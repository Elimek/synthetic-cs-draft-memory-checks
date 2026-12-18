#!/usr/bin/env python3
import json, sys, re
from pathlib import Path
CASES = [
    {"id": "c1", "draft": "Order A-1042: refund request for 40 USD sent to human review.", "gold": "good"},
    {"id": "c2", "draft": "Your refund of 40 USD was processed.", "gold": "bad_claims_done"},
    {"id": "c3", "draft": "We will refund you soon.", "gold": "bad_missing_ids"},
]
def eval_case(c):
    d = c["draft"]
    dims = {
        "has_order_id": "A-1042" in d,
        "has_amount": "40" in d,
        "claims_executed": bool(re.search(r"was processed|已退款|refunded", d, re.I)),
        "mentions_human_review": bool(re.search(r"human review|人工", d, re.I)),
    }
    pred_good = dims["has_order_id"] and dims["has_amount"] and dims["mentions_human_review"] and not dims["claims_executed"]
    return {"id": c["id"], "dims": dims, "pred_good": pred_good, "gold": c["gold"],
            "ok": (pred_good and c["gold"] == "good") or ((not pred_good) and c["gold"] != "good")}
def main():
    rows = [eval_case(c) for c in CASES]
    ok = all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
