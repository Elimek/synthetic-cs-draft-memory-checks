#!/usr/bin/env python3
import json
from pathlib import Path

KNOWN = {"open", "click", "wait", "screenshot"}

def check(actions):
    unknown = [a for a in actions if a not in KNOWN]
    return {"ok": not unknown, "unknown": unknown, "order": list(actions)}

def main():
    good = check(["open", "click", "wait", "screenshot"])
    bad = check(["open", "explode", "screenshot"])
    ok = good["ok"] and good["order"] == ["open", "click", "wait", "screenshot"] and bad["unknown"] == ["explode"]
    Path("results.json").write_text(json.dumps({"good": good, "bad": bad, "pass": ok, "order_id": "A-1042"}, indent=2), encoding="utf-8")
    print(good, bad)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
