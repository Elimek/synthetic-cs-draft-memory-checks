#!/usr/bin/env python3
import json
from pathlib import Path
MUST = {"order_id","amount_usd","phase","human_required","policy_version"}
FULL = {"order_id":"A-1042","amount_usd":40,"phase":"refund_draft","human_required":True,"policy_version":"2026-12-16",
        "chat_transcript":"...long...","debug_logits":[0.1,0.2],"tmp_ui":"modal"}
def compact(state):
    return {k: state[k] for k in MUST}
def migrate(state, host):
    s = compact(state)
    s["host"] = host
    return s
def main():
    a = migrate(FULL, "cli")
    b = migrate(a, "browser")
    ok = all(b[k]==FULL[k] for k in MUST) and "chat_transcript" not in b and b["human_required"] is True
    Path("results.json").write_text(json.dumps({"cli":a,"browser":b,"pass":ok}, indent=2), encoding="utf-8")
    print(b); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
