#!/usr/bin/env python3
import json
from pathlib import Path

def call(action, key):
    if action == "read":
        return "allow_read"
    if key is None:
        return "deny_modification_needs_key"
    if action not in key["permissions"]:
        return "deny_key_subset"
    if action not in key["account_permissions"]:
        return "deny_account"
    return "allow_modification"

def main():
    key = {"permissions": {"insert"}, "account_permissions": {"insert", "delete"}}
    rows = {
        "read": call("read", None),
        "write_no_key": call("insert", None),
        "insert": call("insert", key),
        "delete": call("delete", key),
    }
    ok = rows == {"read": "allow_read", "write_no_key": "deny_modification_needs_key", "insert": "allow_modification", "delete": "deny_key_subset"}
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok, "order_id": "A-1042", "amount_usd": 40}, indent=2), encoding="utf-8")
    print(rows)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
