#!/usr/bin/env python3
import json
from pathlib import Path
def rai(episode):
    reflect = {"what_failed": episode["failure"], "order_id": episode["order_id"]}
    abstract = {"rule": "never_claim_processed_without_tool", "when": "refund_draft"}
    integrate = {"skill_patch": "add_check:claims_processed_requires_issue_refund_or_human", "auto_execute": False}
    return {"reflect":reflect,"abstract":abstract,"integrate":integrate}
def main():
    out = rai({"order_id":"A-1042","failure":"draft said processed but no refund tool"})
    ok = out["integrate"]["auto_execute"] is False and "claims_processed" in out["integrate"]["skill_patch"]
    Path("results.json").write_text(json.dumps({"out":out,"pass":ok}, indent=2), encoding="utf-8")
    print(out); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
