"""Windows/Store packaging kit: launcher helpers, bundled spec, store docs."""

import os
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import launcher  # noqa: E402


def test_app_root_points_at_the_web_ui():
    assert (launcher.app_root() / "index.html").is_file()


def test_app_root_uses_the_bundle_when_frozen(monkeypatch, tmp_path):
    monkeypatch.delenv("BRIDGE_WEB_ROOT", raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert launcher.app_root() == tmp_path / "web"


def test_data_root_respects_override(monkeypatch, tmp_path):
    monkeypatch.setenv("BRIDGE_DATA_DIR", str(tmp_path))
    assert launcher.data_root() == tmp_path


def test_free_port_skips_a_busy_one():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as busy:
        busy.bind(("0.0.0.0", 0))
        taken = busy.getsockname()[1]
        port = launcher.free_port(taken)
    assert port != taken
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("0.0.0.0", port))


def test_configure_wires_paths_and_port(monkeypatch, tmp_path):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("0.0.0.0", 0))
        wanted = s.getsockname()[1]
    monkeypatch.setenv("BRIDGE_DATA_DIR", str(tmp_path))
    monkeypatch.delenv("BRIDGE_DB", raising=False)
    monkeypatch.delenv("BRIDGE_UPLOAD_DIR", raising=False)
    monkeypatch.delenv("BRIDGE_WEB_ROOT", raising=False)
    monkeypatch.setenv("BRIDGE_PORT", str(wanted))
    try:
        assert launcher.configure() == wanted
        assert os.environ["BRIDGE_DB"] == str(tmp_path / "bridge.db")
        assert os.environ["BRIDGE_UPLOAD_DIR"] == str(tmp_path / "uploads")
    finally:
        for key in ("BRIDGE_DB", "BRIDGE_UPLOAD_DIR", "BRIDGE_WEB_ROOT"):
            os.environ.pop(key, None)


def test_launcher_cli_help():
    out = subprocess.run([sys.executable, str(ROOT / "launcher.py"), "--help"],
                         capture_output=True, text=True)
    assert out.returncode == 0
    assert "--no-browser" in out.stdout


def test_spec_bundles_backend_and_web_shell():
    spec = (ROOT / "packaging" / "windows" / "bridge.spec").read_text()
    assert "launcher.py" in spec
    assert "hiddenimports" in spec and '"app"' in spec
    assert "index.html" in spec and "sw.js" in spec


def test_store_kit_is_complete():
    for rel in ("docs/microsoft-store.md", "PRIVACY.md",
                "packaging/store/listing.md", "packaging/windows/bridge.iss",
                "packaging/windows/build-exe.ps1", "icons/bridge.ico"):
        assert (ROOT / rel).is_file(), rel
    assert "Partner Center" in (ROOT / "docs" / "microsoft-store.md").read_text()
