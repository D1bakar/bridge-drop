#!/usr/bin/env bash
# Install Bridge for the current user (Linux desktop).
#   ./install.sh              app-menu launcher
#   ./install.sh --autostart  also start Bridge at login (systemd user service)
#   ./install.sh --remove     undo both
set -euo pipefail
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
DESKTOP="${XDG_DATA_HOME:-$HOME/.local/share}/applications/bridge.desktop"
UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
UNIT="$UNIT_DIR/bridge.service"

remove() {
  rm -f "$DESKTOP" "$UNIT"
  if command -v systemctl >/dev/null; then
    systemctl --user disable --now bridge.service 2>/dev/null || true
    systemctl --user daemon-reload 2>/dev/null || true
  fi
  echo "Bridge launcher and autostart removed."
}

AUTOSTART=0
case "${1:-}" in
  --remove) remove; exit 0 ;;
  --autostart) AUTOSTART=1 ;;
  "") ;;
  *) echo "usage: $0 [--autostart|--remove]"; exit 2 ;;
esac

"$APP_DIR/start-bridge.sh" --setup-only

mkdir -p "$(dirname "$DESKTOP")"
cat > "$DESKTOP" <<EOF
[Desktop Entry]
Type=Application
Name=Bridge
Comment=Send files between this computer and your phone
Exec=bash -lc '"$APP_DIR/start-bridge.sh"'
Terminal=true
Icon=$APP_DIR/icons/bridge-192.png
Categories=Utility;Network;
EOF
chmod +x "$DESKTOP"

if [ "$AUTOSTART" = 1 ]; then
  mkdir -p "$UNIT_DIR"
  cat > "$UNIT" <<EOF
[Unit]
Description=Bridge - PC to phone file transfer
After=network-online.target

[Service]
WorkingDirectory=$APP_DIR
ExecStart="$APP_DIR/start-bridge.sh"
Restart=on-failure

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable --now bridge.service
  echo "Bridge starts at login. Check it with: systemctl --user status bridge.service"
fi

echo "Bridge is in your app menu. Open it, then browse http://127.0.0.1:8000/."
