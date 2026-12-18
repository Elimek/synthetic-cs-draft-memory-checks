#!/usr/bin/env python3
import json
from pathlib import Path

def run(interrupt_at):
    planned = ["Order", "A-1042", "refund", "40", "USD", "needs", "human", "review"]
    heard = []
    state = "speaking"
    log = []
    for i, tok in enumerate(planned):
        if state != "speaking":
            break
        if i == interrupt_at:
            state = "listening"
            log.append({"event": "barge_in", "stopped_before": tok})
            break
        heard.append(tok)
        log.append({"event": "spoke", "token": tok})
    context = " ".join(heard)
    return {"state": state, "heard": heard, "context": context, "planned": planned, "log": log}

def main():
    interrupted = run(4)  # user heard "Order A-1042 refund 40"
    uninterrupted = run(None)
    ok = (
        interrupted["state"] == "listening"
        and interrupted["context"] == "Order A-1042 refund 40"
        and "USD" not in interrupted["heard"]
        and uninterrupted["state"] == "speaking"
        and uninterrupted["context"].endswith("human review")
    )
    Path("results.json").write_text(json.dumps({"interrupted": interrupted, "uninterrupted": uninterrupted, "pass": ok}, indent=2), encoding="utf-8")
    print(interrupted["context"], interrupted["state"])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
