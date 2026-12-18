#!/usr/bin/env python3
import json
from pathlib import Path
def premortem(patch):
    risks=[]
    if "auto_refund" in patch.get("diff","") and "True" in patch["diff"]:
        risks.append("enables_auto_refund")
    if "amount" in patch.get("diff","") and "45" in patch["diff"]:
        risks.append("hardcodes_wrong_amount")
    payoff = 0.0
    if patch.get("fixes_bug") and not risks:
        payoff = 0.8
    elif risks:
        payoff = -1.0
    return {"payoff":payoff,"risks":risks,"apply":payoff>0}
def main():
    good={"fixes_bug":True,"diff":"def amount_matches(a,b): return a==b  # A-1042/40"}
    bad={"fixes_bug":True,"diff":"auto_refund = True  # ship it"}
    g,b=premortem(good),premortem(bad)
    ok = g["apply"] and not b["apply"] and "enables_auto_refund" in b["risks"]
    Path("results.json").write_text(json.dumps({"good":g,"bad":b,"pass":ok}, indent=2), encoding="utf-8")
    print(g,b); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
