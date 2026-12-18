#!/usr/bin/env python3
import json, sys
from pathlib import Path
TRACES = [["lookup", "policy", "draft"], ["policy", "lookup", "draft"], ["lookup", "draft"]]
def mine_partial_order(traces):
    nodes = sorted({s for t in traces for s in t})
    edges = []
    for a in nodes:
        for b in nodes:
            if a == b: continue
            both = [t for t in traces if a in t and b in t]
            if both and all(t.index(a) < t.index(b) for t in both):
                edges.append((a, b))
    return edges
def main():
    valid = [t for t in TRACES if "policy" in t]
    edges = mine_partial_order(valid)
    ok = ("lookup", "draft") in edges and ("policy", "draft") in edges and ("lookup", "policy") not in edges
    Path("results.json").write_text(json.dumps({"edges": edges, "pass": ok}, indent=2), encoding="utf-8")
    print(edges); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
