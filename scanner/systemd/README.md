# Scheduled external monitoring · Refs #35, #43

For the independent EC2 study in #86, use [WEB24.md](WEB24.md) instead.
It has its own units and data. The external-to-AWS requirement below is separate.
The optional `kevilo-web24-telegram` units are for that study only.
Install only the two `pbl517-monitor` units for the generic setup below.

## KEVILO on the separate monitoring EC2 · 29 December 2026

The [EC2 run record](../../evidence/MON-01/ec2-20261229/README.md) covers the
six fixed TCP ports listed below. The deployed service and timer match
`8b630ce`. The host adds a systemd drop-in for a private runtime directory,
encrypted Telegram credentials and the handling of exit 1. The original
scanner still records the actual exit status and pending deliveries in its audit.
Read the audit even when systemd reports success. A filtered port is unresolved.

The timer stays active between runs. Its one-shot service normally returns to
inactive after each run. Check the next trigger with
`systemctl list-timers pbl517-monitor.timer kevilo-health.timer` and read
`sudo journalctl -u pbl517-monitor.service -n 40 --no-pager`.
The state, audit and HTML report belong to the monitor's private state directory.
The five-minute HTTPS check keeps its own schedule, history and Telegram listener.
The existing bot's `/status` and `/report` refer to HTTPS. Do not start a second
poller with the same bot token. The TCP service sends notifications only.

## External Ubuntu VM

Installation and reboot on a VM outside AWS are still pending for #35.
Run this on the group's external Ubuntu VM, separate from the monitored EC2.

1. Clone the reviewed source at `/opt/pbl4-517`, with read access for the runtime user.
   Install Nmap using the [scanner setup](../README.md#cài-nmap). Both the timer
   and Telegram `/scan` use the same Nmap CLI.
2. Create a dedicated system user/group `pbl517-monitor` with no login shell.
3. Create `/etc/pbl517-monitor.env` owned by root, mode 0600. Set `SCANNER_TARGET`
   to the authorized EC2 IP/hostname, `SCANNER_ALLOWED_TARGETS` to the approved
   literal IPv4 (otherwise only loopback is allowed), `SCANNER_PORTS=22,80,443,3000,5432,8080`,
   and optional Telegram/Discord variables from the root `.env.example`.
   Do not put credentials into units, command lines, screenshots or Git.
4. Copy the two reviewed unit files into `/etc/systemd/system/`.
5. Run `sudo systemd-analyze verify /etc/systemd/system/pbl517-monitor.service
   /etc/systemd/system/pbl517-monitor.timer`, then `sudo systemctl daemon-reload`.
6. Run `sudo systemctl start pbl517-monitor.service` once; inspect
   `sudo journalctl -u pbl517-monitor.service --since today` and
   `/var/lib/pbl517-monitor/`. Exit 1 is degraded monitoring, not a safe result.
7. Enable scheduling with `sudo systemctl enable --now pbl517-monitor.timer`.
   Inspect `systemctl list-timers pbl517-monitor.timer`; record at least two runs.
8. With the agreed VM reboot window, reboot and verify the timer and new audit
   records resume. Record VM identity, time, target, source revision and outcome.

The timer runs 30 seconds after boot and about 60 seconds after each completion,
with small jitter. Overlap is prevented by systemd plus the state lock. Runtime
state/reports/audit are private under StateDirectory; JSON audit rotation is bounded.
The system journal uses the VM's existing retention policy; check available space.

ChatOps is optional and is not started by this timer. If running the listener
separately on the same VM, configure `TELEGRAM_ALLOWED_USER_IDS`,
`SCANNER_ALLOWED_TARGETS` (IPv4 literals only), `SCANNER_TARGET` and
`SCANNER_STATE_FILE=/var/lib/pbl517-monitor/scanner.state.json` in its private
environment. Use a runtime identity with access to that state directory; do not
make state or secrets public to solve permissions. Both chat and sender must be
authorized, including button callbacks. See the scanner README for limits.

For the EC2 port-change exercise (#36/#41), use a harmless temporary listener and
restrict its SG source to the scanner IP /32. Capture baseline, change, both real
channel receipts, rollback and final probes. Filtered after SG rollback means no
TCP connection could be established from this scanner, not confirmed service stop.
Check rules and service state separately. Never expose the real DB or backend.

Rollback: `sudo systemctl disable --now pbl517-monitor.timer`; stop any running
monitor service; preserve private state/evidence; remove only the installed units
if retiring monitoring, then daemon-reload. Do not alter the web EC2 to install
this external scheduler. Keep the HTTPS timer and chat service running independently.
