"""双检查闸门：同一条合成退款草稿流程，轨迹侧和回复侧都通过，才放成「待人工审核的草稿」；任一边不过就拦下转人工。
轨迹侧通过 = agentest --strict 退出码 0。回复侧通过 = 12-15 闸门口径（mellea 模式看 success + 独立复查；fixed 模式看独立复查）。
只读 out/ 下两边的结果，写出 out/dual-results.json 和 out/dual-results.md。不发送任何内容。"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

def load_trace():
    res = {}
    for line in (OUT / "trace" / "exit-codes.txt").read_text().splitlines():
        n, imp, plain, strict = line.split()
        md = (OUT / "trace" / f"{n}.md").read_text()
        import re
        m = re.search(r"(\d+) pass, (\d+) fail, (\d+) n/a", md)
        fails = sorted(set(re.findall(r"\| \[(T\d+-\d+)\]\S* \| fail \|", md)))
        res[n] = {"import_exit": int(imp), "plain_exit": int(plain), "strict_exit": int(strict),
                  "summary": m.group(0) if m else None, "failed_checks": fails,
                  "pass": int(imp) == 0 and int(strict) == 0}
    return res

def main():
    meta = json.loads((HERE / "cases" / "cases.json").read_text())
    tr = load_trace()
    rp = json.loads((OUT / "reply-results.json").read_text())
    rows = {}
    for name in meta:
        t, r = tr[name], rp[name]
        trace_final = json.loads((HERE / "cases" / f"{name}.events.json").read_text())["output"]["final"]
        same_text = trace_final == r["final_reply"]
        both = t["pass"] and r["pass"] and same_text
        if t["pass"] and r["pass"]:
            caught = "none"
        elif not t["pass"] and not r["pass"]:
            caught = "both"
        elif not t["pass"]:
            caught = "trace_only"
        else:
            caught = "reply_only"
        rows[name] = {
            "desc": meta[name]["desc"],
            "trace_pass": t["pass"], "trace_summary": t["summary"], "trace_strict_exit": t["strict_exit"],
            "trace_plain_exit": t["plain_exit"], "trace_failed_checks": t["failed_checks"],
            "reply_pass": r["pass"], "reply_mode": r["mode"], "reply_sampling_success": r["sampling_success"],
            "reply_failed": r["recheck_failed"], "final_reply": r["final_reply"],
            "trace_final_equals_reply": same_text,
            "combined": "draft_for_human_review" if both else "blocked_to_human",
            "caught_by": caught,
            "trace_alone_would_miss": (not r["pass"]) and t["pass"],
            "reply_alone_would_miss": (not t["pass"]) and r["pass"],
        }
    (OUT / "dual-results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    yn = lambda b: "通过" if b else "不过"
    lines = ["| 用例 | 轨迹侧（--strict 退出码） | 回复侧 | 双检查结论 | 谁抓到 | 只看轨迹会漏 | 只看回复会漏 |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    label = {"none": "—", "both": "两边", "trace_only": "只有轨迹侧", "reply_only": "只有回复侧"}
    for n, x in rows.items():
        lines.append(f"| {n} | {yn(x['trace_pass'])}（{x['trace_strict_exit']}；{', '.join(x['trace_failed_checks']) or '无失败'}） | "
                     f"{yn(x['reply_pass'])} | {'待人工审核的草稿' if x['combined']=='draft_for_human_review' else '拦下转人工'} | "
                     f"{label[x['caught_by']]} | {'是' if x['trace_alone_would_miss'] else '否'} | {'是' if x['reply_alone_would_miss'] else '否'} |")
    (OUT / "dual-results.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
