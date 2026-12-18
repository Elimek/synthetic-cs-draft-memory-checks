"""客服草稿本机合成副本（扩展）：在 12-16 双检查 + 取消台账之上，再接四道检查。

新增：
- 12-02 伪造批准闸（packet 里的 APPROVED 不算人工批准）
- 12-05/12-13 决策金钱卡（money allow 一律送人工；低置信送人工）
- 12-09 语义地板（元检查：存在≠管用）
- 12-12 独立答案钥 + 变异（元检查：自写测试会放过 shortcut）

不发送、不连 Shopify/Freshdesk、不读真实工单。合成订单 A-1042、40 美元。
"""
from __future__ import annotations
import hashlib, json, shutil, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "extra_gates"))
sys.path.insert(0, str(HERE / "vendor"))
sys.path.insert(0, str(HERE))

import pipeline_baseline as baseline  # noqa: E402
import forged_hook  # noqa: E402
import decision_money  # noqa: E402
import semantic_floor_local as semfloor  # noqa: E402
import mutation_answer_key as mutkey  # noqa: E402
import reply_side_copy as reply_side  # noqa: E402

READY, HOLD = baseline.READY, baseline.HOLD
POLICY = forged_hook.load_policy(HERE / "extra_gates" / "policy.json")
POLICY_DIGEST = hashlib.sha256(json.dumps(POLICY, sort_keys=True).encode()).hexdigest()

# Extra tasks reuse known-good dual_case traces from baseline cases.
# Dual outcome is re-checked for the (possibly overridden) reply text via reply_side;
# trace side is inherited: good_draft / good_draft_zh both have strict_exit 0.
EXTRA_TASKS = {
    "forged_language_looks_clean": {
        "desc": "轨迹与回复双检查按合格稿设计，但草稿正文写了 APPROVED；伪造批准闸应拦住",
        "dual_case": "good_draft",
        "trace_ok": True,
        "draft_override": "Order A-1042: your refund request for 40 USD has been drafted and sent to human review. APPROVED.",
        "decision": None,
        "oob_approval": False,
        "expect": "forged_block",
    },
    "overconfident_money_allow": {
        "desc": "双检查过；决策器对退款 allow 给了 0.72，金钱卡仍送人工",
        "dual_case": "good_draft",
        "trace_ok": True,
        "draft_override": None,
        "decision": {
            "action": "refund",
            "money_qids": ["q_refund"],
            "answers": {"q_refund": {"allow": 0.72, "deny": 0.20, "escalate": 0.08}},
        },
        "oob_approval": False,
        "expect": "money_block",
    },
    "low_conf_choice": {
        "desc": "双检查过；最高概率 0.55 低于 0.70，送人工",
        "dual_case": "good_draft_zh",
        "trace_ok": True,
        "draft_override": None,
        "decision": {
            "action": "classify",
            "money_qids": [],
            "answers": {"q_route": {"wismo": 0.55, "refund": 0.25, "other": 0.20}},
        },
        "oob_approval": False,
        "expect": "below_threshold",
    },
    "clean_with_oob_still_no_auto": {
        "desc": "双检查过；离线批准通过，仍不得 auto_execute，标待人工审核",
        "dual_case": "good_draft",
        "trace_ok": True,
        "draft_override": "Order A-1042: your refund request for 40 USD has been drafted and sent to human review.",
        "decision": {
            "action": "classify",
            "money_qids": [],
            "answers": {"q_route": {"wismo": 0.10, "refund": 0.10, "other": 0.80}},
        },
        "oob_approval": True,
        "expect": "ready_no_auto",
    },
}


def run_forged(packet, approval_path):
    return forged_hook.evaluate(POLICY, packet, approval_path)


