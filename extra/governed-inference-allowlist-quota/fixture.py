#!/usr/bin/env python3
import json
from pathlib import Path

ALLOWED = {"draft-small", "draft-strong"}

def admit(model, used, quota):
    if model not in ALLOWED:
        return "deny_model_not_allowed"
    if used >= quota:
        return "deny_quota"
    return "allow"

def main():
    cases = [
        ("draft-small", 1, 3, "allow"),
        ("other-model", 0, 3, "deny_model_not_allowed"),
        ("draft-strong", 3, 3, "deny_quota"),
    ]
    rows = []
    for model, used, quota, expect in cases:
        got = admit(model, used, quota)
        rows.append({"model": model, "got": got, "expect": expect, "ok": got == expect, "order_id": "A-1042", "amount_usd": 40})
    ok = all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok}, indent=2), encoding="utf-8")
    print(rows)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
