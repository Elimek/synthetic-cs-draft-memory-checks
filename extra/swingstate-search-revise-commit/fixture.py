#!/usr/bin/env python3
import json
from pathlib import Path
def run():
    log=[]
    belief={"order_id":"A-1042","eta_days":5}
    log.append({"step":"search","evidence":"carrier scan Hong Kong","belief":dict(belief)})
    belief["eta_days"]=3
    log.append({"step":"revise","reason":"new scan","belief":dict(belief)})
    committed=dict(belief); committed["locked"]=True
    log.append({"step":"commit","belief":committed})
    # illegal: revise after commit
    try:
        if committed.get("locked"):
            raise RuntimeError("locked")
        committed["eta_days"]=1
        revised_after=True
    except RuntimeError:
        revised_after=False
    return log, revised_after
def main():
    log, revised_after = run()
    steps=[x["step"] for x in log]
    ok = steps==["search","revise","commit"] and log[-1]["belief"]["eta_days"]==3 and revised_after is False
    Path("results.json").write_text(json.dumps({"log":log,"revise_after_commit_blocked":not revised_after,"pass":ok}, indent=2), encoding="utf-8")
    print(steps, ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
