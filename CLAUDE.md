# gis-sandbox

A personal tutorial project for learning QGIS and the modern GIS stack by prompting.

## How to teach
- Explain the idea in a sentence or two, run something small, then say what the result shows.
- Give the QGIS equivalent (menu path or Processing tool) alongside any code.
- Check results: compare counts between tools, and state the CRS and units.
- New topics become `lessons/NN_topic.py`: runnable top to bottom, with `# %%` cells. Update the README table.

## Commands
- `uv run scripts/make_data.py` recreates the synthetic data in `data/`
- `uv run lessons/02_duckdb_spatial.py` runs a lesson; results go in `output/`
- `scripts/qgis_process.sh list` runs QGIS tools without opening QGIS
- `uv add <package>` adds a dependency; don't use pip or conda

## Live QGIS (the `qgis` MCP server)
- Needs QGIS opened with `scripts/open_qgis.sh` and Start Server clicked. Call `ping` first.
- Edit `data/town.gpkg` or a copy, never the Parquet files. Say what will change before editing features.
- Keep the plugin and the commit pinned in `scripts/qgis_mcp.sh` on the same version.

## Data rules
- This repository is public. Never commit anything from `data/` or `output/`, `.env`, or client data.
- Synthetic layers are in EPSG:32617 (metres). Timestamps are stored in UTC and shown in local time.
- Real SCADA: work from exports, never a connection to a control system.
