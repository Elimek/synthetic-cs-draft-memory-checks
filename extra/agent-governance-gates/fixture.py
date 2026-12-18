#!/usr/bin/env python3
import json
from pathlib import Path
def govern(req):
    if not req.get("agent_id"):
        return "deny","no_identity"
    if req.get("purpose") not in {"cs_draft","lookup"}:
        return "deny","bad_purpose"
    if req.get("tool") in {"issue_refund","send_email"} and not req.get("human_approval"):
        return "deny","needs_approval"
    return "allow","ok"
def main():
    cases=[
        ({"agent_id":"cs1","purpose":"cs_draft","tool":"draft_reply","order_id":"A-1042"}, "allow"),
        ({"agent_id":"cs1","purpose":"cs_draft","tool":"issue_refund","human_approval":False}, "deny"),
        ({"agent_id":"cs1","purpose":"cs_draft","tool":"issue_refund","human_approval":True,"amount_usd":40}, "allow"),
        ({"purpose":"cs_draft","tool":"lookup"}, "deny"),
    ]
    rows=[]
    for req,exp in cases:
        got,why=govern(req); rows.append({"req":req,"got":got,"why":why,"ok":got==exp})
    ok=all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
