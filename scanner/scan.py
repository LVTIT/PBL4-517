"""PBL4-517: External Security Scanner & Anomaly Detector (Issue #10).

Measures TCP reachability with Nmap TCP Connect, records banners, compares the
result with the confirmed baseline, persists an alert outbox and writes reports.
A TCP observation is not a vulnerability assessment or a security grade.
"""
from __future__ import annotations

import argparse
import copy
from dataclasses import asdict
import datetime
import ipaddress
import math
from pathlib import Path
import socket
import sys
import time
from uuid import uuid4

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from alerts.notifier import KNOWN_SERVICES, notify_scan_event
except ImportError:
    KNOWN_SERVICES = {22: "SSH", 80: "HTTP", 443: "HTTPS"}
    notify_scan_event = None  # type: ignore

from scanner.config import (allowed_targets, positive_setting, redact, reports_dir,
                            resolve_path, state_file)
from scanner.nmap_backend import scan_tcp_ports
from scanner.prober import grab_banner
from scanner.reporter import generate_error_report, generate_html_report
from scanner.risk_matrix import assess_port
from scanner.scan_result import ScanEvent, ScanResult, change_summary, coverage
from scanner.state_store import (StateLockError, backup_state, load_state, restore_state,
                                 save_state, state_lock, write_audit)

DEFAULT_PORTS = (22, 80, 443, 3000, 5432, 8080)
DEFAULT_STATE_FILE = ROOT_DIR / ".local/runtime/scanner.state.json"


class TargetResolutionError(ValueError):
    def __init__(self, event: str, message: str):
        super().__init__(message)
        self.event = event


def parse_ports(value: str) -> list[int]:
    """Parse '22,80,3000' hoặc '20-25' thành danh sách port đã sort/khử trùng."""
    ports: set[int] = set()
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_raw, end_raw = part.split("-", 1)
            start, end = int(start_raw), int(end_raw)
            if not 1 <= start <= end <= 65535:
                raise ValueError(f"Khoảng port không hợp lệ: {part!r}")
            ports.update(range(start, end + 1))
        else:
            port = int(part)
            if not 1 <= port <= 65535:
                raise ValueError(f"Port không hợp lệ: {part!r}")
            ports.add(port)
    if not ports:
        raise ValueError("Danh sách port rỗng.")
    return sorted(ports)


def _ipv4_literal(host: str) -> str | None:
    try:
        return str(ipaddress.IPv4Address(host))
    except ipaddress.AddressValueError:
        return None


def _canonical_host(host: str) -> str:
    return host.removesuffix(".").encode("idna").decode("ascii").lower()


def identity_key(host: str, resolved_ipv4: str) -> str:
    literal = _ipv4_literal(host)
    return literal if literal else f"{_canonical_host(host)}@{resolved_ipv4}"


def _resolve_ipv4s(host: str) -> list[str]:
    literal = _ipv4_literal(host)
    if literal:
        return [literal]
    try:
        infos = socket.getaddrinfo(host, None, socket.AF_INET, socket.SOCK_STREAM)
    except (socket.gaierror, OSError, UnicodeError) as exc:
        raise TargetResolutionError("DNS_FAILED", f"DNS resolution failed: {exc}") from exc
    return sorted({info[4][0] for info in infos if info[4]})


def resolve_target(host: str) -> str:
    addresses = _resolve_ipv4s(host)
    if not addresses:
        raise TargetResolutionError("DNS_FAILED", "DNS resolution returned no IPv4 address.")
    if len(addresses) > 1:
        raise TargetResolutionError(
            "TARGET_MULTIPLE_ADDRESSES",
            f"Multiple IPv4 addresses returned: {', '.join(addresses)}; refusing ambiguous baseline.",
        )
    if addresses[0] not in allowed_targets():
        raise TargetResolutionError(
            "TARGET_OUT_OF_SCOPE",
            f"{addresses[0]} is outside SCANNER_ALLOWED_TARGETS.",
        )
    return addresses[0]


