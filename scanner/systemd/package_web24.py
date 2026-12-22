"""Build a Linux archive from tracked blobs at HEAD, never from a live .env or state."""
from pathlib import Path
import subprocess

FILES = [
    "alerts/__init__.py", "alerts/notifier.py", "scanner/report.css",
    "scanner/config.py", "scanner/nmap_backend.py", "scanner/prober.py",
    "scanner/reporter.py", "scanner/risk_matrix.py", "scanner/scan.py",
    "scanner/scan_result.py", "scanner/state_store.py",
    "scanner/systemd/web24.py", "scanner/systemd/install-web24.sh",
    "scanner/systemd/kevilo-web24.service", "scanner/systemd/kevilo-web24.timer",
    "scanner/systemd/WEB24.md",
]


def build():
    root = Path(__file__).resolve().parents[2]
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    archive = root / ".local" / "deliverables" / f"kevilo-web24-{revision[:8]}.tar.gz"
    archive.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "-c", "core.autocrlf=false", "archive", "--format=tar.gz",
                    f"--output={archive}", "--prefix=kevilo-web24/",
                    f"--add-virtual-file=kevilo-web24/REVISION:{revision}",
                    revision, "--", *FILES], cwd=root, check=True)
    return archive


if __name__ == "__main__":
    print(build())
