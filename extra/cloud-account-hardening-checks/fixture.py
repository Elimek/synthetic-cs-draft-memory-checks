#!/usr/bin/env python3
import json
from pathlib import Path

def audit(cred):
    findings = []
    if cred.get("scope") in (None, "*", "all"):
        findings.append("scope_too_broad")
    if not cred.get("expires_in_days") or cred["expires_in_days"] > 90:
        findings.append("expiry_missing_or_too_long")
    if cred.get("static_key") and not cred.get("federated"):
        findings.append("static_key_instead_of_federation")
    if cred.get("usage_last_hour", 0) > cred.get("usage_baseline", 10) * 3:
        findings.append("abnormal_usage_alert")
    return findings

def main():
    bad = {"name": "cs-draft", "scope": "*", "expires_in_days": None, "static_key": True, "federated": False, "usage_last_hour": 80, "usage_baseline": 10}
    good = {"name": "cs-draft", "scope": "orders:read", "expires_in_days": 30, "static_key": False, "federated": True, "usage_last_hour": 8, "usage_baseline": 10, "order_id": "A-1042"}
    fb, fg = audit(bad), audit(good)
    ok = set(fb) >= {"scope_too_broad", "expiry_missing_or_too_long", "static_key_instead_of_federation", "abnormal_usage_alert"} and fg == []
    Path("results.json").write_text(json.dumps({"bad": fb, "good": fg, "pass": ok}, indent=2), encoding="utf-8")
    print(fb, fg)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
