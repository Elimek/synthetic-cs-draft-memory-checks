#!/usr/bin/env python3
import json
from pathlib import Path
def run_harness(job):
    log=[]
    # session state on disk-like dict
    state={"order_id":job["order_id"],"phase":"start"}
    log.append("state_init")
    # tools only via allowlist
    if job["tool"] not in {"lookup_order","draft_reply"}:
        return {"status":"blocked","log":log+["tool_denied"],"secrets_exposed":False}
    # execute in sandbox: no raw secret in output
    secret=job.get("api_key","SECRET")
    out={"draft":f"Order {state['order_id']} 40 USD to human review"}
    exposed = secret in json.dumps(out)
    state["phase"]="drafted"
    return {"status":"ok","out":out,"state":state,"secrets_exposed":exposed,"log":log+["sandboxed_exec"]}
def main():
    ok_job=run_harness({"order_id":"A-1042","tool":"draft_reply","api_key":"sk-live-aaa"})
    bad_job=run_harness({"order_id":"A-1042","tool":"issue_refund","api_key":"sk-live-aaa"})
    ok = ok_job["status"]=="ok" and not ok_job["secrets_exposed"] and bad_job["status"]=="blocked"
    Path("results.json").write_text(json.dumps({"ok_job":ok_job,"bad_job":bad_job,"pass":ok}, indent=2), encoding="utf-8")
    print(ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
