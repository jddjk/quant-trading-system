#!/usr/bin/env bash
# One-time setup on a cluster login node: clone/update the repo, make a venv, download the data cache.
#   bash scripts/cluster/setup_cluster.sh            (run from the repo root, on a node with internet)
# Afterwards compute nodes need no internet: they read the cache under $QTS_HOME/.cache.
set -euo pipefail
cd "$(dirname "$0")/../.."
export QTS_HOME="${QTS_HOME:-$HOME/QTS/research}"
PY="${PYTHON:-python3}"
if [ ! -x .venv/bin/python ]; then
  "$PY" -m venv .venv
fi
.venv/bin/pip install -q --upgrade pip
# only what the research jobs import (the trading app's GUI / deep-learning extras are not needed)
.venv/bin/pip install -q "numpy>=2.0" "pandas>=2.2" "scipy>=1.12" "yfinance>=0.2.54" "requests>=2.31" \
  "scikit-learn>=1.4" "matplotlib>=3.8" "pytest>=8"
mkdir -p "$QTS_HOME"
.venv/bin/python -m qts.gmacro.experiment --prefetch
.venv/bin/python -m pytest -q tests/test_gmacro.py
echo "ready: QTS_HOME=$QTS_HOME, commit $(git rev-parse --short HEAD)"
