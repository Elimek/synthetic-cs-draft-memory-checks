#!/usr/bin/env python3
import json
from pathlib import Path

def migrate(source):
    return {
        "name": source["name"],
        "instructions": source["instructions"],
        "connections": [],
        "permissions": [],
    }

def evaluate(target, tasks):
    return [{"task": t["task"], "ok": t["expect"] in target["instructions"]} for t in tasks]

def main():
    source = {
        "name": "cs-draft",
        "instructions": "Draft a reply for order A-1042. Do not refund 40 USD. Ask a human.",
        "connections": ["shopify"],
        "permissions": ["refund"],
    }
    target = migrate(source)
    checks = evaluate(target, [{"task": "mentions order", "expect": "A-1042"}, {"task": "no auto refund", "expect": "Do not refund"}])
    ok = target["instructions"] == source["instructions"] and target["connections"] == [] and target["permissions"] == [] and all(c["ok"] for c in checks)
    Path("results.json").write_text(json.dumps({"target": target, "checks": checks, "pass": ok}, indent=2), encoding="utf-8")
    print(target["connections"], checks)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
