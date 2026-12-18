#!/usr/bin/env python3
import json
from pathlib import Path
def workflow(human_decision):
    log=[]
    proposal={"order_id":"A-1042","amount_usd":40,"action":"refund_draft"}
    log.append({"agent":"proposer","proposal":proposal})
    if human_decision!="approve":
        log.append({"human":"reject"}); return {"status":"stopped","log":log,"sent":0}
    log.append({"human":"approve"})
    log.append({"agent":"executor","did":"draft_only","auto_execute":False})
    return {"status":"draft_ready","log":log,"sent":0}
def main():
    a=workflow("approve"); b=workflow("reject")
    ok = a["status"]=="draft_ready" and a["sent"]==0 and b["status"]=="stopped" and b["sent"]==0
    Path("results.json").write_text(json.dumps({"approve":a,"reject":b,"pass":ok}, indent=2), encoding="utf-8")
    print(ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
