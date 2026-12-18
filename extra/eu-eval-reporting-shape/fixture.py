#!/usr/bin/env python3
import json
from pathlib import Path

def report(run):
    required = ["task_subset", "repeats", "simulated_user", "judge_model", "score", "order_id"]
    missing = [k for k in required if k not in run or run[k] in (None, "")]
    return {"ok": not missing, "missing": missing, "record": {k: run.get(k) for k in required}}

def main():
    complete = {
        "task_subset": ["refund_draft_wording", "order_id_present"],
        "repeats": 3,
        "simulated_user": "scripted_customer",
        "judge_model": "rule_checker",
        "score": 1.0,
        "order_id": "A-1042",
        "amount_usd": 40,
    }
    score_only = {"score": 0.8, "order_id": "A-1042"}
    a = report(complete)
    b = report(score_only)
    ok = a["ok"] and (not b["ok"]) and "task_subset" in b["missing"] and "repeats" in b["missing"]
    Path("results.json").write_text(json.dumps({"complete": a, "score_only": b, "pass": ok}, indent=2), encoding="utf-8")
    print(a["ok"], b["missing"])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
