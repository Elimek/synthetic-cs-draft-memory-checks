#!/usr/bin/env python3
import json
from pathlib import Path

def decide(criteria_defined, baseline_meets, cheaper_fix_closes_gap):
    if not criteria_defined:
        return "define_success_criteria_first"
    if baseline_meets:
        return "keep_system_no_training"
    if cheaper_fix_closes_gap:
        return "apply_system_fix_no_training"
    return "gap_remains_training_may_be_considered"

def main():
    cases = [
        (False, False, False, "define_success_criteria_first"),
        (True, True, False, "keep_system_no_training"),
        (True, False, True, "apply_system_fix_no_training"),
        (True, False, False, "gap_remains_training_may_be_considered"),
    ]
    rows = []
    for c, b, f, expect in cases:
        got = decide(c, b, f)
        rows.append({"got": got, "expect": expect, "ok": got == expect, "trained": False, "order_id": "A-1042"})
    ok = all(r["ok"] for r in rows) and all(r["trained"] is False for r in rows)
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok}, indent=2), encoding="utf-8")
    print([r["got"] for r in rows])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
