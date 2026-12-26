"""Run one production scanner CLI phase for the Issue #87 SG-chain evidence.

The scanner is invoked exactly as an operator would run it. The state file is
shared across phases so baseline, uncertain and recovery transitions are
produced by the real implementation. Real Discord/Telegram credentials come
from the repository .env; the script never reads or writes their values.

Usage from the repository root:
    python -B evidence/TEST-02/issue-87/round3/sg-chain/run_sg_phase.py allow

Environment overrides used here:
    SCANNER_ALLOWED_TARGETS=18.143.141.53
    SCANNER_NMAP_PATH=<path to nmap>
    PBL517_REPORTS_DIR=<this evidence folder>/reports
"""
from __future__ import annotations

import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent
TARGET = "18.143.141.53"
PORTS = "18444"
TIMEOUT = "1"
STATE = BASE / "state" / "scanner.state.json"
REPORTS = BASE / "reports"
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=BASE.parents[4],
                      capture_output=True, text=True, check=False).stdout.strip()


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in {
            "allow", "block-1", "block-2", "block-3", "recovered"}:
        print(__doc__, file=sys.stderr)
        return 2
    phase = sys.argv[1]
    STATE.parent.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update({
        "PYTHONUTF8": "1",
        "SCANNER_ALLOWED_TARGETS": TARGET,
        "PBL517_REPORTS_DIR": str(REPORTS),
    })
    nmap = env.get("SCANNER_NMAP_PATH") or str(BASE.parents[4] / ".local/nmap-win/nmap-7.92/nmap.exe")
    if Path(nmap).is_file():
        env["SCANNER_NMAP_PATH"] = nmap
    command = [
        sys.executable, "-B", "scanner/scan.py", TARGET,
        "--ports", PORTS, "--timeout", TIMEOUT,
        "--state-file", str(STATE), "--no-banner",
    ]
    started = utc_now()
    start_ns = time.time_ns()
    completed = subprocess.run(command, cwd=BASE.parents[4], env=env,
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=120)
    end_ns = time.time_ns()
    ended = utc_now()
    stdout_path = BASE / f"{phase}.stdout.txt"
    stderr_path = BASE / f"{phase}.stderr.txt"
    stdout_path.write_text(completed.stdout, encoding="utf-8")
    stderr_path.write_text(completed.stderr, encoding="utf-8")
    record = {
        "phase": phase,
        "started_utc": started,
        "ended_utc": ended,
        "duration_ms": round((end_ns - start_ns) / 1e6, 3),
        "exit_code": completed.returncode,
        "target": TARGET,
        "ports": PORTS,
        "timeout_seconds": TIMEOUT,
        "state_file": str(STATE.relative_to(BASE.parents[4])),
        "stdout": stdout_path.name,
        "stderr": stderr_path.name,
        "git_head": HEAD,
        "nmap": nmap,
    }
    with (BASE / "runs.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    if completed.stdout:
        print(completed.stdout, end="")
    if completed.stderr:
        print(completed.stderr, end="", file=sys.stderr)
    print(json.dumps(record, ensure_ascii=False))
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
