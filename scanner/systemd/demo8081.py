"""Temporary fixed-port KEVILO demo. A detached security group means standby."""
from collections import deque
from datetime import datetime, timedelta, timezone
import http.client
import json
import os
from pathlib import Path
import socket
import sys
import time

GROUP = 'KEVILO-DEMO-8081'
PORT = 8081
VN = timezone(timedelta(hours=7))


def metadata(method, path, headers):
    # Direct IMDSv2 calls only. Neither the session header nor metadata is logged.
    conn = http.client.HTTPConnection('169.254.169.254', timeout=1)
    try:
        conn.request(method, path, headers=headers)
        response = conn.getresponse()
        if response.status != 200:
            raise OSError('Instance metadata not available')
        return response.read(4096).decode('utf-8').strip()
    finally:
        conn.close()


def attached():
    try:
        token = metadata('PUT', '/latest/api/token', {'X-aws-ec2-metadata-token-ttl-seconds': '10'})
        names = metadata('GET', '/latest/meta-data/security-groups',
                         {'X-aws-ec2-metadata-token': token}).splitlines()
        return GROUP in names and 'launch-wizard-1' in names
    except (OSError, ValueError, http.client.HTTPException):
        return False


def serve():
    local = os.environ['DEMO_BIND']
    source = os.environ['DEMO_SOURCE']
    listener = None
    last = None
    while True:
        enabled = attached()
        if not enabled and listener:
            listener.close()
            listener = None
        if enabled and not listener:
            listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            listener.bind((local, PORT))
            listener.listen(4)
            listener.settimeout(0.5)
        if last != enabled:
            print('listener=on' if enabled else 'listener=off', flush=True)
            last = enabled
        if not listener:
            time.sleep(3)
            continue
        next_check = time.monotonic() + 3
        while time.monotonic() < next_check:
            try:
                conn, peer = listener.accept()
            except TimeoutError:
                continue
            with conn:
                if peer[0] == source:
                    print('connection=monitor', flush=True)


class Changes:
    """One open alert per cycle. Require two unavailable readings before rearming."""
    def __init__(self):
        self.active = False
        self.misses = 0

    def observe(self, state):
        if state == 'open':
            self.misses = 0
            if not self.active:
                self.active = True
                return '🟢 BẬT · 8081/tcp OPEN\nEC2 Scanner đã kết nối được tới cổng thử.'
        elif state in ('closed', 'filtered') and self.active:
            self.misses += 1
            if self.misses >= 2:
                self.active = False
                self.misses = 0
                if state == 'closed':
                    return '🔴 TẮT · 8081/tcp CLOSED\nMáy web từ chối kết nối.'
                return ('🔴 MẤT KẾT NỐI · 8081/tcp FILTERED\n'
                        'Khi tắt nhóm demo, Scanner không còn truy cập được. '
                        'FILTERED chưa xác nhận dịch vụ đã dừng.')
        else:
            self.misses = 0
        return None


def observe_demo():
    from alerts.notifier import send_telegram_alert
    from scanner.config import allowed_targets
    from scanner.nmap_backend import scan_tcp_ports

    target = '52.221.157.206'
    if allowed_targets() != {target}:
        raise ValueError('Unexpected demo target')
    folder = Path(os.environ['CREDENTIALS_DIRECTORY'])
    account = json.loads((folder / 'telegram').read_text())
    policy = json.loads((folder / 'policy').read_text())
    chat = str(account['chat'])
    if (chat != str(policy['chat']) or not chat.startswith('-') or
            account['token'].partition(':')[0] != str(policy['bot_id'])):
        raise ValueError('Unexpected group or bot')
    changes = Changes()
    pending = deque()
    while True:
        try:
            state = scan_tcp_ports(target, [PORT], timeout=1.0)[PORT]
        except (OSError, ValueError, RuntimeError):
            state = 'error'
        at = datetime.now(VN).strftime('%H:%M:%S %d/%m/%Y')
        change = changes.observe(state)
        if change:
            pending.append(f'KEVILO · DEMO 8081 · {at} VN\n{change}')
        if pending and send_telegram_alert(account['token'], chat, pending[0]):
            pending.popleft()
            print('Telegram confirmed', flush=True)
        print(f'{at} state={state} pending={len(pending)}', flush=True)
        time.sleep(5)


if __name__ == '__main__':
    if sys.argv[1:] == ['web']:
        serve()
    elif sys.argv[1:] == ['monitor']:
        observe_demo()
    else:
        raise SystemExit('Choose web or monitor')
