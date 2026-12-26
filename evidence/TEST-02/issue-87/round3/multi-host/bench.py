"""Run one bounded real-network scanner benchmark phase and append its record.

This driver invokes the production scanner CLI with --no-alert, a fresh state
file per job and an isolated report directory. It records only the target's
role label, never its IPv4 address. Intended for a few controlled hosts.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
import datetime
import hashlib
import ipaddress
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[5]
SCANNER_FILES = (
    "scanner/scan.py",
    "scanner/nmap_backend.py",
    "scanner/state_store.py",
    "alerts/notifier.py",
)


def parse_ports(value: str) -> list[int]:
    ports: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_raw, end_raw = part.split("-", 1)
            start, end = int(start_raw), int(end_raw)
            if not 1 <= start <= end <= 65535:
                raise ValueError(f"invalid port range: {part!r}")
            ports.update(range(start, end + 1))
        else:
            port = int(part)
            if not 1 <= port <= 65535:
                raise ValueError(f"invalid port: {part!r}")
            ports.add(port)
    if not ports:
        raise ValueError("empty port list")
    return sorted(ports)


def memory_mib() -> int | None:
    try:
        if os.name == "nt":
            class Memory(ctypes.Structure):
                _fields_ = [
                    ("length", ctypes.c_ulong),
                    ("load", ctypes.c_ulong),
                    ("total_phys", ctypes.c_ulonglong),
                    ("avail_phys", ctypes.c_ulonglong),
                    ("total_page", ctypes.c_ulonglong),
                    ("avail_page", ctypes.c_ulonglong),
                    ("total_virtual", ctypes.c_ulonglong),
                    ("avail_virtual", ctypes.c_ulonglong),
                    ("avail_extended", ctypes.c_ulonglong),
                ]
            value = Memory()
            value.length = ctypes.sizeof(Memory)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(value)):
                return round(value.total_phys / 1048576)
        else:
            for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
                if line.startswith("MemTotal:"):
                    return round(int(line.split()[1]) / 1024)
    except (OSError, ValueError, AttributeError):
        pass
    return None


def nmap_version(nmap: str | None) -> str | None:
    if not nmap:
        return None
    try:
        output = subprocess.run([nmap, "--version"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    first = output.stdout.splitlines()[0].strip() if output.stdout else ""
    return first or None


def file_sha256(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def utc_iso(epoch_ns: int) -> str:
    return datetime.datetime.fromtimestamp(epoch_ns / 1e9, datetime.timezone.utc).isoformat()


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    index = max(0, math.ceil(fraction * len(ordered)) - 1)
    return ordered[index]


def run_job(index: int, args, ports: list[int], repo: Path, nmap: str | None,
            work: Path, barrier: threading.Barrier) -> dict:
    job_dir = work / f"job-{index:02d}"
    job_dir.mkdir(parents=True)
    state_path = job_dir / "state.json"
    env = os.environ.copy()
    env.update({
        "PYTHONUTF8": "1",
        "PYTHONPATH": str(repo),
        "SCANNER_ALLOWED_TARGETS": args.target,
        "PBL517_REPORTS_DIR": str(job_dir / "reports"),
        # The benchmark must never deliver alerts even if configuration exists.
        "DISCORD_WEBHOOK_URL": "",
        "TELEGRAM_BOT_TOKEN": "",
        "TELEGRAM_CHAT_ID": "",
    })
    if nmap:
        env["SCANNER_NMAP_PATH"] = nmap
    command = [
        sys.executable, "-B", str(repo / "scanner/scan.py"), args.target,
        "--ports", ",".join(str(p) for p in ports), "--timeout", str(args.timeout),
        "--state-file", str(state_path), "--no-banner", "--no-alert",
    ]
    # Every job waits for the same phase start so concurrent jobs begin together.
    barrier.wait(timeout=30)
    start_epoch = time.time_ns()
    start = time.perf_counter_ns()
    error = None
    stdout = ""
    stderr = ""
    code = None
    try:
        completed = subprocess.run(command, cwd=str(repo), env=env, capture_output=True,
                                   text=True, encoding="utf-8", errors="replace", timeout=90)
        code, stdout, stderr = completed.returncode, completed.stdout, completed.stderr
    except subprocess.TimeoutExpired:
        code, error = -1, "timeout"
    except OSError as exc:
        code, error = -2, type(exc).__name__
    end = time.perf_counter_ns()
    end_epoch = time.time_ns()
    total_ms = round((end - start) / 1e6, 3)

    results = None
    events: list[str] = []
    audit_ok = False
    audit_path = Path(str(state_path) + ".audit.log")
    try:
        rows = [json.loads(line) for line in audit_path.read_text(encoding="utf-8").splitlines() if line]
        committed = [row for row in rows if row.get("phase") == "committed"]
        if committed and rows[-1].get("phase") == "committed":
            last = committed[-1]
            if last.get("exit_status") == code and isinstance(last.get("results"), dict):
                results = {str(p): last["results"].get(str(p), "missing") for p in ports}
                events = [event.get("event_type") for event in last.get("events", [])
                          if isinstance(event, dict)]
                audit_ok = True
    except (OSError, ValueError, TypeError):
        pass
    ok = code in (0, 1) and audit_ok and results is not None and error is None
    counts = {state: 0 for state in ("open", "closed", "filtered", "other")}
    if results:
        for state in results.values():
            counts[state if state in ("open", "closed", "filtered") else "other"] += 1
    scanner_ms = None
    match = re.search(r"Thời gian quét\s*:\s*([0-9.]+)s", stdout)
    if match:
        scanner_ms = round(float(match.group(1)) * 1000, 3)
    row = {
        "run_id": uuid4().hex,
        "job_index": index,
        "ok": ok,
        "exit_code": code,
        "total_ms": total_ms,
        "scanner_reported_ms": scanner_ms,
        "start_epoch_ns": start_epoch,
        "end_epoch_ns": end_epoch,
        "classification": results,
        "class_counts": counts,
        "event_types": events,
    }
    if not ok:
        row["stderr_tail"] = stderr[-300:]
        if error:
            row["error"] = error
    return row


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", required=True)
    parser.add_argument("--host-label", required=True)
    parser.add_argument("--target-label", required=True)
    parser.add_argument("--target", required=True, help="IPv4 target; not written to output")
    parser.add_argument("--ports", default="22,80,443,3000,5432,8080")
    parser.add_argument("--timeout", type=float, default=1.0)
    parser.add_argument("--concurrency", type=int, required=True)
    parser.add_argument("--jobs", type=int, required=True)
    parser.add_argument("--start-at", type=float, help="Unix epoch seconds; all jobs wait until then")
    parser.add_argument("--nmap", help="Nmap executable path for this scanner host")
    parser.add_argument("--revision", help="Git revision of the scanner sources")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    args = parser.parse_args(argv)

    args.target = str(ipaddress.IPv4Address(args.target))
    ports = parse_ports(args.ports)
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be positive and finite")
    if args.concurrency < 1 or args.jobs < 1:
        parser.error("--concurrency and --jobs must be positive")
    repo = args.repo_root.resolve()
    if not (repo / "scanner/scan.py").is_file():
        parser.error("repository scanner not found")
    nmap = args.nmap or os.environ.get("SCANNER_NMAP_PATH") or shutil.which("nmap")
    if not nmap:
        parser.error("Nmap executable not supplied and not on PATH")
    if not args.start_at:
        args.start_at = time.time() + 0.5
    start_epoch_ns = int(args.start_at * 1e9)
    while time.time_ns() < start_epoch_ns:
        time.sleep(max(0.0, min(0.05, (start_epoch_ns - time.time_ns()) / 1e9)))

    host = {
        "role": args.host_label,
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "memory_mib": memory_mib(),
        "python": platform.python_version(),
        "nmap": nmap_version(nmap),
    }
    sources = {
        "revision": args.revision,
        "sha256": {name: file_sha256(repo / name) for name in SCANNER_FILES},
        "bench_sha256": file_sha256(Path(__file__).resolve()),
    }
    barrier = threading.Barrier(args.jobs)
    with tempfile.TemporaryDirectory(prefix="pbl4-r3-scan-") as tmp:
        work = Path(tmp)
        threads = min(args.jobs, args.concurrency)
        # Jobs beyond one wave must be scheduled in waves; each wave starts together.
        all_jobs: list[dict] = []
        remaining = list(range(args.jobs))
        wave = 0
        while remaining:
            batch = remaining[:threads]
            remaining = remaining[threads:]
            wave += 1
            wave_barrier = threading.Barrier(len(batch))
            # All waves wait for the same requested start time, so later waves start after prior work.
            with ThreadPoolExecutor(max_workers=len(batch)) as pool:
                futures = [pool.submit(run_job, index, args, ports, repo, nmap, work, wave_barrier)
                           for index in batch]
                all_jobs.extend(future.result() for future in futures)
            wave_delay = max(0, (start_epoch_ns - time.time_ns()) / 1e9)
            if remaining and wave_delay > 0:
                time.sleep(wave_delay)

    all_jobs.sort(key=lambda row: row["job_index"])
    ok_jobs = [row for row in all_jobs if row["ok"]]
    durations = [row["total_ms"] for row in ok_jobs]
    class_totals = {state: sum(row["class_counts"][state] for row in ok_jobs)
                    for state in ("open", "closed", "filtered", "other")}
    span_ns = (max(row["end_epoch_ns"] for row in all_jobs)
               - min(row["start_epoch_ns"] for row in all_jobs)) if all_jobs else 0
    summary = {
        "jobs": args.jobs,
        "ok": len(ok_jobs),
        "failed": args.jobs - len(ok_jobs),
        "completion_rate": len(ok_jobs) / args.jobs,
        "wall_span_ms": round(span_ns / 1e6, 3),
        "throughput_jobs_per_s": round(len(ok_jobs) / (span_ns / 1e9), 3) if span_ns > 0 else 0.0,
        "job_ms": ({"min": round(min(durations), 3), "median": round(percentile(durations, 0.5), 3),
                    "p95": round(percentile(durations, 0.95), 3), "max": round(max(durations), 3)}
                   if durations else None),
        "port_observations": len(ok_jobs) * len(ports),
        "class_totals": class_totals,
        "event_types": {name: sum(row["event_types"].count(name) for row in ok_jobs)
                        for name in sorted({name for row in ok_jobs for name in row["event_types"]})},
    }
    record = {
        "schema": 1,
        "phase": args.phase,
        "host": host,
        "target_label": args.target_label,
        "ports": ports,
        "timeout_seconds": args.timeout,
        "concurrency": args.concurrency,
        "scheduled_start_utc": utc_iso(start_epoch_ns),
        "scheduled_start_epoch_ns": start_epoch_ns,
        "sources": sources,
        "jobs": all_jobs,
        "summary": summary,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("a", encoding="utf-8", newline="\n") as file:
        file.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(json.dumps({"phase": args.phase, "host": args.host_label,
                      "summary": summary}, ensure_ascii=False))
    return 0 if summary["ok"] == args.jobs else 1


if __name__ == "__main__":
    raise SystemExit(main())
