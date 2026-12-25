"""Issue #85 checks: per-port history, DNS identity, durability, alerts and ChatOps.

All DNS, Nmap, filesystem failures and alert delivery are simulated; no test
contacts the network or sends a real message.
"""
import contextlib
import errno
import io
import json
import os
from pathlib import Path
import socket
import tempfile
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from alerts import bot_listener, notifier
from scanner import config, reporter, scan
from scanner.risk_matrix import assess_port
from scanner.scan import evaluate_diff_and_notify, main
from scanner.state_store import (load_state, restore_state, save_state, state_lock,
                                 write_audit)


def scan_xml(port: int, state: str) -> bytes:
    return (
        f'<nmaprun><host><address addr="127.0.0.1" addrtype="ipv4"/>'
        f'<ports><port protocol="tcp" portid="{port}"><state state="{state}"/></port></ports>'
        f'</host><runstats><finished exit="success"/></runstats></nmaprun>'
    ).encode()


class PortHistoryTests(unittest.TestCase):
    """A4: last observed vs last confirmed, stale transitions and not_measured."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.state = self.root / "state.json"
        env = patch.dict(os.environ, {
            "SCANNER_STALE_UNCERTAIN_RUNS": "3",
            "SCANNER_STALE_HOURS": "24",
            "PBL517_REPORTS_DIR": str(self.root / "reports"),
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def observe(self, results, now):
        with patch("scanner.scan.time.time", return_value=now):
            return evaluate_diff_and_notify(
                "127.0.0.1", results, 0.1, self.state, {}, no_alert=True,
            )

    def test_status_separates_open_filtered_and_missing(self):
        self.observe({80: "open", 81: "open", 82: "open"}, 10)
        self.observe({80: "filtered", 82: "open"}, 20)
        text = bot_listener._format_status(load_state(self.state))
        self.assertNotIn("80/tcp", text)
        self.assertNotIn("81/tcp", text)
        self.assertIn("82/tcp", text)
        self.assertIn("Không đo lần này: `81`", text)

    def test_subset_does_not_recover_unmeasured_ports(self):
        self.observe({80: "filtered", 81: "filtered"}, 10)
        for now, ports in enumerate(({443: "closed"}, {80: "open"}, {443: "closed"}), 11):
            self.assertNotIn("SCAN_RECOVERED", [e.event_type for e in self.observe(ports, now).events])
        self.assertIn("SCAN_RECOVERED", [e.event_type for e in self.observe({81: "closed"}, 20).events])

    def test_failed_cycle_preserves_counter_but_missing_port_resets_it(self):
        self.observe({80: "open"}, 1000)
        for now in (1300, 1600):
            self.observe({80: "filtered"}, now)
        previous = self.state.read_bytes()
        with patch.object(scan, "scan_tcp_ports", side_effect=RuntimeError("lab failure")):
            self.assertEqual(main(["127.0.0.1", "--ports", "80", "--state-file",
                                   str(self.state), "--no-alert"]), 2)
        self.assertEqual(previous, self.state.read_bytes())
        self.assertEqual(self.observe({80: "filtered"}, 2200).event_type, "PORT_CONFIRMATION_STALE")
        self.observe({80: "open"}, 2500)
        for now in (2800, 3100):
            self.observe({80: "filtered"}, now)
        self.observe({81: "closed"}, 3400)
        self.observe({80: "filtered"}, 3700)
        item = load_state(self.state)["127.0.0.1"]["port_states"]["80"]
        self.assertEqual(item["consecutive_uncertain"], 1)
        self.assertFalse(item["stale"])

    def test_stale_after_three_uncertain_runs_alerts_once_then_recovers(self):
        self.observe({80: "open"}, 1000)
        self.assertEqual(self.observe({80: "filtered"}, 1010).event_type, "SCAN_UNCERTAIN")
        self.assertEqual(self.observe({80: "filtered"}, 1020).event_type, "NO_CHANGE")
        stale = self.observe({80: "filtered"}, 1030)
        self.assertEqual([event.event_type for event in stale.events], ["PORT_CONFIRMATION_STALE"])
        item = load_state(self.state)["127.0.0.1"]["port_states"]["80"]
        self.assertEqual(
            (item["last_observed_state"], item["last_confirmed_state"], item["stale"]),
            ("filtered", "open", True),
        )
        again = self.observe({80: "filtered"}, 1040)
        self.assertEqual(again.event_type, "NO_CHANGE")
        self.assertEqual(again.events, ())
        recovered = self.observe({80: "open"}, 1050)
        self.assertEqual(recovered.event_type, "SCAN_RECOVERED")
        item = load_state(self.state)["127.0.0.1"]["port_states"]["80"]
        self.assertEqual((item["last_observed_state"], item["stale"]), ("open", False))
        self.assertEqual(load_state(self.state)["127.0.0.1"]["baseline_open_ports"], [80])

    def test_stale_after_24h_confirmation_age(self):
        with patch.dict(os.environ, {"SCANNER_STALE_UNCERTAIN_RUNS": "99"}):
            self.observe({80: "open"}, 0)
            result = self.observe({80: "filtered"}, 86401)
        self.assertIn("PORT_CONFIRMATION_STALE", [event.event_type for event in result.events])
        item = load_state(self.state)["127.0.0.1"]["port_states"]["80"]
        self.assertTrue(item["stale"])
        self.assertEqual(item["last_confirmed_state"], "open")

    def test_filtered_then_closed_and_filtered_then_open_sequences(self):
        self.observe({80: "open"}, 1000)
        self.assertEqual(self.observe({80: "filtered"}, 1010).event_type, "SCAN_UNCERTAIN")
        self.assertEqual(self.observe({80: "filtered"}, 1020).event_type, "NO_CHANGE")
        closed = self.observe({80: "closed"}, 1030)
        self.assertEqual(closed.event_type, "PORT_CLOSED")
        self.assertEqual(load_state(self.state)["127.0.0.1"]["baseline_open_ports"], [])
        item = load_state(self.state)["127.0.0.1"]["port_states"]["80"]
        self.assertEqual((item["last_observed_state"], item["last_confirmed_state"], item["stale"]),
                         ("closed", "closed", False))

        self.observe({80: "open"}, 2000)
        self.assertEqual(self.observe({80: "filtered"}, 2010).event_type, "SCAN_UNCERTAIN")
        recovered = self.observe({80: "open"}, 2020)
        self.assertEqual(recovered.event_type, "SCAN_RECOVERED")
        self.assertEqual(load_state(self.state)["127.0.0.1"]["baseline_open_ports"], [80])

    def test_missing_port_is_not_measured_not_closed(self):
        self.observe({80: "open", 443: "open"}, 1000)
        result = self.observe({80: "open"}, 1010)
        self.assertEqual(result.events, ())
        record = load_state(self.state)["127.0.0.1"]
        self.assertEqual(record["baseline_open_ports"], [80, 443])
        item = record["port_states"]["443"]
        self.assertEqual(
            (item["last_observed_state"], item["last_confirmed_state"]),
            ("not_measured", "open"),
        )
        with patch.object(reporter, "REPORTS_DIR", self.root / "reports"):
            html = reporter.generate_html_report(
                "127.0.0.1", "127.0.0.1", {80: "open"}, {}, 0.1,
                scan_result=result,
            ).read_text(encoding="utf-8")
        self.assertIn("Không đo trong lần này", html)
        self.assertIn("443/tcp", html)
        self.assertNotIn("Vừa xác nhận đóng", html)

    def test_filtered_port_is_not_displayed_as_open_or_silently_dropped(self):
        self.observe({80: "open"}, 1000)
        result = self.observe({80: "filtered"}, 90000)
        with patch.object(reporter, "REPORTS_DIR", self.root / "reports"):
            html = reporter.generate_html_report(
                "127.0.0.1", "127.0.0.1", {80: "filtered"}, {}, 0.1,
                scan_result=result,
            ).read_text(encoding="utf-8")
        self.assertIn("Chưa xác định", html)
        self.assertIn("Xác nhận gần nhất: OPEN", html)
        self.assertIn("xác nhận đã cũ", html)
        self.assertNotIn("Đã mở từ trước", html)


class TargetResolutionTests(unittest.TestCase):
    """A5: fail-closed IPv4 resolution, allowlist and baseline identity."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.state = self.root / "state.json"
        self.reports = self.root / "reports"

    def env(self, allowed="127.0.0.1"):
        values = {
            "SCANNER_ALLOWED_TARGETS": allowed,
            "PBL517_REPORTS_DIR": str(self.reports),
            "TELEGRAM_BOT_TOKEN": "",
            "DISCORD_WEBHOOK_URL": "",
        }
        return patch.dict(os.environ, values, clear=True)

    def run_main(self, host, resolved, *, returncode=0, ports="80", extra=(), allowed="127.0.0.1"):
        addresses = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (resolved, 0))] if resolved else []
        with self.env(allowed), \
             patch("scanner.scan.socket.getaddrinfo", return_value=addresses), \
             patch("scanner.scan.scan_tcp_ports", return_value={80: "open"}) as tcp:
            code = main([host, "--ports", ports, "--state-file", str(self.state),
                         "--no-alert", "--no-banner", *extra])
        return code, tcp

    def audit_rows(self):
        path = Path(str(self.state) + ".audit.log")
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def test_dns_failure_multiple_addresses_and_out_of_scope_preserve_state(self):
        self.state.write_text(json.dumps({"127.0.0.1": {"baseline_open_ports": [80]}}), encoding="utf-8")
        before = self.state.read_bytes()
        with self.env(), patch("scanner.scan.socket.getaddrinfo",
                               side_effect=socket.gaierror("simulated")):
            self.assertEqual(main(["owned.invalid", "--ports", "80", "--state-file", str(self.state),
                                   "--no-alert", "--no-banner"]), 2)
        self.assertEqual(self.state.read_bytes(), before)
        self.assertEqual(
            (self.audit_rows()[-1]["event"], self.audit_rows()[-1]["exit_status"]),
            ("DNS_FAILED", 2),
        )

        two = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 0)),
               (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.2", 0))]
        with self.env(), patch("scanner.scan.socket.getaddrinfo", return_value=two):
            self.assertEqual(main(["owned.invalid", "--ports", "80", "--state-file", str(self.state),
                                   "--no-alert", "--no-banner"]), 2)
        self.assertEqual(self.audit_rows()[-1]["event"], "TARGET_MULTIPLE_ADDRESSES")

        code, tcp = self.run_main("outside.invalid", "192.0.2.10")
        self.assertEqual(code, 2)
        tcp.assert_not_called()
        self.assertEqual(self.audit_rows()[-1]["event"], "TARGET_OUT_OF_SCOPE")
        code, tcp = self.run_main("192.0.2.10", "192.0.2.10")
        self.assertEqual(code, 2)
        self.assertEqual(self.audit_rows()[-1]["event"], "TARGET_OUT_OF_SCOPE")
        self.assertEqual(self.state.read_bytes(), before)

    def test_dns_empty_answer_is_dns_failed(self):
        with self.env(), patch("scanner.scan.socket.getaddrinfo", return_value=[]):
            self.assertEqual(main(["empty.invalid", "--ports", "80", "--state-file", str(self.state),
                                   "--no-alert", "--no-banner"]), 2)
        self.assertEqual(self.audit_rows()[-1]["event"], "DNS_FAILED")

    def test_dns_identity_change_requires_explicit_reset_baseline(self):
        allowed = "127.0.0.1,127.0.0.2"
        with self.env(allowed):
            code, _ = self.run_main("owned.invalid", "127.0.0.1", allowed=allowed)
            self.assertEqual(code, 0)
            state = load_state(self.state)
            self.assertEqual(list(state), ["owned.invalid@127.0.0.1"])
            self.assertEqual(state["owned.invalid@127.0.0.1"]["baseline_open_ports"], [80])
            before = self.state.read_bytes()

            code, tcp = self.run_main("owned.invalid", "127.0.0.2", allowed=allowed)
            self.assertEqual(code, 2)
            tcp.assert_not_called()
            self.assertEqual(self.state.read_bytes(), before)
            self.assertEqual(self.audit_rows()[-1]["event"], "TARGET_IDENTITY_CHANGED")

            code, _ = self.run_main("owned.invalid", "127.0.0.2", extra=("--reset-baseline",),
                                    allowed=allowed)
            self.assertEqual(code, 0)
            state = load_state(self.state)
            self.assertEqual(list(state), ["owned.invalid@127.0.0.2"])
            self.assertEqual(state["owned.invalid@127.0.0.2"]["baseline_open_ports"], [80])

    def test_dns_case_and_root_dot_do_not_create_new_baselines(self):
        allowed = "127.0.0.1,127.0.0.2"
        self.assertEqual(self.run_main("Owned.invalid.", "127.0.0.1", allowed=allowed)[0], 0)
        self.assertEqual(list(load_state(self.state)), ["owned.invalid@127.0.0.1"])
        code, tcp = self.run_main("OWNED.INVALID", "127.0.0.2", allowed=allowed)
        self.assertEqual(code, 2)
        tcp.assert_not_called()
        self.assertEqual(self.audit_rows()[-1]["event"], "TARGET_IDENTITY_CHANGED")

    def test_chatops_accepts_only_allowlisted_ipv4_literals(self):
        with self.env("127.0.0.1"):
            self.assertEqual(bot_listener._scan_target("127.0.0.1"), "127.0.0.1")
            for bad in ("localhost", "127.0.0.1.example", "::1", "127.1", "192.0.2.1", "127.0.0.0/8"):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    bot_listener._scan_target(bad)


class DurabilityTests(unittest.TestCase):
    """A6/B14: backup/restore, disk-full safety, bounded snapshots and audit."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_last_known_good_backup_restores_and_corrupt_backup_is_rejected(self):
        state = self.root / "state.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80, 443]}})
        backup = Path(str(state) + ".bak")
        self.assertTrue(backup.is_file())
        self.assertEqual(load_state(state)["127.0.0.1"]["baseline_open_ports"], [80, 443])
        self.assertEqual(restore_state(state)["127.0.0.1"]["baseline_open_ports"], [80])
        self.assertEqual(load_state(state)["127.0.0.1"]["baseline_open_ports"], [80])
        backup.write_text("{broken", encoding="utf-8")
        before = state.read_bytes()
        with self.assertRaises(ValueError):
            restore_state(state)
        self.assertEqual(state.read_bytes(), before)

    def test_disk_full_while_saving_preserves_state_and_backup(self):
        state = self.root / "state.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80, 443]}})
        before = state.read_bytes()
        backup_before = Path(str(state) + ".bak").read_bytes()
        with patch("scanner.state_store.os.fsync", side_effect=OSError(errno.ENOSPC, "No space left")):
            with self.assertRaises(OSError):
                save_state(state, {"127.0.0.1": {"baseline_open_ports": [22]}})
        self.assertEqual(state.read_bytes(), before)
        self.assertEqual(Path(str(state) + ".bak").read_bytes(), backup_before)
        self.assertEqual([p.name for p in self.root.iterdir() if p.name.startswith("tmp")], [])

    def test_state_save_failure_after_intent_audit_leaves_baseline_and_records_failure(self):
        state = self.root / "state.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        before = state.read_bytes()
        with patch("scanner.state_store.os.replace", side_effect=OSError(errno.ENOSPC, "disk full")), \
             patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root / "reports")}, clear=True), \
             patch("scanner.scan.scan_tcp_ports", return_value={80: "closed"}), \
             patch("scanner.scan.generate_html_report", return_value=self.root / "reports/latest.html"):
            result = main(["127.0.0.1", "--ports", "80", "--state-file", str(state),
                           "--no-alert", "--no-banner"])
        self.assertEqual(result, 2)
        self.assertEqual(state.read_bytes(), before)
        rows = [json.loads(line) for line in Path(str(state) + ".audit.log").read_text(
            encoding="utf-8").splitlines()]
        self.assertEqual([row["phase"] for row in rows], ["intent", "failed"])
        self.assertEqual(rows[-1]["event"], "SCAN_FAILED")
        self.assertNotIn("committed", [row["phase"] for row in rows])

    def test_report_failure_preserves_baseline_and_change_for_retry(self):
        path = self.root / "state.json"
        save_state(path, {"127.0.0.1": {"baseline_open_ports": [80]}})
        before = path.read_bytes()
        args = ["127.0.0.1", "--ports", "80", "--state-file", str(path), "--no-banner"]
        with patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root)}, clear=True), \
             patch.object(scan, "scan_tcp_ports", return_value={80: "closed"}), \
             patch.object(scan, "configured_alert_channels", return_value=["telegram"]), \
             patch.object(scan, "notify_scan_event", return_value={"telegram": True}) as send:
            with patch.object(scan, "generate_html_report", side_effect=OSError(errno.ENOSPC, "full")):
                self.assertEqual(main(args), 2)
            self.assertEqual(path.read_bytes(), before)
            send.assert_not_called()
            self.assertEqual(main(args), 0)
            self.assertEqual(send.call_args.kwargs["event_type"], "PORT_CLOSED")

    def test_late_audit_failure_identifies_published_state(self):
        path = self.root / "state.json"
        def audit(*args, **fields):
            if fields["phase"] == "committed":
                raise OSError(errno.ENOSPC, "full")
            write_audit(*args, **fields)
        with patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root)}, clear=True), \
             patch.object(scan, "scan_tcp_ports", return_value={80: "closed"}), \
             patch.object(scan, "write_audit", side_effect=audit):
            self.assertEqual(main(["127.0.0.1", "--ports", "80", "--state-file", str(path), "--no-alert"]), 2)
        saved = load_state(path)["127.0.0.1"]
        row = json.loads(Path(str(path)+".audit.log").read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual(row["phase"], "partial")
        self.assertEqual(row["scan_id"], saved["last_scan_id"])
        self.assertEqual(row["events"], saved["last_events"])

    def test_restore_backup_cli_restores_previous_state(self):
        state = self.root / "state.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80, 443]}})
        with patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root / "reports")}, clear=True):
            code = main(["127.0.0.1", "--state-file", str(state), "--restore-backup"])
        self.assertEqual(code, 0)
        self.assertEqual(load_state(state)["127.0.0.1"]["baseline_open_ports"], [80])
        self.assertTrue(Path(str(state) + ".before-restore.bak").is_file())

    def test_locked_state_rejects_second_scanner_without_changing_baseline(self):
        state = self.root / "state.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        before = state.read_bytes()
        with patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root / "reports")}, clear=True), \
             patch("scanner.scan.scan_tcp_ports", return_value={80: "closed"}) as tcp:
            with state_lock(state):
                code = main(["127.0.0.1", "--ports", "80", "--state-file", str(state),
                             "--no-alert", "--no-banner"])
        self.assertEqual(code, 2)
        tcp.assert_not_called()
        self.assertEqual(state.read_bytes(), before)

    def test_corrupt_state_via_cli_fails_visibly_and_is_not_overwritten(self):
        state = self.root / "state.json"
        state.write_text("{broken", encoding="utf-8")
        before = state.read_bytes()
        with patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root / "reports")}, clear=True), \
             patch("scanner.scan.scan_tcp_ports") as tcp:
            code = main(["127.0.0.1", "--ports", "80", "--state-file", str(state),
                         "--no-banner"])
        self.assertEqual(code, 2)
        tcp.assert_not_called()
        self.assertEqual(state.read_bytes(), before)
        self.assertIn("restore its backup", (self.root / "reports/latest.md").read_text(encoding="utf-8"))
        rows = [json.loads(line) for line in Path(str(state) + ".audit.log").read_text(
            encoding="utf-8").splitlines()]
        self.assertEqual((rows[-1]["phase"], rows[-1]["event"]), ("failed", "SCAN_FAILED"))

    def test_disk_full_while_auditing_fails_scan_and_leaves_baseline(self):
        state = self.root / "state.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        before = state.read_bytes()
        with patch("scanner.state_store._StrictRotatingFileHandler._open",
                   side_effect=OSError(errno.ENOSPC, "No space left")), \
             patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root / "reports")}, clear=True), \
             patch("scanner.scan.scan_tcp_ports", return_value={80: "open"}):
            result = main(["127.0.0.1", "--ports", "80", "--state-file", str(state),
                           "--no-alert", "--no-banner"])
        self.assertEqual(result, 2)
        self.assertEqual(state.read_bytes(), before)
        with patch("scanner.state_store._StrictRotatingFileHandler._open",
                   side_effect=OSError(errno.ENOSPC, "No space left")):
            with self.assertRaises(OSError):
                write_audit(state, event="TEST")

    def test_frozen_wall_clock_does_not_overwrite_snapshots(self):
        reports = self.root / "reports"
        moment = reporter.datetime.datetime.now(reporter.datetime.timezone.utc)
        names = []
        with patch.object(reporter, "REPORTS_DIR", reports), patch.object(reporter, "datetime") as clock:
            clock.datetime.now.return_value = moment
            for _ in range(13):
                meta = {}
                reporter.generate_html_report("localhost", "127.0.0.1", {80: "open"}, {}, 0.1,
                                              archive_snapshot=True, metadata=meta)
                names.append(Path(meta["snapshot"]))
        self.assertEqual(len(set(names)), 13)
        self.assertEqual(set(reports.glob("audit_*.html")), set(names[-10:]))

    def test_snapshot_retention_keeps_twelve_to_ten_and_scan_audit_names_path(self):
        reports = self.root / "reports"
        with patch.object(reporter, "REPORTS_DIR", reports):
            for _ in range(12):
                metadata = {}
                reporter.generate_html_report(
                    "127.0.0.1", "127.0.0.1", {80: "open"}, {}, 0.1,
                    archive_snapshot=True, metadata=metadata,
                )
                self.assertTrue(Path(metadata["snapshot"]).is_file())
            self.assertEqual(len(list(reports.glob("audit_*.html"))), 10)
            metadata = {}
            reporter.generate_html_report(
                "127.0.0.1", "127.0.0.1", {80: "open"}, {}, 0.1,
                archive_snapshot=True, metadata=metadata,
            )
            self.assertEqual(len(metadata["pruned_snapshots"]), 1)
            self.assertNotIn(metadata["pruned_snapshots"][0], {path.name for path in reports.glob("audit_*.html")})
            self.assertFalse((reports / metadata["pruned_snapshots"][0]).exists())
            self.assertTrue(Path(metadata["snapshot"]).is_file())

        state = self.root / "scanstate.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        with patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(reports)}, clear=True), \
             patch("scanner.scan.scan_tcp_ports", return_value={80: "open", 8080: "open"}):
            self.assertEqual(main(["127.0.0.1", "--ports", "80,8080", "--state-file", str(state),
                                   "--no-alert", "--no-banner"]), 0)
        row = [json.loads(line) for line in Path(str(state) + ".audit.log").read_text(
            encoding="utf-8").splitlines()][-1]
        self.assertEqual(row["phase"], "committed")
        self.assertEqual(row["event"], "NEW_PORT_DETECTED")
        self.assertTrue(Path(row["snapshot_path"]).is_file())
        self.assertEqual(len(row["pruned_snapshots"]), 1)
        self.assertFalse((reports / row["pruned_snapshots"][0]).exists())
        self.assertEqual(len(list(reports.glob("audit_*.html"))), 10)


class AlertOutboxTests(unittest.TestCase):
    """A7: at-least-once outbox survives timeout and process interruption."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.state = Path(temporary.name) / "state.json"

    @patch("scanner.scan.configured_alert_channels", return_value=["telegram"])
    def test_timeout_keeps_pending_event_with_backoff_and_retries_same_event_id(self, channels):
        accepted = []
        def accept(**kw):
            accepted.append((kw["event_id"], tuple(kw["channels"])))
            if len(accepted) == 1:
                raise TimeoutError("lost acknowledgement")
            return {"telegram": True}
        with patch("scanner.scan.notify_scan_event", side_effect=accept) as notify:
            evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
            pending = load_state(self.state)["127.0.0.1"]["pending_alerts"]
            self.assertEqual(len(pending), 1)
            event_id = pending[0]["payload"]["event_id"]
            self.assertEqual(pending[0]["attempts"], 1)
            self.assertGreater(pending[0]["next_attempt_at"], 0)
            self.assertEqual(notify.call_count, 1)
            evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
            self.assertEqual(notify.call_count, 1, "Backoff must suppress immediate retry")
            pending[0]["next_attempt_at"] = 0
            saved = load_state(self.state)
            saved["127.0.0.1"]["pending_alerts"][0]["next_attempt_at"] = 0
            save_state(self.state, saved)
            evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
            self.assertEqual(accepted, [(event_id, ("telegram",))] * 2)
            self.assertEqual(notify.call_args.kwargs["event_id"], event_id)
            self.assertEqual(load_state(self.state)["127.0.0.1"]["pending_alerts"], [])

    @patch("scanner.scan.configured_alert_channels", return_value=["telegram"])
    def test_interrupted_delivery_is_replayed_after_restart(self, channels):
        sent = []

        def deliver_then_interrupt(**kwargs):
            sent.append(kwargs["event_id"])
            raise KeyboardInterrupt

        with patch("scanner.scan.notify_scan_event", side_effect=deliver_then_interrupt) as notify:
            with self.assertRaises(KeyboardInterrupt):
                evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
            self.assertEqual(notify.call_count, 1)
            self.assertEqual(len(sent), 1)
        pending = load_state(self.state)["127.0.0.1"]["pending_alerts"]
        self.assertEqual(len(pending), 1)
        event_id = pending[0]["payload"]["event_id"]
        self.assertEqual(event_id, sent[0])
        with patch("scanner.scan.notify_scan_event", return_value={"telegram": True}) as notify:
            evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
        notify.assert_called_once()
        self.assertEqual(notify.call_args.kwargs["event_id"], event_id)
        self.assertEqual(load_state(self.state)["127.0.0.1"]["pending_alerts"], [])

    @patch("scanner.scan.configured_alert_channels", return_value=["discord", "telegram"])
    def test_both_channel_failures_are_tracked_independently(self, channels):
        with patch("scanner.scan.notify_scan_event", return_value={"discord": False, "telegram": False}) as notify:
            evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
            pending = load_state(self.state)["127.0.0.1"]["pending_alerts"]
            self.assertEqual(pending[0]["channels"], ["discord", "telegram"])
            self.assertEqual(pending[0]["attempts"], 1)
            saved = load_state(self.state)
            saved["127.0.0.1"]["pending_alerts"][0]["next_attempt_at"] = 0
            save_state(self.state, saved)
            notify.return_value = {"discord": True, "telegram": False}
            evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
            pending = load_state(self.state)["127.0.0.1"]["pending_alerts"]
            self.assertEqual(pending[0]["channels"], ["telegram"])
            saved = load_state(self.state)
            saved["127.0.0.1"]["pending_alerts"][0]["next_attempt_at"] = 0
            save_state(self.state, saved)
            notify.return_value = {"telegram": True}
            evaluate_diff_and_notify("127.0.0.1", {80: "open"}, 0.1, self.state, {}, no_alert=False)
        self.assertEqual(load_state(self.state)["127.0.0.1"]["pending_alerts"], [])
        self.assertEqual(notify.call_count, 3)


    def test_dns_reset_retains_old_queue_until_acknowledged(self):
        def measure(ip, **opts):
            return evaluate_diff_and_notify("owned.invalid@" + ip, {80: "open"}, 0.1, self.state, {},
                                            target_host="owned.invalid", target_ip=ip, **opts)
        with patch.object(scan, "configured_alert_channels", return_value=["telegram"]), \
             patch.object(scan, "notify_scan_event", return_value={"telegram": False}) as send, \
             patch.object(scan.time, "time", return_value=100):
            event = measure("127.0.0.1").events[0]
            before = self.state.read_bytes()
            with self.assertRaisesRegex(RuntimeError, "pending alerts"):
                measure("127.0.0.2", reset_baseline=True, no_alert=True)
            self.assertEqual(self.state.read_bytes(), before)
            send.return_value = {"telegram": True}
            with patch.object(scan.time, "time", return_value=500):
                measure("127.0.0.2", reset_baseline=True)
            retry = send.call_args_list[1].kwargs
            self.assertEqual(retry["event_id"], event.event_id)
            self.assertEqual(retry["target_host"], "owned.invalid@127.0.0.1")
            self.assertEqual(list(load_state(self.state)), ["owned.invalid@127.0.0.2"])


class ChatOpsSafetyTests(unittest.TestCase):
    """A8: rate limit, single-flight scan and redaction."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.state = self.root / "state.json"
        bot_listener._reset_scan_state()
        self.addCleanup(bot_listener._reset_scan_state)
        self.common = patch.multiple(
            bot_listener,
            _authorized_sender=lambda *_: True,
            _state_file=lambda: self.state,
            _scan_target=lambda target: "127.0.0.1",
        )
        self.common.start()
        self.addCleanup(self.common.stop)

    def test_rate_limit_default_three_per_window_and_per_user(self):
        env = patch.dict(os.environ, {"CHATOPS_SCAN_LIMIT": "2",
                                      "CHATOPS_SCAN_WINDOW_SECONDS": "60"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        proc = SimpleNamespace(returncode=0, stdout="[EVENT: NO_CHANGE] uncertain=[]; pending_alerts=0\n",
                               stderr="")
        with patch("alerts.bot_listener.subprocess.run", return_value=proc) as run, \
             patch("alerts.bot_listener.send_telegram_alert") as send:
            for _ in range(2):
                bot_listener.handle_command("unused-token", "trusted-chat", "/scan 127.0.0.1", user_id=123)
            self.assertEqual(run.call_count, 2)
            bot_listener.handle_command("unused-token", "trusted-chat", "/scan 127.0.0.1", user_id=123)
            self.assertEqual(run.call_count, 2)
            self.assertIn("Thao tác quá nhanh", send.call_args.args[2])
            bot_listener.handle_command("unused-token", "trusted-chat", "/scan 127.0.0.1", user_id=456)
            self.assertEqual(run.call_count, 3)

    def test_only_one_scan_runs_at_a_time(self):
        with patch("alerts.bot_listener.subprocess.run") as run, \
             patch("alerts.bot_listener.send_telegram_alert") as send:
            self.assertTrue(bot_listener._SCAN_GATE.acquire(blocking=False))
            try:
                bot_listener.handle_command("unused-token", "trusted-chat", "/scan 127.0.0.1", user_id=123)
            finally:
                bot_listener._SCAN_GATE.release()
            run.assert_not_called()
            self.assertIn("Đang có lượt quét khác", send.call_args.args[2])

    def test_polling_rejects_callback_during_command_without_queueing(self):
        started, finish = threading.Event(), threading.Event()
        workers = []
        def slow(*args):
            workers.append(threading.current_thread())
            started.set()
            finish.wait(5)
        message = {"chat": {"id": 1}, "from": {"id": 123}, "text": "/scan"}
        updates = [{"update_id": 1, "message": message}, {"update_id": 2, "callback_query": {
            "message": message, "from": message["from"], "data": "scan_default"}}]
        with patch.dict(os.environ, {"TELEGRAM_ALLOWED_USER_IDS": "123"}), \
             patch.object(bot_listener, "get_credentials", return_value=("", "fake", "1")), \
             patch.object(bot_listener, "verify_bot_credentials", return_value=None), \
             patch.object(bot_listener, "register_bot_commands"), \
             patch.object(bot_listener, "answer_callback_query"), \
             patch.object(bot_listener, "send_telegram_alert") as send, \
             patch.object(bot_listener, "_handle_scan_command", side_effect=slow) as run, \
             patch.object(bot_listener.urllib.request, "urlopen") as poll:
            response = poll.return_value
            response.__enter__.return_value.read.return_value = json.dumps({"ok": True, "result": updates}).encode()
            poll.side_effect = [response, KeyboardInterrupt]
            try:
                self.assertEqual(bot_listener.run_listener(), 0)
                self.assertTrue(started.wait(2))
                self.assertIn("Đang có lượt quét khác", send.call_args.args[2])
            finally:
                finish.set()
                for worker in workers:
                    if worker is not threading.current_thread():
                        worker.join(2)
            run.assert_called_once()

    def test_rate_limit_window_expires(self):
        with patch("alerts.bot_listener.time.monotonic", side_effect=[100.0, 101.0, 162.0]):
            self.assertEqual(bot_listener._allow_scan_rate("chat", 1), (True, 0))
            self.assertEqual(bot_listener._allow_scan_rate("chat", 1), (True, 0))
            # Default limit is 3; two consumed so a third is still allowed.
            self.assertEqual(bot_listener._allow_scan_rate("chat", 1), (True, 0))
        with patch("alerts.bot_listener.time.monotonic", return_value=200.0):
            self.assertTrue(bot_listener._allow_scan_rate("chat", 1)[0])


class RedactionTests(unittest.TestCase):
    """A8: tokens never appear in errors, audit, reports or state."""

    SECRET = "123456:SECRET-BOT-TOKEN"
    WEBHOOK = "https://discord.invalid/api/webhooks/1/SECRET-WEBHOOK"

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        env = patch.dict(os.environ, {
            "TELEGRAM_BOT_TOKEN": self.SECRET,
            "DISCORD_WEBHOOK_URL": self.WEBHOOK,
            "SCANNER_ALLOWED_TARGETS": "127.0.0.1",
            "PBL517_REPORTS_DIR": str(self.root / "reports"),
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def test_notifier_errors_are_redacted(self):
        error = RuntimeError(f"failed with {self.SECRET} and {self.WEBHOOK}")
        with patch("alerts.notifier.urllib.request.urlopen", side_effect=error):
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                self.assertFalse(notifier.send_telegram_alert(self.SECRET, "chat", "text"))
                self.assertFalse(notifier.send_discord_alert(self.WEBHOOK, "title", "desc", 0))
        output = stderr.getvalue()
        self.assertNotIn(self.SECRET, output)
        self.assertNotIn(self.WEBHOOK, output)
        self.assertIn("[redacted]", output)

    def test_scan_failure_redacts_error_in_audit_report_and_stderr(self):
        state = self.root / "state.json"
        save_state(state, {"127.0.0.1": {"baseline_open_ports": [80]}})
        before = state.read_bytes()
        with patch("scanner.scan.scan_tcp_ports", side_effect=RuntimeError(f"boom {self.SECRET}")), \
             patch.dict(os.environ, {"PBL517_REPORTS_DIR": str(self.root / "reports")}):
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                code = main(["127.0.0.1", "--ports", "80", "--state-file", str(state),
                             "--no-banner"])
        self.assertEqual(code, 2)
        self.assertEqual(state.read_bytes(), before)
        audit = (self.root / "state.json.audit.log").read_text(encoding="utf-8")
        report_html = (self.root / "reports/latest.html").read_text(encoding="utf-8")
        report_md = (self.root / "reports/latest.md").read_text(encoding="utf-8")
        for text in (stderr.getvalue(), audit, report_html, report_md):
            self.assertNotIn(self.SECRET, text)
            self.assertIn("[redacted]", text)

    def test_chatops_scan_error_redacts_token(self):
        bot_listener._reset_scan_state()
        self.addCleanup(bot_listener._reset_scan_state)
        with patch.multiple(bot_listener, _authorized_sender=lambda *_: True,
                            _state_file=lambda: self.root / "state.json",
                            _scan_target=lambda target: "127.0.0.1"), \
             patch("alerts.bot_listener.subprocess.run",
                   return_value=SimpleNamespace(returncode=2, stdout="",
                                                stderr=f"[-] failed {self.SECRET}\n")), \
             patch("alerts.bot_listener.send_telegram_alert") as send:
            bot_listener.handle_command(self.SECRET, "trusted-chat", "/scan 127.0.0.1", user_id=123)
        text = send.call_args.args[2]
        self.assertNotIn(self.SECRET, text)
        self.assertIn("[redacted]", text)

    def test_same_open_count_with_different_policy_is_not_a_security_verdict(self):
        web = assess_port(443)
        database = assess_port(5432)
        self.assertEqual((web.severity, database.severity), ("INFO", "CRITICAL"))
        self.assertNotEqual(web.recommendation, database.recommendation)
        reports = self.root / "reports"
        with patch.object(reporter, "REPORTS_DIR", reports):
            scene_a = reporter.generate_html_report(
                "127.0.0.1", "127.0.0.1", {443: "open", 80: "closed"}, {}, 0.1,
            ).read_text(encoding="utf-8")
            markdown_a = (reports / "latest.md").read_text(encoding="utf-8")
            scene_b = reporter.generate_html_report(
                "127.0.0.1", "127.0.0.1", {5432: "open", 80: "closed"}, {}, 0.1,
            ).read_text(encoding="utf-8")
            markdown_b = (reports / "latest.md").read_text(encoding="utf-8")
        self.assertIn("Mức tham khảo theo cổng: INFO", scene_a)
        self.assertIn("Mức tham khảo theo cổng: CRITICAL", scene_b)
        self.assertIn("Mức tham khảo theo cổng: INFO", markdown_a)
        self.assertIn("Mức tham khảo theo cổng: CRITICAL", markdown_b)
        for html in (scene_a, scene_b):
            for state, count in (("open", 1), ("closed", 1), ("filtered", 0)):
                self.assertRegex(html, f'class="{state}"><dt>[^<]+</dt><dd>{count}</dd>')
        for text in (scene_a, scene_b, markdown_a, markdown_b):
            self.assertNotIn("Xếp hạng", text)
            self.assertNotIn("Risk score", text)
            self.assertNotIn("Điểm tham khảo", text)

    def test_risk_matrix_has_no_composite_grade_or_cvss_score(self):
        p80 = assess_port(80)
        p23456 = assess_port(23456)
        self.assertEqual(p80.severity, "INFO")
        self.assertEqual(p23456.severity, "LOW")
        for profile in (p80, p23456):
            self.assertFalse(hasattr(profile, "cvss_score"))
            self.assertFalse(hasattr(profile, "impact"))
        from scanner import risk_matrix
        self.assertFalse(hasattr(risk_matrix, "calculate_system_posture"))
        self.assertNotIn("risk_score", Path(scan.__file__).read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
