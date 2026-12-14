#!/usr/bin/env bash
# Bridge one-click start for Linux / macOS / WSL. Keep this window open.
# First run creates .venv and installs backend/requirements.txt.
set -euo pipefail
cd "$(dirname "$0")"

PORT="${BRIDGE_PORT:-8000}"
PY="${PYTHON:-python3}"
SETUP_ONLY=0
[ "${1:-}" = "--setup-only" ] && SETUP_ONLY=1

if [ ! -x .venv/bin/python ]; then
  echo "Bridge: first run - creating .venv and installing dependencies..."
  if ! "$PY" -m venv .venv 2>/dev/null; then
    echo "Could not create a virtualenv. On Debian/Ubuntu run:"
    echo "  sudo apt install python3-venv python3-pip"
    exit 1
  fi
  .venv/bin/pip install --quiet --upgrade pip
  .venv/bin/pip install --quiet -r backend/requirements.txt
fi

if [ "$SETUP_ONLY" = 1 ]; then
  echo "Bridge is installed and ready to run."
  exit 0
fi

export BRIDGE_PORT="$PORT"
echo "Bridge starting - keep this window open."
echo "PC: http://127.0.0.1:${PORT}/"
exec .venv/bin/python -m uvicorn app:app --app-dir backend --host 0.0.0.0 --port "$PORT"
