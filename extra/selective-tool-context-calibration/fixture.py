#!/usr/bin/env python3
import json
from pathlib import Path
FULL = ["lookup_order","issue_refund","send_email","archive_old","lookup_legacy","draft_reply","weather"]
CALIBRATED = ["lookup_order","draft_reply"]  # money tools excluded until human
# synthetic queries: calibrated accuracy vs full-pool distraction accuracy
QUERIES = [
    {"qid":"q1","full_ok":False,"cal_ok":True},  # distraction caused wrong tool
    {"qid":"q2","full_ok":True,"cal_ok":True},
    {"qid":"q3","full_ok":False,"cal_ok":True},
    {"qid":"q4","full_ok":True,"cal_ok":True},
    {"qid":"q5","full_ok":False,"cal_ok":False},
]
def gate(queries, min_adv=0.15):
    full_acc = sum(q["full_ok"] for q in queries)/len(queries)
    cal_acc = sum(q["cal_ok"] for q in queries)/len(queries)
    use_cal = (cal_acc - full_acc) >= min_adv
    return {"full_acc":full_acc,"cal_acc":cal_acc,"use_calibrated":use_cal,"tools": CALIBRATED if use_cal else FULL}
def main():
    g = gate(QUERIES)
    # must not auto-include issue_refund
    ok = g["use_calibrated"] and "issue_refund" not in g["tools"] and g["cal_acc"] > g["full_acc"]
    Path("results.json").write_text(json.dumps({"gate":g,"order_id":"A-1042","pass":ok}, indent=2), encoding="utf-8")
    print(g); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
