#!/usr/bin/env python3
import json
from pathlib import Path
# tiny "trees": each maps feature path -> leaf score
TREES = [
    {("zone","HK"): 1.0, ("zone","US"): 2.0},
    {("weight","light"): 0.5, ("weight","heavy"): 1.5},
    {("zone","HK"): 0.2, ("zone","US"): 0.8},  # shares zone path with tree0
]
def naive(rows):
    calls=0; out=[]
    for row in rows:
        total=0.0
        for tree in TREES:
            key=("zone", row["zone"]) if ("zone", row["zone"]) in tree else ("weight", row["weight"])
            # walk both features separately counting each lookup
            for feat in ("zone","weight"):
                k=(feat, row[feat])
                calls += 1
                if k in tree:
                    total += tree[k]
        out.append(total)
    return out, calls
def memo(rows):
    cache={}; calls=0; out=[]
    for row in rows:
        total=0.0
        for ti, tree in enumerate(TREES):
            for feat in ("zone","weight"):
                k=(feat, row[feat])
                ck=(ti,)+k
                if ck in cache:
                    val=cache[ck]
                else:
                    calls += 1
                    val=tree.get(k, 0.0)
                    cache[ck]=val
                total += val if k in tree else 0.0
            # fix double-count: only add once per matching key
        # recompute cleanly with memoized leaf reads
        total=0.0
        for ti, tree in enumerate(TREES):
            for feat in ("zone","weight"):
                k=(feat, row[feat])
                ck=(ti,)+k
                if ck not in cache:
                    calls += 1; cache[ck]=tree.get(k,0.0)
                if k in tree:
                    total += cache[ck]
        out.append(round(total,4))
    return out, calls, len(cache)
def main():
    rows=[{"order_id":"A-1042","zone":"HK","weight":"light"}]*5 + [{"order_id":"A-1043","zone":"US","weight":"heavy"}]*3
    n_out,n_calls=naive(rows)
    m_out,m_calls,m_cache=memo(rows)
    ok = n_out==m_out and m_calls < n_calls
    Path("results.json").write_text(json.dumps({"naive_calls":n_calls,"memo_calls":m_calls,"cache_entries":m_cache,"scores_match":n_out==m_out,"pass":ok}, indent=2), encoding="utf-8")
    print(n_calls, m_calls, ok); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
