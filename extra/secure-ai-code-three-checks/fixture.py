#!/usr/bin/env python3
import json
from pathlib import Path

def build_check(change):
    findings = []
    if change.get("tests_pass") and change.get("secret_in_diff"):
        findings.append("secret_exposed_even_if_tests_pass")
    if change.get("query_built_by_concat"):
        findings.append("query_concatenates_input")
    return findings

def merge_review(pr):
    findings = []
    if pr.get("reviewer_added_secret"):
        findings.append("reviewer_change_introduced_secret")
    if not pr.get("checked_before_merge"):
        findings.append("missing_pre_merge_check")
    return findings

def project_check(repo):
    if repo.get("untouched_file_has_known_issue"):
        return ["risk_outside_the_change"]
    return []

def main():
    build = build_check({"tests_pass": True, "secret_in_diff": True, "query_built_by_concat": True})
    merge = merge_review({"reviewer_added_secret": True, "checked_before_merge": True})
    project = project_check({"untouched_file_has_known_issue": True})
    clean = build_check({"tests_pass": True, "secret_in_diff": False, "query_built_by_concat": False})
    ok = (
        "secret_exposed_even_if_tests_pass" in build
        and "query_concatenates_input" in build
        and merge == ["reviewer_change_introduced_secret"]
        and project == ["risk_outside_the_change"]
        and clean == []
    )
    Path("results.json").write_text(json.dumps({"build": build, "merge": merge, "project": project, "clean": clean, "pass": ok, "order_id": "A-1042"}, indent=2), encoding="utf-8")
    print(build, merge, project)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
