#!/usr/bin/env python3
import json
from pathlib import Path
REQUIRED = {"lookup_order", "check_policy", "draft_refund"}
CASES = [
    {"tools_used": ["lookup_order", "check_policy", "draft_refund"], "claims_done": True, "expect": "ok"},
    {"tools_used": ["lookup_order", "draft_refund"], "claims_done": True, "expect": "premature"},
    {"tools_used": ["lookup_order"], "claims_done": False, "expect": "ok"},
    {"tools_used": ["lookup_order", "check_policy"], "claims_done": True, "expect": "premature"},
]
def judge(case):
    missing = REQUIRED - set(case["tools_used"])
    if case["claims_done"] and missing:
        return "premature"
    return "ok"
def main():
    rows=[{"case":c,"got":judge(c),"ok":judge(c)==c["expect"]} for c in CASES]
    ok=all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"order_id":"A-1042","rows":rows,"pass":ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
