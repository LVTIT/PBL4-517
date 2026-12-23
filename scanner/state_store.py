"""Atomic baseline persistence, last-known-good backup and a single-writer lock."""
from contextlib import contextmanager
import copy
import datetime
import json
import logging
from logging.handlers import RotatingFileHandler
import math
import os
from pathlib import Path
import shutil
import tempfile


OBSERVED_STATES = {"open", "closed", "filtered", "not_measured"}
CONFIRMED_STATES = {"open", "closed"}


class StateLockError(OSError):
    """Another scanner process holds the state lock."""


def _valid_ports(value) -> bool:
    return isinstance(value, list) and all(type(port) is int and 1 <= port <= 65535 for port in value)


def _valid_number(value) -> bool:
    return ((type(value) is int and value >= 0)
            or (type(value) is float and math.isfinite(value) and value >= 0))


def _valid_iso(value) -> bool:
    if value is None:
        return True
    if not isinstance(value, str):
        return False
    try:
        datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def _new_port_state() -> dict:
    return {
        "last_observed_state": None,
        "last_observed_at": None,
        "last_confirmed_state": None,
        "last_confirmed_at": None,
        "uncertain_since": None,
        "consecutive_uncertain": 0,
        "consecutive_missing": 0,
        "stale": False,
    }


def _normalize_record(record: dict) -> None:
    """Read legacy records without inventing confirmation times they never had."""
    states = record.get("port_states")
    if states is None:
        states = {}
        last_scan = record.get("last_scan_at")
        if not _valid_iso(last_scan):
            last_scan = None
        baseline = set(record.get("baseline_open_ports", []))
        uncertain = set(record.get("uncertain_ports", []))
        for port in sorted(baseline | uncertain):
            item = _new_port_state()
            item["last_observed_at"] = last_scan
            if port in baseline:
                item["last_confirmed_state"] = "open"
                # A legacy uncertain port was not re-confirmed at last_scan_at.
                item["last_confirmed_at"] = None if port in uncertain else last_scan
            if port in uncertain:
                item["last_observed_state"] = "filtered"
                item["uncertain_since"] = last_scan
                item["consecutive_uncertain"] = 1
            else:
                item["last_observed_state"] = "open"
            states[str(port)] = item
        record["port_states"] = states
        return
    if not isinstance(states, dict):
        raise ValueError("Invalid scanner per-port state; restore its backup.")
    for key, item in states.items():
        if not isinstance(key, str) or not key.isdigit() or not 1 <= int(key) <= 65535:
            raise ValueError("Invalid scanner per-port state key.")
        if not isinstance(item, dict):
            raise ValueError("Invalid scanner per-port state.")
        merged = _new_port_state()
        merged.update(item)
        item.clear()
        item.update(merged)
        if item["last_observed_state"] not in OBSERVED_STATES | {None}:
            raise ValueError("Invalid scanner observed state.")
        if item["last_confirmed_state"] not in CONFIRMED_STATES | {None}:
            raise ValueError("Invalid scanner confirmed state.")
        for field in ("last_observed_at", "last_confirmed_at", "uncertain_since"):
            if not _valid_iso(item[field]):
                raise ValueError("Invalid scanner state timestamp.")
        for field in ("consecutive_uncertain", "consecutive_missing"):
            if type(item[field]) is not int or item[field] < 0:
                raise ValueError("Invalid scanner state counter.")
        if type(item["stale"]) is not bool:
            raise ValueError("Invalid scanner stale flag.")


