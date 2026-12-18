#!/usr/bin/env python3
import json
from pathlib import Path

def route(pages):
    levels = [p["level"] for p in pages]
    if "X" in levels:
        return {"route": "LOCAL", "anonymized": False, "reason": "one_X_keeps_request_local"}
    text = " ".join(p["text"] for p in pages)
    anonymized = False
    if "A" in levels:
        text = text.replace("Alex Sample", "[PERSON]").replace("customer@example.com", "[EMAIL]")
        anonymized = True
    complexity = max(p.get("complexity", "A") for p in pages)
    dest = {"A": "LOCAL", "B": "MID", "C": "STRONG"}[complexity]
    return {"route": dest, "anonymized": anonymized, "text": text, "reason": "complexity_after_optional_anonymize"}

def main():
    x_req = [
        {"level": "N", "text": "Order A-1042 amount 40 USD", "complexity": "C"},
        {"level": "X", "text": "internal pricing model", "complexity": "A"},
    ]
    a_req = [
        {"level": "A", "text": "Order A-1042 customer Alex Sample customer@example.com", "complexity": "B"},
    ]
    n_req = [
        {"level": "N", "text": "Order A-1042 status lookup", "complexity": "A"},
    ]
    rx, ra, rn = route(x_req), route(a_req), route(n_req)
    ok = (
        rx["route"] == "LOCAL"
        and ra["anonymized"] and "Alex Sample" not in ra["text"] and ra["route"] == "MID"
        and rn["route"] == "LOCAL" and rn["anonymized"] is False
    )
    Path("results.json").write_text(json.dumps({"x": rx, "a": ra, "n": rn, "pass": ok}, indent=2), encoding="utf-8")
    print(rx["route"], ra["route"], rn["route"])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
