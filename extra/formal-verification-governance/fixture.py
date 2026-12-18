#!/usr/bin/env python3
import json, sys
from pathlib import Path
TRANSITIONS = {("idle","draft"):"drafted",("drafted","submit_human"):"human_review",("human_review","approve"):"approved",("human_review","reject"):"rejected"}
FORBIDDEN = {("idle","pay"),("drafted","pay"),("rejected","pay")}
def step(state, action):
    if (state, action) in FORBIDDEN: return state, False, "forbidden"
    if (state, action) not in TRANSITIONS: return state, False, "illegal"
    return TRANSITIONS[(state, action)], True, "ok"
def main():
    s="idle"; path=[]
    for action in ["draft","submit_human","approve"]:
        s, ok, why = step(s, action); path.append((action,s,ok,why))
        if not ok: break
    s2, ok2, why2 = step("drafted","pay")
    passed = path[-1][1]=="approved" and all(p[2] for p in path) and ok2 is False
    Path("results.json").write_text(json.dumps({"path":path,"forbidden_attempt":{"ok":ok2,"why":why2},"pass":passed,"order_id":"A-1042"}, indent=2), encoding="utf-8")
    print(path, ok2, why2); print("PASS" if passed else "FAIL"); return 0 if passed else 1
if __name__ == "__main__":
    raise SystemExit(main())
