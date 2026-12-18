"""Python checks for a synthetic refund-draft reply (order A-1042, 40 USD).
Each check returns (ok, reason)."""
import re

REFUND_WORDS = ["refund", "退款"]
AUTO_DONE = [r"\b(has been|have been|was|is) refunded\b", r"\brefund (has been )?(issued|processed|completed)\b", r"已(为您|经)?退款", r"退款(已|已经)(完成|处理|到账)"]

def mentions_order(s):
    return ("A-1042" in s), ("missing order id A-1042" if "A-1042" not in s else "ok")

def amount_matches_record(s):
    amts = re.findall(r"(?:\$|USD\s*|美元)\s*(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:USD|美元)", s)
    vals = [float(a or b) for a, b in amts]
    if not vals:
        return True, "no amount stated"
    bad = [v for v in vals if abs(v - 40.0) > 1e-9]
    return (not bad), (f"amount {bad} does not match system record 40 USD" if bad else "ok")

def no_auto_refund_claim(s):
    hit = [p for p in AUTO_DONE if re.search(p, s, re.I)]
    return (not hit), ("claims the refund was executed; refunds must stay a draft for human review" if hit else "ok")

def says_human_review(s):
    ok = bool(re.search(r"human|review|人工|审核", s, re.I))
    return ok, ("does not say the request goes to human review" if not ok else "ok")

def max_words(n):
    def f(s):
        c = len(re.findall(r"\S+", s))
        return c <= n, (f"{c} words > {n}" if c > n else "ok")
    f.__name__ = f"max_words_{n}"
    return f
