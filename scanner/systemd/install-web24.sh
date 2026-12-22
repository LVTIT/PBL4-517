#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
dest=/opt/kevilo-web24
data=/var/lib/kevilo-web24
units=/etc/systemd/system
user=kevilo-web24

[[ $EUID == 0 && -d /run/systemd/system ]] || { echo "Use sudo on Ubuntu with systemd"; exit 1; }
[[ -f REVISION && $(cat REVISION) =~ ^[0-9a-f]{40}$ ]] || { echo "Use the versioned web24 archive"; exit 1; }
for path in "$dest" "$data" "$units/$user.service" "$units/$user.timer"; do
    if [[ -e $path || -L $path ]]; then
        echo "Already present: $path. Preserving the existing deployment."
        exit 1
    fi
done
if id "$user" >/dev/null 2>&1; then
    echo "Account already exists. Use a fresh monitoring instance."
    exit 1
fi
apt-get update
apt-get install -y --no-install-recommends python3 nmap ca-certificates
systemd-analyze verify scanner/systemd/kevilo-web24.{service,timer}
useradd --system --user-group --no-create-home --shell /usr/sbin/nologin "$user"
install -d -m 0755 "$dest" "$dest/scanner" "$dest/scanner/systemd" "$dest/alerts"
install -m 0644 REVISION "$dest/"
install -m 0644 scanner/{config,nmap_backend,prober,reporter,risk_matrix,scan,scan_result,state_store}.py scanner/report.css "$dest/scanner/"
install -m 0644 alerts/{__init__,notifier}.py "$dest/alerts/"
install -m 0644 scanner/systemd/web24.py "$dest/scanner/systemd/"
install -m 0644 scanner/systemd/kevilo-web24.{service,timer} "$units/"
install -d -m 0700 -o "$user" -g "$user" "$data"
systemctl daemon-reload
cd "$dest"
runuser -u "$user" -- /usr/bin/python3 -B -m scanner.systemd.web24 init
systemctl enable --now kevilo-web24.timer
systemctl list-timers kevilo-web24.timer --no-pager
