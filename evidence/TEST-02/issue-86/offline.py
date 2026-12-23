"""Offline checks for #86. Run from repository root as documented in README.md."""
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import platform
from statistics import median
from tempfile import TemporaryDirectory
import time
import tracemalloc

from alerts.web24_telegram import forward
from scanner.scan import evaluate_diff_and_notify


def evaluate(root):
    # The label describes whether a confirmed port change should be reported.
    # None excludes an observation from the binary confusion matrix.
    cases = [
        ("service up", "open", None, "INITIAL_SCAN"),
        ("stable up", "open", False, "NO_CHANGE"),
        ("service stopped", "closed", True, "PORT_CLOSED"),
        ("stable down", "closed", False, "NO_CHANGE"),
        ("service started", "open", True, "NEW_PORT_DETECTED"),
        ("silent drop", "filtered", None, "SCAN_UNCERTAIN"),
        ("network outage", "filtered", None, "NO_CHANGE"),
        ("network restored", "open", False, "SCAN_RECOVERED"),
        ("explicit refusal", "closed", True, "PORT_CLOSED"),
        ("service restored", "open", True, "NEW_PORT_DETECTED"),
    ]
    matrix = dict(tp=0, fp=0, fn=0, tn=0, excluded=0)
    records = []
    for label, status, truth, expected in cases:
        result = evaluate_diff_and_notify(
            "sample", {443: status}, 0, root / "test.json", {}, no_alert=True)
        actual = result.event_type
        changed = actual in ("PORT_CLOSED", "NEW_PORT_DETECTED")
        key = "excluded" if truth is None else ("t" if changed == truth else "f") + ("p" if changed else "n")
        matrix[key] += 1
        records.append([label, status, expected, actual, key])
    if any(r[2] != r[3] for r in records):
        raise RuntimeError(records)
    return records, matrix


def replay(root):
    # All inputs and the recipient are local. Seconds below are model times.
    (root / "study.json").write_text('{"start":0,"revision":"demo"}')
    messages = []
    def inbox(text):
        messages.append(text.splitlines()[0])
        return True
    for i, (status, code) in enumerate([("open", 0), ("open", 0), ("filtered", 1),
                                        (None, 2), ("open", 0), ("open", 0)]):
        (root / f"slot-{i:03}.json").write_text(json.dumps(dict(
            slot=i, revision="demo", finished=True, tcp=status, health="ok", scanner_exit=code)))
        for second in (20, 80):
            forward(root, root / "cursor.json", 300*i + second, inbox)
    if len(messages) != 4 or "phục hồi" not in messages[-1]:
        raise RuntimeError(messages)
    (root / "study.json").write_text('{"start":0,"revision":"different"}')
    try:
        forward(root, root / "cursor.json", 1800, inbox)
    except ValueError as exc:
        if "Study changed" in str(exc):
            return messages
        raise
    raise RuntimeError("Mixed two studies")


def report_cost(n):
    # Only measure Python history formatting on generated rows. No network or Nmap.
    from scanner.scan_result import history_lines
    repeats = 300000 // n
    rows = {str(k): dict(last_observed_state="not_measured", last_confirmed_state="open",
                         last_confirmed_at="2026-12-22T17:20:00+00:00", consecutive_missing=2, stale=False)
            for k in range(1, n+1)}
    timing = []
    for _ in range(7):
        start = time.perf_counter_ns()
        cpu = time.process_time_ns()
        for _ in range(repeats):
            lines = history_lines(rows)
        timing.append([(time.perf_counter_ns()-start)/(1000*repeats), (time.process_time_ns()-cpu)/(1000*repeats)])
    tracemalloc.start()
    history_lines(rows)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return dict(input=n, output=len(lines), wall_us=round(median(t[0] for t in timing), 3),
                cpu_us=round(median(t[1] for t in timing), 3), peak_python_bytes=peak)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
        observations, matrix = evaluate(Path(tmp))
        titles = replay(Path(tmp))
    print(json.dumps(dict(
        utc=datetime.now(timezone.utc).isoformat(), python=platform.python_version(),
        os=platform.system(), synthetic=True, observations=observations, confusion=matrix,
        local_messages=titles, changed_study_rejected=True,
        history_only=[report_cost(n) for n in (2, 10, 100, 1000)]
    ), ensure_ascii=False, indent=2))
