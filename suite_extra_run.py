"""Run every extra/ fixture and map to the 87 this-round rows.

Records HKT time and exit code. Datasette permissions + datasette-auth-atproto share one directory.
Does not modify fixtures. Synthetic only.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
EXTRA = HERE / "extra"
CLASSIFIED = HERE / "logs" / "tech-classified.json"
OUT = HERE / "out" / "suite"


def hkt_now() -> str:
    return datetime.now(ZoneInfo("Asia/Hong_Kong")).strftime("%Y-%m-%d %H:%M:%S")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    classified = json.loads(CLASSIFIED.read_text())
    new_rows = [r for r in classified["rows"] if r["verdict"] == "这次新做"]
    dirs = sorted(p.name for p in EXTRA.iterdir() if p.is_dir() and (p / "fixture.py").exists())

    by_dir = {d: [] for d in dirs}
    unmapped = []
    for r in new_rows:
        reason = r.get("reason") or ""
        hit = None
        for d in dirs:
            if ("extra/" + d) in reason:
                hit = d
                break
        if hit:
            by_dir[hit].append({"date": r["date"], "title": r["title"], "n": r.get("n")})
        else:
            unmapped.append(r["title"])

    start = hkt_now()
    results = []
    fail = 0
    for d in dirs:
        fx = EXTRA / d / "fixture.py"
        t0 = hkt_now()
        proc = subprocess.run(
            [sys.executable, str(fx)],
            cwd=str(EXTRA / d),
            capture_output=True,
            text=True,
        )
        code = proc.returncode
        if code != 0:
            fail += 1
        results.append({
            "dir": d,
            "when_hkt": t0,
            "exit": code,
            "classified_rows": by_dir[d],
            "classified_row_count": len(by_dir[d]),
            "stdout_tail": (proc.stdout or "")[-200:],
            "stderr_tail": (proc.stderr or "")[-200:],
        })

    end = hkt_now()
    summary = {
        "start_hkt": start,
        "end_hkt": end,
        "extra_dirs": len(dirs),
        "classified_new": len(new_rows),
        "fail": fail,
        "shared_datasette_permissions": {
            "dir": "datasette-permissions-allowdeny",
            "rows": by_dir.get("datasette-permissions-allowdeny", []),
            "note": "Datasette permissions intro and datasette-auth-atproto share this directory",
        },
        "unmapped_new_titles": unmapped,
        "results": results,
    }
    (OUT / "suite-results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    sep = chr(9)
    nl = chr(10)
    lines = [sep.join(["dir", "when_hkt", "exit", "classified_row_count"])]
    for r in results:
        lines.append(sep.join([r["dir"], r["when_hkt"], str(r["exit"]), str(r["classified_row_count"])]))
    (OUT / "suite-exit-codes.tsv").write_text(nl.join(lines) + nl, encoding="utf-8")
    print("extra_dirs=%s classified_new=%s fail=%s" % (len(dirs), len(new_rows), fail))
    print("shared datasette rows=%s" % len(by_dir.get("datasette-permissions-allowdeny", [])))
    print("unmapped=%s" % len(unmapped))
    if unmapped:
        for title in unmapped:
            print("UNMAPPED", title)
    print("start=%s end=%s" % (start, end))
    return 0 if fail == 0 and not unmapped else 1


if __name__ == "__main__":
    raise SystemExit(main())
