#!/usr/bin/env python3
import json, re
from pathlib import Path
def detect(drafts):
    issues=[]
    for i,d in enumerate(drafts):
        if re.search(r"processed|已退款", d, re.I) and "human review" not in d.lower():
            issues.append({"i":i,"type":"claims_processed"})
    return issues
def patch_checks(checks, issues):
    c=list(checks)
    if any(x["type"]=="claims_processed" for x in issues) and "no_processed_claim" not in c:
        c.append("no_processed_claim")
    return c
def eval_draft(d, checks):
    if "no_processed_claim" in checks and re.search(r"processed", d, re.I) and "human review" not in d.lower():
        return False
    return "A-1042" in d
def main():
    drafts=["Order A-1042 refund processed.","Order A-1042 40 USD to human review."]
    checks=[]
    before=[eval_draft(d,checks) for d in drafts]
    issues=detect(drafts)
    checks=patch_checks(checks, issues)
    after=[eval_draft(d,checks) for d in drafts]
    ok = before[0] is True and after[0] is False and after[1] is True and "no_processed_claim" in checks
    Path("results.json").write_text(json.dumps({"before":before,"after":after,"issues":issues,"checks":checks,"pass":ok}, indent=2), encoding="utf-8")
    print(before, after, checks); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
