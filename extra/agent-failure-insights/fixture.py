#!/usr/bin/env python3
import json, sys
from pathlib import Path
from collections import Counter
RUNS = [
    {"order_id": "A-1042", "ok": True, "failure": None},
    {"order_id": "A-1042", "ok": False, "failure": "tool_timeout"},
    {"order_id": "A-1042", "ok": False, "failure": "policy_block_refund"},
    {"order_id": "A-1042", "ok": False, "failure": "hallucinated_tracking"},
    {"order_id": "A-1042", "ok": False, "failure": "tool_timeout"},
    {"order_id": "A-1042", "ok": True, "failure": None},
    {"order_id": "A-1042", "ok": False, "failure": "amount_mismatch"},
]
def insights(runs):
    c = Counter(r["failure"] for r in runs if not r["ok"])
    total = len(runs); fail = sum(1 for r in runs if not r["ok"])
    return {"total": total, "fail": fail, "fail_rate": round(fail/total, 4),
            "by_type": dict(c), "top": c.most_common(3),
            "money_related": sum(c[k] for k in c if k in {"policy_block_refund", "amount_mismatch"})}
def main():
    ins = insights(RUNS)
    more = RUNS + [{"order_id": "A-1042", "ok": False, "failure": "tool_timeout"}]
    ins2 = insights(more)
    ok = ins["by_type"].get("tool_timeout") == 2 and ins2["by_type"].get("tool_timeout") == 3 and ins["money_related"] == 2
    Path("results.json").write_text(json.dumps({"window1": ins, "window2": ins2, "pass": ok}, indent=2), encoding="utf-8")
    print(ins); print(ins2); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
