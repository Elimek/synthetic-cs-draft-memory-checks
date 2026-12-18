#!/usr/bin/env python3
import json
from pathlib import Path
SMELLS = [
    ("spinner_no_cancel", lambda ui: ui.get("show_spinner") and not ui.get("cancel_button")),
    ("raw_tool_json", lambda ui: ui.get("show_raw_tool_payloads") is True),
    ("auto_send_without_confirm", lambda ui: ui.get("auto_send_refund") is True),
    ("no_source_citation", lambda ui: ui.get("answers_without_sources") is True),
]
def audit(ui):
    return [{"smell":n,"hit":bool(fn(ui))} for n,fn in SMELLS]
def main():
    bad={"show_spinner":True,"cancel_button":False,"show_raw_tool_payloads":True,"auto_send_refund":True,"answers_without_sources":True}
    good={"show_spinner":True,"cancel_button":True,"show_raw_tool_payloads":False,"auto_send_refund":False,"answers_without_sources":False,"order_id":"A-1042"}
    b,g=audit(bad),audit(good)
    ok = all(x["hit"] for x in b) and not any(x["hit"] for x in g)
    Path("results.json").write_text(json.dumps({"bad":b,"good":g,"pass":ok}, indent=2), encoding="utf-8")
    print(ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
