#!/usr/bin/env python3
import json
from pathlib import Path

def change(actor, has_perm, model, action, yaml_locked, history):
    if not has_perm:
        return "deny_missing_manage_llm_models"
    if yaml_locked:
        return "yaml_takes_priority"
    history.append({"who": actor, "model": model, "action": action})
    return "changed"

def main():
    history = []
    a = change("viewer", False, "draft-small", "block", False, history)
    b = change("admin", True, "draft-small", "block", True, history)
    c = change("admin", True, "draft-small", "allow", False, history)
    ok = a.startswith("deny") and b == "yaml_takes_priority" and c == "changed" and history == [{"who": "admin", "model": "draft-small", "action": "allow"}]
    Path("results.json").write_text(json.dumps({"denied": a, "yaml": b, "changed": c, "history": history, "pass": ok, "order_id": "A-1042"}, indent=2), encoding="utf-8")
    print(a, b, c, history)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
