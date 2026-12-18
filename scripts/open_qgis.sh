#!/usr/bin/env bash
# Open QGIS (macOS) with the token loaded, so the plugin only accepts this project's server.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -f .env ]; then echo "Run scripts/setup_qgis_token.sh first" >&2; exit 1; fi
if pgrep -xq QGIS; then echo "QGIS is already open. Quit it first so it picks up the token." >&2; exit 1; fi
set -a; source .env; set +a
mkdir -p output
nohup /Applications/QGIS.app/Contents/MacOS/QGIS "$@" > output/qgis.log 2>&1 &
echo "QGIS is starting. In it, click Start Server in the QGIS MCP panel."
