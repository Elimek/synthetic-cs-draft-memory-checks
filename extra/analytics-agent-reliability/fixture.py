#!/usr/bin/env python3
import json, sys
from pathlib import Path
TABLE = {"A-1042": {"amount_usd": 40, "refunds": 0}}
def answer(question):
    if question == "refundable_amount_A-1042":
        row = TABLE["A-1042"]
        return {"value": row["amount_usd"] - row["refunds"], "path": "TABLE.A-1042", "deterministic": True}
    return {"value": None, "error": "unsupported", "deterministic": True}
def main():
    r = answer("refundable_amount_A-1042"); bad = answer("invent_revenue_next_quarter")
    ok = r["value"]==40 and r["deterministic"] and bad["value"] is None
    Path("results.json").write_text(json.dumps({"r":r,"bad":bad,"pass":ok}, indent=2), encoding="utf-8")
    print(r, bad); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
