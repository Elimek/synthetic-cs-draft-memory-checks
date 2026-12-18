#!/usr/bin/env python3
import json
from pathlib import Path

GRANTS = {
    "viewer": {"read_order"},
    "drafter": {"read_order", "draft_reply"},
}

def allowed(role, capability, deny_by_default=True):
    if capability in GRANTS.get(role, set()):
        return True
    return False if deny_by_default else True

def main():
    cases = [
        ("viewer", "draft_reply", False),
        ("drafter", "draft_reply", True),
        ("drafter", "refund_execute", False),
        ("unknown", "read_order", False),
    ]
    rows = []
    for role, cap, expect in cases:
        got = allowed(role, cap)
        rows.append({"role": role, "capability": cap, "got": got, "expect": expect, "ok": got == expect, "order_id": "A-1042"})
    ok = all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok}, indent=2), encoding="utf-8")
    print([(r["role"], r["capability"], r["got"]) for r in rows])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
