#!/usr/bin/env python3
import json
from pathlib import Path

ACL = {"order-A-1042.txt": {"cs"}, "payroll.txt": {"finance"}}

def access(user, filename, via_copy):
    allowed = user in ACL.get(filename, set())
    if via_copy and not allowed:
        return "deny_copy_bypasses_permission"
    return "allow" if allowed else "deny_no_file_permission"

def main():
    rows = {
        "cs_own": access("cs", "order-A-1042.txt", False),
        "cs_payroll": access("cs", "payroll.txt", False),
        "cs_payroll_copy": access("cs", "payroll.txt", True),
    }
    ok = rows == {"cs_own": "allow", "cs_payroll": "deny_no_file_permission", "cs_payroll_copy": "deny_copy_bypasses_permission"}
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok, "order_id": "A-1042", "amount_usd": 40}, indent=2), encoding="utf-8")
    print(rows)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
