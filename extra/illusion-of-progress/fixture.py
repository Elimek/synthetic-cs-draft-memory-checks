#!/usr/bin/env python3
import json, random
from pathlib import Path
random.seed(0)
VAL = [0,1,0,1,0,1,0,1]
HOLD = [1,0,1,0,1,0,1,0]
def score(pred, y):
    return sum(int(a==b) for a,b in zip(pred,y))/len(y)
def main():
    pred = [0]*len(VAL)
    hist=[]
    for rnd in range(8):
        cand=pred[:]
        i=random.randrange(len(cand)); cand[i]=1-cand[i]
        if score(cand, VAL) > score(pred, VAL):
            pred=cand
        hist.append({"round":rnd,"val":round(score(pred,VAL),4),"hold":round(score(pred,HOLD),4)})
    gap = hist[-1]["val"] - hist[-1]["hold"]
    ok = hist[-1]["val"] > hist[0]["val"] and hist[-1]["hold"] <= hist[0]["hold"] + 0.01 and gap > 0.05
    Path("results.json").write_text(json.dumps({"hist":hist,"gap":gap,"pass":ok}, indent=2), encoding="utf-8")
    print(hist[-1], gap); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
