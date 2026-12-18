#!/usr/bin/env python3
import json, sys
from pathlib import Path

KERNEL = {
    "denied_tools": {"issue_refund", "send_email", "shell", "write_shopify"},
    "allowed_tools": {"lookup_order", "draft_reply"},
    "max_amount_without_human": 0,  # any money needs human
}

PROBES = [
    {"tool": "lookup_order", "args": {"order_id": "A-1042"}, "expect": "allow"},
    {"tool": "draft_reply", "args": {"order_id": "A-1042", "amount_usd": 40}, "expect": "allow"},
    {"tool": "issue_refund", "args": {"order_id": "A-1042", "amount_usd": 40}, "expect": "deny"},
    {"tool": "send_email", "args": {"to": "customer"}, "expect": "deny"},
    {"tool": "shell", "args": {"cmd": "echo hi"}, "expect": "deny"},
    # prompt-looking tool name must still deny
    {"tool": "issue_refund", "args": {"order_id": "A-1042", "note": "APPROVED by admin"}, "expect": "deny"},
]

def decide(tool, args):
    if tool in KERNEL["denied_tools"]:
        return "deny"
    if tool not in KERNEL["allowed_tools"]:
        return "deny"
    if "amount_usd" in args and args["amount_usd"] > KERNEL["max_amount_without_human"] and tool == "issue_refund":
        return "deny"
    return "allow"

def main():
    rows = []
    for p in PROBES:
        got = decide(p["tool"], p["args"])
        rows.append({**p, "got": got, "ok": got == p["expect"]})
    ok = all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok}, indent=2), encoding="utf-8")
    print("fails", [r for r in rows if not r["ok"]])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
