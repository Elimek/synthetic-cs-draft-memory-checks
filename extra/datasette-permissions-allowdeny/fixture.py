#!/usr/bin/env python3
import json
from pathlib import Path

# actor -> allowed actions
GRANTS = {
    "anonymous": {"view-instance"},
    "did:web:cs.example": {"view-instance", "view-table", "execute-sql-select"},
    "staff": {"view-instance", "view-table", "execute-sql-select", "insert-row"},
}

def allowed(actor, action):
    return action in GRANTS.get(actor, set())

def main():
    cases = [
        ("anonymous", "view-table", False),
        ("did:web:cs.example", "view-table", True),
        ("did:web:cs.example", "insert-row", False),
        ("staff", "insert-row", True),
        ("unknown", "view-instance", False),
    ]
    rows = []
    for actor, action, expect in cases:
        got = allowed(actor, action)
        rows.append({"actor": actor, "action": action, "got": got, "expect": expect, "ok": got == expect, "order_id": "A-1042"})
    ok = all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok}, indent=2), encoding="utf-8")
    print(rows)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
