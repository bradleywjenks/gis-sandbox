# gis-sandbox

Prompt-driven tutorials for QGIS and the modern GIS stack. Open the folder in
[Claude Code](https://claude.com/claude-code), ask for what you want to explore, and check the result in QGIS.
All data is synthetic and generated locally.

## Start

Requires [uv](https://docs.astral.sh/uv/) and [QGIS](https://qgis.org/) 3.28 or later. The `.sh` helpers assume macOS.

```bash
uv sync
uv run scripts/make_data.py
uv run lessons/01_coordinate_systems.py
```

## Lessons

| # | Topic | Status |
|---|---|---|
| 1 | [Coordinate systems](lessons/01_coordinate_systems.py) | Ready |
| 2 | [Spatial SQL with DuckDB and GeoParquet](lessons/02_duckdb_spatial.py) | Ready |
| 3 | [DuckDB vs SedonaDB](lessons/03_duckdb_vs_sedonadb.py) | Ready |
| 4 | Rasters and terrain | Planned |
| 5 | PostGIS in Docker | Planned |
| 6 | Web maps with PMTiles and MapLibre | Planned |
| 7 | Water network model | Planned |
| 8 | [Viewing SCADA on a map](lessons/08_scada_map.py) | Ready |

## Connect Claude to a running QGIS

This uses the [QGIS MCP](https://github.com/nkarasiak/qgis-mcp) plugin, so Claude can load, style and edit layers
in the open QGIS window.

1. Run `scripts/setup_qgis_token.sh` once.
2. Open QGIS with `scripts/open_qgis.sh`.
3. In **Plugins > Manage and Install Plugins**, install **QGIS MCP** version 0.16.2, then quit and repeat step 2.
4. Click **Start Server** in the QGIS MCP panel.
5. Open this folder in Claude Code, approve the `qgis` server, and ask: "Ping QGIS".

The plugin lets Claude run Python inside QGIS with your user permissions. The token stops other programs from using
the connection by accident, but it is not a sandbox. Work on copies of data you care about.

## Prompts to try

- "Teach me lesson 2, one step at a time."
- "Load the town into QGIS and style the pipes by diameter."
- "Build lesson 4 using open elevation data."
- "Which sensors had gaps in October, and were they real outages?"
