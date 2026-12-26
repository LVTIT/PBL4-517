"""Offline timing of history updates only. No network I/O or real host addresses."""
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
import time

from scanner.state_store import load_state, save_state, write_audit


def trial(groups):
    import psutil
    process = psutil.Process()
    count = 100 // groups
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "history.json"
        start = time.perf_counter_ns()
        cpu = time.process_time_ns()
        for i in range(groups):
            state = load_state(path)
            state[f"fixture-{i}"] = {"baseline_open_ports": list(range(1, count + 1))}
            save_state(path, state)
            write_audit(path, fixture=i, count=count)
        elapsed = (time.perf_counter_ns() - start) / 1e6
        used = (time.process_time_ns() - cpu) / 1e6
        peak = process.memory_info().peak_wset / 1048576
        assert sum(len(row["baseline_open_ports"]) for row in load_state(path).values()) == 100
        return [round(n, 3) for n in (elapsed, used, peak)]


if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(json.dumps(trial(int(sys.argv[1]))))
    else:
        for hosts in (1, 10, 100):
            samples = [json.loads(subprocess.check_output(
                [sys.executable, "-B", __file__, str(hosts)])) for _ in range(3)]
            print(json.dumps(dict(groups=hosts, per_group=100 // hosts, samples=samples,
                                  medians=list(map(median, zip(*samples))))))
