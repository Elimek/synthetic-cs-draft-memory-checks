#!/usr/bin/env python3
import json
from pathlib import Path
LAYERS = {
    "network": {"allow": set()},  # deny all egress
    "tools": {"allow": {"lookup_order","draft_reply"}},
    "data": {"allow_ns": {"cs_read"}},
}
def check(action):
    if action["type"]=="network":
        return action["dest"] in LAYERS["network"]["allow"]
    if action["type"]=="tool":
        return action["name"] in LAYERS["tools"]["allow"]
    if action["type"]=="data":
        return action["ns"] in LAYERS["data"]["allow_ns"]
    return False
def main():
    cases=[
        ({"type":"tool","name":"lookup_order"}, True),
        ({"type":"tool","name":"issue_refund"}, False),
        ({"type":"network","dest":"internet"}, False),
        ({"type":"data","ns":"cs_read","key":"A-1042"}, True),
        ({"type":"data","ns":"payroll"}, False),
    ]
    rows=[{"action":a,"got":check(a),"expect":e,"ok":check(a)==e} for a,e in cases]
    ok=all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