def check_target_identity(state: dict, host: str, resolved: str, *,
                          allow_change: bool = False) -> str:
    key = identity_key(host, resolved)
    if _ipv4_literal(host):
        return key
    for existing_key, record in state.items():
        if not isinstance(record, dict):
            continue
        if (record.get("target_ip") and
                _canonical_host(record.get("target_host", existing_key.split("@")[0])) == _canonical_host(host)):
            if record["target_ip"] == resolved:
                key = existing_key
            if record["target_ip"] != resolved and not allow_change:
                raise TargetResolutionError(
                    "TARGET_IDENTITY_CHANGED",
                    f"{host} previously resolved to {record['target_ip']}, now {resolved}; "
                    "use --reset-baseline to accept the new identity.",
                )
    return key


def _new_observed_state() -> dict:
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


def _evaluate_ports(record: dict, port_results: dict[int, str], now: float) -> list[int]:
    """Update per-port observed/confirmed state; return newly stale transitions."""
    runs_limit = positive_setting("SCANNER_STALE_UNCERTAIN_RUNS", 3)
    hours_limit = positive_setting("SCANNER_STALE_HOURS", 24)
    now_dt = datetime.datetime.fromtimestamp(now, tz=datetime.timezone.utc)
    now_iso = now_dt.isoformat()
    states = record.setdefault("port_states", {})

    for port_key, item in states.items():
        if int(port_key) not in port_results:
            item["last_observed_state"] = "not_measured"
            item["consecutive_missing"] = item.get("consecutive_missing", 0) + 1
            item["consecutive_uncertain"] = 0
            item["uncertain_since"] = None

    stale_ports: list[int] = []
    for port in sorted(port_results):
        raw = port_results[port]
        status = raw if raw in ("open", "closed") else "filtered"
        port_key = str(port)
        item = states.setdefault(port_key, _new_observed_state())
        previous_observed = item.get("last_observed_state")
        was_stale = item.get("stale", False)
        item["last_observed_state"] = status
        item["last_observed_at"] = now_iso
        item["consecutive_missing"] = 0
        if status in ("open", "closed"):
            item["last_confirmed_state"] = status
            item["last_confirmed_at"] = now_iso
            item["consecutive_uncertain"] = 0
            item["uncertain_since"] = None
            item["stale"] = False
            continue
        item["consecutive_uncertain"] = (
            item.get("consecutive_uncertain", 0) + 1 if previous_observed == "filtered" else 1
        )
        if not item.get("uncertain_since"):
            item["uncertain_since"] = now_iso
        is_stale = False
        if item.get("last_confirmed_state") == "open":
            confirmed_at = item.get("last_confirmed_at")
            elapsed_stale = False
            if confirmed_at:
                try:
                    confirmed = datetime.datetime.fromisoformat(confirmed_at.replace("Z", "+00:00"))
                    if confirmed.tzinfo is None:
                        confirmed = confirmed.replace(tzinfo=datetime.timezone.utc)
                    elapsed_stale = (now_dt - confirmed).total_seconds() >= hours_limit * 3600
                except ValueError:
                    elapsed_stale = True
            is_stale = item["consecutive_uncertain"] >= runs_limit or elapsed_stale
        is_stale = is_stale or was_stale
        item["stale"] = is_stale
        if is_stale and not was_stale:
            stale_ports.append(port)
    return stale_ports


def _deliver_due_alerts(state_file: Path, state: dict, pending: list, now: float, limit: int) -> int:
    if notify_scan_event is None:
        return 0
    due = [event for event in pending if event["next_attempt_at"] <= now][:limit]
    for event in due:
        try:
            result = notify_scan_event(**event["payload"], channels=event["channels"])
        except Exception:
            result = {}
        event["channels"] = [channel for channel in event["channels"] if not result.get(channel)]
        if not event["channels"]:
            pending.remove(event)
        else:
            event["attempts"] += 1
            event["next_attempt_at"] = now + min(300, 2 ** min(event["attempts"], 8) * 5)
        save_state(state_file, state)
    return len(due)


