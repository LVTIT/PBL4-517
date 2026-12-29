"""Continuous, fixed HTTPS observation. Never use chat input to choose an endpoint."""
from datetime import datetime, timezone, timedelta
from html import escape
import json
import os
from pathlib import Path
import tempfile
import time

from alerts.kevilo_tcp import EVENTS, PORTS, STATES
from scanner.kevilo_https import HOST, health

VN = timezone(timedelta(hours=7))
STATE = Path("/var/lib/kevilo-health/history.json")
MAX_ROWS = 288
STALE = 660


def read(path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return fallback


def save(path, data):
    # Shared readers see one whole snapshot, including during a Telegram upload.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as tmp:
        name = Path(tmp.name)
        json.dump(data, tmp, separators=(",", ":"))
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        os.replace(name, path)
        if os.name == "posix":
            fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        name.unlink(missing_ok=True)


def when(epoch):
    return datetime.fromtimestamp(epoch, VN).strftime("%H:%M:%S %d/%m/%Y")


def describe(code):
    if code == "ok":
        return "✅ HTTPS 200 · API hoạt động · database connected"
    return "⚠️ Chưa xác nhận dịch vụ hoạt động · " + code


def history(path):
    try:
        rows = read(path, {"rows": []})["rows"]
        if not isinstance(rows, list) or len(rows) > MAX_ROWS:
            return []
        for at, code in rows:
            if (type(at) not in (float, int) or not 0 < at < 4102444800
                    or not isinstance(code, str) or len(code) > 80):
                return []
        return rows
    except (ValueError, TypeError, OSError, KeyError, RecursionError):
        return []


def https_summary(rows, now):
    if not rows:
        return "HTTPS · Chưa có mẫu hợp lệ."
    at, code = rows[-1]
    age = now - at
    note = "" if 0 <= age <= STALE else "\n⚠️ Dữ liệu đã cũ hoặc sai giờ. Chưa biết trạng thái hiện tại."
    return (f"HTTPS · {when(at)}{note}\n{describe(code)}\n"
            f"Chu kỳ 5 phút · Đã lưu {len(rows)} mẫu")


def port_lines(results):
    for state, label in STATES.items():
        ports = [port for port in PORTS if results[port] == state]
        if ports:
            yield f"{state.upper()} · {label} · {', '.join(ports)}"


def direct_status(results, rows, now):
    lines = [f"KEVILO · EC2 Scanner · {HOST}", f"TCP · 6 cổng · Đo theo yêu cầu lúc {when(now)} (VN)"]
    lines.extend(port_lines(results))
    lines.extend(["", "Mẫu định kỳ gần nhất", https_summary(rows, now),
                  "", "Lượt đo riêng này không thay đổi mốc so sánh hay báo cáo định kỳ."])
    return "\n".join(lines)


def tcp_summary(tcp, now):
    if not tcp:
        return "TCP · Chưa có lượt đo hợp lệ cho 6 cổng."
    lines = [f"TCP · 6 cổng · {when(tcp.at)}"]
    if tcp.stale(now):
        lines.append("⚠️ Dữ liệu TCP đã cũ hoặc sai giờ. Chỉ xem để đối chiếu.")
    lines.extend(port_lines(tcp.results))
    lines.append(f"{EVENTS[tcp.event]} · {tcp.pending} tin chờ")
    return "\n".join(lines)


def status(rows, now, tcp=None):
    return (f"KEVILO · EC2 Scanner · Giờ Việt Nam\n{HOST}\n\n{tcp_summary(tcp, now)}"
            f"\n\n{https_summary(rows, now)}")


def report(rows, now, tcp=None):
    lines = [
        '<!doctype html><html lang="vi"><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>KEVILO · 6 cổng TCP và HTTPS</title>',
        '<style>body{font:16px/1.5 system-ui,sans-serif;margin:2rem auto;max-width:800px;'
        'padding:0 14px;color:#172d45;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}'
        'h1{font-size:1.7rem;margin:.3rem 0}h2{font-size:1.2rem;margin:1.6rem 0 .5rem}'
        'p{white-space:pre-line;border-left:4px solid #245ac2;background:#eff5ff;padding:12px;margin:.6rem 0}'
        'small{font-size:.9rem;color:#41556a}table{width:100%;text-align:left;border-collapse:collapse}'
        'td,th{padding:8px;border-bottom:1px solid #cdd8e4}thead{background:#163651;color:white}'
        '.open{color:#086343}.filtered{color:#854400}.closed{color:#9e2832}'
        '@media(max-width:440px){td,th{padding:7px 3px;font-size:.875rem}}'
        '@media print{tr,h2{break-inside:avoid}h2{break-after:avoid}thead{color:#172d45}}</style>',
        '<body><strong>KEVILO · EC2 Scanner</strong><h1>6 cổng TCP và HTTPS</h1>',
        f'<small>{HOST} · Xuất lúc {when(now)} · Giờ Việt Nam (UTC+7)</small>',
        '<h2>TCP · Lượt đo gần nhất</h2>',
        f'<p>{escape(tcp_summary(tcp, now))}</p>',
    ]
    if tcp:
        lines.append('<table aria-label="Kết quả 6 cổng TCP"><thead><tr><th>Cổng</th>'
                     '<th>Gợi ý dịch vụ</th><th>Trạng thái</th></tr></thead><tbody>')
        for port, label in PORTS.items():
            state = tcp.results[port]
            lines.append(f'<tr><th scope="row">{port}</th><td>{label}</td>'
                         f'<td class="{state}"><b>{state.upper()}</b></td></tr>')
        lines.append('</tbody></table><small>FILTERED nghĩa là chưa xác định cổng mở hay đóng. '
                     'Tên dịch vụ chỉ là gợi ý theo số cổng.</small>')
    lines.extend(['<h2>HTTPS · /api/health</h2>', f'<p>{escape(https_summary(rows, now))}</p>'])
    if not rows:
        return "\n".join(lines + ["</body></html>"])
    successes = sum(code == "ok" for _, code in rows)
    lines.extend([f'<strong>{successes}/{len(rows)} lượt đạt</strong> · Từ {when(rows[0][0])} đến {when(rows[-1][0])}.',
                  '<table aria-label="Lịch sử HTTPS"><thead><tr><th>Giờ Việt Nam</th>'
                  '<th>Kết quả</th></tr></thead><tbody>'])
    for at, code in reversed(rows):
        lines.append(f"<tr><td>{when(at)}</td><td>{escape(describe(code))}</td></tr>")
    return "\n".join(lines + ["</tbody></table></body></html>"])


def observe(path, send, first_notice=False):
    state = read(path, {"rows": [], "pending": []})
    rows, queue = state["rows"], state["pending"]
    code = health()
    at = int(time.time())
    previous = rows[-1][1] if rows else None
    rows.append([at, code])
    del rows[:-MAX_ROWS]
    if previous != code and (previous is not None or code != "ok" or first_notice):
        title = "Cảnh báo" if code != "ok" else ("Đã phục hồi" if previous else "Đã bật giám sát")
        if len(queue) >= 100:
            # Refuse to evict an undelivered incident, still retain the latest observation.
            state["overflow"] = True
        else:
            queue.append(f"KEVILO · {title}\n{when(at)} (VN) · EC2 giám sát\n"
                         f"{describe(code)}\nChu kỳ 5 phút · /status · /health · /report")
    save(path, state)
    print(f"health={code} at={at} rows={len(rows)} waiting={len(queue)}", flush=True)
    for _ in range(min(2, len(queue))):
        send(queue[0])  # Raises on an unconfirmed response. Retry on the next tick.
        queue.pop(0)
        save(path, state)
        print("Telegram confirmed notification", flush=True)
    if state.get("overflow"):
        if len(queue) < 100:
            queue.append("KEVILO · Hàng đợi cảnh báo đã đầy, kiểm tra lịch sử.\n" + status(rows, at))
            del state["overflow"]
            save(path, state)
        raise RuntimeError("Notification queue limit reached")
