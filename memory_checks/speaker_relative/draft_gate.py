"""Draft gate for synthetic customer-service drafts.
Before a draft states an order status or refund amount for a customer, look the fact up in
the speaker-aware (anchor) memory. If the memory is undetermined, not found, or disagrees
with the draft, mark the draft 需人工核对. Otherwise it stays 待人工审核的草稿.
Nothing is sent. Synthetic only."""
import json, re
from relref import Memory

AMOUNT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*USD")
STATUS_WORDS = {"delivered": "delivered", "in transit": "in_transit", "in_transit": "in_transit",
                "已送达": "delivered", "运输中": "in_transit"}

DRAFTS = [
  {"id": "D01", "customer": "CustA", "history": "E1-rel", "text": "Hi, your refund of 40 USD for order A-1042 has been approved.", "expect": "待人工审核的草稿"},
  {"id": "D02", "customer": "CustB", "history": "E1-rel", "text": "Hi, your order B-2077 is in transit.", "expect": "待人工审核的草稿"},
  {"id": "D03", "customer": "CustB", "history": "E1-rel", "text": "Hi, your refund of 40 USD for order B-2077 is approved.", "expect": "需人工核对"},
  {"id": "D04", "customer": "CustB", "history": "E1-rel", "text": "Hi, your order B-2077 was delivered.", "expect": "需人工核对"},
  {"id": "D05", "customer": "CustA", "history": "E1-rel", "text": "Thanks for writing in. We will check and reply.", "expect": "待人工审核的草稿"},
  {"id": "D06", "customer": "CustA", "history": "E1-exp", "text": "Hi, your refund of 40 USD for order A-1042 has been approved.", "expect": "待人工审核的草稿"},
  {"id": "D07", "customer": "CustC", "history": "E1-rel", "text": "Hi, your refund of 40 USD is approved.", "expect": "需人工核对"},
  {"id": "D08", "customer": "CustA", "history": "E1-rel", "text": "Hi, your order A-1042 was delivered and your refund of 40 USD is approved.", "expect": "待人工审核的草稿"},
]

def asserted(text):
    out = []
    m = AMOUNT_RE.search(text)
    if m:
        v = m.group(1)
        out.append(("refund", "amount", (v[:-2] if v.endswith(".0") else v) + " USD"))
    low = text.lower()
    for w, s in STATUS_WORDS.items():
        if w in low:
            out.append(("order", "status", s)); break
    return out

def gate(draft, history, strategy="anchor"):
    m = Memory(strategy)
    for sp, d, t in history["turns"]:
        m.write(sp, d, t)
    claims = asserted(draft["text"])
    reasons = []
    for rel, attr, val in claims:
        st, vals = m.query(draft["customer"], draft["customer"], rel, attr)
        if st != "determined":
            reasons.append(f"{rel} {attr}: memory {st} {vals}")
        elif vals[0] != val:
            reasons.append(f"{rel} {attr}: draft says {val}, memory says {vals[0]}")
    return ("需人工核对" if reasons else "待人工审核的草稿"), reasons, claims

def main():
    cases = {h["id"]: h for h in json.load(open("cases/cases.json"))}
    res = []
    ok = 0
    for d in DRAFTS:
        verdict, reasons, claims = gate(d, cases[d["history"]])
        # comparison: same draft against phrase-keyed memory
        v2, r2, _ = gate(d, cases[d["history"]], "phrase")
        good = verdict == d["expect"]
        ok += good
        res.append({"id": d["id"], "customer": d["customer"], "history": d["history"], "claims": claims,
                    "anchor_gate": verdict, "reasons": reasons, "phrase_gate": v2, "phrase_reasons": r2,
                    "expect": d["expect"], "ok": good})
        print(f'{d["id"]} {d["customer"]} anchor={verdict} phrase={v2} expect={d["expect"]} {"OK" if good else "FAIL"} | {"; ".join(reasons)}')
    json.dump(res, open("out/draft-results.json", "w"), indent=1, ensure_ascii=False)
    print(f"drafts {ok}/{len(DRAFTS)} match expected")
    return 0 if ok == len(DRAFTS) else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
