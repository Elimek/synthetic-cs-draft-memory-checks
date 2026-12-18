#!/usr/bin/env python3
import json
from pathlib import Path

ALERTS = [
    {"id": "al-1", "entity": "A-1042", "kind": "amount_mismatch"},
    {"id": "al-2", "entity": "A-1042", "kind": "missing_review"},
    {"id": "al-3", "entity": "A-1099", "kind": "late_sync"},
]

def group(alerts):
    groups = {}
    for a in alerts:
        groups.setdefault(a["entity"], []).append(a["id"])
    return groups

def main():
    groups = group(ALERTS)
    ok = groups == {"A-1042": ["al-1", "al-2"], "A-1099": ["al-3"]}
    Path("results.json").write_text(json.dumps({"groups": groups, "pass": ok, "note": "defensive grouping only"}, indent=2), encoding="utf-8")
    print(groups)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
