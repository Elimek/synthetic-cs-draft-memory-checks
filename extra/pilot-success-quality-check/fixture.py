#!/usr/bin/env python3
import json
from pathlib import Path

def judge(plan, result):
    missing = [k for k in ("baseline_minutes", "win_minutes", "quality_reviews") if k not in plan]
    if missing:
        return {"decision": "not_ready", "missing": missing}
    faster = result["minutes"] <= plan["win_minutes"]
    reviews = result["quality_reviews"]
    quality_ok = reviews and all(x["ok"] for x in reviews)
    if faster and not quality_ok:
        return {"decision": "faster_but_quality_worse", "faster": True, "quality_ok": False}
    if faster and quality_ok:
        return {"decision": "win", "faster": True, "quality_ok": True}
    return {"decision": "not_yet", "faster": faster, "quality_ok": quality_ok}

def main():
    plan = {"baseline_minutes": 12, "win_minutes": 6, "quality_reviews": 5, "order_id": "A-1042"}
    hidden = judge(plan, {"minutes": 4, "quality_reviews": [{"ok": True}, {"ok": False}]})
    win = judge(plan, {"minutes": 5, "quality_reviews": [{"ok": True}, {"ok": True}]})
    no_plan = judge({}, {"minutes": 4, "quality_reviews": [{"ok": True}]})
    ok = hidden["decision"] == "faster_but_quality_worse" and win["decision"] == "win" and no_plan["decision"] == "not_ready"
    Path("results.json").write_text(json.dumps({"hidden": hidden, "win": win, "no_plan": no_plan, "pass": ok}, indent=2), encoding="utf-8")
    print(hidden["decision"], win["decision"], no_plan["decision"])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
