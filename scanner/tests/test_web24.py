"""Synthetic/offline B12 checks, including the real scan-to-audit path."""
import json
import os
from pathlib import Path
import shutil
import ssl
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scanner.systemd import web24


class Web24Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.info = dict(start=300, revision="a" * 40, target=web24.HOST)
        env = patch.dict(os.environ, {}, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def test_init_next_boundary_and_no_overwrite(self):
        with patch("time.time", return_value=299), patch("subprocess.check_output", return_value="Nmap test"):
            web24.initialize(self.root, self.info["revision"])
            self.assertEqual(json.loads((self.root / "study.json").read_text())["start"], 300)
            with self.assertRaises(FileExistsError):
                web24.initialize(self.root, "b" * 40)

    @patch("scanner.scan.notify_scan_event")
    @patch("scanner.scan.grab_banner")
    @patch("scanner.scan.scan_tcp_ports", side_effect=[{443: "open"}, {443: "filtered"}, RuntimeError("offline")])
    @patch("scanner.systemd.web24.health", return_value="ok")
    def test_scanner_failure_uncertainty_and_boot_change(self, health, tcp, banner, notify):
        for at, boot, status in [(300, "a", 0), (600, "b", 1), (1200, "b", 2)]:
            self.assertEqual(web24.run(self.root, self.info, at, boot), status)
        for call in tcp.call_args_list:
            self.assertEqual(call.args[:2], (web24.HOST, [443]))
        banner.assert_not_called()
        notify.assert_not_called()
        web24.run(self.root, self.info, 1201, "b")
        web24.run(self.root, self.info, 299, "a")
        web24.run(self.root, self.info, 300 + 290 * 300, "b")
        self.assertEqual(health.call_count, 3)
        result = web24.summarize(self.root, self.info, 1205)
        self.assertEqual(result["missing_slots"], [2])
        self.assertEqual(result["completed"], 3)
        self.assertEqual([result[k] for k in ("conclusive", "uncertain", "failed")], [1, 1, 1])
        self.assertEqual(result["events"], {"INITIAL_SCAN": 1, "SCAN_UNCERTAIN": 1})
        self.assertEqual(len(result["first_observation_per_boot_utc_including_extra"]), 2)
        self.assertGreater(result["audit_bytes"], 0)
        self.assertGreater(result["state_bytes"], 0)
        self.assertFalse(result["observations_span_24h"])
        self.assertIsNone(result["alert_latency_seconds"])

    def test_interruption_and_revision_mismatch(self):
        with patch("scanner.scan.main", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            web24.run(self.root, self.info, 300, "x")
        result = web24.summarize(self.root, self.info, 601)
        self.assertEqual(result["unfinished_slots"], [0])
        self.assertEqual(result["missing_slots"], [1])
        self.assertEqual(result["completed"], 0)
        with self.assertRaises(ValueError):
            web24.summarize(self.root, dict(self.info, revision="other"), 601)

    def test_24h_boundary_does_not_inflate_count(self):
        for slot in range(290):
            at = 300 + 300 * slot
            row = dict(slot=slot, revision=self.info["revision"], started=at, finished=at+1,
                       boot_id="a", scanner_exit=0, tcp="open", health="ok")
            (self.root / f"slot-{slot:03}.json").write_text(json.dumps(row))
        result = web24.summarize(self.root, self.info, 90000)
        self.assertEqual(result["expected_24h"], 288)
        self.assertEqual(result["completed"], 288)
        self.assertEqual(result["extra_completed"], 2)
        self.assertEqual(result["missing_slots"], [])
        self.assertTrue(result["observations_span_24h"])
        self.assertEqual(result["https_health"], {"ok": 288})

    @patch("http.client.HTTPSConnection")
    def test_health_validates_certificate_status_and_body_without_redirects(self, connect):
        client = connect.return_value
        response = client.getresponse.return_value
        for status, body, expected in [
            (200, b'{"data":{"status":"ok","database":"connected"}}', "ok"),
            (200, b'{"data":{"status":"ok"}}', "unexpected_body"),
            (200, b"invalid", "invalid_json"), (302, b"", "http_302"), (503, b"", "http_503"),
        ]:
            response.status = status
            response.read.return_value = body
            self.assertEqual(web24.health(), expected)
        client.request.side_effect = ssl.SSLCertVerificationError()
        self.assertEqual(web24.health(), "certificate_error")
        self.assertTrue(connect.call_args.kwargs["context"].check_hostname)
        client.request.assert_called_with("GET", "/api/health")
        self.assertEqual(client.request.call_count, 6)

    @unittest.skipUnless(shutil.which("systemd-analyze"), "requires Linux systemd utilities")
    def test_systemd_units(self):
        folder = Path(web24.__file__).parent
        subprocess.run(["bash", "-n", folder / "install-web24.sh"], check=True)
        subprocess.run(["systemd-analyze", "verify", folder / "kevilo-web24.service",
                        folder / "kevilo-web24.timer"], check=True)
