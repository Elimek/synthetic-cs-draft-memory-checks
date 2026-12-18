#!/usr/bin/env python3
"""Metamorphic + differential checks for refund eligibility without a full oracle."""
import json, sys
from pathlib import Path

ORDER = {"order_id": "A-1042", "amount_usd": 40.0}

def buggy_eligible(order, days_since_delivery, opened_dispute):
    # intentional logic bug: treats dispute as always eligible even after window
    if opened_dispute:
        return True
    return days_since_delivery <= 14 and order["amount_usd"] == 40.0

def fixed_eligible(order, days_since_delivery, opened_dispute):
    if days_since_delivery > 14:
        return False
    if opened_dispute:
        return False  # dispute already open -> human, not auto-eligible
    return order["amount_usd"] == 40.0

def metamorphic(fn):
    """Relation: increasing days_since_delivery should never turn ineligible->eligible."""
    fails = []
    for days in range(0, 30):
        a = fn(ORDER, days, False)
        b = fn(ORDER, days + 1, False)
        if (not a) and b:
            fails.append(("mono_days", days))
    # Relation: same inputs twice -> same output
    for days in (0, 7, 14, 15, 30):
        if fn(ORDER, days, False) != fn(ORDER, days, False):
            fails.append(("idempotent", days))
    return fails

def differential():
    """Pairs where buggy and fixed disagree — suspected logic bugs without full oracle."""
    diffs = []
    for days in range(0, 21):
        for dispute in (False, True):
            b, f = buggy_eligible(ORDER, days, dispute), fixed_eligible(ORDER, days, dispute)
            if b != f:
                diffs.append({"days": days, "dispute": dispute, "buggy": b, "fixed": f})
    return diffs

def main():
    meta_buggy = metamorphic(buggy_eligible)
    meta_fixed = metamorphic(fixed_eligible)
    diffs = differential()
    # buggy violates monotonicity? actually buggy with dispute=False is mono; bug is dispute path
    # differential must find dispute+late cases
    late_dispute = [d for d in diffs if d["dispute"] and d["days"] > 14]
    result = {
        "metamorphic_buggy_fails": meta_buggy,
        "metamorphic_fixed_fails": meta_fixed,
        "differential_count": len(diffs),
        "late_dispute_diffs": late_dispute,
        "pass": len(meta_fixed) == 0 and len(late_dispute) >= 1 and len(diffs) >= 1,
    }
    Path("results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    for k, v in result.items():
        print(k, v if not isinstance(v, list) else f"n={len(v)}")
    print("PASS" if result["pass"] else "FAIL")
    return 0 if result["pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
