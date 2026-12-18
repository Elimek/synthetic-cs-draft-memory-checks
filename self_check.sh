#!/bin/bash
# 两周接入合成客服草稿副本自检。
# 注意：不要在 echo 之后用 `[ $? -eq 0 ]`，那会测到 echo 而不是 Python。
set -u
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
PY=${PY:-python3}
if [ ! -x "$PY" ]; then
  PY=python3
fi
rc=0
echo "self_check start $(TZ=Asia/Hong_Kong date '+%F %T %Z')"
mkdir -p out
rm -rf out/stage

"$PY" pipeline_two_week.py out/stage > out/pipeline-run.txt 2> out/pipeline-run.err
pipe_rc=$?
echo "pipeline_two_week.py exit=$pipe_rc"
[ "$pipe_rc" -eq 0 ] || rc=1

"$PY" check_expected.py out/stage > out/check-expected.txt 2>&1
check_rc=$?
echo "check_expected.py exit=$check_rc"
[ "$check_rc" -eq 0 ] || rc=1

(cd extra_gates && "$PY" -c 'import semantic_floor_local as s; import json; r=s.run_floor(); print(json.dumps(r,ensure_ascii=False)); raise SystemExit(0 if r["pass"] else 1)') > out/meta-sem.txt 2>&1
sem_rc=$?
echo "semantic_floor exit=$sem_rc"
[ "$sem_rc" -eq 0 ] || rc=1

(cd extra_gates && "$PY" mutation_answer_key.py) > out/meta-mut.txt 2>&1
mut_rc=$?
echo "mutation_answer_key exit=$mut_rc"
[ "$mut_rc" -eq 0 ] || rc=1

"$PY" check_memory_attach.py out/stage > out/check-memory-attach.txt 2>&1
mem_rc=$?
echo "check_memory_attach.py exit=$mem_rc"
[ "$mem_rc" -eq 0 ] || rc=1

"$PY" suite_extra_run.py > out/suite-run.txt 2>&1
suite_rc=$?
echo "suite_extra_run.py exit=$suite_rc"
[ "$suite_rc" -eq 0 ] || rc=1

echo "self_check end $(TZ=Asia/Hong_Kong date '+%F %T %Z') exit=$rc"
exit "$rc"
