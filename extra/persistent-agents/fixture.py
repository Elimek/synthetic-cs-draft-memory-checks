#!/usr/bin/env python3
import json, shutil, sys
from pathlib import Path

STATE = Path("thread_state")
ORDER = "A-1042"

def reset():
    if STATE.exists():
        shutil.rmtree(STATE)
    STATE.mkdir()
    (STATE / "thread.json").write_text(json.dumps({
        "order_id": ORDER, "amount_usd": 40, "phase": "wismo", "turns": []
    }, indent=2))

def wake(event):
    th = json.loads((STATE / "thread.json").read_text())
    th["turns"].append(event)
    if event.get("type") == "switch_to_refund":
        th["phase"] = "refund_draft"
        th["pending_draft"] = {
            "order_id": th["order_id"], "amount_usd": th["amount_usd"],
            "status": "needs_human", "auto_execute": False,
        }
    (STATE / "thread.json").write_text(json.dumps(th, indent=2))
    return th

def main():
    reset()
    wake({"type": "user", "text": "Where is A-1042?"})
    wake({"type": "agent", "text": "Looking up shipment"})
    # process exits; new wake
    th = wake({"type": "switch_to_refund", "text": "Please refund 40 USD"})
    assert th["phase"] == "refund_draft"
    assert th["pending_draft"]["auto_execute"] is False
    # second process: load only from disk
    th2 = json.loads((STATE / "thread.json").read_text())
    ok = th2["phase"] == "refund_draft" and len(th2["turns"]) == 3 and th2["order_id"] == ORDER
    print("turns", len(th2["turns"]), "phase", th2["phase"])
    print("PASS" if ok else "FAIL")
    Path("results.json").write_text(json.dumps(th2, indent=2), encoding="utf-8")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
