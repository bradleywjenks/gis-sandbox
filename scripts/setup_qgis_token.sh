#!/usr/bin/env bash
# Create .env with a random token shared by QGIS and the MCP server.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -e .env ]; then echo ".env already exists; leaving it alone."; exit 0; fi
(umask 077; echo "QGIS_MCP_TOKEN=$(openssl rand -hex 32)" > .env)
echo "Created .env"
