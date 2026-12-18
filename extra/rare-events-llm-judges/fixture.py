#!/usr/bin/env python3
import json
from pathlib import Path
N=1000
FLAGGED=50
def estimate(flagged, reviewed_flagged, reviewed_unflagged, tp_in_reviewed_flagged, rare_in_reviewed_unflagged):
    tp_rate = tp_in_reviewed_flagged/reviewed_flagged
    fn_rate = rare_in_reviewed_unflagged/reviewed_unflagged
    est = flagged*tp_rate + (N-flagged)*fn_rate
    # Bernoulli variance of rate estimators, scaled by stratum size^2
    var_proxy_unflag = ((N-flagged)**2) * (fn_rate*(1-fn_rate)/max(reviewed_unflagged,1))
    var_proxy_flag = (flagged**2) * (tp_rate*(1-tp_rate)/max(reviewed_flagged,1))
    return {"est":est,"var_unflag":var_proxy_unflag,"var_flag":var_proxy_flag,
            "unflag_share": var_proxy_unflag/(var_proxy_unflag+var_proxy_flag+1e-12)}
def main():
    # tight unflagged review budget: 1 hit in 5 reviews -> high unflag variance share
    e = estimate(FLAGGED, reviewed_flagged=40, reviewed_unflagged=5, tp_in_reviewed_flagged=8, rare_in_reviewed_unflagged=1)
    e2 = estimate(FLAGGED, reviewed_flagged=40, reviewed_unflagged=200, tp_in_reviewed_flagged=8, rare_in_reviewed_unflagged=2)
    ok = e["unflag_share"] > 0.9 and e2["unflag_share"] < e["unflag_share"]
    Path("results.json").write_text(json.dumps({"tight_budget":e,"more_unflag_review":e2,"pass":ok,"note":"shape only; not paper numbers"}, indent=2), encoding="utf-8")
    print(e["unflag_share"], e2["unflag_share"]); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
