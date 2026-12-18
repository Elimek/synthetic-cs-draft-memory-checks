#!/usr/bin/env python3
import json
from pathlib import Path

def route(question, identity):
    if not identity:
        return {"source": None, "reason": "no_identity"}
    if "trend" in question:
        source = "dashboard"
    elif "amount" in question:
        source = "dataset"
    else:
        source = "agent"
    return {"source": source, "identity": identity, "named_by_user": False}

def main():
    a = route("what is the amount for A-1042", "cs-user")
    b = route("show the refund trend", "cs-user")
    c = route("draft a reply", "cs-user")
    d = route("draft a reply", "")
    ok = a["source"] == "dataset" and b["source"] == "dashboard" and c["source"] == "agent" and d["reason"] == "no_identity"
    Path("results.json").write_text(json.dumps({"a": a, "b": b, "c": c, "d": d, "pass": ok, "amount_usd": 40}, indent=2), encoding="utf-8")
    print(a["source"], b["source"], c["source"], d)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