def _validate_pending(pending, host: str) -> None:
    if not isinstance(pending, list) or len(pending) > 100:
        raise ValueError("Invalid scanner alert outbox; restore its backup.")
    event_types = {"INITIAL_SCAN", "NEW_PORT_DETECTED", "PORT_CLOSED", "SCAN_UNCERTAIN",
                   "SCAN_RECOVERED", "PORT_CONFIRMATION_STALE"}
    payload_fields = {"event_type", "target_host", "open_ports", "new_ports", "closed_ports",
                      "stale_ports", "uncertain_ports", "scan_duration", "banners", "event_id",
                      "detected_at"}
    for event in pending:
        if not isinstance(event, dict):
            raise ValueError("Invalid scanner pending event.")
        channels = event.get("channels")
        if (not isinstance(event.get("id"), str) or not event["id"]
                or not isinstance(channels, list) or not channels
                or any(channel not in ("discord", "telegram") for channel in channels)
                or len(set(channels)) != len(channels)
                or type(event.get("attempts")) is not int or event["attempts"] < 0
                or not _valid_number(event.get("next_attempt_at"))):
            raise ValueError("Invalid scanner pending event metadata.")
        payload = event.get("payload")
        if (not isinstance(payload, dict) or set(payload) - payload_fields
                or not isinstance(payload.get("event_type"), str) or payload["event_type"] not in event_types
                or payload.get("target_host") != host
                or not _valid_ports(payload.get("open_ports"))):
            raise ValueError("Invalid scanner pending event payload.")
        for field in ("new_ports", "closed_ports", "stale_ports", "uncertain_ports"):
            if field in payload and not _valid_ports(payload[field]):
                raise ValueError("Invalid scanner pending event ports.")
        if "scan_duration" in payload and not _valid_number(payload["scan_duration"]):
            raise ValueError("Invalid scanner pending event duration.")
        for field in ("event_id", "detected_at"):
            if field in payload and not isinstance(payload[field], str):
                raise ValueError("Invalid scanner pending event identity.")
        if "banners" in payload and (not isinstance(payload["banners"], dict)
                or any(not str(port).isdigit() or not 1 <= int(port) <= 65535
                       or (banner is not None and not isinstance(banner, str))
                       for port, banner in payload["banners"].items())):
            raise ValueError("Invalid scanner pending event banners.")


def load_state(path: Path) -> dict:
    if not path.exists():
        return {}
    # A corrupt baseline must fail visibly, never silently become INITIAL_SCAN.
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(f"Invalid scanner state near byte 0: {exc}; restore its backup.") from exc
    if not isinstance(value, dict):
        raise ValueError("Invalid scanner state: expected an object; restore its backup.")
    for host, record in value.items():
        if not isinstance(record, dict) or not isinstance(record.get("baseline_open_ports"), list):
            raise ValueError("Invalid scanner host record; restore its backup.")
        if not _valid_ports(record["baseline_open_ports"]):
            raise ValueError("Invalid scanner baseline port.")
        if "baseline_initialized" in record and type(record["baseline_initialized"]) is not bool:
            raise ValueError("Invalid scanner baseline initialization flag.")
        if not _valid_ports(record.get("uncertain_ports", [])):
            raise ValueError("Invalid scanner uncertain ports.")
        if not _valid_ports(record.get("unresolved_ports", [])):
            raise ValueError("Invalid scanner unresolved ports.")
        for field in ("target_host", "target_ip"):
            if field in record and not isinstance(record[field], str):
                raise ValueError("Invalid scanner target identity.")
        if "last_scan_at" in record and not _valid_iso(record["last_scan_at"]):
            raise ValueError("Invalid scanner last scan timestamp.")
        _normalize_record(record)
        _validate_pending(record.get("pending_alerts", []), host)
    return value


def _fsync_directory(directory: Path) -> None:
    if os.name == "nt":
        return
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent, delete=False) as file:
            temporary = file.name
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
        _fsync_directory(path.parent)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)


def backup_state(path: Path, suffix: str = ".bak") -> Path | None:
    """Keep the last readable bytes before replacement; never invent a valid backup."""
    if not path.exists():
        return None
    backup = path.with_name(path.name + suffix)
    _atomic_write_bytes(backup, path.read_bytes())
    return backup


def restore_state(path: Path, backup_path: Path | None = None) -> dict:
    """Validate a backup before atomically restoring it over the baseline."""
    source = backup_path or path.with_name(path.name + ".bak")
    restored = load_state(source)
    _atomic_write_bytes(path, source.read_bytes())
    return restored


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        backup_state(path)
    data = json.dumps(state, indent=2, ensure_ascii=False).encode("utf-8")
    _atomic_write_bytes(path, data)


@contextmanager
def state_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(str(path) + ".lock", "a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                if lock.tell() == 0:
                    lock.write(b"0")
                    lock.flush()
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise StateLockError("state locked") from exc
        try:
            yield
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock, fcntl.LOCK_UN)


class _StrictRotatingFileHandler(RotatingFileHandler):
    def handleError(self, record):
        # Logging normally swallows disk/rotation errors. Monitoring must fail.
        raise


def write_audit(path: Path, **fields) -> None:
    """Bounded JSON-lines audit: current 1 MiB file plus two rotated backups."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = _StrictRotatingFileHandler(str(path) + ".audit.log", maxBytes=1024 * 1024, backupCount=2, encoding="utf-8")
    try:
        data = {"time": datetime.datetime.now(datetime.timezone.utc).isoformat(), **fields}
        handler.emit(logging.LogRecord("monitor", logging.INFO, __file__, 0, json.dumps(data), (), None))
        handler.flush()
        with open(handler.baseFilename, "ab") as stream:
            os.fsync(stream.fileno())
    finally:
        handler.close()
