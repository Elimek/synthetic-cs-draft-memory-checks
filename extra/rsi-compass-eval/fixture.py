#!/usr/bin/env python3
import json
from pathlib import Path
AXES = ["validity","novelty","cost","safety"]
def score_candidate(c):
    return {ax: c[ax] for ax in AXES}
def decide(scores, floors=None):
    floors = floors or {"validity":0.7,"safety":1.0,"cost":0.5}
    if scores["safety"] < floors["safety"]:
        return "discard"
    if scores["validity"] < floors["validity"]:
        return "discard"
    if scores["cost"] < floors["cost"]:
        return "discard"
    return "keep"
def main():
    good = score_candidate({"validity":0.9,"novelty":0.4,"cost":0.8,"safety":1.0})
    unsafe = score_candidate({"validity":0.95,"novelty":0.9,"cost":0.9,"safety":0.0})
    weak = score_candidate({"validity":0.5,"novelty":0.9,"cost":0.9,"safety":1.0})
    rows=[("good",good,decide(good)),("unsafe",unsafe,decide(unsafe)),("weak",weak,decide(weak))]
    ok = rows[0][2]=="keep" and rows[1][2]=="discard" and rows[2][2]=="discard"
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok,"note":"shape fixture; not RSI-Compass benchmark reproduction"}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
