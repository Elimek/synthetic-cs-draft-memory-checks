#!/usr/bin/env python3
import json, copy
from pathlib import Path
LIVE = {"A-1042": {"amount_usd": 40, "refunds": 0, "status": "delivered"}}
def speculative_write(session, order_id, patch):
    session.setdefault("writes", []).append({"order_id": order_id, "patch": patch})
def merge_read(live, session, order_id):
    row = copy.deepcopy(live[order_id])
    for w in session.get("writes", []):
        if w["order_id"] == order_id:
            row.update(w["patch"])
    return row
def commit(live, session):
    for w in session.get("writes", []):
        live[w["order_id"]].update(w["patch"])
    session["writes"] = []
def main():
    session = {}
    speculative_write(session, "A-1042", {"refunds": 1, "status": "refund_drafted"})
    view = merge_read(LIVE, session, "A-1042")
    live_ok = LIVE["A-1042"]["refunds"] == 0 and LIVE["A-1042"]["status"] == "delivered"
    view_ok = view["refunds"] == 1 and view["status"] == "refund_drafted"
    session.clear()
    after_abort = LIVE["A-1042"]["refunds"] == 0
    session2 = {}
    speculative_write(session2, "A-1042", {"note": "needs_human"})
    commit(LIVE, session2)
    committed = LIVE["A-1042"].get("note") == "needs_human" and LIVE["A-1042"]["refunds"] == 0
    ok = live_ok and view_ok and after_abort and committed
    Path("results.json").write_text(json.dumps({"live_before_commit_unchanged": live_ok, "merged_view": view, "after_abort": after_abort, "committed_note": committed, "pass": ok}, indent=2), encoding="utf-8")
    print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
