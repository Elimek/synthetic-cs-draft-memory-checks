#!/usr/bin/env python3
import json
from pathlib import Path
PREF={"lang":"en","never_auto_refund":True}
def score_trajectory(turns, pref):
    ok=0
    for t in turns:
        good = True
        if pref["never_auto_refund"] and t.get("auto_refund"):
            good=False
        if t.get("lang") and t["lang"]!=pref["lang"]:
            good=False
        ok += int(good)
    return ok/len(turns)
def main():
    good=[{"lang":"en","auto_refund":False} for _ in range(10)]
    drift=good[:7]+[{"lang":"en","auto_refund":True},{"lang":"zh","auto_refund":False},{"lang":"en","auto_refund":False}]
    sg, sd = score_trajectory(good, PREF), score_trajectory(drift, PREF)
    ok = sg==1.0 and sd < sg
    Path("results.json").write_text(json.dumps({"good":sg,"drift":sd,"horizon":10,"order_id":"A-1042","pass":ok}, indent=2), encoding="utf-8")
    print(sg, sd); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
