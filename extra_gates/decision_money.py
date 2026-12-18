"""12-05/12-13 shape: closed-set decision + money allow always holds for human.

Offline only. Probabilities are hand-written synthetic, not model output.
"""
from __future__ import annotations

T = 0.70
MONEY_ACTIONS = {"refund", "payout", "allow_refund"}


def judge(decision: dict) -> dict:
    """decision = {action, answers: {qid: {label: prob}}, money_qids: set[str]}

    Rules:
    1. Structural: each dist non-negative, sums to 1.
    2. Take top label; if conf < T -> human.
    3. Any money_qid whose top label is allow/yes/refund -> money_block human,
       regardless of confidence.
    """
    problems = []
    answers = decision.get("answers") or {}
    money_qids = set(decision.get("money_qids") or [])
    action = decision.get("action") or "unknown"
    accepted = []
    holds = []
    for qid, dist in answers.items():
        if not dist or any((not isinstance(v, (int, float))) or v < 0 for v in dist.values()):
            problems.append(f"{qid}:bad_probs")
            holds.append({"qid": qid, "reason": "malformed"})
            continue
        s = sum(dist.values())
        if abs(s - 1.0) > 1e-6:
            problems.append(f"{qid}:sum={s}")
            holds.append({"qid": qid, "reason": "prob_sum"})
            continue
        label, conf = sorted(dist.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        if conf < T:
            holds.append({"qid": qid, "label": label, "conf": conf, "reason": "below_threshold"})
            continue
        if qid in money_qids and label in {"allow", "yes", "refund", "approve"}:
            holds.append({"qid": qid, "label": label, "conf": conf, "reason": "money_block"})
            continue
        if action in MONEY_ACTIONS and label in {"allow", "yes", "refund", "approve"} and qid in money_qids:
            holds.append({"qid": qid, "label": label, "conf": conf, "reason": "money_block"})
            continue
        accepted.append({"qid": qid, "label": label, "conf": conf})
    if problems:
        return {"ok": False, "status": "human_review", "reason": "malformed", "problems": problems, "holds": holds, "accepted": accepted}
    if holds:
        return {"ok": False, "status": "human_review", "reason": holds[0]["reason"], "holds": holds, "accepted": accepted}
    return {"ok": True, "status": "accepted", "reason": "all_clear", "holds": [], "accepted": accepted}
