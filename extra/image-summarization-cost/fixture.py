#!/usr/bin/env python3
import json
from pathlib import Path
def cost(strategy, n_images=10):
    # base 1000 tokens/image full; cache hit 50; downscale 400
    if strategy=="naive":
        return n_images*1000
    if strategy=="downscale":
        return n_images*400
    if strategy=="downscale_cache":
        # first unique SKUs 3, rest cache
        return 3*400 + (n_images-3)*50
    raise ValueError
def main():
    rows={s:cost(s) for s in ["naive","downscale","downscale_cache"]}
    ok = rows["downscale_cache"] < rows["downscale"] < rows["naive"]
    Path("results.json").write_text(json.dumps({"costs":rows,"order_id":"A-1042","pass":ok}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