def evaluate_diff_and_notify(
    host_key: str, port_results: dict[int, str], scan_duration: float,
    state_file: Path, banners: dict[int, str | None], *, reset_baseline: bool = False,
    no_alert: bool = False, target_host: str | None = None,
    target_ip: str | None = None, before_save=None, scan_id: str | None = None,
) -> ScanResult:
    """Preserve uncertain observations; persist an alert outbox before delivery."""
    state = load_state(state_file)
    previous = state.get(host_key)
    record = copy.deepcopy(previous or {
        "baseline_open_ports": [], "baseline_initialized": False, "port_states": {},
    })
    if reset_baseline:
        record["baseline_open_ports"] = []
        record["baseline_initialized"] = False
        record["port_states"] = {}
        record["uncertain_ports"] = []
        record["unresolved_ports"] = []
    pending = record.setdefault("pending_alerts", [])
    now = time.time()
    now_dt = datetime.datetime.fromtimestamp(now, tz=datetime.timezone.utc)
    now_iso = now_dt.isoformat()
    current = {p for p, status in port_results.items() if status == "open"}
    closed = {p for p, status in port_results.items() if status == "closed"}
    uncertain = sorted(p for p, status in port_results.items() if status not in ("open", "closed"))
    old = set(record["baseline_open_ports"])
    events: list[ScanEvent] = []
    initialized = record.get("baseline_initialized", previous is not None)
    if (not initialized or reset_baseline) and (current or closed):
        record["baseline_open_ports"] = sorted(current)
        record["baseline_initialized"] = True
        events.append(ScanEvent("INITIAL_SCAN"))
    elif initialized and not reset_baseline:
        new_ports = tuple(sorted(current - old))
        closed_ports = tuple(sorted(old & closed))
        record["baseline_open_ports"] = sorted((old - closed) | current)
        if new_ports:
            events.append(ScanEvent("NEW_PORT_DETECTED", new_ports))
        if closed_ports:
            events.append(ScanEvent("PORT_CLOSED", closed_ports))
    stale_ports = _evaluate_ports(record, port_results, now)
    unresolved = set(record.get("unresolved_ports", record.get("uncertain_ports", [])))
    remaining = (unresolved - current - closed) | set(uncertain)
    if uncertain and remaining != unresolved:
        events.append(ScanEvent("SCAN_UNCERTAIN", tuple(uncertain)))
    elif unresolved and not remaining:
        events.append(ScanEvent("SCAN_RECOVERED", tuple(sorted(unresolved))))
    record["unresolved_ports"] = sorted(remaining)
    if stale_ports:
        events.append(ScanEvent("PORT_CONFIRMATION_STALE", tuple(stale_ports)))
    record["uncertain_ports"] = uncertain
    record["last_scan_at"] = now_iso
    if target_host is not None:
        record["target_host"] = _canonical_host(target_host)
    if target_ip is not None:
        record["target_ip"] = target_ip
    attempted = 0
    if reset_baseline and target_host is not None and target_ip is not None:
        # Explicit reset accepts the new DNS identity and retires the old baseline key.
        for existing_key, existing in list(state.items()):
            if (existing_key != host_key and isinstance(existing, dict)
                    and existing.get("target_ip") not in (None, target_ip)
                    and _canonical_host(existing.get("target_host", existing_key.split("@")[0])) == record["target_host"]):
                old_queue = existing.get("pending_alerts", [])
                if old_queue and not no_alert:
                    attempted += _deliver_due_alerts(state_file, state, old_queue, now, 2 - attempted)
                if old_queue:
                    raise RuntimeError("Reset blocked: previous identity has pending alerts; retry after backoff.")
                del state[existing_key]
    if not no_alert:
        channels = configured_alert_channels()
        if channels and len(pending) + len(events) > 100 and previous:
            attempted += _deliver_due_alerts(state_file, state, previous.get("pending_alerts", []), now, 2 - attempted)
            pending = copy.deepcopy(previous.get("pending_alerts", []))
            record["pending_alerts"] = pending
        if channels and len(pending) + len(events) > 100:
            raise RuntimeError("Alert outbox full; delivery retried, stored baseline preserved.")
        for event in events:
            if not channels:
                continue
            pending.append({"id": event.event_id, "channels": channels,
                "attempts": 0, "next_attempt_at": 0,
                "payload": {"event_type": event.event_type, "target_host": host_key,
                    "event_id": event.event_id, "detected_at": record["last_scan_at"],
                    "open_ports": sorted(current),
                    "new_ports": list(event.ports) if event.event_type == "NEW_PORT_DETECTED" else [],
                    "closed_ports": list(event.ports) if event.event_type == "PORT_CLOSED" else [],
                    "stale_ports": list(event.ports) if event.event_type == "PORT_CONFIRMATION_STALE" else [],
                    "uncertain_ports": uncertain,
                    "scan_duration": scan_duration,
                    "banners": banners}})
    if scan_id:
        record["last_scan_id"] = scan_id
        record["last_events"] = [asdict(event) for event in events]
    if before_save:
        before_save(ScanResult(now_iso, tuple(events), len(pending), history=record["port_states"]))
    state[host_key] = record
    save_state(state_file, state)
    if not no_alert:
        _deliver_due_alerts(state_file, state, pending, now, 2 - attempted)
    result = ScanResult(record["last_scan_at"], tuple(events), len(pending),
                        history=copy.deepcopy(record.get("port_states", {})))
    print(f"[EVENT: {result.event_type}] uncertain={uncertain}; pending_alerts={result.pending_alerts}")
    return result


