#!/usr/bin/env bash
# QTS autopilot launcher (macOS / Linux). Usage: ./scripts/autopilot_mac_linux.sh 2027-05-07
# Data and accounts go to ~/QTS. Stop with Ctrl+C (or close the terminal).
set -e
cd "$(dirname "$0")/.."
UNTIL="${1:-}"
if [ -z "$UNTIL" ]; then read -r -p "Run paper trading until which date (YYYY-MM-DD)? " UNTIL; fi
git pull --ff-only >/dev/null 2>&1 || true
PY=python3; command -v python3 >/dev/null || PY=python
if command -v systemd-inhibit >/dev/null 2>&1; then
  exec systemd-inhibit --what=sleep --why="QTS autopilot" "$PY" -m qts autopilot --until "$UNTIL"
else
  exec "$PY" -m qts autopilot --until "$UNTIL"
fi
