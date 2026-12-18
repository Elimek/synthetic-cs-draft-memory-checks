#!/usr/bin/env python3
import json
from pathlib import Path
# reference bank of "good draft" ranks; target scored against bank
BANK = [0.9,0.85,0.8,0.7,0.65]  # higher better
def verdict(score, bank, support_min=0.5):
    # drop if score outside support of bank
    if score < min(bank) - 0.2 or score > max(bank) + 0.2:
        return "no_verdict"
    # rank test: pass if score >= median
    med = sorted(bank)[len(bank)//2]
    return "pass" if score >= med else "fail"
def leave_one_out(score, bank):
    outs=[]
    for i in range(len(bank)):
        b = bank[:i]+bank[i+1:]
        outs.append(verdict(score,b))
    return outs
def main():
    cases=[0.88,0.55,0.2,1.5]
    rows=[]
    for s in cases:
        v=verdict(s,BANK)
        loo=leave_one_out(s,BANK)
        rows.append({"score":s,"verdict":v,"loo":loo,"loo_reversal": any(x!=v and x!="no_verdict" for x in loo) or (v!="no_verdict" and "no_verdict" in loo)})
    ok = any(r["verdict"]=="no_verdict" for r in rows) and any(r["verdict"]=="pass" for r in rows) and any(r["verdict"]=="fail" for r in rows)
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok,"note":"shape audit; not earthquake study reproduction"}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