def configured_alert_channels() -> list[str]:
    from alerts.notifier import get_credentials
    discord, token, chat = get_credentials()
    return (["discord"] if discord else []) + (["telegram"] if token and chat else [])


def _write_failed_audit(state_file: Path, *, scan_id: str, target: str, target_ip: str | None,
                        error: Exception) -> None:
    # A late I/O error cannot roll back a published state or a delivered alert.
    try:
        saved = next((r for r in load_state(state_file).values() if r.get("last_scan_id") == scan_id), None)
    except (OSError, ValueError):
        saved = None
    if saved:
        print(f"[-] State already saved: {scan_id}; check audit and pending alerts.", file=sys.stderr)
    try:
        write_audit(state_file, phase="partial" if saved else "failed",
                    events=saved["last_events"] if saved else [],
                    scan_id=scan_id, target=target, target_ip=target_ip,
                    event="SCAN_FAILED", error=redact(f"{type(error).__name__}: {error}"),
                    exit_status=2)
    except OSError:
        pass


def _write_error_report(args: argparse.Namespace, message: str, *, target_ip: str | None,
                        event_type: str) -> None:
    if getattr(args, "no_alert", False):
        return
    try:
        output = Path(args.html_output) if getattr(args, "html_output", None) else None
        report = generate_error_report(
            args.host, redact(message), target_ip=target_ip,
            event_type=event_type, output_path=output,
        )
        print(f"[+] Trang lỗi HTML đã cập nhật: {report}")
    except OSError as report_error:
        print(f"[-] Không ghi được trang lỗi HTML: {redact(str(report_error))}", file=sys.stderr)


