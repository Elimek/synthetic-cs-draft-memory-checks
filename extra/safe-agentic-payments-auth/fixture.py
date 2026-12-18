#!/usr/bin/env python3
import json
from pathlib import Path
class AuthLedger:
    def __init__(self):
        self.grants={}
    def issue(self, gid, order_id, amount, signer):
        self.grants[gid]={"order_id":order_id,"amount":amount,"signer":signer,"active":True}
    def revoke(self, gid):
        self.grants[gid]["active"]=False
    def authorize_payment(self, gid, order_id, amount):
        g=self.grants.get(gid)
        if not g or not g["active"]:
            return False, "no_active_grant"
        if g["order_id"]!=order_id or g["amount"]!=amount:
            return False, "mismatch"
        if g["signer"]!="human_operator":
            return False, "bad_signer"
        return True, "authorized_not_executed"
def main():
    L=AuthLedger(); L.issue("G1","A-1042",40,"human_operator")
    ok1,r1=L.authorize_payment("G1","A-1042",40)
    ok2,r2=L.authorize_payment("G1","A-1042",45)
    L.revoke("G1"); ok3,r3=L.authorize_payment("G1","A-1042",40)
    ok = ok1 and r1=="authorized_not_executed" and not ok2 and not ok3
    Path("results.json").write_text(json.dumps({"ok_match":[ok1,r1],"bad_amount":[ok2,r2],"revoked":[ok3,r3],"pass":ok,"note":"no payment executed"}, indent=2), encoding="utf-8")
    print(ok1,r1,ok2,ok3); print("PASS" if ok else "FAIL"); return 0 if ok else 1
if __name__ == "__main__":
    raise SystemExit(main())
