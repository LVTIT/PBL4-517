# Scheduled external monitoring · Refs #35, #43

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

## Temporary EC2 demo on TCP 8081 (Refs #36)

This session uses [demo8081.py](demo8081.py) separately from the scheduled
six-port baseline, ChatOps commands and HTTPS checks. It requires both temporary
services to be running. The EC2 group alone cannot start a new session.

1. In EC2, select the KEVILO **Web** instance and open **Actions → Security →
   Change security groups**. Keep `launch-wizard-1` and any other original
   associations. Check that the detached group `KEVILO-DEMO-8081` has a single
   inbound permission for TCP 8081 from the approved Scanner public IPv4 /32.
   Stop if the source, group, interface or target has changed.
2. To turn it on, select `KEVILO-DEMO-8081`, click **Add security group** and
   **Save**. Wait for the Telegram `OPEN` message before changing it back.
3. Reopen **Change security groups**, **Remove** only `KEVILO-DEMO-8081` and
   **Save**. Confirm the original groups remain. Wait for the second message
   before another cycle. Two consecutive unavailable results rearm the alert.
   A timeout can produce `FILTERED`. Verify the Web listener separately.
4. Always detach the demo group after use, even when a message is missing.
   The six-hour timeout stops the processes. It does not detach AWS groups.
   Do not run a second listener, grant public access or change the six ports.

### Session lifecycle

The trial used two transient `kevilo-demo8081.service` units with
`RuntimeMaxSec=21600`, no automatic restart, a read-only filesystem,
empty capability set and no new privileges. Each host has a root-owned copy of
the same reviewed script in `/run`. A reboot or time limit ends the session.
A new session requires a fresh authorization and a check that TCP 8081 is unused.

- **Web** runs the `web` mode as a dynamic user. It reads the primary instance's
  group names through IMDSv2 every three seconds. Both names must match before
  binding the Web private IPv4 (`DEMO_BIND`). Missing metadata closes the
  listener. Restrict the unit's IP access to IMDS and the Scanner /32
  (`DEMO_SOURCE`). The listener exchanges no application data.
- **Scanner** runs `monitor` from the existing KEVILO runtime, with the target
  allowlist restricted to the fixed Web address. It uses the existing Nmap
  backend and two systemd encrypted credentials named `telegram` and `policy`.
  The bot and group must match. No incoming bot command changes this check.
  Pending messages are retried in memory only while this process runs.
- **Verification and early stop**. Read `sudo journalctl -u kevilo-demo8081.service`
  on each host. After detaching, verify `ss -H -ltn '( sport = :8081 )'` is empty
  on Web. To end the session early, stop only `kevilo-demo8081.service` on Web
  then Scanner with `sudo systemctl stop kevilo-demo8081.service`. Preserve the
  regular timers. Withdraw any temporary administration rules after verification.

See [the dated run record](../../evidence/MON-02/ec2-8081-20261229/README.md)
for the observed transitions and the limits of the Telegram-only test.

## ChatOps and scheduled monitoring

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
