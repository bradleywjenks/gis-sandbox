#!/usr/bin/env bash
# Start the MCP server that links Claude to QGIS. Claude Code runs this via .mcp.json.
# Pinned to the commit of release v0.16.2; keep the QGIS plugin on the same version.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -f .env ]; then echo "Run scripts/setup_qgis_token.sh first" >&2; exit 1; fi
set -a; source .env; set +a
REF=83c158ef80f15c48530ea2d2e0e82d09017c2f16
exec uvx --from "https://github.com/nkarasiak/qgis-mcp/archive/$REF.zip" qgis-mcp-server
