# Scheduled external monitoring · Refs #35, #43

## KEVILO Telegram on EC2 Scanner

The [command list](../README.md#4-telegram-chatops-bot-tương-tác-hai-chiều) applies
to the group bot from 09:20 ICT on 29 December. Earlier HTTPS-only observations
describe the setup before this change. The group gained a fixed-target `/scan`
at 09:27. The standalone Web24 study has its own units.

For an existing KEVILO installation with both timers and encrypted credentials,
deploy a tested release of the chat modules under `/opt/kevilo-summary/current`.
The directory must be root-owned and readable by the two service accounts.
Include the notifier, scanner config, Nmap backend and fixed HTTPS client.
Keep the current scanner and HTTPS installation paths, state and credentials.

1. Create `/var/lib/kevilo-tcp` with owner `pbl517-monitor`, group `kevilo-web24`
   and mode `2750`. Install the optional [drop-in](pbl517-monitor.service.d/telegram-report.conf)
   alongside existing overrides. After each run the scanner atomically replaces
   `latest.json` (0640) with six results, event type, timestamp and pending count.
   The last audit entry must be committed for the expected host. Exit 1 can
   include filtered ports. Keep the EC2 override which accepts that exit code.
2. Back up the existing chat service. Install [kevilo-chat.service](kevilo-chat.service)
   in `/etc/systemd/system/`. Verify both units with `systemd-analyze verify`,
   run `sudo systemctl daemon-reload` and restart only `kevilo-chat.service`.
   Keep exactly one poller. Its encrypted policy authorizes the group and individual
   sender IDs. Register the commands in `alerts.kevilo_chat.COMMANDS` for that chat only.
3. Check `systemctl list-timers pbl517-monitor.timer kevilo-health.timer` and
   `systemctl is-active kevilo-chat.service`. After a completed cycle, compare
   the last committed observation with the timestamp and results in `/status`.
   TCP older than 180 seconds and HTTPS older than 660 seconds have separate
   warnings. A missing source does not suppress results from the other one.
4. For rollback restore the saved chat unit and group menu, remove only the
   report drop-in, reload systemd and restart the bot. Preserve both scheduled
   jobs, their histories, credentials and the Telegram cursor.

## Other deployments

For the independent EC2 study in #86, use [WEB24.md](WEB24.md) instead.
It has its own units and data. The external-to-AWS requirement below is separate.
The optional `kevilo-web24-telegram` units are for that study only.
Install only the two `pbl517-monitor` units for the generic setup below.

Status: templates implemented; actual Ubuntu VM install/reboot and EC2 acceptance
are pending. Do not describe Docker/Windows unit checks as VM reboot evidence.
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
this external scheduler. No unit was installed by the current local task.
