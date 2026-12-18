#!/usr/bin/env python3
import json
from pathlib import Path
ALLOW={"sql_select","list_tables"}
DENY={"shell","write_file","http_fetch","sql_write"}
def decide(tool):
    if tool in DENY: return "deny"
    if tool in ALLOW: return "allow"
    return "deny"  # default deny
def main():
    cases=[("sql_select","allow"),("list_tables","allow"),("shell","deny"),("sql_write","deny"),("http_fetch","deny")]
    rows=[{"tool":t,"got":decide(t),"expect":e,"ok":decide(t)==e} for t,e in cases]
    ok=all(r["ok"] for r in rows)
    Path("results.json").write_text(json.dumps({"rows":rows,"pass":ok,"note":"local shape only; not deployed"}, indent=2), encoding="utf-8")
    print(rows); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
