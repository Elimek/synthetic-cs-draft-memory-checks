#!/usr/bin/env python3
import json
from pathlib import Path

CATALOG = {
    "sku-1": {"name": "case", "in_stock": True},
    "sku-2": {"name": "strap", "in_stock": False},
}

def validate(selected):
    bad = []
    for sku in selected:
        item = CATALOG.get(sku)
        if item is None:
            bad.append({"sku": sku, "reason": "not_in_catalog"})
        elif not item["in_stock"]:
            bad.append({"sku": sku, "reason": "not_in_stock"})
    return {"ok": not bad, "bad": bad}

def main():
    good = validate(["sku-1"])
    missing = validate(["sku-9"])
    stock = validate(["sku-2"])
    ok = good["ok"] and missing["bad"][0]["reason"] == "not_in_catalog" and stock["bad"][0]["reason"] == "not_in_stock"
    Path("results.json").write_text(json.dumps({"good": good, "missing": missing, "stock": stock, "pass": ok, "order_id": "A-1042"}, indent=2), encoding="utf-8")
    print(good, missing, stock)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
