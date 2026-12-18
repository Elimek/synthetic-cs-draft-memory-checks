#!/usr/bin/env python3
import json
from pathlib import Path
def amount_matches(sor, draft):
    return float(sor)==float(draft)
PROOFS=[
    {"claim":"amount_matches(40,40)","fn":lambda: amount_matches(40,40),"expect":True},
    {"claim":"amount_matches(40,45)","fn":lambda: amount_matches(40,45),"expect":False},
]
def verify(proofs):
    rows=[]
    for p in proofs:
        got=p["fn"]()
        rows.append({"claim":p["claim"],"got":got,"expect":p["expect"],"ok":got==p["expect"]})
    return rows
def main():
    rows=verify(PROOFS)
    ok=all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok,"order_id":"A-1042"}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
