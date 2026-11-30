#!/usr/bin/env bash
# ==============================================================================
# ZZLUXORA v10.1 - One-Click Stage Lighting Console Launcher (Linux Mint / Debian)
# ==============================================================================

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

# Ensure Python 3 runs with UTF-8 encoding
export PYTHONUTF8=1
export PYTHONUNBUFFERED=1

# Prefer repository virtualenv Python when present, then fall back to system python3
if [ -x ".venv/bin/python" ]; then
    PYTHON_BIN=".venv/bin/python"
elif [ -x ".venv/bin/python3" ]; then
    PYTHON_BIN=".venv/bin/python3"
elif command -v python3 &> /dev/null; then
    PYTHON_BIN="python3"
else
    echo "[ERROR] Python 3 tidak ditemukan di .venv/bin/python maupun sistem!"
    exit 1
fi

echo "=================================================="
echo "ZZLUXORA v10.1 - Stage Lighting Console"
echo "=================================================="
echo "Memulai antarmuka konsol..."

exec "$PYTHON_BIN" main.py "$@"
