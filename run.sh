#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "==> Syncing dependencies..."
uv sync --quiet

echo "==> Starting YOLO demo (press Q in the window to quit)"
echo ""

while true; do
    uv run python demo.py
    EXIT_CODE=$?

    if [ $EXIT_CODE -eq 0 ]; then
        echo ""
        echo "==> Demo exited cleanly. Goodbye!"
        break
    else
        echo ""
        echo "==> Demo crashed (exit code $EXIT_CODE). Restarting in 2 seconds..."
        sleep 2
        echo "==> Restarting..."
        echo ""
    fi
done
