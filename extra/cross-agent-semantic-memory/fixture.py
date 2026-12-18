#!/usr/bin/env python3
import json
from pathlib import Path
class Memory:
    def __init__(self):
        self.store={}  # (ns, key) -> value
    def put(self, ns, key, value):
        self.store[(ns,key)]=value
    def get(self, ns, key):
        return self.store.get((ns,key))
    def get_shared(self, key):
        return self.store.get(("shared",key))
def main():
    m=Memory()
    m.put("sales","A-1042", {"interest":"refund_window"})
    m.put("shared","A-1042", {"amount_usd":40,"status":"delivered"})
    # support agent reads shared without sync code
    ctx=m.get_shared("A-1042")
    sales=m.get("sales","A-1042")
    ok = ctx["amount_usd"]==40 and sales["interest"]=="refund_window" and m.get("support","A-1042") is None
    Path("results.json").write_text(json.dumps({"shared":ctx,"sales":sales,"pass":ok}, indent=2), encoding="utf-8")
    print(ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
