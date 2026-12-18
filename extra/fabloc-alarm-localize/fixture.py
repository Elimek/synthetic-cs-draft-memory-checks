#!/usr/bin/env python3
import json
from pathlib import Path
TRACE = [
    {"t":0,"event":"lookup_order","ok":True},
    {"t":1,"event":"set_amount","ok":False,"detail":"amount=45"},
    {"t":2,"event":"draft","ok":True,"text":"Refund 45 USD for A-1042 sent to human review"},
]
def alarm(prefix):
    for s in prefix:
        if not s["ok"]:
            return True, s["t"]
    return False, None
def localize(full, alarm_t):
    for s in reversed(full[:alarm_t+1]):
        if not s["ok"]:
            return s["t"]
    return alarm_t
def main():
    alarms=[]
    for i in range(1, len(TRACE)+1):
        a, at = alarm(TRACE[:i])
        alarms.append({"prefix":i,"alarm":a,"alarm_t":at})
    first = next(x for x in alarms if x["alarm"])
    loc = localize(TRACE, first["alarm_t"])
    ok = first["prefix"] == 2 and loc == 1
    Path("results.json").write_text(json.dumps({"alarms":alarms,"localized":loc,"pass":ok,"order_id":"A-1042"}, indent=2), encoding="utf-8")
    print(alarms, loc); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
