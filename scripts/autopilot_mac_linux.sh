#!/usr/bin/env bash
# QTS autopilot launcher (macOS / Linux). Usage: ./scripts/autopilot_mac_linux.sh 2027-05-07 [toss]
# Data and accounts go to ~/QTS. Stop with Ctrl+C (or close the terminal).
set -e
cd "$(dirname "$0")/.."
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
UNTIL="${1:-}"
if [ -z "$UNTIL" ]; then read -r -p "Run until which date (YYYY-MM-DD)? " UNTIL; fi
BROKER="${2:-}"
ARGS=(-m qts autopilot --until "$UNTIL")
[ -n "$BROKER" ] && ARGS+=(--broker "$BROKER" --broker-strategy v5_deep_100)
if command -v caffeinate >/dev/null 2>&1; then exec caffeinate -i "$PY" "${ARGS[@]}"
elif command -v systemd-inhibit >/dev/null 2>&1; then exec systemd-inhibit --what=sleep --why="QTS autopilot" "$PY" "${ARGS[@]}"
else exec "$PY" "${ARGS[@]}"; fi
