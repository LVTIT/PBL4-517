"""Live-monitor regression tests with simulated web and bot I/O."""
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import Mock, patch

from alerts import kevilo_chat as chat
from alerts import kevilo_tcp as tcp
from alerts import kevilo_watch as watch


class HealthTests(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "history.json"
        self.send = Mock()
        self.bot = Mock(chat="-500", users={"111"}, since=100)
        self.bot.name = "testbot"
        self.limits = {}
        self.audit = self.path.with_name("audit.jsonl")
        self.snapshot = self.path.with_name("latest.json")
        self.enterContext(patch.object(tcp, "SNAPSHOT", self.snapshot))
        self.enterContext(patch.object(chat, "STATE", self.path))
        self.record = dict(phase="committed", target=tcp.HOST, target_ip=tcp.HOST, scanner="nmap",
                           exit_status=1, detected_at="1970-01-01T00:03:10+00:00",
                           event="NO_CHANGE", pending_alerts=0, private_data="DO_NOT_SHARE",
                           results={port: "open" if port in ("80", "443") else "filtered" for port in tcp.PORTS})

    def publish(self, **fields):
        self.audit.write_text(json.dumps({**self.record, **fields}) + "\n", encoding="utf-8")
        tcp.publish(self.audit, self.snapshot)

    def command(self, text, user=111, group=-500, date=200, **fields):
        msg = {"from": {"id": user, "is_bot": False}, "chat": {"id": group},
               "text": text, "date": date, **fields}
        chat.handle(self.bot, {"message": msg}, self.limits, 200)

    @patch("alerts.kevilo_watch.health", side_effect=["ok", "ok", "http_503", "http_503", "ok"])
    def test_transitions(self, mock_health):
        for _ in range(5):
            watch.observe(self.path, self.send, first_notice=True)
        self.assertEqual(self.send.call_count, 3)
        for expected, call in zip(("Đã bật", "Cảnh báo", "phục hồi"), self.send.call_args_list):
            self.assertIn(expected, call.args[0])
        self.assertEqual(len(watch.read(self.path, {})["rows"]), 5)

    @patch("alerts.kevilo_watch.health", return_value="ok")
    def test_retry_does_not_erase_history(self, mock_health):
        self.send.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            watch.observe(self.path, self.send, first_notice=True)
        self.send.side_effect = None
        watch.observe(self.path, self.send)
        self.assertEqual(self.send.call_args_list[0], self.send.call_args_list[1])
        self.assertFalse(watch.read(self.path, {})["pending"])

    @patch("alerts.kevilo_watch.health", return_value="ok")
    def test_rolling_window_past_study_limit(self, mock_health):
        watch.save(self.path, {"rows": [[i, "ok"] for i in range(288)], "pending": []})
        for _ in range(4):
            watch.observe(self.path, self.send)
        rows = watch.read(self.path, {})["rows"]
        self.assertEqual((len(rows), rows[0][0]), (288, 4))
        self.send.assert_not_called()

    @patch("alerts.kevilo_chat.health", return_value="ok")
    def test_policy_and_live_check(self, mock_health):
        self.command("/health", user=99)
        self.command("/health", group=-501)
        self.command("/health", date=99)
        self.command("/health", sender_chat={"id": -500})
        self.command("/health", forward_origin={"type": "user"})
        for text in ("/health arg", "/health@other", "/scan 443", "/unknown"):
            self.command(text)
        self.bot.send.assert_not_called()
        mock_health.assert_not_called()
        for _ in range(4):
            self.command("/health@TestBot")
        self.assertEqual(mock_health.call_count, 3)
        self.assertEqual(self.bot.send.call_count, 3)
        self.assertFalse(self.path.exists())

    @patch("alerts.kevilo_tcp.allowed_targets", return_value={tcp.HOST})
    @patch("alerts.kevilo_tcp.scan_tcp_ports")
    def test_direct_scan_fixed_scope_and_cooldown(self, scan, targets):
        scan.return_value = {int(k): v for k, v in self.record["results"].items()}
        self.publish()
        watch.save(self.path, {"rows": [[197, "ok"]]})
        files = [self.audit, self.snapshot, self.path]
        before = [p.read_bytes() for p in files]
        self.command("/scan@TestBot")
        scan.assert_called_once_with(tcp.HOST, [22, 80, 443, 3000, 5432, 8080], timeout=1.0)
        reply = self.bot.send.call_args.args[0]
        for text in ("Đo theo yêu cầu", "80, 443", "FILTERED", "22, 3000, 5432, 8080", "HTTPS 200"):
            self.assertIn(text, reply)
        self.bot.users.add("222")
        self.command("/scan", user=222)
        self.assertIn("30 giây", self.bot.send.call_args.args[0])
        scan.assert_called_once()
        self.limits[(self.bot.chat, "/scan")] = [170]
        self.command("/scan")
        self.assertEqual(scan.call_count, 2)
        self.assertEqual(before, [p.read_bytes() for p in files])

    @patch("alerts.kevilo_tcp.scan_tcp_ports")
    def test_direct_scan_rejects_overrides_and_denied_requests(self, scan):
        for name in ("/scan 443", "/scan 127.0.0.1", "/scan@other", "/scan@TestBot 22", "/scan\n80"):
            self.command(name)
        self.command("/scan", user=99)
        self.command("/scan", group=-501)
        self.command("/scan", date=99)
        self.command("/scan", forward_origin={})
        self.bot.send.assert_not_called()
        with patch.object(tcp, "allowed_targets", return_value={"127.0.0.1"}):
            self.command("/scan")
        scan.assert_not_called()
        self.assertIn("Chưa đo được", self.bot.send.call_args.args[0])

    @patch("alerts.kevilo_tcp.allowed_targets", return_value={tcp.HOST})
    @patch("alerts.kevilo_tcp.scan_tcp_ports", side_effect=[RuntimeError("PRIVATE"), {80: "open"}])
    def test_direct_failure_never_claims_a_cached_result(self, scan, targets):
        self.publish()
        for _ in range(2):
            self.limits.clear()
            self.command("/scan")
            reply = self.bot.send.call_args.args[0]
            self.assertIn("Chưa đo được", reply)
            self.assertNotIn("PRIVATE", reply)
            self.assertNotIn("OPEN", reply)

    def test_queries_read_only(self):
        with patch.object(chat, "STATE", self.path):
            self.command("/help")
            self.command("/ping")
            self.command("/report")
            self.assertIn("Chưa có", self.bot.send.call_args.args[0])
            watch.save(self.path, {"rows": [[197, "ok"]], "pending": []})
            snapshot = self.path.read_bytes()
            self.command("/status")
            self.assertIn("connected", self.bot.send.call_args.args[0])
            self.command("/report")
            self.bot.document.assert_called_once_with([[197, "ok"]], 200, None)
            self.assertEqual(snapshot, self.path.read_bytes())
        self.assertIn("đã cũ", watch.status([[1, "ok"]], 800))
        self.assertIn("&lt;a&gt;", watch.report([[1, "<a>"]], 1))

    def test_combined_commands(self):
        self.publish()
        self.assertNotIn("DO_NOT_SHARE", self.snapshot.read_text())
        rows = [[160, "http_503"], [197, "ok"]]
        watch.save(self.path, {"rows": rows})
        before = self.snapshot.read_bytes()
        self.command("/status@TestBot")
        text = self.bot.send.call_args.args[0]
        for part in ("80, 443", "22, 3000, 5432, 8080", "FILTERED", "07:03:10", "07:03:17", "connected"):
            self.assertIn(part, text)
        self.command("/report")
        self.bot.document.assert_called_once_with(rows, 200, tcp.read_sample())
        with patch.object(chat, "send_telegram_document") as send:
            def capture(token, group, path):
                self.assertEqual(path.name, "KEVILO-TCP-HTTPS.html")
                html = path.read_text(encoding="utf-8")
                self.assertEqual(html.count('scope="row"'), 6)
                for label in ("1/2 lượt đạt", "http_503", "HTTPS 200", "5432", "07:03:10", "07:03:17"):
                    self.assertIn(label, html)
                return True
            send.side_effect = capture
            chat.Telegram.document(self.bot, *self.bot.document.call_args.args)
            send.assert_called_once()
        self.assertEqual(before, self.snapshot.read_bytes())

    def test_bad_or_incomplete_latest_result_never_exposes_previous_success(self):
        for fields in (dict(target_ip="127.0.0.1"), dict(phase="intent"), dict(phase="failed"),
                       dict(phase="partial"), dict(results={"80": "open"}), dict(exit_status=2),
                       dict(results={**self.record["results"], "22": "<b>"})):
            self.publish()
            self.assertIsNotNone(tcp.read_sample())
            self.publish(**fields)
            self.assertIsNone(tcp.read_sample())
        self.snapshot.write_text("{")
        watch.save(self.path, {"rows": [[197, "ok"]]})
        self.command("/status")
        text = self.bot.send.call_args.args[0]
        self.assertIn("Chưa có lượt đo hợp lệ", text)
        self.assertIn("HTTPS 200", text)

    def test_https_unavailable_still_reports_tcp_and_ages_independently(self):
        self.publish(results={**self.record["results"], "3000": "closed"}, pending_alerts=1)
        self.path.write_text("{")
        self.command("/report")
        html = watch.report(*self.bot.document.call_args.args)
        self.assertIn("CLOSED", html)
        self.assertIn("1 tin chờ", html)
        self.assertIn("HTTPS · Chưa có", html)
        text = watch.status([[395, "ok"]], 400, tcp.read_sample())
        self.assertIn("TCP đã cũ", text)
        self.assertNotIn("Dữ liệu đã cũ", text)
        self.assertIn("TCP đã cũ", watch.status([], 100, tcp.read_sample()))

    @patch("alerts.kevilo_chat.read_sample")
    def test_access_controls_before_read(self, read):
        for name in ("/status", "/report"):
            self.command(name, user=112)
            self.command(name, group=1)
            self.command(name + " 443")
            self.command(name, forward_origin={})
        read.assert_not_called()
        self.bot.send.assert_not_called()
        self.bot.document.assert_not_called()

    def test_bad_credentials_fail_closed(self):
        self.path.with_name("telegram").write_text(json.dumps({"token": "5:fake", "chat": "-20"}))
        self.path.with_name("policy").write_text(json.dumps(
            dict(users=["1"], name="testbot", since=1, chat="-50", bot_id=5)))
        with self.assertRaises(ValueError):
            chat.Telegram(self.path.parent)
