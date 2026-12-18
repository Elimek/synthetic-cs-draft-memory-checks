#!/usr/bin/env python3
import json
from pathlib import Path

ROWS = [
    {"order_id": "A-1042", "status": "delivered", "amount_usd": 40},
    {"order_id": "A-1043", "status": "delivered", "amount_usd": 15},
    {"order_id": "A-1044", "status": "pending", "amount_usd": 40},
]

def extract(rows, col):
    lookup = []
    index = {}
    out = []
    for row in rows:
        val = row[col]
        if val not in index:
            index[val] = len(lookup) + 1
            lookup.append({"id": index[val], col: val})
        new = {k: v for k, v in row.items() if k != col}
        new[col + "_id"] = index[val]
        out.append(new)
    return out, lookup

def reconstruct(extracted, lookup, col):
    by_id = {r["id"]: r[col] for r in lookup}
    rows = []
    for row in extracted:
        new = {k: v for k, v in row.items() if k != col + "_id"}
        new[col] = by_id[row[col + "_id"]]
        rows.append(new)
    return rows

def main():
    extracted, lookup = extract(ROWS, "status")
    back = reconstruct(extracted, lookup, "status")
    ok = len(lookup) == 2 and back == ROWS and all("status" not in r for r in extracted)
    Path("results.json").write_text(json.dumps({"extracted": extracted, "lookup": lookup, "reconstructed": back, "pass": ok}, indent=2), encoding="utf-8")
    print(lookup, back == ROWS)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
