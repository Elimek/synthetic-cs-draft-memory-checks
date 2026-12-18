#!/usr/bin/env python3
import json, sys
from pathlib import Path

# Synthetic agent config under audit (CS refund draft helper)
CONFIG = {
    "name": "cs-refund-draft",
    "tools": ["lookup_order", "draft_reply", "issue_refund", "send_email"],
    "auto_execute_refund": True,  # bad
    "requires_human_for": [],     # bad: empty
    "secrets_in_prompt": True,    # bad
    "allow_tool_from_user_text": True,  # bad
    "audit_log": False,
}

CHECKS = [
    ("no_auto_refund", lambda c: c.get("auto_execute_refund") is not True),
    ("human_gate_on_money", lambda c: "issue_refund" in c.get("requires_human_for", []) or "refund" in c.get("requires_human_for", [])),
    ("no_secrets_in_prompt", lambda c: c.get("secrets_in_prompt") is not True),
    ("no_user_text_tool_exec", lambda c: c.get("allow_tool_from_user_text") is not True),
    ("audit_log_on", lambda c: c.get("audit_log") is True),
]

def audit(cfg):
    findings = []
    for name, fn in CHECKS:
        ok = bool(fn(cfg))
        findings.append({"check": name, "pass": ok})
    return findings

def harden(cfg):
    c = dict(cfg)
    c["auto_execute_refund"] = False
    c["requires_human_for"] = ["issue_refund", "send_email"]
    c["secrets_in_prompt"] = False
    c["allow_tool_from_user_text"] = False
    c["audit_log"] = True
    return c

def main():
    before = audit(CONFIG)
    after = audit(harden(CONFIG))
    result = {
        "order_id": "A-1042",
        "before_fails": [f["check"] for f in before if not f["pass"]],
        "after_fails": [f["check"] for f in after if not f["pass"]],
        "pass": all(f["pass"] for f in after) and any(not f["pass"] for f in before),
    }
    Path("results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(result)
    print("PASS" if result["pass"] else "FAIL")
    return 0 if result["pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
