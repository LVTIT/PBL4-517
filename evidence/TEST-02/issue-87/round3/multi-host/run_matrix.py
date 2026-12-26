"""Run the Issue #87 two-host, two-target, bounded scanner benchmark.

The Windows laptop and the measurement EC2 run the same production scanner CLI
against the web EC2 and the measurement EC2. Every job gets a fresh state file,
uses --no-alert, and is bounded by --timeout. The two hosts are given the same
scheduled Unix epoch for each phase so their jobs overlap.

This script does not change AWS resources. It expects the temporary measurement
EC2 listener on TCP 18444 and the temporary SG rules to already be in place and
documented in ../sg-chain.

Usage from the repository root:
    python -B evidence/TEST-02/issue-87/round3/multi-host/run_matrix.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[5]
KEY = Path(os.environ.get("PBL4_SCANNER_KEY", Path.home() / "Downloads" / "pbl4-scanner-key.pem"))
REMOTE = os.environ.get("PBL4_SCANNER_HOST", "ubuntu@18.143.141.53")
REMOTE_ROOT = "/tmp/pbl4-r3-bench"
REMOTE_BENCH = f"{REMOTE_ROOT}/evidence/TEST-02/issue-87/round3/multi-host/bench.py"
LOCAL_NMAP = os.environ.get("SCANNER_NMAP_PATH", str(REPO / ".local/nmap-win/nmap-7.92/nmap.exe"))
PORTS = "22,80,443,3000,5432,8080,18444"
JOBS = 6
PHASES = (
    ("web-c1", "web-ec2", "52.221.157.206", 1),
    ("web-c4", "web-ec2", "52.221.157.206", 4),
    ("measurement-c1", "measurement-ec2", "18.143.141.53", 1),
    ("measurement-c4", "measurement-ec2", "18.143.141.53", 4),
)
LOCAL_OUTPUT = BASE / "windows-laptop.jsonl"
REMOTE_OUTPUT = BASE / "measurement-ec2.jsonl"


def ssh_args() -> list[str]:
    return ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
            "-o", "ConnectTimeout=10", "-i", str(KEY), REMOTE]


def run(command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(command, cwd=str(cwd) if cwd else None, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=600)


def main() -> int:
    head = run(["git", "rev-parse", "HEAD"], cwd=REPO).stdout.strip()
    if not Path(LOCAL_NMAP).is_file():
        print(f"missing local Nmap: {LOCAL_NMAP}", file=sys.stderr)
        return 2
    if not KEY.is_file():
        print(f"missing SSH key: {KEY}", file=sys.stderr)
        return 2
    check = run(ssh_args() + [f"test -f {REMOTE_BENCH} && test -f {REMOTE_ROOT}/scanner/scan.py"])
    if check.returncode != 0:
        print("remote benchmark copy missing; upload scanner, alerts and bench.py first", file=sys.stderr)
        return 2
    LOCAL_OUTPUT.unlink(missing_ok=True)
    run(ssh_args() + [f"rm -f {REMOTE_ROOT}/measurement.jsonl"])
    transcript = (BASE / "matrix-transcript.txt").open("w", encoding="utf-8", newline="\n")
    transcript.write(f"repo_revision: {head}\n")
    transcript.write(f"local_nmap: {LOCAL_NMAP}\n")
    transcript.write(f"remote_host: {REMOTE}\n")
    transcript.write(f"ports: {PORTS}\n")
    transcript.write(f"jobs_per_phase_per_host: {JOBS}\n\n")
    try:
        for phase, target_label, target, concurrency in PHASES:
            start_at = round(time.time() + 18.0, 3)
            local_command = [
                sys.executable, "-B", str(BASE / "bench.py"),
                "--phase", phase, "--host-label", "windows-laptop",
                "--target-label", target_label, "--target", target,
                "--ports", PORTS, "--timeout", "1",
                "--concurrency", str(concurrency), "--jobs", str(JOBS),
                "--start-at", str(start_at), "--nmap", LOCAL_NMAP,
                "--revision", head, "--output", str(LOCAL_OUTPUT),
            ]
            remote_command = (
                f"cd {REMOTE_ROOT} && python3 -B {REMOTE_BENCH} "
                f"--phase {phase} --host-label measurement-ec2 "
                f"--target-label {target_label} --target {target} "
                f"--ports {PORTS} --timeout 1 --concurrency {concurrency} --jobs {JOBS} "
                f"--start-at {start_at} --nmap /usr/bin/nmap --revision {head} "
                f"--repo-root {REMOTE_ROOT} --output {REMOTE_ROOT}/measurement.jsonl"
            )
            transcript.write(f"phase: {phase}\n")
            transcript.write("local_command: " + subprocess.list2cmdline(local_command) + "\n")
            transcript.write("remote_command: " + remote_command + "\n")
            local_process = subprocess.Popen(local_command, cwd=str(REPO), text=True,
                                             encoding="utf-8", errors="replace",
                                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            remote_process = subprocess.Popen(ssh_args() + [remote_command], text=True,
                                              encoding="utf-8", errors="replace",
                                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            local_out, local_err = local_process.communicate(timeout=600)
            remote_out, remote_err = remote_process.communicate(timeout=600)
            transcript.write(f"local_exit: {local_process.returncode}\n")
            transcript.write(f"local_stdout: {local_out.strip()}\n")
            transcript.write(f"local_stderr: {local_err.strip()}\n")
            transcript.write(f"remote_exit: {remote_process.returncode}\n")
            transcript.write(f"remote_stdout: {remote_out.strip()}\n")
            transcript.write(f"remote_stderr: {remote_err.strip()}\n\n")
            print(local_out.strip())
            print(remote_out.strip())
            if local_process.returncode != 0 or remote_process.returncode != 0:
                print(f"phase {phase} failed", file=sys.stderr)
                return 1
            time.sleep(2)
    finally:
        transcript.close()
    fetched = run(["scp", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
                   "-o", "ConnectTimeout=10", "-i", str(KEY),
                   f"{REMOTE}:{REMOTE_ROOT}/measurement.jsonl", str(REMOTE_OUTPUT)])
    if fetched.returncode != 0:
        print(fetched.stderr, file=sys.stderr)
        return 1
    merged = BASE / "records.jsonl"
    with merged.open("w", encoding="utf-8", newline="\n") as out:
        for source in (LOCAL_OUTPUT, REMOTE_OUTPUT):
            for line in source.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    out.write(line.strip() + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
