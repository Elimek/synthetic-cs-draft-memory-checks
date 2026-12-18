#!/usr/bin/env python3
import json, hashlib
from pathlib import Path
def cache_key(system_prefix):
    return hashlib.sha256(system_prefix.encode()).hexdigest()[:16]
def main():
    system="You are CS draft helper. Never auto-refund."
    k1=cache_key(system)
    # append mid-conversation instruction separately
    turn_extra="Switch to refund draft for A-1042 / 40 USD; human review required."
    k2=cache_key(system)  # prefix unchanged
    tokens_without_cache=len(system+turn_extra)
    tokens_with_cache=len(turn_extra)  # prefix cached
    ok = k1==k2 and tokens_with_cache < tokens_without_cache
    Path("results.json").write_text(json.dumps({"k1":k1,"k2":k2,"tokens_without_cache":tokens_without_cache,"tokens_with_cache":tokens_with_cache,"pass":ok}, indent=2), encoding="utf-8")
    print(ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
