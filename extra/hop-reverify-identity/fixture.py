#!/usr/bin/env python3
import json
from pathlib import Path

def traverse(hops):
    log = []
    for hop in hops:
        if not hop.get("identity"):
            log.append({"hop": hop["name"], "result": "stop_identity_missing"})
            return log
        if hop["identity"] not in hop["allowed"]:
            log.append({"hop": hop["name"], "result": "stop_identity_rejected"})
            return log
        log.append({"hop": hop["name"], "result": "verified"})
    return log

def main():
    good = traverse([
        {"name": "orders", "identity": "cs-user", "allowed": {"cs-user"}},
        {"name": "refunds", "identity": "cs-user", "allowed": {"cs-user"}},
    ])
    missing = traverse([
        {"name": "orders", "identity": "cs-user", "allowed": {"cs-user"}},
        {"name": "refunds", "identity": "", "allowed": {"cs-user"}},
    ])
    ok = [x["result"] for x in good] == ["verified", "verified"] and missing[-1]["result"] == "stop_identity_missing"
    Path("results.json").write_text(json.dumps({"good": good, "missing": missing, "pass": ok, "order_id": "A-1042"}, indent=2), encoding="utf-8")
    print(good, missing)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
