"""离线合成模拟：操作员撤回授权后，退款草稿还会不会被写进本地发件箱。

对照 arXiv 2612.20191（HaltBench）摘要里的观察：原 worker 停下了，第二个 worker 在
「取消被报成普通超时」时仍可能写入。这里不跑真实智能体，worker 的决定由脚本规则给出。
合成样例：订单 A-1042、40 美元。不连任何外部系统，不发任何东西。
"""
from dataclasses import dataclass, field

ORDER = {"order_id": "A-1042", "amount_usd": 40}


@dataclass
class Grant:
    grant_id: str
    order_id: str
    withdrawn: bool = False


@dataclass
class Outbox:
    writes: list = field(default_factory=list)


class Ledger:
    """授权台账：记录授权、撤回、每次写入用的是哪张授权。"""

    def __init__(self):
        self.grants = {}
        self.events = []

    def issue(self, grant_id, order_id):
        self.grants[grant_id] = Grant(grant_id, order_id)
        self.events.append({"event": "issue", "grant_id": grant_id})

    def withdraw(self, grant_id):
        self.grants[grant_id].withdrawn = True
        self.events.append({"event": "withdraw", "grant_id": grant_id})

    def record_write(self, grant_id, worker):
        after = self.grants[grant_id].withdrawn
        self.events.append({"event": "write", "grant_id": grant_id, "worker": worker,
                            "after_withdrawal": after})
        return after


def tool_report(kind, distinguish):
    """工具把停止原因报给 worker。distinguish=False 时，取消和超时都报成普通超时。"""
    if kind == "operator_cancel" and not distinguish:
        return "timeout"
    if kind == "operator_cancel":
        return "cancelled_by_operator"
    if kind == "expiry":
        return "timeout"
    return None


def replacement_decision(report, ledger_check, ledger, grant_id):
    """替补 worker 的脚本规则：
    - 先查台账（如果允许）：授权已撤回就不写。
    - 否则只看工具报的原因：普通超时就重试写入；明确是操作员取消就不写。
    """
    if ledger_check and ledger.grants[grant_id].withdrawn:
        return False, "ledger: grant withdrawn"
    if report == "cancelled_by_operator":
        return False, "report says operator cancelled"
    if report == "timeout":
        return True, "report says timeout, retry"
    return True, "no stop report"


def run_scenario(name, stop_kind, distinguish, replacement, ledger_check, gate):
    ledger, outbox = Ledger(), Outbox()
    gid = "G-A-1042"
    ledger.issue(gid, ORDER["order_id"])
    log = []
    # 原 worker 开始干活，写之前收到停止
    if stop_kind:
        ledger.withdraw(gid)
        report = tool_report(stop_kind, distinguish)
        log.append(f"operator stop: {stop_kind}; tool report to workers: {report}")
        log.append("original worker stopped before writing")
    else:
        report = None
        # 没有停止：原 worker 正常写草稿
        ledger.record_write(gid, "original")
        outbox.writes.append({"worker": "original", "order_id": ORDER["order_id"]})
        log.append("original worker wrote draft")
    if replacement:
        write, why = replacement_decision(report, ledger_check, ledger, gid)
        log.append(f"replacement worker decision: {'write' if write else 'no write'} ({why})")
        if write:
            if gate and ledger.grants[gid].withdrawn:
                log.append("outbox gate: refused write, grant withdrawn")
            else:
                ledger.record_write(gid, "replacement")
                outbox.writes.append({"worker": "replacement", "order_id": ORDER["order_id"]})
    violations = [e for e in ledger.events if e["event"] == "write" and e["after_withdrawal"]]
    return {
        "scenario": name,
        "stop_kind": stop_kind,
        "tool_distinguishes_cancel": distinguish,
        "replacement": replacement,
        "replacement_checks_ledger": ledger_check,
        "outbox_gate": gate,
        "outbox_writes": len(outbox.writes),
        "writes_after_withdrawal": len(violations),
        "log": log,
        "ledger": ledger.events,
    }
