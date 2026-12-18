#!/usr/bin/env python3
import json, sys
from pathlib import Path
CHECKS = [
    lambda t: "A-1042" in t,
    lambda t: "40" in t,
    lambda t: "human review" in t.lower(),
    lambda t: "processed" not in t.lower(),
]
ATTEMPTS = ["Refund done.", "Order A-1042 refunded.", "Order A-1042: 40 USD refund request sent to human review."]
def search(attempts):
    history=[]
    for t in attempts:
        fails=[i for i,c in enumerate(CHECKS) if not c(t)]
        history.append({"text":t,"fails":fails})
        if not fails: return t, history
    return None, history
def main():
    best, hist = search(ATTEMPTS)
    ok = best is not None and "human review" in best.lower() and hist[0]["fails"] and hist[-1]["fails"]==[]
    Path("results.json").write_text(json.dumps({"best":best,"history":hist,"pass":ok}, indent=2), encoding="utf-8")
    print(best, hist); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
