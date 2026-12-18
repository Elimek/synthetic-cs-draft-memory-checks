#!/usr/bin/env python3
import json
from pathlib import Path

def call(agent_request, backend_token_valid):
    if agent_request.get("credential"):
        return "deny_agent_must_not_carry_credential"
    if not backend_token_valid:
        return "stop_backend_token_expired"
    return "gateway_signs_and_forwards"

def main():
    a = call({"order_id": "A-1042"}, True)
    b = call({"order_id": "A-1042", "credential": "secret"}, True)
    c = call({"order_id": "A-1042"}, False)
    ok = a == "gateway_signs_and_forwards" and b == "deny_agent_must_not_carry_credential" and c == "stop_backend_token_expired"
    Path("results.json").write_text(json.dumps({"ok_call": a, "carried": b, "expired": c, "pass": ok}, indent=2), encoding="utf-8")
    print(a, b, c)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
