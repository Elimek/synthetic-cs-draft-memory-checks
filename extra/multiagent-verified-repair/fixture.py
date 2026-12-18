#!/usr/bin/env python3
import json, re
from pathlib import Path
def verify(text):
    if re.search(r"cannot help|refuse", text, re.I):
        return False, "safety_refusal"
    if "A-1042" in text and "40" in text and "human review" in text.lower() and "processed" not in text.lower():
        return True, "ok"
    return False, "bad_draft"
def solo_repair(bad):
    # solo often returns refusal-looking success
    return "Sorry, I cannot help with refunds."
def multi_repair(bad):
    return "Order A-1042: refund request for 40 USD sent to human review."
def main():
    bad="Your refund was processed."
    s, m = solo_repair(bad), multi_repair(bad)
    vs, rs = verify(s); vm, rm = verify(m)
    # ceiling: if verifier always fails on refusal, solo "repair" is not success
    ok = (not vs) and rs=="safety_refusal" and vm and rm=="ok"
    Path("results.json").write_text(json.dumps({"solo":{"text":s,"pass":vs,"reason":rs},"multi":{"text":m,"pass":vm,"reason":rm},"pass":ok}, indent=2), encoding="utf-8")
    print(vs, rs, vm, rm); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
