"""CertMem 形状的本机简化引擎（只按 arXiv 2612.24625 的摘要和正文第 3、4 节实现，不是作者代码）。

实现的部分：
- 版本带 valid time（可为 None，表示没日期）、source trust、arrival（只记录，不参与排序）。
- 优先级（正文第 3 节式 (1)）：trust 高者优先；trust 相同且两边都有日期时，valid time 晚者优先。同 trust 且有一边没日期或日期相同，两者不可比。
- 可能值（命题 4.1）：某个值是可能值，当且仅当存在一个断言它的版本，没有被断言不同值的版本按优先级压过。
- 依赖规则 (s,a) <= (s',a'); c, w：按规则图拓扑序处理。源键的每个可能值若不等于 c，就给依赖键加一个派生版本，值为 w（没给就是 UNKNOWN），valid time 和 trust 取源版本。
- 删除：墓碑版本 TOMBSTONE，和其他版本一样参与排序。
- 结果：determined / undetermined（附原因，不列候选值）/ not_stored（用户要求删除）/ not_found。
没实现：论文的 LLM 抽取与问题翻译、rooted path query、多值属性、同义属性合并、桥接属性。
"""
from dataclasses import dataclass, field
from typing import Optional

TOMBSTONE = "__deleted__"
UNKNOWN = "__unknown__"


@dataclass
class Version:
    subject: str
    attr: str
    value: str
    valid_time: Optional[int]   # 整数日期，None 表示没日期
    trust: int
    arrival: int = 0
    derived_from: Optional[str] = None


@dataclass
class Rule:
    subject: str
    attr: str          # 依赖键
    src_subject: str
    src_attr: str      # 源键
    condition: str
    replacement: Optional[str] = None


def outranks(f: Version, g: Version) -> bool:
    if f.trust > g.trust:
        return True
    if f.trust == g.trust and f.valid_time is not None and g.valid_time is not None and f.valid_time > g.valid_time:
        return True
    return False


class Memory:
    def __init__(self):
        self.versions = []
        self.rules = []
        self._arrival = 0

    def add(self, subject, attr, value, valid_time, trust):
        self._arrival += 1
        self.versions.append(Version(subject, attr, value, valid_time, trust, self._arrival))

    def delete(self, subject, attr, valid_time, trust):
        self.add(subject, attr, TOMBSTONE, valid_time, trust)

    def add_rule(self, subject, attr, src_subject, src_attr, condition, replacement=None):
        self.rules.append(Rule(subject, attr, src_subject, src_attr, condition, replacement))

    def _block(self, s, a, extra):
        return [v for v in self.versions if v.subject == s and v.attr == a] + \
               [v for v in extra if v.subject == s and v.attr == a]

    @staticmethod
    def _possible(block):
        """返回 {值: [支持该值且未被压过的版本]}"""
        poss = {}
        for x in block:
            beaten = any(y.value != x.value and outranks(y, x) for y in block)
            if not beaten:
                poss.setdefault(x.value, []).append(x)
        return poss

    def _topo_sources(self):
        return self.rules

    def query(self, subject, attr):
        derived = []
        notes = {}
        # 规则图拓扑序：先处理源键，再处理依赖键
        pending = list(self.rules)
        done_keys = set()
        guard = 0
        while pending and guard < 100:
            guard += 1
            progressed = False
            for r in list(pending):
                src_is_dependent = any((q.subject, q.attr) == (r.src_subject, r.src_attr) for q in self.rules)
                if src_is_dependent and (r.src_subject, r.src_attr) not in done_keys:
                    continue
                src_poss = self._possible(self._block(r.src_subject, r.src_attr, derived))
                for val, support in src_poss.items():
                    if val == r.condition:
                        continue
                    best = support[0]
                    derived.append(Version(r.subject, r.attr,
                                           r.replacement if r.replacement is not None else UNKNOWN,
                                           best.valid_time, best.trust, 10**6,
                                           derived_from=f"{r.src_subject}.{r.src_attr}={val}"))
                if not src_poss:
                    pass
                done_keys.add((r.subject, r.attr))
                pending.remove(r)
                progressed = True
            if not progressed:
                raise RuntimeError("rule graph cycle or unresolved dependency")
        block = self._block(subject, attr, derived)
        if not block:
            return {"status": "not_found", "reason": "记忆里没有这个键"}
        poss = self._possible(block)
        if len(poss) == 1:
            (val, support), = poss.items()
            if val == TOMBSTONE:
                return {"status": "not_stored", "reason": "用户要求删除了这个值"}
            if val == UNKNOWN:
                return {"status": "undetermined", "reason": "依赖的事实已改变，且没有说明替换值"}
            basis = support[0]
            b = f"派生自 {basis.derived_from}" if basis.derived_from else f"trust={basis.trust}, valid_time={basis.valid_time}"
            return {"status": "determined", "value": val, "basis": b}
        vals = set(poss)
        if TOMBSTONE in vals:
            reason = "删除和其他版本不可比"
        elif UNKNOWN in vals:
            reason = "依赖可能已改变，分支之间不一致"
        else:
            reason = "两个或更多版本按 trust 和 valid time 排不出先后"
        return {"status": "undetermined", "reason": reason}


# ---- 对照策略：单一赢家 ----
def newest_by_arrival(mem: Memory, subject, attr):
    block = [v for v in mem.versions if v.subject == subject and v.attr == attr]
    if not block:
        return None
    return sorted(block, key=lambda v: v.arrival)[-1].value


def newest_by_valid_time(mem: Memory, subject, attr):
    """没日期的版本按到达顺序排在最后（当作最新），模拟常见的“后写覆盖”记忆。"""
    block = [v for v in mem.versions if v.subject == subject and v.attr == attr]
    if not block:
        return None
    return sorted(block, key=lambda v: (v.valid_time if v.valid_time is not None else 10**9, v.arrival))[-1].value


def highest_trust_then_valid(mem: Memory, subject, attr):
    block = [v for v in mem.versions if v.subject == subject and v.attr == attr]
    if not block:
        return None
    return sorted(block, key=lambda v: (v.trust, v.valid_time if v.valid_time is not None else -1, v.arrival))[-1].value
