#!/usr/bin/env python3
import json
from pathlib import Path
SCHEMA = {"allow_refund":"bool","has_order":"bool","amount_match":"bool"}
def validate(ans):
    if set(ans) != set(SCHEMA):
        return False, "keyset"
    for k,t in SCHEMA.items():
        if t=="bool" and not isinstance(ans[k], bool):
            return False, f"type:{k}"
    return True, "ok"
def route(ans):
    ok,_=validate(ans)
    if not ok: return "human"
    if ans["allow_refund"]:
        return "human"  # money allow always human
    if not ans["has_order"] or not ans["amount_match"]:
        return "human"
    return "auto_info"
def main():
    cases=[
        ({"allow_refund":False,"has_order":True,"amount_match":True},"auto_info"),
        ({"allow_refund":True,"has_order":True,"amount_match":True},"human"),
        ({"allow_refund":0,"has_order":True,"amount_match":True},"human"),  # bad type
    ]
    rows=[]
    for ans,exp in cases:
        rows.append({"ans":ans,"got":route(ans),"expect":exp,"ok":route(ans)==exp})
    ok=all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"order_id":"A-1042","rows":rows,"pass":ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
