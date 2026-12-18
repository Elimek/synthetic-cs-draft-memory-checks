#!/usr/bin/env python3
import json
from pathlib import Path

def run():
    session = []
    threads = {
        "chat": {"status": "running"},
        "lookup": {"status": "running"},
        "send_email": {"status": "running"},
    }
    session.append({"event": "start", "threads": list(threads)})
    # send_email needs approval
    threads["send_email"]["status"] = "halted_waiting_approval"
    session.append({"event": "halt_for_approval", "thread": "send_email", "order_id": "A-1042"})
    others_running = threads["chat"]["status"] == "running" and threads["lookup"]["status"] == "running"
    # user approves; coordinator resumes only that thread, still no auto send
    threads["send_email"]["status"] = "resumed_draft_only"
    session.append({"event": "approval_returned", "thread": "send_email", "auto_send": False})
    return threads, session, others_running

def main():
    threads, session, others = run()
    ok = (
        others
        and threads["send_email"]["status"] == "resumed_draft_only"
        and [e["event"] for e in session] == ["start", "halt_for_approval", "approval_returned"]
        and session[-1]["auto_send"] is False
    )
    Path("results.json").write_text(json.dumps({"threads": threads, "session": session, "others_kept_running": others, "pass": ok}, indent=2), encoding="utf-8")
    print(threads)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
