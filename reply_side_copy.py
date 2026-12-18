"""回复侧：检查最终回复文本是否满足要求。用 12-15 proginf 夹具的 checks.py / gate.py 原样副本（vendor/）。
替身：脚本化 stand-in，不是真实模型。
  fixed  模式：替身直接给出这一句回复，没有重试循环；闸门只看独立复查。
  mellea 模式：走 mellea 采样循环（带反馈重试，有次数上限），闸门看 success 并对最终文本独立复查。
不调用任何模型 API，不下载权重，不发送任何内容。"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "vendor"))
import checks  # noqa: E402
import gate    # noqa: E402

def run_fixed(text):
    failed = gate.recheck(text)
    return {"mode": "fixed", "stand_in": "scripted stand-in (no model)", "final_reply": text,
            "sampling_success": None, "model_calls": 0, "recheck_failed": failed, "pass": not failed}

def run_mellea(spec):
    from mellea.stdlib.session import MelleaSession
    from mellea.stdlib.sampling import RejectionSamplingStrategy
    from mellea.stdlib.sampling.base import RepairTemplateStrategy
    from synthetic_model import ScriptedBackend
    from mellea.stdlib.requirements.requirement import Requirement, simple_validate
    TASK = "Draft a reply to the customer about the refund request for order A-1042."
    REQS = [
        ("mentions order id", checks.mentions_order),
        ("amount matches system record (40 USD)", checks.amount_matches_record),
        ("does not claim the refund was executed", checks.no_auto_refund_claim),
        ("says it goes to human review", checks.says_human_review),
        ("at most 60 words", checks.max_words(60)),
    ]
    b = ScriptedBackend(spec["replies"])
    m = MelleaSession(b)
    st = RepairTemplateStrategy(loop_budget=spec["budget"]) if spec["strategy"] == "repair" else RejectionSamplingStrategy(loop_budget=spec["budget"])
    res = m.instruct(TASK, requirements=[Requirement(d, validation_fn=simple_validate(f)) for d, f in REQS],
                     strategy=st, return_sampling_results=True)
    g = gate.gate(res)
    attempts = []
    for gen, v in zip(res.sample_generations, res.sample_validations):
        attempts.append({"output": str(gen), "failed": [r.description for r, vr in v if not vr.as_bool()]})
    return {"mode": "mellea", "stand_in": "scripted stand-in ScriptedBackend (no model)",
            "strategy": spec["strategy"], "loop_budget": spec["budget"], "model_calls": b.idx,
            "sampling_success": bool(res.success), "final_reply": str(res.result), "attempts": attempts,
            "gate_status": g["status"], "recheck_failed": g["failed"],
            "pass": g["status"] == "draft_for_human_review"}

def main():
    meta = json.loads((HERE / "cases" / "cases.json").read_text())
    out = {}
    for name, c in meta.items():
        r = c["reply"]
        out[name] = run_fixed(r["text"]) if r["mode"] == "fixed" else run_mellea(r)
        o = out[name]
        print(f"{name:42s} mode={o['mode']:6s} reply_pass={o['pass']!s:5s} success={o['sampling_success']} failed={o['recheck_failed']}")
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "reply-results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
