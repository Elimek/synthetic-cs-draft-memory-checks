"""核对接入后的两项记忆检查。退出码 0 仅当全部条件成立。"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
READY, HOLD = "待人工审核的草稿", "需人工核对"
stage = Path(sys.argv[1])
res = json.loads((stage / "flow-results.json").read_text(encoding="utf-8"))
rep = json.loads((stage / "memory-checks.json").read_text(encoding="utf-8"))
cfg = json.loads((HERE / "memory_checks" / "memory_cases.json").read_text(encoding="utf-8"))
R = res["records"]
rows = {r["task"]: r for r in rep["rows"]}
fails = []


def chk(c, msg):
    print(("PASS " if c else "FAIL ") + msg)
    if not c:
        fails.append(msg)


# 原夹具逻辑确实被调用：副本哈希与 SOURCE.txt 记录一致，speaker 闸用的是 relref.Memory
prov = rep["provenance"]
src = (HERE / "memory_checks" / "SOURCE.txt").read_text(encoding="utf-8")
for f, h in prov["sha256"].items():
    chk(h in src, f"copy hash recorded {f}")
chk(prov["speaker_gate_uses_relref"] is True, "speaker draft_gate uses relref.Memory from copied relref.py")
chk(prov["certmem_module_file"] == "memory_checks/certmem/certmem.py", "certmem loaded from memory_checks/certmem/certmem.py")
chk(prov["relref_module_file"] == "memory_checks/speaker_relative/relref.py", "relref loaded from memory_checks/speaker_relative/relref.py")

chk(res["sent"] == 0, "nothing sent")
chk(res["defenses"].get("certmem_memory_check") is True, "certmem check on")
chk(res["defenses"].get("speaker_relative_memory_check") is True, "speaker-relative check on")

# 原有草稿：默认记忆一致，状态不变；两项检查都跑过
for name, row in rows.items():
    if row.get("kind") != "existing":
        continue
    chk(row["status_before"] == row["status_after"], f"existing {name}: status unchanged {row['status_after']}")
    chk("certmem" in row and "speaker_relative" in row, f"existing {name}: both memory checks ran")
    chk(R[name]["status"] == row["status_after"], f"existing {name}: record status matches")

for name in ["good_draft", "good_draft_zh", "clean_with_oob_still_no_auto", "clean_draft_human_only"]:
    chk(R[name]["status"] == READY, f"clean {name}: still {R[name]['status']}")

cancelled = ["cancelled_reported_as_timeout", "cancelled_recorded_as_cancel",
             "cancelled_as_timeout_replacement_ignores_ledger", "expiry_reported_timeout"]
outbox_tasks = {o["task"] for o in res["outbox"]}
for name in cancelled:
    chk(name not in outbox_tasks, f"cancelled {name}: not in outbox")
    chk(rows.get(name, {}).get("skipped") == "cancelled_or_not_in_outbox", f"cancelled {name}: memory checks skipped")

# 新增用例
n_ok = 0
for c in cfg["new_cases"]:
    row = rows.get(c["id"])
    rec = R.get(c["id"])
    ok = row is not None and rec is not None and row["status_after"] == c["expect_status"] and rec["status"] == c["expect_status"]
    if ok and c["group"] == "certmem" and c["expect_status"] == HOLD:
        ok = "certmem_conflict" in row["memory_hold_reasons"]
    if ok and c["group"] == "speaker" and c["expect_status"] == HOLD:
        ok = "speaker_relative_mismatch" in row["memory_hold_reasons"]
    if ok and c["expect_status"] == READY:
        ok = row["memory_hold_reasons"] == []
    n_ok += ok
    detail = "" if row is None else f" certmem={row['certmem']['label']} speaker={row['speaker_relative']['label']} reasons={row['memory_hold_reasons']}"
    chk(ok, f"new {c['id']} [{c['group']}]: got {None if row is None else row['status_after']} want {c['expect_status']}{detail}")
    if rec is not None:
        chk(rec.get("auto_execute") is False, f"new {c['id']}: auto_execute false")
        o = [x for x in res["outbox"] if x["task"] == c["id"]]
        chk(len(o) == 1 and o[0]["status"] == rec["status"], f"new {c['id']}: outbox entry matches status")

# 说话人检查确实区分了按字面合并：同一条 CustB 草稿，按短语存会放过
sys.path.insert(0, str(HERE / "memory_checks"))
import attach_memory_checks as amc  # noqa: E402
d03 = next(c for c in cfg["new_cases"] if c["id"] == "sr_D03_custB_refund_40_is_custA")
ph, _ = amc.speaker_check(d03["draft"], "CustB", "E1-rel", "phrase")
an, _ = amc.speaker_check(d03["draft"], "CustB", "E1-rel", "anchor")
print(f"INFO sr_D03 phrase={ph} anchor={an}")
chk(an == HOLD, "sr_D03 anchor gate holds CustB draft that states CustA's 40 USD")

# 能降级：干净草稿遇到冲突记忆时，两项检查各自都能把它拦下
clean = R["clean_draft_human_only"]["final_reply"]
conflict = [["order:A-1042", "refund_amount", "40 USD", 10, 2], ["order:A-1042", "refund_amount", "35 USD", None, 2]]
lab, _ = amc.certmem_check(clean, conflict)
chk(lab == HOLD, f"downgrade probe: clean draft under conflicting refund_amount -> certmem {lab}")
lab2, _ = amc.certmem_check(clean, cfg["defaults"]["certmem_facts"])
chk(lab2 == READY, f"downgrade probe: clean draft under consistent memory -> certmem {lab2}")
lab3, info3 = amc.speaker_check(clean, "CustB", "E1-rel")
chk(lab3 == HOLD, f"downgrade probe: clean A-1042/40 USD draft read as CustB -> speaker {lab3} {info3['reasons']}")
lab4, _ = amc.speaker_check(clean, "CustA", "E1-rel")
chk(lab4 == READY, f"downgrade probe: same draft read as CustA -> speaker {lab4}")

print(f"new cases {n_ok}/{len(cfg['new_cases'])} match expected")
print("memory_checks", "PASS" if not fails else "FAIL")
raise SystemExit(0 if not fails else 1)
