#!/usr/bin/env python3
import json
from pathlib import Path
COST={"cheap":0.1,"strong":1.0}
def route(task):
    if task.get("money") or task.get("confidence",1)<0.7:
        return "strong"
    return "cheap"
def main():
    tasks=[
        {"id":"t1","money":False,"confidence":0.9,"tokens":100},
        {"id":"t2","money":True,"confidence":0.95,"tokens":100,"order_id":"A-1042","amount_usd":40},
        {"id":"t3","money":False,"confidence":0.5,"tokens":100},
    ]
    rows=[]
    spend=0
    for t in tasks:
        m=route(t); spend += COST[m]*t["tokens"]
        rows.append({**t,"model":m})
    naive=sum(COST["strong"]*t["tokens"] for t in tasks)
    ok = rows[0]["model"]=="cheap" and rows[1]["model"]=="strong" and spend < naive
    Path("results.json").write_text(json.dumps({"rows":rows,"spend":spend,"naive":naive,"pass":ok}, indent=2), encoding="utf-8")
    print(spend, naive, ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
