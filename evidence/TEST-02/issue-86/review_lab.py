"""Check the fixed, offline #86 dataset. No network access or notification."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from scanner.scan import evaluate_diff_and_notify


def check_source_change(directory):
    # Synthetic source labels. The application sees only the observation,
    # so mixing two observers can make a policy difference look like a change.
    observations = [
        ("192.0.2.1", "open"), ("192.0.2.2", "closed"), ("192.0.2.1", "open")
    ]
    for separate in (False, True):
        events = []
        for source, status in observations:
            path = directory / (source if separate else "shared")
            with redirect_stdout(StringIO()):
                result = evaluate_diff_and_notify(
                    "sample", {21000: status}, 0, path, {}, no_alert=True)
            events.append(result.event_type)
        expected = (["INITIAL_SCAN", "INITIAL_SCAN", "NO_CHANGE"] if separate else
                    ["INITIAL_SCAN", "PORT_CLOSED", "NEW_PORT_DETECTED"])
        if events != expected:
            raise ValueError(f"Unexpected source comparison {events}")
        print("Separate source files" if separate else "Shared source file", events)


def review(rows, state):
    expected_cases = ["allowed", "stopped", "started", "reject with tcp reset",
                      "restored", "drop", "drop", "restored"] + ["cost"] * 24 + ["end"]
    if [row["case"] for row in rows] != expected_cases:
        raise ValueError("Incomplete or reordered records")
    groups = defaultdict(list)
    totals = Counter()
    events = Counter()
    reachable = Counter()
    process = Counter()
    previous = None
    for index, row in enumerate(rows):
        label = row["case"]
        up = label not in ("stopped", "end")
        if row["listener"] is not up:
            raise ValueError(f"Listener mismatch at {index}")
        expected = "filtered" if label == "drop" else (
            "open" if up and label != "reject with tcp reset" else "closed")
        if row["n"] != 1 and label != "cost":
            raise ValueError(f"Unexpected sample size at {index}")
        expected_counts = Counter([expected])
        if label == "cost":
            groups[row["n"], row["timeout"]].append(row)
            expected_counts["closed"] += row["n"] - 1
            totals.update(row["counts"])
        if row["first"] != expected or Counter(row["counts"]) != expected_counts:
            raise ValueError(f"Measurement mismatch at {index}")
        with redirect_stdout(StringIO()):
            result = evaluate_diff_and_notify(
                "sample", {21000: row["first"]}, row["total_ms"] / 1000,
                state, {}, no_alert=True)
        types = [e.event_type for e in result.events] or ["NO_CHANGE"]
        events.update(types)
        if label == "drop":
            continue
        current = (expected == "open", up)
        if previous:
            detected = any(e in ("NEW_PORT_DETECTED", "PORT_CLOSED") for e in types)
            for k, matrix in enumerate((reachable, process)):
                truth = current[k] != previous[k]
                key = ("T" if truth == detected else "F") + ("P" if detected else "N")
                matrix[key] += 1
        previous = current
    if set(groups) != {(n, t) for n in (2, 10, 100, 1000) for t in (0.2, 0.8)}:
        raise ValueError("Missing performance group")
    print("Performance counts", dict(totals))
    print("Events", dict(events))
    print("TCP changes", dict(reachable), "Listener changes", dict(process))
    keys = ["total_ms", "child_wall_ms", "child_cpu_ms", "python_cpu_ms",
            "child_peak_kib", "python_peak_kib"]
    print("n timeout", *keys)
    for key, group in sorted(groups.items()):
        if len(group) != 3:
            raise ValueError("Expected three repetitions")
        print(*key, *(round(median(r[field] for r in group), 3) for field in keys))


if __name__ == "__main__":
    path = Path(__file__).with_name("loopback.jsonl")
    with TemporaryDirectory() as directory:
        check_source_change(Path(directory))
        review([json.loads(line) for line in path.read_text(encoding="utf8").splitlines()],
               Path(directory) / "baseline.json")
