"""Forward changes from a bounded Web24 study without writing to scanner data."""
from contextlib import redirect_stderr
from datetime import datetime, timedelta, timezone
from io import StringIO
import json
import os
from pathlib import Path
import time
from uuid import uuid4

from alerts.notifier import send_telegram_alert
from scanner.state_store import save_state, write_audit
from scanner.systemd.web24 import DATA, INTERVAL, TOTAL

GRACE_SECONDS = 90  # The observation service has a 75-second timeout.
VN = timezone(timedelta(hours=7))


def observation(directory, study, slot, now):
    scheduled = study["start"] + slot * INTERVAL
    path = directory / f"slot-{slot:03}.json"
    try:
        row = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        row = None
    except (json.JSONDecodeError, UnicodeError):
        return None if now < scheduled + GRACE_SECONDS else "Dữ liệu không hợp lệ"
    if row is None or isinstance(row, dict) and "finished" not in row:
        if now < scheduled + GRACE_SECONDS:
            return None
        return "Thiếu lượt đo" if row is None else "Lượt đo chưa hoàn tất"
    if (not isinstance(row, dict) or row.get("revision") != study["revision"]
            or row.get("slot") != slot or row.get("scanner_exit") not in (0, 1, 2)):
        return "Dữ liệu không hợp lệ"
    tcp = {"open": "OPEN", "closed": "CLOSED", "filtered": "FILTERED"}.get(row.get("tcp"), "chưa rõ")
    if row["scanner_exit"] == 2:
        tcp = "lỗi đo"
    elif row["scanner_exit"] == 1:
        tcp = "chưa xác định"
    health = row.get("health")
    if health not in ("ok", "certificate_error", "tls_error", "connection_error",
                      "invalid_json", "unexpected_body") and not (
            isinstance(health, str) and len(health) == 8 and health.startswith("http_")
            and health[5:].isdigit()):
        health = "unknown"
    return f"TCP 443 {tcp} · HTTPS health {health.replace('_', ' ').upper()}"


HEALTHY = "TCP 443 OPEN · HTTPS health OK"


def forward(directory, cursor, now, send):
    study = json.loads((directory / "study.json").read_text(encoding="utf-8"))
    start = study["start"]
    due = min(TOTAL - 1, int((now - start) // INTERVAL))
    if due < 0:
        return
    if cursor.exists():
        state = json.loads(cursor.read_text(encoding="utf-8"))
        if state["study"] != study:
            raise ValueError("Study changed. Use a separate notification state.")
    else:
        # Start at the current slot so enabling alerts cannot replay older incidents.
        state = {"study": study, "next": due, "previous": None}
        save_state(cursor, state)
    budget = 2
    for slot in range(state["next"], due + 1):
        pending = state.get("pending")
        status = pending["status"] if pending else observation(directory, study, slot, now)
        if status is None:
            return
        final = slot == TOTAL - 1
        if status != state["previous"] or final:
            if status != HEALTHY:
                title = "Cảnh báo"
            elif state["previous"] is None:
                title = "Đã bật cảnh báo tự động"
            elif state["previous"] != HEALTHY:
                title = "Đã phục hồi"
            else:
                title = "Mốc cuối"
            when = datetime.fromtimestamp(start + slot * INTERVAL, VN)
            message = (f"KEVILO · {title}\nEC2 · {when:%H:%M %d/%m} (giờ VN) · Mốc {slot + 1}/{TOTAL}\n"
                       f"{status}")
            if final:
                message += "\nĐã đến cuối lịch đo. Kiểm tra báo cáo tổng hợp và các mốc thiếu."
            elif state["previous"] is None:
                message += "\nBot sẽ báo khi trạng thái thay đổi và khi đến cuối lịch đo."
            # Freeze the observation across retries, even if a late slot arrives.
            if not pending:
                pending = {"id": uuid4().hex, "attempt": 0, "status": status}
                state["pending"] = pending
            pending["attempt"] += 1
            save_state(cursor, state)
            fields = dict(event_id=pending["id"], attempt=pending["attempt"],
                          slot=slot, study_start=start, status=status)
            write_audit(cursor, phase="sending", **fields)
            message += f"\nID: {pending['id']}"
            try:
                accepted = send(message)
            except Exception:
                write_audit(cursor, phase="unconfirmed", **fields)
                raise
            write_audit(cursor, phase="ack" if accepted else "unconfirmed", **fields)
            if not accepted:
                raise RuntimeError("Telegram did not acknowledge the alert. Retry next tick.")
            del state["pending"]
            print(f"Telegram accepted slot={slot} status={status}", flush=True)
            budget -= 1
        state.update(next=slot + 1, previous=status)
        save_state(cursor, state)
        if budget == 0:
            break


def main():
    cursor = Path(os.environ["STATE_DIRECTORY"]) / "cursor.json"
    source = Path(os.environ["CREDENTIALS_DIRECTORY"]) / "telegram"
    credentials = json.loads(source.read_text(encoding="utf-8"))

    def send(message):
        # The existing notifier may log network exceptions containing a URL.
        with redirect_stderr(StringIO()):
            return send_telegram_alert(credentials["token"], credentials["chat"], message)

    forward(DATA, cursor, time.time(), send)


if __name__ == "__main__":
    main()
