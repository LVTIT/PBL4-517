"""Read only the published evidence. No credentials or network required."""
import hashlib
import json
from pathlib import Path

base = Path(__file__).parent
data = json.loads((base / "history.json").read_bytes())
audit = [json.loads(row) for row in (base / "trial.jsonl").read_bytes().splitlines()]
desktop = (base / "desktop.txt").read_text(encoding="utf-8")
revision = hashlib.sha256((base / "acceptance.py").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
assert len(audit) == 18 and audit[0]["phase"] == "start" and audit[-1]["phase"] == "closed"
assert audit[0]["revision"] == data["study.json"]["revision"] == revision
assert data["cursor.json"]["next"] == 3 and data["cursor.json"]["study"] == data["study.json"]
assert audit[0]["interval"] == 300
for i, status in enumerate(["ok", "http_503", "ok"]):
    row = data[f"slot-{i:03}.json"]
    event = f"PBL4-R2-26-{i}"
    rows = [entry for entry in audit if entry.get("event") == event]
    expected = (["changed", "history", "read", "sending", "ack", "cursor"] if i
                else ["history", "read", "initial_local", "cursor"])
    assert [r["phase"] for r in rows] == expected
    phases = {r["phase"]: r for r in rows}
    h = phases["history"]
    assert row["slot"] == i and row["event"] == event and row["revision"] == revision
    assert row["health"] == h["health"] == status and row["finished"] == h["end_ns"] / 1e9
    assert h["due"] == data["study.json"]["start"] + 300 * i
    assert phases["cursor"]["next"] == i + 1
    if not i:
        continue
    change, ack = phases["changed"], phases["ack"]
    assert change["code"] == (503 if i == 1 else 200)
    assert ack["ok"] is True and phases["sending"]["attempt"] == 1
    message = phases["sending"]["text"].replace("[", "").replace("]", "").replace("\n", " ")
    assert desktop.count(message) == 1 and event in message
    marks = [change["epoch_ns"], h["begin_ns"], h["end_ns"], h["epoch_ns"],
             phases["read"]["epoch_ns"], ack["sent_ns"], ack["epoch_ns"]]
    assert marks == sorted(marks)
    print(event, "ms", [round((b-a)/1e6, 3) for a, b in zip(marks, marks[1:])],
          "total", round((marks[-1]-marks[0])/1e6, 3))
