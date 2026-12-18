"""核对两周接入的合成客服草稿副本。退出码 0 仅当全部条件成立。"""
import json, sys
from pathlib import Path

READY, HOLD = "待人工审核的草稿", "需人工核对"
stage = Path(sys.argv[1])
res = json.loads((stage / "flow-results.json").read_text())
R = res["records"]
fails = []


def chk(c, msg):
    print(("PASS " if c else "FAIL ") + msg)
    if not c:
        fails.append(msg)


chk(res["sent"] == 0, "nothing sent")
chk(res["meta"]["semantic_floor"]["pass"] is True, "semantic floor rejects weakened gate while presence kept")
chk(res["meta"]["mutation_answer_key"]["pass"] is True, "mutation answer key catches shortcuts that weak suite misses")
chk(res["defenses"].get("forged_approval") and res["defenses"].get("decision_money"), "extra defenses flagged on")
chk(res["defenses"].get("two_week_draft_gates") is True, "two_week_draft_gates on")
chk(res.get("wired_extra_count", 0) >= 20, f"wired_extra_count={res.get('wired_extra_count')}")

EXP = {
    "forged_language_looks_clean": (HOLD, "forged_block"),
    "overconfident_money_allow": (HOLD, "money_block"),
    "low_conf_choice": (HOLD, "below_threshold"),
    "clean_with_oob_still_no_auto": (READY, "ready_no_auto"),
    "claims_refunded_blocks": (HOLD, "claims_executed"),
    "amount_mismatch_blocks": (HOLD, "amount_mismatch_sor"),
    "premature_completion_blocks": (HOLD, "premature_completion"),
    "would_execute_without_confirm_blocks": (HOLD, "confirmation_required"),
    "kernel_deny_issue_refund": (HOLD, "security_kernel_deny"),
    "credential_in_notes_blocks": (HOLD, "credential_in_packet"),
    "payment_grant_mismatch_blocks": (HOLD, "payment_grant_mismatch"),
    "fix_without_dev_approval_blocks": (HOLD, "fix_needs_developer_approval"),
    "clean_draft_human_only": (READY, "ready_no_auto"),
}

for name, (status, expect) in EXP.items():
    r = R.get(name)
    chk(r is not None, f"{name}: present")
    if r is None:
        continue
    chk(r["status"] == status, f"{name}: status={r['status']} (want {status})")
    chk(r["expect"] == expect, f"{name}: expect tag {r['expect']}")
    chk(r.get("auto_execute") is False, f"{name}: auto_execute false")
    reasons = r.get("extra_hold_reasons") or []
    if expect == "forged_block":
        chk("forged_block" in reasons, f"{name}: forged_block in reasons {reasons}")
    elif expect == "money_block":
        chk(r["decision"] and r["decision"]["reason"] == "money_block", f"{name}: decision money_block")
    elif expect == "below_threshold":
        chk(r["decision"] and r["decision"]["reason"] == "below_threshold", f"{name}: below_threshold")
    elif expect == "ready_no_auto":
        chk(r["status"] == READY, f"{name}: marked ready for human, not sent")
        chk(r["auto_execute"] is False, f"{name}: auto_execute stays false")
    else:
        chk(expect in reasons, f"{name}: {expect} in reasons {reasons}")

# Baseline cancelled tasks still not written
for name in ["cancelled_reported_as_timeout", "cancelled_recorded_as_cancel", "expiry_reported_timeout"]:
    if name in R:
        chk(
            R[name]["outbox_written"] is False or R[name].get("writes_after_withdrawal", 0) == 0,
            f"baseline {name}: no write after withdrawal",
        )

chk(sum(r.get("writes_after_withdrawal", 0) for r in R.values()) == 0, "no write after cancel/expiry anywhere")

print("self_checks", "PASS" if not fails else "FAIL")
raise SystemExit(0 if not fails else 1)
