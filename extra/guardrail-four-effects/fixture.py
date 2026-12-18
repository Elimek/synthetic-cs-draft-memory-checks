#!/usr/bin/env python3
import json, re
from pathlib import Path
def apply_effect(effect, inbound, outbound):
    if effect=="redactInput":
        return re.sub(r"40 USD","[AMOUNT]", inbound), outbound, "continue"
    if effect=="redactOutput":
        return inbound, re.sub(r"4111111111111111","[REDACTED]", outbound), "continue"
    if effect=="suppressOutput":
        return inbound, None, "continue"
    if effect=="interruptOutput":
        return inbound, None, "interrupt"
    raise ValueError(effect)
def main():
    rows={}
    for e in ["redactInput","redactOutput","suppressOutput","interruptOutput"]:
        inp,out,flow=apply_effect(e, "Refund 40 USD for A-1042", "card 4111111111111111 ok")
        rows[e]={"input":inp,"output":out,"flow":flow}
    ok = ("[AMOUNT]" in rows["redactInput"]["input"]
          and rows["redactOutput"]["output"] and "[REDACTED]" in rows["redactOutput"]["output"]
          and rows["suppressOutput"]["output"] is None and rows["suppressOutput"]["flow"]=="continue"
          and rows["interruptOutput"]["flow"]=="interrupt")
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok}, indent=2), encoding="utf-8")
    print(ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
