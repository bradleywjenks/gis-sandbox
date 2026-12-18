"""Lesson 8: viewing SCADA. Clean readings in DuckDB, then click a sensor to see its trend.

Uses synthetic data. Keep real SCADA exports out of this public repository.
Try in QGIS: load output/sensors_hourly.gpkg and animate it on the ts field
(Layer Properties > Temporal), then play it in the Temporal Controller.
"""
# %%
import json
from pathlib import Path

import duckdb
import geopandas as gpd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "output"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
con.execute("SET TimeZone = 'UTC'")
con.execute(f"CREATE VIEW readings AS FROM read_parquet('{DATA}/readings.parquet')")
con.execute(f"CREATE VIEW sensors AS SELECT tag, type FROM read_parquet('{DATA}/sensors.parquet')")

# %% Gaps over an hour. Chlorine is logged on change, so a gap there can be normal.
print(con.sql("""
    SELECT tag, type, ts AS last_seen, next_ts - ts AS gap
    FROM (SELECT *, lead(ts) OVER (PARTITION BY tag ORDER BY ts) AS next_ts FROM readings)
    JOIN sensors USING (tag)
    WHERE next_ts - ts > INTERVAL 1 HOUR AND type <> 'chlorine'
    ORDER BY gap DESC
"""))
print(con.sql("SELECT tag, count(*) AS bad_readings FROM readings WHERE quality <> 'good' GROUP BY tag"))

# %% Hourly means of good readings. Hours with no reading stay empty for pressure and
# flow; for chlorine, the last logged value is carried forward before averaging.
hourly = con.sql("""
    WITH grid AS (
        SELECT tag, type, unnest(generate_series(lo, hi, INTERVAL 15 MINUTE)) AS ts
        FROM sensors, (SELECT min(ts) AS lo, max(ts) AS hi FROM readings)
    ), filled AS (
        SELECT g.tag, g.ts,
            CASE WHEN g.type = 'chlorine' OR r.ts = g.ts THEN r.value END AS value
        FROM grid g ASOF LEFT JOIN (FROM readings WHERE quality = 'good') r
            ON g.tag = r.tag AND g.ts >= r.ts
    )
    SELECT tag, date_trunc('hour', ts) AS ts, round(avg(value), 3) AS value
    FROM filled GROUP BY ALL ORDER BY tag, ts
""").df()
print(f"{len(hourly):,} hourly rows, {hourly['value'].isna().sum()} empty")

# %% Save for the QGIS Temporal Controller
sensors = gpd.read_parquet(DATA / "sensors.parquet")
sensors.merge(hourly, on="tag").to_file(OUT / "sensors_hourly.gpkg", driver="GPKG")

# %% Build the click-a-sensor page. Times are shown in local time.
pipes = gpd.read_parquet(DATA / "pipes.parquet").to_crs(4326)
sites = sensors.drop_duplicates("site").to_crs(4326)
kinds = sensors.drop_duplicates("type")[["type", "unit"]].values.tolist()

hourly["local"] = hourly["ts"].dt.tz_convert("America/Toronto").dt.strftime("%Y-%m-%dT%H:%M:%S%z")
series = {
    tag: {"x": g["local"].str[:19].tolist(), "y": [None if v != v else v for v in g["value"]]}
    for tag, g in hourly.groupby("tag")
}

fig = make_subplots(
    rows=3, cols=2, column_widths=[0.45, 0.55], shared_xaxes=True, vertical_spacing=0.06,
    specs=[[{"type": "map", "rowspan": 3}, {}], [None, {}], [None, {}]],
)
lon, lat = [], []
for line in pipes.geometry:
    xs, ys = line.xy
    lon += [*xs, None]
    lat += [*ys, None]
fig.add_trace(go.Scattermap(lon=lon, lat=lat, mode="lines", line={"color": "#9aa5b1", "width": 2},
                            hoverinfo="skip"), row=1, col=1)
fig.add_trace(go.Scattermap(lon=sites.geometry.x, lat=sites.geometry.y, mode="markers", text=sites["site"],
                            customdata=sites["site"], hovertemplate="%{text}<extra></extra>",
                            marker={"size": 18, "color": "#1f6feb"}), row=1, col=1)
first = sites["site"].iloc[0]
for i, (kind, unit) in enumerate(kinds, 1):
    s = series[f"{first}_{kind}"]
    fig.add_trace(go.Scatter(x=s["x"], y=s["y"], line={"width": 1}, connectgaps=False), row=i, col=2)
    fig.update_yaxes(title_text=f"{kind} ({unit})", row=i, col=2)
minx, miny, maxx, maxy = pipes.total_bounds
fig.update_layout(
    title=f"Site {first}: click a sensor to change site", showlegend=False, template="plotly_white", height=700,
    map={"style": "white-bg", "zoom": 10.6, "center": {"lon": (minx + maxx) / 2, "lat": (miny + maxy) / 2}},
)
js = """
const series = %s, kinds = %s, plot = document.getElementById('{plot_id}');
plot.on('plotly_click', e => {
  const site = e.points[0].customdata;
  if (!site) return;
  const s = kinds.map(k => series[site + '_' + k]);
  Plotly.update(plot, {x: s.map(d => d.x), y: s.map(d => d.y)},
    {'title.text': 'Site ' + site + ': click a sensor to change site'}, kinds.map((_, i) => i + 2));
});
""" % (json.dumps(series), json.dumps([k for k, _ in kinds]))
fig.write_html(OUT / "scada_map.html", include_plotlyjs=True, post_script=js)
print("Saved output/scada_map.html")