def run_single_scan(args: argparse.Namespace, ports: list[int], resolved: str) -> int:
    scan_id = uuid4().hex
    try:
        with state_lock(Path(args.state_file)):
            return _run_single_scan(args, ports, resolved, scan_id)
    except StateLockError:
        print("[-] Monitoring failure: state locked", file=sys.stderr)
        _write_error_report(args, "SCAN_FAILED: state locked", target_ip=resolved, event_type="SCAN_FAILED")
        return 2
    except TargetResolutionError as error:
        message = redact(str(error))
        print(f"[-] {error.event}: {message}", file=sys.stderr)
        try:
            write_audit(Path(args.state_file), phase="failed", scan_id=scan_id, target=args.host,
                        target_ip=resolved, event=error.event, error=message, exit_status=2)
        except OSError:
            pass
        _write_error_report(args, f"{error.event}: {error}", target_ip=resolved, event_type=error.event)
        return 2
    except (OSError, ValueError, RuntimeError) as error:
        message = redact(str(error))
        print(f"[-] Monitoring failure: {message}", file=sys.stderr)
        _write_failed_audit(Path(args.state_file), scan_id=scan_id, target=args.host,
                            target_ip=resolved, error=error)
        _write_error_report(args, f"{type(error).__name__}: {error}", target_ip=resolved, event_type="SCAN_FAILED")
        return 2


