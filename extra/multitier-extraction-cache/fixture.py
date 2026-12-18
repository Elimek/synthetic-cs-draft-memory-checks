#!/usr/bin/env python3
import json
from pathlib import Path

class Cache:
    def __init__(self):
        self.store = {}
        self.extract_calls = 0

    def get_layer(self, doc_id, layer, compute):
        key = (doc_id, layer)
        if key in self.store:
            return self.store[key], True
        self.extract_calls += 1
        val = compute()
        self.store[key] = val
        return val, False

def main():
    cache = Cache()
    doc = "A-1042"
    def extract_text():
        return {"order_id": "A-1042", "amount_usd": 40, "status": "delivered"}
    def extract_pages():
        return ["page1: A-1042 amount 40 USD"]

    # first turn extracts
    text1, hit1 = cache.get_layer(doc, "text", extract_text)
    pages1, hitp1 = cache.get_layer(doc, "pages", extract_pages)
    first_calls = cache.extract_calls
    # follow-up questions reuse
    text2, hit2 = cache.get_layer(doc, "text", extract_text)
    pages2, hitp2 = cache.get_layer(doc, "pages", extract_pages)
    text3, hit3 = cache.get_layer(doc, "text", extract_text)
    ok = (
        first_calls == 2
        and cache.extract_calls == 2
        and hit1 is False and hit2 is True and hit3 is True
        and text2["amount_usd"] == 40
        and pages2 == pages1
    )
    Path("results.json").write_text(json.dumps({
        "first_calls": first_calls,
        "after_followups": cache.extract_calls,
        "followup_hits": [hit2, hitp2, hit3],
        "pass": ok,
        "note": "synthetic shape; not AWS reproduction",
    }, indent=2), encoding="utf-8")
    print("calls", cache.extract_calls, "ok", ok)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
