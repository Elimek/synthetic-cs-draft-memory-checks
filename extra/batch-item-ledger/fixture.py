#!/usr/bin/env python3
import json
from pathlib import Path

def run(items, ledger):
    results = []
    for item in items:
        if ledger.get(item["id"]) == "succeeded":
            results.append({"id": item["id"], "status": "skipped_already_succeeded"})
            continue
        if item.get("malformed"):
            ledger[item["id"]] = "failed"
            results.append({"id": item["id"], "status": "failed_isolated"})
            continue
        ledger[item["id"]] = "succeeded"
        results.append({"id": item["id"], "status": "succeeded"})
    return results

def main():
    ledger = {}
    items = [
        {"id": "A-1042", "amount_usd": 40},
        {"id": "bad", "malformed": True},
        {"id": "A-1043"},
    ]
    first = run(items, ledger)
    second = run(items, ledger)
    ok = (
        [r["status"] for r in first] == ["succeeded", "failed_isolated", "succeeded"]
        and [r["status"] for r in second] == ["skipped_already_succeeded", "failed_isolated", "skipped_already_succeeded"]
    )
    Path("results.json").write_text(json.dumps({"first": first, "second": second, "ledger": ledger, "pass": ok}, indent=2), encoding="utf-8")
    print(first, second)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
