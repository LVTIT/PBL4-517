"""Read-only Telegram interface for KEVILO TCP and HTTPS monitoring."""
from contextlib import redirect_stderr
import http.client
import io
import json
import os
from pathlib import Path
import ssl
import sys
import tempfile
import time

from alerts.kevilo_tcp import measure_fixed_ports, read_sample
from alerts.kevilo_watch import (STATE, describe, direct_status, health, history,
                                observe, read, report, save, status, when)
from alerts.notifier import send_telegram_document

COMMANDS = {
    "ping": "Kiểm tra bot trên EC2",
    "scan": "Đo ngay 6 cổng TCP của KEVILO",
    "status": "Xem 6 cổng TCP và HTTPS gần nhất",
    "health": "Kiểm tra HTTPS KEVILO ngay",
    "report": "Tải báo cáo 6 cổng TCP và lịch sử HTTPS",
    "help": "Xem hướng dẫn",
}
HELP = "KEVILO · 6 cổng TCP và HTTPS\n" + "\n".join(f"/{k} • {v}" for k, v in COMMANDS.items())
SCAN_INTERVAL = 30


class Telegram:
    def __init__(self, folder):
        account = read(folder / "telegram", {})
        policy = read(folder / "policy", {})
        self.token = account["token"]
        self.chat = str(account["chat"])
        self.users = set(policy["users"])
        self.name = policy["name"].lower()
        self.since = policy["since"]
        self.notice = policy.get("notice", False)
        if (not self.users or not all(isinstance(u, str) and u.isascii() and u.isdigit() for u in self.users)
                or not self.chat.startswith("-") or self.chat != str(policy["chat"])
                or self.token.partition(":")[0] != str(policy["bot_id"])):
            raise ValueError("Telegram identity mismatch")

    def call(self, method, **params):
        conn = http.client.HTTPSConnection("api.telegram.org", timeout=32, context=ssl.create_default_context())
        try:
            conn.request("POST", f"/bot{self.token}/{method}", json.dumps(params),
                         {"Content-Type": "application/json"})
            res = conn.getresponse()
            if res.status != 200:
                raise RuntimeError(f"Telegram HTTP {res.status}")
            data = json.loads(res.read(2_000_000))
            if data.get("ok") is not True:
                raise RuntimeError("Unconfirmed Telegram request")
            return data["result"]
        finally:
            conn.close()

    def verify(self):
        me = self.call("getMe")
        if me["username"].lower() != self.name or not me["is_bot"]:
            raise ValueError("Unexpected Telegram bot")
        group = self.call("getChat", chat_id=self.chat)
        if str(group["id"]) != self.chat or group["type"] not in ("group", "supergroup"):
            raise ValueError("Unexpected Telegram chat")
        if self.call("getWebhookInfo")["url"]:
            raise ValueError("Telegram webhook in use")

    def send(self, text):
        msg = self.call("sendMessage", chat_id=self.chat, text=text)
        if str(msg["chat"]["id"]) != self.chat:
            raise ValueError("Unexpected recipient")
        print(f"ack message={int(msg['message_id'])}", flush=True)

    def document(self, rows, now, tcp):
        with tempfile.TemporaryDirectory() as temp, redirect_stderr(io.StringIO()):
            path = Path(temp) / "KEVILO-TCP-HTTPS.html"
            path.write_text(report(rows, now, tcp), encoding="utf-8")
            if not send_telegram_document(self.token, self.chat, path):
                raise RuntimeError("Report not confirmed")


def handle(bot, update, limits, now):
    msg = update.get("message") or {}
    sender = msg.get("from") or {}
    uid = str(sender.get("id"))
    if (str(msg.get("chat", {}).get("id")) != bot.chat or uid not in bot.users
            or sender.get("is_bot", True) or "sender_chat" in msg or "forward_origin" in msg
            or msg.get("date", 0) < max(bot.since, now - 120) or msg.get("date", 0) > now + 10):
        return
    name, sep, mention = msg.get("text", "").strip().lower().partition("@")
    if not name.startswith("/") or name[1:] not in COMMANDS or (sep and mention != bot.name):
        return
    recent = [t for t in limits.get((uid, name), []) if now - t < 60]
    if len(recent) >= 3:
        return
    limits[uid, name] = recent + [now]
    if name == "/ping":
        bot.send("KEVILO · Bot trên EC2 đang trả lời · " + when(now) + " (VN)")
    elif name == "/help":
        bot.send(HELP)
    elif name == "/scan":
        # One poller, one fixed target. Share a cooldown across all allowed senders.
        key = (bot.chat, name)
        last = limits.get(key, [])
        if last and now - last[0] < SCAN_INTERVAL:
            bot.send(f"Vừa đo theo yêu cầu. Thử lại sau {SCAN_INTERVAL - (now - last[0])} giây hoặc dùng /status.")
            return
        limits[key] = [now]
        try:
            results = measure_fixed_ports()
        except (RuntimeError, OSError, ValueError):
            bot.send("Chưa đo được 6 cổng. Dùng /status để xem kết quả định kỳ gần nhất.")
            return
        bot.send(direct_status(results, history(STATE), int(time.time())))
    elif name == "/health":
        code = health()
        bot.send("KEVILO · Kiểm tra trực tiếp\n" + when(time.time()) + " (VN)\n" + describe(code))
    else:
        rows, tcp = history(STATE), read_sample()
        if name == "/report" and (rows or tcp):
            bot.document(rows, now, tcp)
        else:
            bot.send(status(rows, now, tcp))
    print(f"answered {name}", flush=True)


def poll(bot, cursor):
    offset = read(cursor, 0)
    if type(offset) is not int or offset < 0:
        raise ValueError("Invalid Telegram cursor")
    limits = {}
    bot.verify()
    print("ChatOps ready", flush=True)
    delay = 2
    while True:
        try:
            updates = bot.call("getUpdates", offset=offset, limit=10, timeout=20)
            for u in updates:
                if u["update_id"] < offset:
                    continue
                # Do not execute an old command twice across a process restart.
                offset = u["update_id"] + 1
                save(cursor, offset)
                try:
                    handle(bot, u, limits, int(time.time()))
                except Exception as exc:
                    print(f"reply failed: {type(exc).__name__}", flush=True)
            delay = 2
        except Exception as exc:
            print(f"poll failed: {type(exc).__name__}", flush=True)
            time.sleep(delay)
            delay = min(delay * 2, 60)


def main():
    bot = Telegram(Path(os.environ["CREDENTIALS_DIRECTORY"]))
    mode, = sys.argv[1:]
    if mode == "monitor":
        observe(STATE, bot.send, bot.notice)
    elif mode == "chat":
        poll(bot, Path(os.environ["STATE_DIRECTORY"]) / "offset.json")
    elif mode == "verify":
        bot.verify()
        print("Telegram identity, group and polling mode verified")
    else:
        raise ValueError("Invalid role")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"KEVILO service failed: {type(exc).__name__}", flush=True)
        sys.exit(1)
