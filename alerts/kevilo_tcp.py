"""Share only the last completed KEVILO observation with the read-only bot."""
from dataclasses import asdict, dataclass
from datetime import datetime
import json
import os
from pathlib import Path
import tempfile

from scanner.kevilo_https import HOST
from scanner.config import allowed_targets
from scanner.nmap_backend import scan_tcp_ports

AUDIT = Path("/var/lib/pbl517-monitor/scanner.state.json.audit.log")
SNAPSHOT = Path("/var/lib/kevilo-tcp/latest.json")
PORTS = {"22": "SSH", "80": "HTTP", "443": "HTTPS", "3000": "API",
         "5432": "PostgreSQL", "8080": "HTTP phụ"}
STATES = {"open": "Mở", "closed": "Từ chối", "filtered": "Chưa xác định"}
EVENTS = {"NO_CHANGE": "Không có thay đổi được xác nhận", "INITIAL_SCAN": "Đã lập mốc",
          "NEW_PORT_DETECTED": "Có cổng mới mở", "PORT_CLOSED": "Có cổng vừa đóng",
          "SCAN_UNCERTAIN": "Chưa xác định đủ trạng thái", "SCAN_RECOVERED": "Đã xác nhận lại",
          "PORT_CONFIRMATION_STALE": "Xác nhận trước đã cũ"}
STALE_SECONDS = 180


def measure_fixed_ports():
    """A one-off observation, separate from the timer's audit and baseline."""
    if HOST not in allowed_targets():
        raise ValueError("KEVILO is not enabled for this service")
    observed = scan_tcp_ports(HOST, [int(port) for port in PORTS], timeout=1.0)
    results = {str(port): state for port, state in observed.items()}
    if results.keys() != PORTS.keys() or any(state not in STATES for state in results.values()):
        raise ValueError("Incomplete TCP observation")
    return results


@dataclass(frozen=True)
class Sample:
    at: float
    results: dict[str, str]
    event: str
    pending: int

    def __post_init__(self):
        if (type(self.at) not in (int, float) or not 0 < self.at < 4102444800
                or not isinstance(self.results, dict) or self.results.keys() != PORTS.keys()
                or any(s not in STATES for s in self.results.values())
                or self.event not in EVENTS or type(self.pending) is not int or self.pending < 0):
            raise ValueError("Invalid TCP observation")

    def stale(self, now):
        return not 0 <= now - self.at <= STALE_SECONDS


def latest(audit):
    # Read only the last record. Never treat an old success as a failed run's result.
    with audit.open("rb") as source:
        source.seek(max(0, os.fstat(source.fileno()).st_size - 16384))
        row = json.loads(source.read().splitlines()[-1])
    if (not isinstance(row, dict) or row["phase"] != "committed"
            or row["target_ip"] != HOST or row["target"] != HOST
            or row["scanner"] != "nmap" or row["exit_status"] not in (0, 1)):
        raise ValueError("Unconfirmed KEVILO observation")
    at = datetime.fromisoformat(row["detected_at"])
    if at.tzinfo is None:
        raise ValueError("Missing timestamp offset")
    return Sample(at.timestamp(), row["results"], row["event"], row["pending_alerts"])


def publish(audit, path):
    try:
        if os.getenv("SERVICE_RESULT", "success") != "success" or os.getenv("EXIT_STATUS", "0") not in ("0", "1"):
            raise ValueError("Monitor failed")
        data = asdict(latest(audit))
    except (OSError, ValueError, KeyError, IndexError, TypeError, OverflowError, RecursionError):
        data = None
        print("TCP observation unavailable")
    # The setgid directory gives the bot's group read access to this file only.
    name = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            name = Path(tmp.name)
            tmp.write(json.dumps(data, allow_nan=False).encode())
            tmp.flush()
            os.fsync(tmp.fileno())
            name.chmod(0o640)
        os.replace(name, path)
    finally:
        if name is not None:
            name.unlink(missing_ok=True)


def read_sample():
    try:
        with SNAPSHOT.open("rb") as source:
            return Sample(**json.loads(source.read(4096)))
    except (OSError, ValueError, TypeError, RecursionError):
        return None


if __name__ == "__main__":
    publish(AUDIT, SNAPSHOT)
