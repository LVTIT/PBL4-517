"""Offline checks for the read-only Telegram companion."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

from alerts import web24_telegram as relay


class TelegramStudyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.data = root / "study"
        self.data.mkdir()
        self.cursor = root / "cursor.json"
        self.send = Mock(return_value=True)
        (self.data / "study.json").write_text('{"start":0,"revision":"test"}')

    def slot(self, number, tcp="open", health="ok", code=0):
        path = self.data / f"slot-{number:03}.json"
        path.write_text(json.dumps(dict(slot=number, revision="test", finished=True,
                                        tcp=tcp, health=health, scanner_exit=code)))
        return path

    def tick(self, number, delay=20):
        relay.forward(self.data, self.cursor, number * relay.INTERVAL + delay, self.send)

    def test_start_latest_no_replay_and_recovery(self):
        self.slot(0, "closed")
        self.slot(1)
        self.slot(2)
        self.slot(3, health="certificate_error")
        self.slot(4, health="certificate_error")
        self.slot(5)
        before = {p: p.read_bytes() for p in self.data.iterdir()}
        self.tick(1)
        self.tick(1)
        self.tick(5)
        self.tick(5)
        self.assertEqual(self.send.call_count, 3)
        messages = [call.args[0] for call in self.send.call_args_list]
        self.assertIn("Đã bật", messages[0])
        self.assertIn("CERTIFICATE ERROR", messages[1])
        self.assertIn("phục hồi", messages[2])
        self.assertEqual(before, {p: p.read_bytes() for p in self.data.iterdir()})

    def test_missing_unfinished_and_invalid(self):
        self.tick(0)
        self.send.assert_not_called()
        self.tick(0, 140)
        self.assertIn("Thiếu lượt", self.send.call_args.args[0])
        self.slot(1).write_text("{}")
        self.tick(1, 140)
        self.assertIn("chưa hoàn tất", self.send.call_args.args[0])
        self.slot(2).write_text("{")
        self.tick(2, 140)
        self.assertIn("không hợp lệ", self.send.call_args.args[0])

    def test_tcp_error_uncertainty_and_closed_are_distinct(self):
        for i, (tcp, code, expected) in enumerate([
                ("filtered", 1, "chưa xác định"), ("closed", 0, "CLOSED"), (None, 2, "lỗi đo")]):
            self.slot(i, tcp, code=code)
            self.tick(i)
            self.assertIn(expected, self.send.call_args.args[0])

    def test_retry_preserves_unsent_change(self):
        self.slot(0, health="http_503")
        self.send.return_value = False
        with self.assertRaises(RuntimeError):
            self.tick(0)
        self.send.return_value = True
        self.slot(1)
        self.tick(1)
        self.assertEqual(self.send.call_args_list[0], self.send.call_args_list[1])
        self.assertIn("phục hồi", self.send.call_args.args[0])

    def test_timeout_after_receiver_processed_and_late_slot(self):
        received = []

        def accept(message):
            received.append(message)
            if len(received) == 1:
                raise TimeoutError("receipt lost")
            return True

        self.send = accept
        with self.assertRaises(TimeoutError):
            self.tick(0, 140)
        # A late healthy observation must not overwrite the pending incident.
        self.slot(0)
        self.slot(1)
        self.tick(1)
        self.assertEqual(len(received), 3)
        self.assertEqual(received[0], received[1])
        self.assertIn("Thiếu lượt", received[1])
        self.assertIn("phục hồi", received[2])
        rows = [json.loads(line) for line in Path(str(self.cursor) + ".audit.log")
                .read_text(encoding="utf-8").splitlines()]
        self.assertEqual([r["phase"] for r in rows],
                         ["sending", "unconfirmed", "sending", "ack", "sending", "ack"])
        self.assertEqual([r["attempt"] for r in rows], [1, 1, 2, 2, 1, 1])
        self.assertEqual(rows[0]["event_id"], rows[3]["event_id"])
        self.assertNotEqual(rows[0]["event_id"], rows[4]["event_id"])
        self.assertNotIn("pending", json.loads(self.cursor.read_bytes()))

    def test_end_once_and_reject_replaced_study(self):
        for slot in (relay.TOTAL - 2, relay.TOTAL - 1):
            self.slot(slot)
            self.tick(slot)
        self.tick(relay.TOTAL + 1)
        self.assertEqual(self.send.call_count, 2)
        self.assertIn("cuối lịch", self.send.call_args.args[0])
        (self.data / "study.json").write_text('{"start":0,"revision":"different"}')
        with self.assertRaises(ValueError):
            self.tick(relay.TOTAL + 2)

    def test_credential_and_data_stay_separate(self):
        self.slot(0)
        root = self.cursor.parent
        (root / "telegram").write_text('{"token":"sample","chat":"group"}')
        with patch.dict(os.environ, STATE_DIRECTORY=str(root), CREDENTIALS_DIRECTORY=str(root)), \
                patch.object(relay, "DATA", self.data), patch.object(relay.time, "time", return_value=20), \
                patch.object(relay, "send_telegram_alert", return_value=True) as sender:
            relay.main()
        self.assertEqual(sender.call_args.args[:2], ("sample", "group"))
        self.assertNotIn("sample", self.cursor.read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("systemd-analyze"), "requires systemd utilities")
    def test_units(self):
        folder = Path(__file__).resolve().parents[1] / "systemd"
        subprocess.run(["systemd-analyze", "verify", folder / "kevilo-web24-telegram.service",
                        folder / "kevilo-web24-telegram.timer"], check=True)
