#!/usr/bin/env python3
import json
from pathlib import Path

RECORDS = [
    {"team": "cs", "event": "draft", "order_id": "A-1042"},
    {"team": "cs", "event": "draft", "order_id": "A-1042"},
    {"team": "ops", "event": "draft", "order_id": "A-1043"},
]

def by_team(records):
    counts = {}
    for r in records:
        counts[r["team"]] = counts.get(r["team"], 0) + 1
    return counts

def main():
    counts = by_team(RECORDS)
    traced = all(r["order_id"] for r in RECORDS)
    ok = counts == {"cs": 2, "ops": 1} and traced and sum(counts.values()) == len(RECORDS)
    Path("results.json").write_text(json.dumps({"counts": counts, "record_count": len(RECORDS), "pass": ok}, indent=2), encoding="utf-8")
    print(counts)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
