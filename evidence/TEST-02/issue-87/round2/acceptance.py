"""One isolated HTTPS acceptance run, no changes to the live KEVILO site or Web24 data."""
import contextlib
import hashlib
import http.server
import io
import json
import os
from pathlib import Path
import ssl
import subprocess
import tempfile
import threading
import time
import urllib.request

import web24_telegram as relay
from scanner.state_store import save_state, write_audit
from scanner.systemd import web24

BASE = Path(os.environ["STATE_DIRECTORY"])
REV = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
RUN = "PBL4-R2-26"
CURSOR = BASE / "cursor.json"


def log(phase, **data):
    write_audit(BASE / "trial", phase=phase, epoch_ns=time.time_ns(), **data)


class Health(http.server.BaseHTTPRequestHandler):
    code = 200

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != "/api/health":
            return self.send_error(404)
        self.send_response(self.code)
        self.end_headers()
        # Test contract only. No database connection or customer data.
        self.wfile.write(b'{"data":{"status":"ok","database":"connected"}}')


def until(epoch):
    time.sleep(max(0, epoch - time.time()))


def run():
    (BASE / "one-run").touch(exist_ok=False)
    auth = json.loads((Path(os.environ["CREDENTIALS_DIRECTORY"]) / "telegram").read_bytes())
    try:
        req = urllib.request.Request("https://api.telegram.org/bot" + auth["token"] + "/getChat",
                                     data=json.dumps({"chat_id": auth["chat"]}).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=8) as response:
            title = json.load(response)["result"]["title"]
    except Exception:
        raise RuntimeError("Destination verification failed") from None
    if title != "PBL4-517 Alerts":
        raise RuntimeError("Unexpected group")
    with tempfile.TemporaryDirectory() as tmp:
        cert, key = str(Path(tmp) / "service.pem"), str(Path(tmp) / "key.pem")
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                        "-days", "1", "-subj", "/CN=localhost", "-addext",
                        "subjectAltName=IP:127.0.0.1", "-keyout", key, "-out", cert],
                       check=True, stderr=subprocess.DEVNULL)
        server = http.server.HTTPServer(("127.0.0.1", 18443), Health)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(cert, key)
        server.socket = ctx.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        os.environ["SSL_CERT_FILE"] = cert
        web24.HOST = "127.0.0.1:18443"
        start = int(time.time()) + 1
        save_state(BASE / "study.json", {"start": start, "revision": REV})
        log("start", revision=REV, start=start, interval=web24.INTERVAL)
        try:
            for i, code in enumerate((200, 503, 200)):
                due = start + web24.INTERVAL * i
                event = f"{RUN}-{i}"
                if i:
                    until(due - (45 if i == 1 else 75))
                    Health.code = code
                    log("changed", event=event, code=code)
                until(due)
                begin = time.time_ns()
                result = web24.health()
                end = time.time_ns()
                if result != ("ok" if code == 200 else "http_503"):
                    log("unexpected", health=result)
                    raise RuntimeError("Unexpected response")
                # HTTP status proves a connection. No independent TCP measurement.
                record = dict(slot=i, revision=REV, tcp="open", scanner_exit=0,
                              health=result, finished=end/1e9, source="HTTPS only", event=event)
                save_state(BASE / f"slot-{i:03}.json", record)
                log("history", event=event, due=due, begin_ns=begin, end_ns=end, health=result)
                if i:
                    until(due + 20)
                log("read", event=event)

                def deliver(message):
                    if i == 0:
                        log("initial_local", event=event)
                        return True
                    label = "Cảnh báo" if code == 503 else "Đã phục hồi"
                    if label not in message:
                        raise RuntimeError("Unexpected relay classification")
                    text = (f"[THỬ NGHIỆM] {event} · {label} · HTTP {code}\n"
                            "Dịch vụ HTTPS thử riêng trên EC2. KEVILO không bị tác động.")
                    (BASE / event).touch(exist_ok=False)
                    log("sending", event=event, attempt=1, text=text)
                    sent = time.time_ns()
                    with contextlib.redirect_stderr(io.StringIO()):
                        ok = relay.send_telegram_alert(auth["token"], auth["chat"], text)
                    log("ack", event=event, sent_ns=sent, ok=ok)
                    return ok

                relay.forward(BASE, CURSOR, time.time(), deliver)
                log("cursor", event=event, next=json.loads(CURSOR.read_bytes())["next"])
        finally:
            Health.code = 200
            server.shutdown()
            server.server_close()
            log("closed")


if __name__ == "__main__":
    run()
