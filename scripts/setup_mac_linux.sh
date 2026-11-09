#!/usr/bin/env bash
# One-time setup (macOS / Linux): creates a private Python environment in .venv and installs everything.
# Uses Python 3.12 or 3.13 only (newer versions are not yet supported by all required packages).
set -e
cd "$(dirname "$0")/.."
PY=""
for v in python3.12 python3.13; do command -v $v >/dev/null && PY=$v && break; done
if [ -z "$PY" ]; then
  echo "Python 3.12 or 3.13 not found. Install Python 3.13 from https://www.python.org/downloads/ and run this again."
  exit 1
fi
echo "Using $($PY --version)"
rm -rf .venv
$PY -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -c "import numpy, pandas, scipy, lightgbm, cvxpy, sklearn, yfinance, jax, flax, streamlit; print('All packages OK')"
echo "Setup finished. Next: ./scripts/autopilot_mac_linux.sh 2027-05-07"
