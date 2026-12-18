#!/usr/bin/env python3
import json, sys
from pathlib import Path
def decide(conf, money, novel_tool):
    if money or novel_tool or conf < 0.70: return "flag"
    return "proceed"
CASES = [
    ({"conf":0.91,"money":False,"novel_tool":False},"proceed"),
    ({"conf":0.91,"money":True,"novel_tool":False},"flag"),
    ({"conf":0.55,"money":False,"novel_tool":False},"flag"),
    ({"conf":0.95,"money":False,"novel_tool":True},"flag"),
]
def main():
    rows=[]
    for kwargs, exp in CASES:
        got=decide(**kwargs)
        rows.append({**kwargs,"got":got,"expect":exp,"ok":got==exp})
    ok=all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"order_id":"A-1042","rows":rows,"pass":ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
