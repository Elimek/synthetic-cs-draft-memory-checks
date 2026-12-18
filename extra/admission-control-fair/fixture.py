#!/usr/bin/env python3
import json
from pathlib import Path
CAPACITY=10
def admit(queue, healthy_capacity):
    accepted=[]; load=0; per={}
    for item in queue:
        t=item["tenant"]; c=item["cost"]
        if load+c > healthy_capacity:
            continue
        # fair share cap: no tenant may exceed 50% of capacity
        if per.get(t,0)+c > healthy_capacity*0.5:
            continue
        accepted.append(item); load+=c; per[t]=per.get(t,0)+c
    return accepted, per, load
def main():
    q=[{"tenant":"noisy","cost":3,"id":"A-1042"}]*5 + [{"tenant":"quiet","cost":1,"id":"A-1043"}]*5
    acc, per, load = admit(q, CAPACITY)
    ok = per.get("noisy",0) <= CAPACITY*0.5 and any(x["tenant"]=="quiet" for x in acc) and load <= CAPACITY
    Path("results.json").write_text(json.dumps({"accepted":acc,"per":per,"load":load,"pass":ok}, indent=2), encoding="utf-8")
    print(per, load, ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
