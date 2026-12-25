"""Offline checks for the second EC2 trial and the Telegram Desktop observations."""
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


BASE = Path(__file__).resolve().parent
VN = timezone(timedelta(hours=7))
NS = 1_000_000_000
MS = 1_000_000


def clock(name):
    rows = [tuple(map(int, line.split()[:3]))
            for line in (BASE / name).read_bytes().splitlines()]
    assert len(rows) == 10
    assert all(a <= b for a, _, b in rows)
    low = max(s - b for a, s, b in rows)
    high = min(s - a for a, s, b in rows)
    assert low <= high, "Inconsistent clock samples"
    return rows[0][0], rows[-1][2], low, high


def timestamp(ns):
    return datetime.fromtimestamp(ns // NS, VN).strftime("%H:%M:%S") + f".{ns % NS // MS:03}"


def verify_display(i, event, phases):
    rows = json.loads((BASE / f"desktop-{i}.json").read_bytes())
    assert len(rows) >= 2 and all(r["valid"] is True for r in rows)
    assert all(r["before"] <= r["after"] for r in rows)
    assert all(a["after"] <= b["before"] for a, b in zip(rows, rows[1:]))
    assert all(not r["contents"] for r in rows[:-1])
    message, = rows[-1]["contents"]
    sent = phases["sending"]["text"].replace("[", "").replace("]", "").replace("\n", " ")
    assert message.startswith("PBL4 Security Bot " + sent + " Received at ")
    assert event in message and ("HTTP 503" if i == 1 else "HTTP 200") in message
    pre = clock(f"clock-{i}-pre.txt")
    post = clock(f"clock-{i}-post.txt")
    # Use the full read window, not an assumed instant within the UI call.
    absent = rows[-2]["before"] * MS
    present = rows[-1]["after"] * MS
    assert pre[1] <= absent < present <= post[0]
    # Assume the offset between samples stayed within their combined envelope.
    # Allow 1 ms in both directions for Date.now() resolution.
    lo = absent + min(pre[2], post[2]) - MS
    hi = present + max(pre[3], post[3]) + MS
    start = phases["changed"]["epoch_ns"]
    lo = max(lo, phases["ack"]["sent_ns"])
    assert start < lo <= hi
    lower = (lo - start) // MS
    upper = -((start - hi) // MS)
    print(event, "laptop", timestamp(absent), timestamp(present),
          "change to Desktop (ms)", lower, upper)


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    original = (BASE.parent / "acceptance.py").read_text(encoding="utf-8")
    assert original.count("PBL4-R2-26") == 1
    digest = hashlib.sha256(original.replace("PBL4-R2-26", "PBL4-R2B-26").encode()).hexdigest()
    logs = [json.loads(line) for line in (BASE / "trial.jsonl").read_bytes().splitlines()]
    history = json.loads((BASE / "history.json").read_bytes())
    assert len(logs) == 18 and logs[0]["phase"] == "start" and logs[-1]["phase"] == "closed"
    assert all(a["epoch_ns"] <= b["epoch_ns"] for a, b in zip(logs, logs[1:]))
    assert logs[0]["interval"] == 300 and logs[0]["revision"] == digest
    assert history["study.json"] == {"revision": digest, "start": logs[0]["start"]}
    assert history["cursor.json"]["study"] == history["study.json"]
    assert history["cursor.json"]["next"] == 3
    for i, health in enumerate(("ok", "http_503", "ok")):
        event = f"PBL4-R2B-26-{i}"
        records = [r for r in logs if r.get("event") == event]
        expected = (["changed", "history", "read", "sending", "ack", "cursor"]
                    if i else ["history", "read", "initial_local", "cursor"])
        assert [r["phase"] for r in records] == expected
        phases = {r["phase"]: r for r in records}
        h = phases["history"]
        row = history[f"slot-{i:03}.json"]
        assert row["revision"] == digest and row["slot"] == i and row["event"] == event
        assert row["health"] == health == h["health"]
        assert row["finished"] == h["end_ns"] / NS
        assert h["due"] == logs[0]["start"] + 300 * i and phases["cursor"]["next"] == i + 1
        if not i:
            continue
        change, ack = phases["changed"], phases["ack"]
        assert change["code"] == (503 if i == 1 else 200)
        assert phases["sending"]["attempt"] == 1 and ack["ok"] is True
        times = [change["epoch_ns"], h["begin_ns"], h["end_ns"], h["epoch_ns"],
                 phases["read"]["epoch_ns"], ack["sent_ns"], ack["epoch_ns"]]
        assert times == sorted(times)
        print(event, "EC2", timestamp(times[0]), "phases (ms)",
              [round((b-a)/MS, 3) for a, b in zip(times, times[1:])],
              "total to API (ms)", round((times[-1]-times[0])/MS, 3))
        verify_display(i, event, phases)


if __name__ == "__main__":
    main()
