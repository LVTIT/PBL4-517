"""One bounded KEVILO availability study. All timestamps and slots use UTC."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import http.client
import json
import os
from pathlib import Path
import platform
import ssl
import subprocess
import time

from scanner import scan
from scanner.state_store import save_state


HOST = "52.221.157.206"
DATA = Path("/var/lib/kevilo-web24")
INTERVAL = 300
SLOTS = 86400 // INTERVAL
# Two extra samples bracket the end even with a few seconds of timer jitter.
TOTAL = SLOTS + 2


def utc(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat()


def initialize(directory, revision):
    start = (int(time.time()) // INTERVAL + 1) * INTERVAL
    info = {
        "revision": revision, "target": HOST, "start": start,
        "python": platform.python_version(),
        "nmap": subprocess.check_output(["/usr/bin/nmap", "--version"], text=True).splitlines()[0],
    }
    with (directory / "study.json").open("x", encoding="utf-8") as file:
        json.dump(info, file)
    print(f"First slot {utc(start)} | 24h boundary {utc(start + 86400)}")


def health():
    # HTTPSConnection checks the certificate and never follows redirects.
    conn = http.client.HTTPSConnection(HOST, timeout=8, context=ssl.create_default_context())
    try:
        conn.request("GET", "/api/health")
        response = conn.getresponse()
        if response.status != 200:
            return f"http_{response.status}"
        body = json.loads(response.read(4097))
        data = body.get("data") if isinstance(body, dict) else None
        if isinstance(data, dict) and data.get("status") == "ok" and data.get("database") == "connected":
            return "ok"
        return "unexpected_body"
    except ssl.SSLCertVerificationError:
        return "certificate_error"
    except ssl.SSLError:
        return "tls_error"
    except (OSError, http.client.HTTPException):
        return "connection_error"
    except (ValueError, RecursionError):
        return "invalid_json"
    finally:
        conn.close()


def run(directory, info, now, boot_id):
    slot = int((now - info["start"]) // INTERVAL)
    if not 0 <= slot < TOTAL:
        return 0
    path = directory / f"slot-{slot:03}.json"
    record = dict(slot=slot, revision=info["revision"], boot_id=boot_id, started=now)
    try:
        with path.open("x", encoding="utf-8") as file:
            json.dump(record, file)
    except FileExistsError:
        return 0  # A retry must not replace an interrupted or completed observation.

    state = directory / "baseline.json"
    audit = directory / "baseline.json.audit.log"
    os.environ["PBL517_REPORTS_DIR"] = str(directory / "reports")
    # This study is authorized for exactly one target; keep the shared scanner
    # allowlist fail-closed for every other target.
    os.environ["SCANNER_ALLOWED_TARGETS"] = HOST
    before = time.monotonic()
    code = scan.main([HOST, "--ports", "443", "--state-file", str(state),
                      "--no-banner", "--no-alert"])
    record.update(scanner_exit=code, scanner_ms=round((time.monotonic() - before) * 1000))  # noqa: E501
    # Only this service writes this private baseline. Never reuse an old row on failure.
    if code in (0, 1):
        row = json.loads(audit.read_text(encoding="utf-8").splitlines()[-1])
        if (row["target_ip"] != HOST or set(row["results"]) != {"443"}
                or row["exit_status"] != code or datetime.fromisoformat(row["time"]).timestamp() < now):
            raise ValueError("Audit does not match this observation")
        record.update(tcp=row["results"]["443"], events=row["events"], detected_at=row["detected_at"])
    record.update(health=health(), finished=time.time())
    save_state(path, record)
    print(f"slot={slot} scanner_exit={code} health={record['health']}")
    return code


def summarize(directory, info, now):
    start = info["start"]
    rows = []
    for path in sorted(directory.glob("slot-*.json")):
        row = json.loads(path.read_text(encoding="utf-8"))
        slot = row["slot"]
        if (row["revision"] != info["revision"] or not 0 <= slot < TOTAL
                or path.name != f"slot-{slot:03}.json"
                or (row["started"] - start) // INTERVAL != slot):
            raise ValueError(f"Inconsistent study record: {path.name}")
        rows.append(row)
    window = [r for r in rows if r["slot"] < SLOTS]
    done = [r for r in window if "finished" in r]
    due = min(SLOTS, max(0, int((now - start) // INTERVAL) + 1))
    seen = {r["slot"] for r in window}
    exits = Counter(r["scanner_exit"] for r in done)
    observations = [r for r in rows if "finished" in r and r["scanner_exit"] in (0, 1)]
    span = observations[-1]["started"] - observations[0]["started"] if observations else 0
    boots = {}
    for row in observations:
        boots.setdefault(row["boot_id"], utc(row["started"]))
    state = directory / "baseline.json"
    return {
        **info, "generated_utc": utc(now), "start_utc": utc(start), "end_utc": utc(start + 86400),
        "interval_seconds": INTERVAL, "window_elapsed": now >= start + 86400,
        "expected_24h": SLOTS, "due": due, "started": len(window), "completed": len(done),
        "missing_slots": sorted(set(range(due)) - seen),
        "unfinished_slots": [r["slot"] for r in window if "finished" not in r],
        "conclusive": exits[0], "uncertain": exits[1], "failed": exits[2],
        "tcp_443": dict(Counter(r["tcp"] for r in done if "tcp" in r)),
        "https_health": dict(Counter(r["health"] for r in done)),
        "events": dict(Counter(e["event_type"] for r in done for e in r.get("events", []))),
        "state_bytes": state.stat().st_size if state.exists() else None,
        "audit_bytes": sum(p.stat().st_size for p in directory.glob("baseline.json.audit.log*")),
        "extra_completed": sum("finished" in r for r in rows if r["slot"] >= SLOTS),
        "observation_span_seconds_including_extra": round(span, 3),
        "observations_span_24h": span >= 86400,
        "first_observation_per_boot_utc_including_extra": list(boots.values()),
        "alert_latency_seconds": None, "alerts_enabled": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "run", "summary"])
    args = parser.parse_args()
    revision = Path("REVISION").read_text(encoding="ascii").strip()
    if args.action == "init":
        initialize(DATA, revision)
        return 0
    info = json.loads((DATA / "study.json").read_text(encoding="utf-8"))
    if info["revision"] != revision or info["target"] != HOST:
        raise ValueError("Study revision or target changed")
    if args.action == "run":
        boot_id = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        return run(DATA, info, time.time(), boot_id)
    print(json.dumps(summarize(DATA, info, time.time()), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
