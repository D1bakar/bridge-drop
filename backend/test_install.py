"""Desktop install: launcher + autostart unit point back at this checkout."""

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _sh(path):
    return subprocess.run(["bash", "-n", str(path)], capture_output=True, text=True)


def test_start_script_parses():
    out = _sh(ROOT / "start-bridge.sh")
    assert out.returncode == 0, out.stderr


def test_install_script_parses_and_offers_lifecycle():
    script = ROOT / "install.sh"
    out = _sh(script)
    assert out.returncode == 0, out.stderr
    src = script.read_text()
    assert "bridge.desktop" in src
    assert "systemd/user" in src
    assert "--autostart" in src and "--remove" in src
    assert "start-bridge.sh" in src


def test_start_script_can_prepare_without_serving():
    src = (ROOT / "start-bridge.sh").read_text()
    assert "--setup-only" in src
