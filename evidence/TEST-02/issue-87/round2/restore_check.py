"""Check a private Web24 backup in an empty directory without touching live data."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile


def verify(archive, expected_hash):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != expected_hash:
        raise ValueError("Unexpected archive digest")
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(archive, "r:gz") as backup:
            members = backup.getmembers()
            if any(not (m.isfile() or m.isdir()) for m in members):
                raise ValueError("Only files and directories expected")
            if len({m.name for m in members}) != len(members):
                raise ValueError("Duplicate archive path")
            backup.extractall(tmp, filter="data")
        root = Path(tmp) / "kevilo-web24"
        study = json.loads((root / "study.json").read_bytes())
        state = json.loads((root / "baseline.json").read_bytes())
        entries = [json.loads(line) for line in (root / "baseline.json.audit.log").read_bytes().splitlines()]
        slots = sorted(root.glob("slot-*.json"))
        if len(slots) != 290 or len(entries) != len(slots) or not state:
            raise ValueError("Expected complete Web24 study")
        for i, (path, entry) in enumerate(zip(slots, entries)):
            row = json.loads(path.read_bytes())
            if (row["slot"] != i or row["revision"] != study["revision"] or
                    row["tcp"] != entry["results"]["443"] or row["events"] != entry["events"] or
                    entry["target_ip"] != study["target"] or not row.get("finished")):
                raise ValueError(f"Inconsistent slot {i}")
        print("Verified", len(slots), "slots against audit and", len(state), "state record(s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("sha256")
    args = parser.parse_args()
    verify(args.archive, args.sha256)
