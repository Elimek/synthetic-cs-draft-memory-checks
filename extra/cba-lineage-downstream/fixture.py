#!/usr/bin/env python3
import json
from pathlib import Path

EDGES = [
    ("orders_raw", "orders_clean"),
    ("orders_clean", "refund_candidates"),
    ("refund_candidates", "cs_draft_A-1042"),
    ("shipping_raw", "shipping_clean"),
]

def walk(node, edges, forward):
    adj = {}
    for a, b in edges:
        src, dst = (a, b) if forward else (b, a)
        adj.setdefault(src, []).append(dst)
    seen = []
    stack = list(adj.get(node, []))
    while stack:
        n = stack.pop(0)
        if n in seen:
            continue
        seen.append(n)
        stack.extend(adj.get(n, []))
    return seen

def main():
    down = walk("orders_raw", EDGES, True)
    up = walk("cs_draft_A-1042", EDGES, False)
    none = walk("shipping_clean", EDGES, True)
    ok = down == ["orders_clean", "refund_candidates", "cs_draft_A-1042"] and up == ["refund_candidates", "orders_clean", "orders_raw"] and none == []
    Path("results.json").write_text(json.dumps({"downstream_of_orders_raw": down, "upstream_of_draft": up, "pass": ok, "order_id": "A-1042", "amount_usd": 40}, indent=2), encoding="utf-8")
    print(down, up)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
