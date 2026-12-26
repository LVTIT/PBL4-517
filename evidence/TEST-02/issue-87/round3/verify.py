"""Offline consistency checks for the Issue #87 round-3 AWS evidence.

Run from the repository root:
    python -B evidence/TEST-02/issue-87/round3/verify.py

The script reads the saved console extracts, CloudTrail extract, scanner audit,
state, stdout records and two-host benchmark records. It does not contact AWS,
send alerts or run Nmap.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
SG = BASE / "sg-chain"
MH = BASE / "multi-host"
FAILS: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        FAILS.append(message)


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def check_resources() -> None:
    """Validate the time correlation in Table 59b without inferring per-job CPU."""
    lines = (MH / "ec2-resources.txt").read_text(encoding="utf-8").splitlines()
    rows = load_jsonl(MH / "measurement-ec2.jsonl")
    phases = ["web-c1", "web-c4", "measurement-c1", "measurement-c4"]
    check([r["phase"] for r in rows] == phases, "EC2 resource order")
    total = Decimal(0)
    for i, expected in enumerate(["1.408", "1.483", "1.910", "1.416"]):
        start, stop, usage = lines[i*3:i*3+3]
        unit = f"session-{634+i}.scope"
        check(all(unit in line for line in (start, stop, usage)), "session ID")
        check("Started " in start and "Deactivated successfully" in stop, "session bounds")
        begin, end = [round(datetime.fromisoformat(line.split()[0]).timestamp() * 1e9)
                      for line in (start, stop)]
        jobs = rows[i]["jobs"]
        check(all(begin <= j["start_epoch_ns"] <= j["end_epoch_ns"] <= end for j in jobs),
              "job outside corresponding session")
        gap = (end - max(j["end_epoch_ns"] for j in jobs)) / 1e6
        check(59 <= round(gap) <= 62, "session end offset")
        seconds = usage.split("Consumed ")[1].split("s CPU time.")[0]
        check(seconds == expected, "Table 59b session CPU")
        total += Decimal(seconds)
    check(total == Decimal("6.217"), "session CPU sum")
    cpu = dict(zip(lines[13].split(";"), lines[14].split(";")))
    ram = dict(zip(lines[15].split(";"), lines[16].split(";")))
    check(cpu["timestamp"] == ram["timestamp"] == "2026-12-26 00:10:00 UTC"
          and cpu["interval"] == "600" and cpu["CPU"] == "-1", "host sample window")
    check(cpu["%user"] == "0.67" and cpu["%system"] == "0.18", "host CPU")
    check(round(int(ram["kbmemused"]) / 1024, 1) == 167.4
          and ram["%memused"] == "9.12", "host memory snapshot")


def main() -> int:
    check_resources()
    runs = load_jsonl(SG / "runs.jsonl")
    check([row["phase"] for row in runs] == ["allow", "block-1", "block-2", "block-3", "recovered"],
          "SG phase order")
    check([row["exit_code"] for row in runs] == [0, 1, 1, 1, 0], "SG exit codes")
    for row in runs:
        check(row["target"] == "18.143.141.53" and row["ports"] == "18444", "SG target/port")
        check(row["git_head"] == "e5d66e31a4976f2aa28e7b57dc62e42f1c46fbf1", "SG revision")
        check((SG / row["stdout"]).is_file() and (SG / row["stderr"]).is_file(), "SG stdout/stderr")

    audit = load_jsonl(SG / "audit.jsonl")
    committed = [row for row in audit if row.get("phase") == "committed"]
    expected = [
        ("INITIAL_SCAN", {"18444": "open"}),
        ("SCAN_UNCERTAIN", {"18444": "filtered"}),
        ("NO_CHANGE", {"18444": "filtered"}),
        ("PORT_CONFIRMATION_STALE", {"18444": "filtered"}),
        ("SCAN_RECOVERED", {"18444": "open"}),
    ]
    check(len(committed) == 5, "SG committed count")
    for row, (event, results) in zip(committed, expected):
        check(row.get("event") == event, f"SG event {event}")
        check(row.get("results") == results, f"SG results {event}")
        check(row.get("pending_alerts") == 0, f"SG alert pending {event}")
        check(row.get("target") == "18.143.141.53", f"SG audit target {event}")
    check(len({row["scan_id"] for row in audit if row.get("phase") == "intent"}) == 5, "SG scan ids")
    check(len({event_id for row in committed for event_id in row.get("event_ids", [])}) == 4,
          "SG event ids")

    check(len(audit) == 10 and [r["phase"] for r in audit] == ["intent", "committed"] * 5,
          "intent/committed order")
    for intent, saved, run in zip(audit[::2], committed, runs):
        check(intent["scan_id"] == saved["scan_id"], "audit scan id mismatch")
        check(saved["exit_status"] == run["exit_code"], "audit exit code mismatch")
    messages = (SG / "telegram.txt").read_text(encoding="utf-8").splitlines()
    messages = [line for line in messages if line.startswith("PBL4 Security Bot ")]
    events = [row for row in committed if row["event_ids"]]
    titles = ["Đã lưu baseline", "Kết quả quét chưa đầy đủ", "Xác nhận cổng đã cũ",
              "Giám sát đã phục hồi"]
    check(len(messages) == len(events) == 4, "Telegram message count")
    for msg, row, title in zip(messages, events, titles):
        check("Mã sự kiện: " + row["event_ids"][0] + " Received at " in msg
              and row["detected_at"] in msg and msg.startswith("PBL4 Security Bot " + title),
              "Telegram transcript mismatch")

    state = json.loads((SG / "final-state.json").read_text(encoding="utf-8"))
    record = state["18.143.141.53"]
    check(record["last_scan_id"] == committed[-1]["scan_id"]
          and record["last_events"] == committed[-1]["events"], "last state vs audit")
    check(record["baseline_open_ports"] == [18444], "SG baseline")
    check(record["unresolved_ports"] == [] and record["pending_alerts"] == [], "SG final queues")
    check(record["port_states"]["18444"]["last_confirmed_state"] == "open", "SG final confirmation")
    check(record["port_states"]["18444"]["stale"] is False, "SG final stale")

    for name in ("sg-baseline.txt", "sg-allow.txt", "sg-block.txt", "sg-restore.txt",
                 "sg-cleanup.txt", "sg-benchmark-allow-self.txt", "cloudtrail-sg-events.txt",
                 "cleanup-probe.txt"):
        check((SG / name).is_file(), f"missing {name}")
    check("sgr-0d70064047b78b186" in (SG / "sg-allow.txt").read_text(encoding="utf-8"), "allow rule id")
    check("sgr-0d70064047b78b186" in (SG / "sg-block.txt").read_text(encoding="utf-8"), "block rule id")
    check("sgr-0b46c6a6d4de44deb" in (SG / "sg-restore.txt").read_text(encoding="utf-8"), "restore rule id")
    check("22/open" in (SG / "cleanup-probe.txt").read_text(encoding="utf-8"), "cleanup SSH open")
    check("18444/filtered" in (SG / "cleanup-probe.txt").read_text(encoding="utf-8"), "cleanup test filtered")
    cloudtrail = (SG / "cloudtrail-sg-events.txt").read_text(encoding="utf-8")
    for event in ("AuthorizeSecurityGroupIngress", "RevokeSecurityGroupIngress"):
        check(event in cloudtrail, f"CloudTrail {event}")
    for stamp in ("2026-12-25T23:55:30Z", "2026-12-25T23:56:56Z",
                  "2026-12-25T23:57:35Z", "2026-12-26T00:02:51Z"):
        check(stamp in cloudtrail, f"CloudTrail {stamp}")

    records = load_jsonl(MH / "records.jsonl")
    check(records == load_jsonl(MH / "windows-laptop.jsonl") + load_jsonl(MH / "measurement-ec2.jsonl"),
          "merged records vs original files")
    check(len(records) == 8, "benchmark record count")
    phases = {"web-c1", "web-c4", "measurement-c1", "measurement-c4"}
    check({row["phase"] for row in records} == phases, "benchmark phases")
    check({row["host"]["role"] for row in records} == {"windows-laptop", "measurement-ec2"},
          "benchmark hosts")
    check({row["target_label"] for row in records} == {"web-ec2", "measurement-ec2"},
          "benchmark targets")
    total_jobs = 0
    total_ports = 0
    medians = [683.3875, 766.4485, 740.768, 792.249, 316.568, 521.481, 335.041, 516.767]
    for index, row in enumerate(records):
        jobs = row["jobs"]
        times = sorted(job["total_ms"] for job in jobs)
        check(len(jobs) == 6 and all(job["exit_code"] == 1 and job["ok"] for job in jobs),
              "completion vs inconclusive status")
        if len(times) == 6 and index < len(medians):
            check(abs((times[2] + times[3]) / 2 - medians[index]) < 1e-6, "Table 59a median")
        span = max(j["end_epoch_ns"] for j in jobs) - min(j["start_epoch_ns"] for j in jobs)
        check(round(span / 1e6, 3) == row["summary"]["wall_span_ms"] and 0 < span < 300_000_000_000,
              "Table 59a duration")
        summary = row["summary"]
        total_jobs += summary["ok"]
        total_ports += summary["port_observations"]
        check(summary["jobs"] == 6 and summary["ok"] == 6 and summary["failed"] == 0,
              f"benchmark jobs {row['phase']} {row['host']['role']}")
        check(summary["completion_rate"] == 1.0, "benchmark completion")
        check(summary["port_observations"] == 42, "benchmark port observations")
        check(summary["event_types"] == {"INITIAL_SCAN": 6, "SCAN_UNCERTAIN": 6},
              "benchmark events")
        check(row["sources"]["revision"] == "e5d66e31a4976f2aa28e7b57dc62e42f1c46fbf1", "benchmark revision")
        expected_counts = {"open": 12, "closed": 0, "filtered": 30, "other": 0}
        if row["host"]["role"] == "measurement-ec2" and row["target_label"] == "measurement-ec2":
            expected_counts = {"open": 6, "closed": 0, "filtered": 36, "other": 0}
        check(all(sum(j["class_counts"][k] for j in jobs) == v for k, v in expected_counts.items()),
              "observations vs totals")
        check(summary["class_totals"] == expected_counts, "benchmark classifications")
    check(total_jobs == 48 and total_ports == 336, "benchmark totals")

    for phase in phases:
        starts = {row["scheduled_start_epoch_ns"] for row in records if row["phase"] == phase}
        check(len(starts) == 1, f"benchmark synchronized start {phase}")
    transcript = (MH / "matrix-transcript.txt").read_text(encoding="utf-8")
    for phase in phases:
        check(f"phase: {phase}" in transcript, f"transcript {phase}")
    check("52.221.157.206" not in (MH / "records.jsonl").read_text(encoding="utf-8"),
          "target IP should not be stored in records")

    if FAILS:
        print("FAIL")
        for item in FAILS:
            print("-", item)
        return 1
    print("PASS")
    print(f"SG phases: {len(runs)}, committed rows: {len(committed)}, matching Telegram entries: {len(messages)}")
    print(f"Benchmark: {total_jobs} jobs, {total_ports} port observations, 4 phases, 2 hosts, 2 targets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
