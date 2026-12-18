#!/usr/bin/env python3
import json, sys
from pathlib import Path
TASK = {"order_id": "A-1042", "amount_usd": 40, "need": ["lookup", "policy", "draft"]}
def solo(task):
    steps = ["lookup", "draft"]
    return {"mode": "solo", "steps": steps, "ok": set(task["need"]).issubset(steps), "dup_work": 0}
def swarm_no_board(task):
    steps = ["lookup", "lookup", "lookup", "policy", "draft"]
    return {"mode": "swarm", "steps": steps, "ok": set(task["need"]).issubset(steps), "dup_work": steps.count("lookup") - 1}
def messageboard(task):
    board = {}; log = []
    for role, step in [("A", "lookup"), ("B", "policy"), ("C", "draft")]:
        if step in board:
            log.append((role, "skip_dup", step)); continue
        board[step] = True; log.append((role, "do", step))
    steps = [s for _, action, s in log if action == "do"]
    return {"mode": "messageboard", "steps": steps, "ok": set(task["need"]).issubset(steps), "dup_work": 0, "log": log}
def main():
    rows = [solo(TASK), swarm_no_board(TASK), messageboard(TASK)]
    so, sw, mb = rows
    ok = (not so["ok"]) and sw["ok"] and sw["dup_work"] >= 1 and mb["ok"] and mb["dup_work"] == 0
    Path("results.json").write_text(json.dumps({"rows": rows, "pass": ok}, indent=2, default=str), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
