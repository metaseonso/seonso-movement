#!/usr/bin/env bash
# One-time setup for a fresh session: a Python venv with the chart libraries. Safe to rerun.
# pyswisseph needs Python 3.11 or 3.12 (it does not build on 3.13).
set -euo pipefail
VENV="${STATION_VENV:-$HOME/.astrology-station-venv}"
if [ ! -x "$VENV/bin/python" ]; then
  PY=""; for c in python3.11 python3.12 python3.10; do command -v "$c" >/dev/null && { PY="$c"; break; }; done
  [ -n "$PY" ] || { echo "Need python3.10-3.12 for pyswisseph (try: apt-get install -y python3.11 python3.11-venv)"; exit 1; }
  "$PY" -m venv "$VENV"
fi
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q pyswisseph astropy numpy cryptography
[ "${1:-}" = "--dragon" ] && "$VENV/bin/pip" install -q scikit-image scipy pillow
"$VENV/bin/python" -c "import swisseph, astropy, cryptography; print('station ready:', '$VENV/bin/python')"
