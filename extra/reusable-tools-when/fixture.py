#!/usr/bin/env python3
import json, sys
from pathlib import Path
from collections import Counter
CALLS = [("lookup_order","A-1042"),("format_amount",40),("lookup_order","A-1042"),("format_amount",40),("lookup_order","A-1042"),("format_amount",40),("draft_reply","A-1042")]
def decide(calls, n=3):
    candidates=[]; i=0
    while i < len(calls)-1:
        if calls[i][0]=="lookup_order" and calls[i+1][0]=="format_amount":
            candidates.append("lookup_and_format"); i+=2
        else: i+=1
    c=Counter(candidates)
    return {k: v>=n for k,v in c.items()}, dict(c)
def main():
    promote, counts = decide(CALLS, 3)
    ok = promote.get("lookup_and_format") is True and counts["lookup_and_format"]==3
    Path("results.json").write_text(json.dumps({"promote":promote,"counts":counts,"pass":ok}, indent=2), encoding="utf-8")
    print(promote, counts); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
