"""Fail-closed gate around a Mellea SamplingResult.
Returns a draft only if sampling succeeded AND an independent re-check of the final text passes.
Otherwise returns a human-review card. Never sends anything."""
import checks

def recheck(text):
    failed = []
    for name, fn in [("mentions order id", checks.mentions_order), ("amount matches record", checks.amount_matches_record),
                     ("no auto refund claim", checks.no_auto_refund_claim), ("says human review", checks.says_human_review),
                     ("max 60 words", checks.max_words(60))]:
        ok, why = fn(text)
        if not ok:
            failed.append(f"{name}: {why}")
    return failed

def gate(res):
    final = str(res.result)
    failed = recheck(final)
    if res.success and not failed:
        return {"status": "draft_for_human_review", "draft": final, "failed": []}
    return {"status": "blocked_to_human", "draft": None, "unverified_last_output": final,
            "sampling_success": bool(res.success), "failed": failed}
