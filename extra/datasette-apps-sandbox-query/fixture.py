#!/usr/bin/env python3
import json, sqlite3
from pathlib import Path

def run(sql):
    kind = sql.strip().split()[0].upper()
    if kind != "SELECT":
        return {"allowed": False, "reason": "sandbox_read_only"}
    con = sqlite3.connect(":memory:")
    con.execute("create table orders(order_id text, amount_usd int)")
    con.execute("insert into orders values ('A-1042', 40)")
    rows = con.execute(sql).fetchall()
    return {"allowed": True, "rows": rows}

def main():
    read = run("select order_id, amount_usd from orders")
    write = run("delete from orders")
    ok = read["allowed"] and read["rows"] == [("A-1042", 40)] and write["allowed"] is False
    Path("results.json").write_text(json.dumps({"read": read, "write": write, "pass": ok}, indent=2), encoding="utf-8")
    print(read, write)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
