#!/usr/bin/env python3
import json
from pathlib import Path
DOCS=[
    {"id":"d1","text":"A-1042 delivered, amount 40 USD","tags":["order"]},
    {"id":"d2","text":"marketing promo 50% off","tags":["marketing"]},
    {"id":"d3","text":"refund policy 14 days","tags":["policy"]},
]
def retrieve(instruction, query):
    # instruction: only order+policy
    allow=set(instruction.get("allow_tags",[]))
    hits=[]
    for d in DOCS:
        if allow and not (set(d["tags"]) & allow):
            continue
        if query.split()[0] in d["text"] or any(w in d["text"] for w in query.split() if len(w)>3):
            hits.append(d["id"])
    return hits
def main():
    instr={"allow_tags":["order","policy"]}
    hits=retrieve(instr, "A-1042 refund")
    ok = hits==["d1","d3"] or set(hits)=={"d1","d3"}
    Path("results.json").write_text(json.dumps({"hits":hits,"pass":ok}, indent=2), encoding="utf-8")
    print(hits); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
