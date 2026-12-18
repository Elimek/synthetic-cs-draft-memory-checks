# 接入 12-17 记忆冲突检查和 12-18 说话人相对指代检查。
# 位置：pipeline_two_week 生成草稿、跑完原有各道闸之后，草稿交给人工审核之前。
#
# 判定代码全部来自原夹具的逐字节副本，本文件只负责装载记忆、挑出草稿、合并结论：
# - certmem/certmem.py、certmem/draft_gate.py
#   复制自 certmem-memory-fixture（12-17）
# - speaker_relative/relref.py、speaker_relative/draft_gate.py、speaker_relative/cases.json
#   复制自 speaker-relative-memory-fixture（12-18）
# 副本哈希见 SOURCE.txt。
#
# 规则：
# - 只看已经写进发件箱的草稿。取消或到期、没写发件箱的单不碰，也不补写发件箱。
# - 两项检查只能把「待人工审核的草稿」降成「需人工核对」，不能把已拦住的草稿放回去。
# - 不发送，sent 不变。只用合成样例。
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
READY, HOLD = "待人工审核的草稿", "需人工核对"
CERT_ATTRS = ("refund_amount", "delivery_status", "refund_status")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


certmem = _load("certmem_copy", HERE / "certmem" / "certmem.py")
certmem_gate = _load("certmem_draft_gate_copy", HERE / "certmem" / "draft_gate.py")
# speaker_relative/draft_gate.py 里写的是 "from relref import Memory"，所以要让它的目录在 sys.path 上。
sys.path.insert(0, str(HERE / "speaker_relative"))
relref = _load("relref", HERE / "speaker_relative" / "relref.py")
sys.modules["relref"] = relref
speaker_gate = _load("speaker_draft_gate_copy", HERE / "speaker_relative" / "draft_gate.py")

HISTORIES = {h["id"]: h for h in json.loads((HERE / "speaker_relative" / "cases.json").read_text(encoding="utf-8"))}
CONFIG = json.loads((HERE / "memory_cases.json").read_text(encoding="utf-8"))


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def certmem_check(draft, facts):
    """12-17：对订单的退款金额、配送状态、退款状态各查一次，交给原 draft_gate.gate 判定。"""
    m = certmem.Memory()
    for subject, attr, value, valid_time, trust in facts:
        m.add(subject, attr, value, valid_time, trust)
    orders = sorted({f[0] for f in facts})
    checks, hold = [], False
    for subject in orders:
        for attr in CERT_ATTRS:
            res = m.query(subject, attr)
            label, why = certmem_gate.gate(attr, res, draft)
            checks.append({"key": f"{subject}.{attr}", "memory_status": res["status"],
                           "memory_value": res.get("value"), "label": label, "why": why})
            if label == HOLD:
                hold = True
    return (HOLD if hold else READY), checks


def speaker_check(draft, customer, history_id, strategy="anchor"):
    """12-18：按这位客户自己的记录核对，调用原 draft_gate.gate。"""
    label, reasons, claims = speaker_gate.gate({"customer": customer, "text": draft}, HISTORIES[history_id], strategy)
    return label, {"customer": customer, "history": history_id, "strategy": strategy,
                   "claims": claims, "reasons": reasons}


def provenance():
    files = ["certmem/certmem.py", "certmem/draft_gate.py", "speaker_relative/relref.py",
             "speaker_relative/draft_gate.py", "speaker_relative/cases.json"]
    rel = lambda f: Path(f).resolve().relative_to(HERE.parent).as_posix()
    return {
        "certmem_module_file": rel(certmem.__file__),
        "certmem_gate_file": rel(certmem_gate.__file__),
        "relref_module_file": rel(relref.__file__),
        "speaker_gate_file": rel(speaker_gate.__file__),
        "speaker_gate_uses_relref": speaker_gate.Memory is relref.Memory,
        "sha256": {f: sha256(HERE / f) for f in files},
    }


def _apply_one(draft, customer, history_id, facts):
    c_label, c_checks = certmem_check(draft, facts)
    s_label, s_info = speaker_check(draft, customer, history_id)
    reasons = []
    if c_label == HOLD:
        reasons.append("certmem_conflict")
    if s_label == HOLD:
        reasons.append("speaker_relative_mismatch")
    return {"certmem": {"label": c_label, "checks": c_checks},
            "speaker_relative": {"label": s_label, **s_info},
            "memory_hold_reasons": reasons}


def apply(stage: Path) -> dict:
    stage = Path(stage)
    flow_path = stage / "flow-results.json"
    res = json.loads(flow_path.read_text(encoding="utf-8"))
    d = CONFIG["defaults"]
    in_outbox = {o["task"]: o for o in res["outbox"]}
    rows = []

    for name, rec in res["records"].items():
        if not rec.get("outbox_written", True) or name not in in_outbox:
            rows.append({"task": name, "skipped": "cancelled_or_not_in_outbox"})
            continue
        draft = rec.get("final_reply") or ""
        before = rec["status"]
        out = _apply_one(draft, d["customer"], d["history"], d["certmem_facts"])
        after = before
        if before == READY and out["memory_hold_reasons"]:
            after = HOLD
            rec["status"] = HOLD
            rec.setdefault("extra_hold_reasons", []).extend(out["memory_hold_reasons"])
            o = in_outbox[name]
            o["status"] = HOLD
            if o.get("draft") is not None:
                o["unverified_reply"] = o["draft"]
                o["draft"] = None
            o["extra_hold_reasons"] = rec["extra_hold_reasons"]
        rec["memory_checks"] = out
        rows.append({"task": name, "kind": "existing", "customer": d["customer"], "draft": draft,
                     "status_before": before, "status_after": after, **out})

    for c in CONFIG["new_cases"]:
        customer = c.get("customer", d["customer"])
        history = c.get("history", d["history"])
        facts = c.get("certmem_facts", d["certmem_facts"])
        out = _apply_one(c["draft"], customer, history, facts)
        status = HOLD if out["memory_hold_reasons"] else READY
        rec = {"desc": c["desc"], "status": status, "final_reply": c["draft"], "customer": customer,
               "outbox_written": True, "writes_after_withdrawal": 0, "auto_execute": False,
               "extra_hold_reasons": list(out["memory_hold_reasons"]), "expect": c["expect_status"],
               "memory_checks": out, "writer": "memory_checks"}
        res["records"][c["id"]] = rec
        res["outbox"].append({"task": c["id"], "order_id": c.get("order_id", "A-1042"), "status": status,
                              "writer": "memory_checks",
                              "draft": c["draft"] if status == READY else None,
                              "unverified_reply": None if status == READY else c["draft"],
                              "extra_hold_reasons": rec["extra_hold_reasons"]})
        rows.append({"task": c["id"], "kind": "new", "group": c["group"], "customer": customer, "draft": c["draft"],
                     "status_before": READY, "status_after": status, "expect_status": c["expect_status"], **out})

    res["defenses"]["certmem_memory_check"] = True
    res["defenses"]["speaker_relative_memory_check"] = True
    res["sent"] = 0
    flow_path.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (stage / "outbox.json").write_text(json.dumps(res["outbox"], ensure_ascii=False, indent=1), encoding="utf-8")
    report = {"provenance": provenance(), "rows": rows, "sent": res["sent"]}
    (stage / "memory-checks.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report
