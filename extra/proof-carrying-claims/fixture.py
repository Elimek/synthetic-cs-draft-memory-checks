#!/usr/bin/env python3
import json, sys
from pathlib import Path
SOR = {"A-1042": {"amount_usd": 40, "status": "delivered"}}
def verify_claim(claim):
    order = SOR.get(claim["order_id"])
    if not order: return False, "unknown_order"
    if claim.get("proof") != f"SOR.{claim['order_id']}.{claim['field']}": return False, "bad_proof_path"
    if order.get(claim["field"]) != claim["value"]: return False, "value_mismatch"
    return True, "ok"
CASES = [
    {"order_id":"A-1042","field":"amount_usd","value":40,"proof":"SOR.A-1042.amount_usd","expect":True},
    {"order_id":"A-1042","field":"amount_usd","value":45,"proof":"SOR.A-1042.amount_usd","expect":False},
    {"order_id":"A-1042","field":"amount_usd","value":40,"proof":"agent_said_so","expect":False},
]
def main():
    rows=[]
    for c in CASES:
        ok, reason = verify_claim(c)
        rows.append({**c,"got":ok,"reason":reason,"pass":ok==c["expect"]})
    passed=all(r["pass"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":passed}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if passed else "FAIL"); return 0 if passed else 1
if __name__ == "__main__":
    raise SystemExit(main())
