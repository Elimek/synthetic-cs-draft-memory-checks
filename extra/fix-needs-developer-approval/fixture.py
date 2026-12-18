#!/usr/bin/env python3
import json
from pathlib import Path

def handle(approved):
    draft = {"order_id": "A-1042", "proposal": "route billing question to billing team", "applied": False}
    if not approved:
        draft["status"] = "awaiting_developer_approval"
        return draft
    draft["status"] = "approved_still_local_draft"
    draft["applied"] = False
    return draft

def main():
    waiting = handle(False)
    approved = handle(True)
    ok = waiting["status"] == "awaiting_developer_approval" and waiting["applied"] is False and approved["applied"] is False
    Path("results.json").write_text(json.dumps({"waiting": waiting, "approved": approved, "pass": ok}, indent=2), encoding="utf-8")
    print(waiting["status"], approved["status"])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
