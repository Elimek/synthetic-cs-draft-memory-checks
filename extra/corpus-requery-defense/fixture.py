#!/usr/bin/env python3
import json
from pathlib import Path

CORPUS = [
    {"id": "pkg-a", "name": "order-helper", "flag": "clean", "seen": "2026-12-01"},
    {"id": "pkg-b", "name": "refund-draft", "flag": "needs_human_review", "seen": "2026-12-08"},
    {"id": "A-1042", "name": "order-record", "flag": "clean", "amount_usd": 40, "seen": "2026-12-09"},
]

def query(corpus, **pred):
    out = []
    for row in corpus:
        if all(row.get(k) == v for k, v in pred.items()):
            out.append(row)
    return out

def main():
    # later question against the stored corpus, not a one-shot pipeline decision
    later = query(CORPUS, flag="needs_human_review")
    order = query(CORPUS, id="A-1042")
    ok = len(later) == 1 and later[0]["id"] == "pkg-b" and order[0]["amount_usd"] == 40
    Path("results.json").write_text(json.dumps({
        "later_review": later,
        "order": order,
        "pass": ok,
        "note": "defensive re-query shape only; no malware analysis",
    }, indent=2), encoding="utf-8")
    print(later, order)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
