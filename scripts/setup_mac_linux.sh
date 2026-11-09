#!/usr/bin/env bash
# One-time setup (macOS / Linux): creates a private Python environment in .venv and installs everything.
set -e
cd "$(dirname "$0")/.."
PY=python3.12; command -v $PY >/dev/null || PY=python3
$PY -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
echo "Setup finished. Next: ./scripts/autopilot_mac_linux.sh 2027-05-07"
