"""Bridge desktop launcher - starts the local server and opens the UI.

Runs from source on any OS and is the entry point of the Windows exe:

    python launcher.py                 # open Bridge in the browser
    python launcher.py --no-browser    # headless (servers, tests)
"""

from __future__ import annotations

import argparse
import os
import socket
import sys
import threading
import webbrowser
from pathlib import Path


def app_root() -> Path:
    """Directory that holds the web UI (index.html, css/, js/)."""
    if os.environ.get("BRIDGE_WEB_ROOT"):
        return Path(os.environ["BRIDGE_WEB_ROOT"])
    if getattr(sys, "_MEIPASS", None):
        return Path(sys._MEIPASS) / "web"
    return Path(__file__).resolve().parent


def data_root() -> Path:
    """Writable per-user data (SQLite + uploads); never inside the bundle."""
    if os.environ.get("BRIDGE_DATA_DIR"):
        return Path(os.environ["BRIDGE_DATA_DIR"])
    if sys.platform.startswith("win"):
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
        return base / "Bridge"
    return Path.home() / ".local" / "share" / "bridge"


def free_port(preferred: int) -> int:
    """First free port at or after `preferred` (the PC may already use 8000)."""
    for port in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("0.0.0.0", port))
                return port
            except OSError:
                continue
    return preferred


def configure() -> int:
    """Point the backend at the bundled UI and per-user data; return the port."""
    web = app_root()
    data = data_root()
    data.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("BRIDGE_WEB_ROOT", str(web))
    os.environ.setdefault("BRIDGE_DB", str(data / "bridge.db"))
    os.environ.setdefault("BRIDGE_UPLOAD_DIR", str(data / "uploads"))
    port = free_port(int(os.environ.get("BRIDGE_PORT", "8000")))
    os.environ["BRIDGE_PORT"] = str(port)
    return port


def ensure_backend_importable() -> None:
    if getattr(sys, "_MEIPASS", None):
        return  # bundled modules sit at the top level
    backend = Path(__file__).resolve().parent / "backend"
    if str(backend) not in sys.path:
        sys.path.insert(0, str(backend))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bridge - send files between this computer and your phone.")
    parser.add_argument("--no-browser", action="store_true",
                        help="do not open the web UI")
    parser.add_argument("--port", type=int, default=None,
                        help="preferred port (default 8000, next free one wins)")
    args = parser.parse_args(argv)

    if args.port:
        os.environ["BRIDGE_PORT"] = str(args.port)

    ensure_backend_importable()
    port = configure()
    url = f"http://127.0.0.1:{port}/"

    print("Bridge is running.")
    print(f"  This computer: {url}")
    print("  Phone: open the address printed above when the server starts.")
    print("Keep this window open. Ctrl+C stops Bridge.")

    if not args.no_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    import uvicorn
    from app import app as bridge_app

    uvicorn.run(bridge_app, host="0.0.0.0", port=port, log_level="warning")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