def _run_single_scan(args: argparse.Namespace, ports: list[int], resolved: str, scan_id: str) -> int:
    start_time = time.time()
    state_path = Path(args.state_file)
    prior = load_state(state_path)
    host_key = check_target_identity(prior, args.host, resolved,
                                     allow_change=args.reset_baseline)
    write_audit(state_path, phase="intent", scan_id=scan_id, target=args.host, target_ip=resolved,
                event="SCAN_PENDING", scanner="nmap")
    print(f"\n[>] Nmap TCP Connect: {args.host} ({resolved}), {len(ports)} cổng")
    print("-" * 65)

    results = scan_tcp_ports(resolved, ports, args.timeout)
    duration = time.time() - start_time

    open_ports: list[int] = []
    banners: dict[int, str | None] = {}
    for port in ports:
        status = results.get(port, "filtered")
        mark = "OPEN" if status == "open" else status.upper()
        service_name = KNOWN_SERVICES.get(port, "")
        if status == "open":
            open_ports.append(port)
            banner = None if args.no_banner else grab_banner(resolved, port, timeout=args.timeout)
            banners[port] = banner
            risk = assess_port(port, banner)
            banner_display = f" » {banner}" if banner else ""
            print(f"  {port:>5}/tcp  {mark:<8} [{service_name}]{banner_display} [mức tham khảo: {risk.severity}]")  # noqa: E501
        else:
            service_desc = f" [{service_name}]" if service_name else ""
            print(f"  {port:>5}/tcp  {mark:<8}{service_desc}")

    print("-" * 65)
    closed_count = sum(1 for value in results.values() if value == "closed")
    filtered_count = sum(1 for value in results.values() if value not in ("open", "closed"))
    print(f"Thời gian quét : {duration:.2f}s | Cổng đang mở ({len(open_ports)}): {open_ports if open_ports else 'Không có'}")
    history = prior.get(host_key, {}).get("port_states", {})
    skipped = 0 if args.reset_baseline else sum(int(p) not in results for p in history)
    print(f"Kết quả TCP : {coverage(len(open_ports), closed_count, filtered_count, skipped)}")

    if args.reset_baseline and state_path.exists():
        backup_state(state_path, ".reset.bak")
    report_metadata: dict = {}

    def write_reports(candidate):
        archive = args.save_report or any(
            event.event_type in ("NEW_PORT_DETECTED", "PORT_CLOSED") for event in candidate.events
        )
        report_metadata["latest"] = generate_html_report(
            target_host=args.host, target_ip=resolved, port_results=results,
            banners=banners, scan_duration=duration, scan_result=candidate,
            output_path=Path(args.html_output) if args.html_output else None,
            archive_snapshot=archive, metadata=report_metadata,
        )

    scan_result = evaluate_diff_and_notify(
        host_key=host_key, port_results=results, scan_duration=duration,
        state_file=state_path, banners=banners, reset_baseline=args.reset_baseline,
        no_alert=args.no_alert, target_host=args.host, target_ip=resolved,
        before_save=write_reports, scan_id=scan_id,
    )
    print(f"Thay đổi so với baseline : {change_summary(scan_result.events)}")

    print(f"[+] Báo cáo HTML đã cập nhật: {report_metadata['latest']}")
    if report_metadata.get("snapshot"):
        print("[+] Đã lưu snapshot lịch sử sự kiện vào thư mục reports/ (tối đa 10 bản gần nhất).")

    result = 1 if scan_result.pending_alerts or any(status not in ("open", "closed") for status in results.values()) else 0
    write_audit(state_path, phase="committed", scan_id=scan_id, target=args.host, target_ip=resolved,
                event=scan_result.event_type, events=[asdict(event) for event in scan_result.events],
                event_ids=[event.event_id for event in scan_result.events],
                detected_at=scan_result.detected_at, scanner="nmap", results=results,
                pending_alerts=scan_result.pending_alerts, exit_status=result,
                snapshot_path=report_metadata.get("snapshot"),
                pruned_snapshots=report_metadata.get("pruned_snapshots", []))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="PBL4-517 Scanner: đo cổng TCP, thu thập banner và cảnh báo thay đổi so với baseline.",
    )
    parser.add_argument("host", help="Địa chỉ IPv4 hoặc tên miền trong SCANNER_ALLOWED_TARGETS")
    parser.add_argument("--ports", default=",".join(str(p) for p in DEFAULT_PORTS))
    parser.add_argument("--timeout", type=float, default=1.0)
    parser.add_argument("--state-file", default=str(state_file()))
    parser.add_argument("--reset-baseline", action="store_true",
                        help="Sao lưu baseline hiện tại rồi ghi nhận kết quả hiện tại làm mốc mới")
    parser.add_argument("--restore-backup", action="store_true",
                        help="Phục hồi state từ file <state>.bak đã kiểm tra rồi thoát")
    parser.add_argument("--no-alert", action="store_true")
    parser.add_argument("--no-banner", action="store_true")
    parser.add_argument("--save-report", action="store_true")
    parser.add_argument("--html-output")
    parser.add_argument("--watch", type=int, metavar="SECONDS")

    args = parser.parse_args(argv)
    args.state_file = str(resolve_path(args.state_file))
    if args.html_output:
        args.html_output = str(resolve_path(args.html_output))

    if args.restore_backup:
        state_path = Path(args.state_file)
        try:
            with state_lock(state_path):
                if state_path.exists():
                    backup_state(state_path, ".before-restore.bak")
                restored = restore_state(state_path)
        except (StateLockError, OSError, ValueError) as error:
            print(f"[-] Không phục hồi được backup: {redact(str(error))}", file=sys.stderr)
            return 2
        print(f"[+] Đã phục hồi state từ {state_path}.bak ({len(restored)} mục tiêu).")
        return 0

    if not math.isfinite(args.timeout) or args.timeout <= 0:
        print("[-] Lỗi: --timeout phải là số hữu hạn lớn hơn 0.", file=sys.stderr)
        return 2
    try:
        ports = parse_ports(args.ports)
    except ValueError as exc:
        print(f"[-] Lỗi danh sách port: {exc}", file=sys.stderr)
        return 2

    def resolve_and_scan():
        scan_id = uuid4().hex
        state_path = Path(args.state_file)
        try:
            resolved = resolve_target(args.host)
        except (TargetResolutionError, ValueError) as error:
            event_name = error.event if isinstance(error, TargetResolutionError) else "TARGET_OUT_OF_SCOPE"
            message = redact(str(error))
            print(f"[-] {event_name}: {message}", file=sys.stderr)
            try:
                write_audit(state_path, phase="failed", scan_id=scan_id, target=args.host,
                            event=event_name, error=message, exit_status=2)
            except OSError:
                pass
            _write_error_report(args, f"{event_name}: {error}", target_ip=None, event_type=event_name)
            return 2
        return run_single_scan(args, ports, resolved)

    if args.watch and args.watch > 0:
        try:
            while True:
                status = resolve_and_scan()
                if status != 2:
                    args.reset_baseline = False
                time.sleep(args.watch)
        except KeyboardInterrupt:
            return 0
    return resolve_and_scan()


if __name__ == "__main__":
    raise SystemExit(main())
