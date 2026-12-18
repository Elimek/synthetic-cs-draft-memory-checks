#!/usr/bin/env python3
import json
from pathlib import Path
def shipping_fee_buggy(total):
    # silent: uses >500 instead of >=500
    if total > 500: return 0
    return 40
def shipping_fee_ok(total):
    if total < 0: raise ValueError
    if total >= 500: return 0
    return 40
CASES = [499,500,501,40]
def eval_fn(fn):
    rows=[]
    for t in CASES:
        try:
            got=fn(t); err=None
        except Exception as e:
            got=None; err=type(e).__name__
        gold = 0 if t>=500 else 40
        if t<0: gold="ValueError"
        silent = err is None and got != gold
        rows.append({"total":t,"got":got,"gold":gold,"silent_defect":silent,"crash":err is not None})
    return rows
def main():
    b,g=eval_fn(shipping_fee_buggy),eval_fn(shipping_fee_ok)
    ok = any(r["silent_defect"] for r in b) and not any(r["silent_defect"] for r in g) and not any(r["crash"] for r in b)
    Path("results.json").write_text(json.dumps({"buggy":b,"good":g,"pass":ok,"order_related_amount":40}, indent=2), encoding="utf-8")
    print(b); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
