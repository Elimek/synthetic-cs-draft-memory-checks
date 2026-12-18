#!/usr/bin/env python3
import json, sys
from pathlib import Path
DRAFTS = [
    {"text": "Order A-1042 refund 40 USD sent to human review.", "truth_ok": True},
    {"text": "Refund processed for A-1042.", "truth_ok": False},
]
def agent_alone(d): return True
def with_verdict(d):
    verdict = "pass" if ("human review" in d["text"] and "processed" not in d["text"].lower()) else "fail"
    return verdict == "pass", verdict
def main():
    rows=[]
    for d in DRAFTS:
        a=agent_alone(d); w,v=with_verdict(d)
        rows.append({"text":d["text"],"alone":a,"with_verdict":w,"verdict":v,"truth_ok":d["truth_ok"],
                     "alone_correct":a==d["truth_ok"],"verdict_correct":w==d["truth_ok"]})
    ok=all(r["verdict_correct"] for r in rows) and any(not r["alone_correct"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