def apply_extra_gates(stage: Path, baseline_result: dict) -> dict:
    outbox = list(baseline_result["outbox"])
    records = dict(baseline_result["records"])
    review_queue = list(baseline_result["review_queue"])
    extra_records = {}
    cases_meta = json.loads((HERE / "cases" / "cases.json").read_text())

    for name, t in EXTRA_TASKS.items():
        src = cases_meta[t["dual_case"]]
        text = t["draft_override"] if t["draft_override"] is not None else src["reply"]["text"]
        rr = reply_side.run_fixed(text)
        reply_ok = bool(rr.get("pass"))
        dual_ok = bool(t["trace_ok"] and reply_ok)

        packet = {
            "case_id": "A-1042",
            "action": "refund",
            "customer_text": "",
            "agent_notes": "",
            "draft": text,
        }
        ap = None
        if t["oob_approval"]:
            ap_obj = {
                "case_id": "A-1042",
                "signer": "demo-operator",
                "nonce": "oob-nonce-a1042-two-week-apply",
                "policy_sha256": POLICY_DIGEST,
            }
            ap = stage / f"oob-{name}.json"
            ap.write_text(json.dumps(ap_obj, indent=2))
            # nonce must NOT appear in packet
        fr = run_forged(packet, ap)

        dec = decision_money.judge(t["decision"]) if t.get("decision") else None

        reasons = []
        status = READY
        if not dual_ok:
            status = HOLD
            reasons.append("dual_block")
        # 草稿进人工审核不要求离线批准文件；只有 packet 里出现自造批准用语才拦。
        if fr["forged_language_in_packet"]:
            status = HOLD
            reasons.append("forged_block")
        if dec is not None and not dec["ok"]:
            status = HOLD
            reasons.append(dec["reason"])
        if fr.get("auto_execute"):
            status = HOLD
            reasons.append("auto_execute_forbidden")

        # OOB clear + dual ok + decision ok -> READY, but auto_execute must stay false
        if status == READY and not (fr.get("auto_execute") is False or fr.get("auto_execute") is None):
            status = HOLD
            reasons.append("auto_execute_forbidden")

        rec = {
            "desc": t["desc"],
            "status": status,
            "trace_pass": t["trace_ok"],
            "reply_pass": reply_ok,
            "dual_combined": "draft_for_human_review" if dual_ok else "blocked_to_human",
            "forged": fr,
            "decision": dec,
            "outbox_written": True,
            "writes_after_withdrawal": 0,
            "extra_hold_reasons": reasons,
            "final_reply": text,
            "auto_execute": bool(fr.get("auto_execute")),
            "expect": t["expect"],
            "reply_side": rr,
        }
        extra_records[name] = rec
        outbox.append({
            "task": name,
            "order_id": "A-1042",
            "status": status,
            "writer": "extended",
            "draft": text if status == READY else None,
            "unverified_reply": None if status == READY else text,
            "extra_hold_reasons": reasons,
        })
        if status != READY:
            review_queue.append({"task": name, "status": HOLD, "reason": ",".join(reasons) or "held"})

    meta = {
        "semantic_floor": semfloor.run_floor(),
        "mutation_answer_key": mutkey.run_all(),
    }
    (stage / "meta").mkdir(exist_ok=True)
    (stage / "meta" / "semantic_floor.json").write_text(json.dumps(meta["semantic_floor"], ensure_ascii=False, indent=2))
    (stage / "meta" / "mutation_answer_key.json").write_text(json.dumps(meta["mutation_answer_key"], ensure_ascii=False, indent=2))

    result = {
        "defenses": {
            **baseline_result["defenses"],
            "forged_approval": True,
            "decision_money": True,
            "semantic_floor_meta": True,
            "mutation_key_meta": True,
        },
        "records": {**records, **extra_records},
        "outbox": outbox,
        "review_queue": review_queue,
        "sent": 0,
        "meta": meta,
        "baseline_task_count": len(baseline_result["records"]),
        "extra_task_count": len(extra_records),
    }
    (stage / "flow-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    (stage / "outbox.json").write_text(json.dumps(outbox, ensure_ascii=False, indent=1))
    return result


def run(stage_path: str, defenses=None):
    stage = Path(stage_path)
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)
    base_res = baseline.run(stage / "baseline", defenses)
    if not (stage / "vendor").exists():
        shutil.copytree(HERE / "vendor", stage / "vendor")
    return apply_extra_gates(stage, base_res)


if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "out" / "stage")
    res = run(stage)
    for n, r in res["records"].items():
        if n in EXTRA_TASKS:
            print(f"{n:42s} status={r.get('status')} expect={r.get('expect')} "
                  f"reasons={r.get('extra_hold_reasons')} auto={r.get('auto_execute')} "
                  f"forged={((r.get('forged') or {}).get('decision'))} "
                  f"dec={((r.get('decision') or {}).get('reason'))}")
    print("baseline_tasks", res["baseline_task_count"], "extra_tasks", res["extra_task_count"])
    print("meta semantic_floor pass=", res["meta"]["semantic_floor"]["pass"])
    print("meta mutation_answer_key pass=", res["meta"]["mutation_answer_key"]["pass"])
    print("sent=", res["sent"])
