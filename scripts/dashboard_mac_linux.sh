#!/usr/bin/env bash
# Opens the QTS dashboard in your browser (http://localhost:8501). Ctrl+C to stop.
cd "$(dirname "$0")/.."
PY=python3; [ -x .venv/bin/python ] && PY=.venv/bin/python
exec "$PY" -m qts gui
