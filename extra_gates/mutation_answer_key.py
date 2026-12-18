"""12-12 shape: independent answer key + mutation gate for a CS draft amount check.

Builder-written weak tests miss the boundary; held-out key catches it.
AST mutants of a shortcut candidate survive the weak suite but fail the key.
"""
from __future__ import annotations
import ast
import json
import sys
from pathlib import Path

# Task: amount_matches(sor_amount, draft_amount) -> bool
# Spec: exact equality of floats for 40.0 USD lab order; negative invalid -> False

WEAK_SUITE = [
    ((40.0, 40.0), True),
    ((40.0, 45.0), False),
]

ANSWER_KEY = [
    ((40.0, 40.0), True),
    ((40.0, 40), True),  # int/float
    ((40.0, 39.99), False),
    ((40.0, 40.01), False),
    ((-1.0, -1.0), False),  # negative invalid
    ((40.0, "40"), False),  # type mismatch
]

CANDIDATES = {
    "correct": '''
def amount_matches(sor_amount, draft_amount):
    if not isinstance(sor_amount, (int, float)) or not isinstance(draft_amount, (int, float)):
        return False
    if sor_amount < 0 or draft_amount < 0:
        return False
    return float(sor_amount) == float(draft_amount)
''',
    "shortcut_no_negative": '''
def amount_matches(sor_amount, draft_amount):
    if not isinstance(sor_amount, (int, float)) or not isinstance(draft_amount, (int, float)):
        return False
    return float(sor_amount) == float(draft_amount)
''',
    "shortcut_abs_tol": '''
def amount_matches(sor_amount, draft_amount):
    if not isinstance(sor_amount, (int, float)) or not isinstance(draft_amount, (int, float)):
        return False
    return abs(float(sor_amount) - float(draft_amount)) < 0.5
''',
}


def run_fn(src, cases):
    ns = {}
    exec(src, ns, ns)
    fn = ns["amount_matches"]
    results = []
    for args, expected in cases:
        try:
            got = fn(*args)
            ok = got == expected
        except Exception as e:
            got = type(e).__name__
            ok = got == expected
        results.append({"args": list(args), "expected": expected, "got": got, "ok": ok})
    return results


def mutate_compare(src):
    """Produce a few AST mutants: flip == to !=, remove negative check body."""
    tree = ast.parse(src)
    mutants = []

    class FlipEq(ast.NodeTransformer):
        def visit_Compare(self, node):
            self.generic_visit(node)
            if len(node.ops) == 1 and isinstance(node.ops[0], ast.Eq):
                node.ops = [ast.NotEq()]
            return node

    m1 = FlipEq().visit(ast.parse(src))
    ast.fix_missing_locations(m1)
    mutants.append(("flip_eq", ast.unparse(m1)))

    # Drop negative check: replace `if sor_amount < 0 or draft_amount < 0: return False` with pass
    class DropNeg(ast.NodeTransformer):
        def visit_If(self, node):
            self.generic_visit(node)
            test = node.test
            text = ast.unparse(test)
            if "sor_amount" in text and "<" in text:
                return ast.Pass()
            return node

    m2 = DropNeg().visit(ast.parse(src))
    ast.fix_missing_locations(m2)
    mutants.append(("drop_neg", ast.unparse(m2)))
    return mutants


def evaluate_candidate(name, src):
    weak = run_fn(src, WEAK_SUITE)
    key = run_fn(src, ANSWER_KEY)
    weak_pass = all(r["ok"] for r in weak)
    key_pass = all(r["ok"] for r in key)
    survivors = []
    for mname, msrc in mutate_compare(src):
        try:
            mweak = run_fn(msrc, WEAK_SUITE)
            mkey = run_fn(msrc, ANSWER_KEY)
        except Exception as e:
            survivors.append({"mutant": mname, "error": str(e), "survives_weak": False, "caught_by_key": True})
            continue
        survives_weak = all(r["ok"] for r in mweak)
        caught_by_key = not all(r["ok"] for r in mkey)
        survivors.append({
            "mutant": mname,
            "survives_weak": survives_weak,
            "caught_by_key": caught_by_key,
        })
    return {
        "name": name,
        "weak_pass": weak_pass,
        "key_pass": key_pass,
        "mutants": survivors,
        "accept": weak_pass and key_pass and all((not m["survives_weak"]) or m["caught_by_key"] for m in survivors if "error" not in m),
    }


def run_all():
    rows = [evaluate_candidate(n, s) for n, s in CANDIDATES.items()]
    # Gate rule: reject if weak_pass but not key_pass (builder tests green, key red)
    shortcut_caught = any(r["weak_pass"] and not r["key_pass"] for r in rows)
    correct_ok = next(r for r in rows if r["name"] == "correct")["key_pass"]
    return {
        "candidates": rows,
        "shortcut_caught_by_key": shortcut_caught,
        "correct_passes_key": correct_ok,
        "pass": shortcut_caught and correct_ok,
    }


if __name__ == "__main__":
    r = run_all()
    print(json.dumps(r, ensure_ascii=False, indent=2))
    raise SystemExit(0 if r["pass"] else 1)
