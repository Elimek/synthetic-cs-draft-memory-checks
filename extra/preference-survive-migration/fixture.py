#!/usr/bin/env python3
import json
from pathlib import Path
POLICY = {"reply_lang":"en","signoff":"Demo Store CS","applies_if":{"audience":"customer"}}
def adapter(policy, host, tools):
    # tools map logical -> concrete
    out={"instructions":[f"lang={policy['reply_lang']}", f"signoff={policy['signoff']}"], "tool_calls":[]}
    if "draft_reply" in tools:
        out["tool_calls"].append({"tool":tools["draft_reply"],"order_id":"A-1042","amount_usd":40})
    # old param 'tone_v1' must not be sent if tool migrated
    assert "tone_v1" not in json.dumps(out)
    return out
def main():
    hosts=[
        adapter(POLICY,"cli",{"draft_reply":"draft_reply"}),
        adapter(POLICY,"browser",{"draft_reply":"compose_customer_draft"}),  # renamed
    ]
    ok = hosts[0]["instructions"]==hosts[1]["instructions"] and hosts[1]["tool_calls"][0]["tool"]=="compose_customer_draft"
    Path("results.json").write_text(json.dumps({"hosts":hosts,"pass":ok}, indent=2), encoding="utf-8")
    print(hosts); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
