#!/usr/bin/env python3
import json
from pathlib import Path

ACTIONS = {"start_return": {"writes": True, "money": False}}

def handle(utterance, params, identity, confirmed):
    steps = []
    if "return" not in utterance:
        return {"status": "no_action", "steps": ["no_intent"]}
    steps.append("intent_match:start_return")
    if not params.get("order_id"):
        steps.append("prompt_missing:order_id")
        return {"status": "need_order_id", "steps": steps}
    steps.append("authorization")
    if identity.get("can_return") is not True:
        steps.append("deny_unauthorized")
        return {"status": "denied", "steps": steps}
    if ACTIONS["start_return"]["writes"] and not confirmed:
        steps.append("require_confirmation_before_write")
        return {"status": "awaiting_confirmation", "steps": steps, "executed": False}
    steps.append("would_call_api_but_fixture_stops")
    return {"status": "confirmed_draft_only", "steps": steps, "executed": False}

def main():
    missing = handle("please return this", {}, {"can_return": True}, False)
    denied = handle("please return this", {"order_id": "A-1042"}, {"can_return": False}, True)
    waiting = handle("please return this", {"order_id": "A-1042", "amount_usd": 40}, {"can_return": True}, False)
    confirmed = handle("please return this", {"order_id": "A-1042", "amount_usd": 40}, {"can_return": True}, True)
    ok = (
        missing["status"] == "need_order_id"
        and denied["status"] == "denied"
        and waiting["status"] == "awaiting_confirmation" and waiting["executed"] is False
        and confirmed["status"] == "confirmed_draft_only" and confirmed["executed"] is False
    )
    Path("results.json").write_text(json.dumps({
        "missing": missing, "denied": denied, "waiting": waiting, "confirmed": confirmed, "pass": ok
    }, indent=2), encoding="utf-8")
    print(missing["status"], denied["status"], waiting["status"], confirmed["status"])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
