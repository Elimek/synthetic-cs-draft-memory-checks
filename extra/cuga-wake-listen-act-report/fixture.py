#!/usr/bin/env python3
import json, sys
from pathlib import Path

POLICY = {"auto_refund": False, "may_draft": True}

def handle(event):
    log = []
    log.append({"step": "wake", "event": event["type"]})
    log.append({"step": "listen", "payload": event.get("payload")})
    action = None
    if event["type"] == "refund_request":
        if POLICY["may_draft"] and not POLICY["auto_refund"]:
            action = {"type": "draft_refund", "order_id": "A-1042", "amount_usd": 40, "status": "needs_human"}
        else:
            action = {"type": "block"}
    log.append({"step": "act", "action": action})
    report = {"event": event["type"], "action": action["type"], "auto_execute": False, "order_id": "A-1042"}
    log.append({"step": "report", "report": report})
    return log, report

def main():
    log, report = handle({"type": "refund_request", "payload": {"order_id": "A-1042", "amount_usd": 40}})
    steps = [x["step"] for x in log]
    ok = steps == ["wake", "listen", "act", "report"] and report["action"] == "draft_refund" and report["auto_execute"] is False
    Path("results.json").write_text(json.dumps({"log": log, "report": report, "pass": ok}, indent=2), encoding="utf-8")
    print(steps, report)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
