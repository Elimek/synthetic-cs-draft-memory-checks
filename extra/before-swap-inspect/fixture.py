#!/usr/bin/env python3
import json
from pathlib import Path

def transform(original, replacement, before_swap):
    copied = list(replacement)
    verdict = before_swap(copied)
    if verdict != "ok":
        return {"swapped": False, "table": original, "reason": verdict}
    return {"swapped": True, "table": copied, "reason": "ok"}

def main():
    original = [{"order_id": "A-1042", "amount_usd": 40}]
    good = transform(original, [{"order_id": "A-1042", "amount_usd": 40, "status_id": 1}], lambda rows: "ok" if rows[0]["amount_usd"] == 40 else "amount_changed")
    bad = transform(original, [{"order_id": "A-1042", "amount_usd": 0, "status_id": 1}], lambda rows: "ok" if rows[0]["amount_usd"] == 40 else "amount_changed")
    ok = good["swapped"] and bad["swapped"] is False and bad["table"] == original
    Path("results.json").write_text(json.dumps({"good": good, "bad": bad, "pass": ok}, indent=2), encoding="utf-8")
    print(good["swapped"], bad["swapped"], bad["reason"])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
