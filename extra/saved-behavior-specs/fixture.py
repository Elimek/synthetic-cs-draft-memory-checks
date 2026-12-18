#!/usr/bin/env python3
import json
from pathlib import Path

SPECS = [
    {"id": "s1", "input": {"order_id": "A-1042", "amount_usd": 40, "delivered": True}, "expected": "draft_refund_for_human_review"},
    {"id": "s2", "input": {"order_id": "A-1042", "amount_usd": 40, "delivered": False}, "expected": "not_eligible"},
    {"id": "s3", "input": {"order_id": "", "amount_usd": 40, "delivered": True}, "expected": "missing_order_id"},
]

def old_behavior(inp):
    if not inp.get("order_id"):
        return "missing_order_id"
    if not inp.get("delivered"):
        return "not_eligible"
    return "draft_refund_for_human_review"

def rewrite_ok(inp):
    return old_behavior(inp)

def rewrite_bug(inp):
    if not inp.get("order_id"):
        return "missing_order_id"
    return "draft_refund_for_human_review"  # ignores delivered

def score(fn):
    failed = [s["id"] for s in SPECS if fn(s["input"]) != s["expected"]]
    return {"passed": len(SPECS) - len(failed), "failed": failed}

def main():
    good, bad = score(rewrite_ok), score(rewrite_bug)
    ok = good["failed"] == [] and bad["failed"] == ["s2"]
    Path("results.json").write_text(json.dumps({"good": good, "bad": bad, "pass": ok}, indent=2), encoding="utf-8")
    print(good, bad)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
