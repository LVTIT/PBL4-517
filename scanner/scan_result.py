"""Changes observed in one scan and shared by alerts, audit and reports."""

from dataclasses import dataclass, field
from uuid import uuid4


@dataclass(frozen=True)
class ScanEvent:
    event_type: str
    ports: tuple[int, ...] = ()
    event_id: str = field(default_factory=lambda: uuid4().hex)


@dataclass(frozen=True)
class ScanResult:
    detected_at: str
    events: tuple[ScanEvent, ...]
    pending_alerts: int
    history: dict = field(default_factory=dict)

    @property
    def event_type(self) -> str:
        return self.events[0].event_type if self.events else "NO_CHANGE"


def coverage(open_count: int, closed_count: int | None, filtered_count: int, skipped: int = 0) -> str:
    closed = "?" if closed_count is None else closed_count
    return f"OPEN {open_count} · CLOSED {closed} · FILTERED {filtered_count} · Không đo {skipped}"


def history_lines(history: dict) -> list[str]:
    lines = []
    for port in sorted(history, key=int):
        item = history[port]
        state = item["last_observed_state"]
        if state in ("filtered", "not_measured"):
            status = "Không đo" if state == "not_measured" else "FILTERED"
            confirmed = (item["last_confirmed_state"] or "?").upper()
            date = item["last_confirmed_at"] or "không rõ thời điểm"
            stale = " · xác nhận đã cũ" if item["stale"] else ""
            lines.append(f"{port}/tcp: {status} · xác nhận gần nhất: {confirmed} ({date}){stale}")
    return lines


def change_summary(events) -> str:
    kinds = {event.event_type for event in events}
    parts = []
    if "INITIAL_SCAN" in kinds:
        return "Đã lưu baseline; chưa có mốc so sánh trước đó"
    if "NEW_PORT_DETECTED" in kinds:
        parts.append("Có cổng mở mới so với baseline")
    if "PORT_CLOSED" in kinds:
        parts.append("Có cổng đã xác nhận đóng")
    if "PORT_CONFIRMATION_STALE" in kinds:
        parts.append("Có cổng cần xác nhận lại")
    if "SCAN_UNCERTAIN" in kinds:
        parts.append("Quan sát chưa đầy đủ")
    elif "SCAN_RECOVERED" in kinds:
        parts.append("Đã xác nhận lại trạng thái cổng")
    return "; ".join(parts) if parts else "Không có thay đổi đã xác nhận so với baseline"
