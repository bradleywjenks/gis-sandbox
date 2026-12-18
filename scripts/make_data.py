"""Generate a synthetic town in data/. Nothing here is real infrastructure.

Layers (EPSG:32617, metres): buildings, river, pipes, sensors.
readings.parquet holds 60 days of pressure, flow and chlorine, in UTC.
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import box
from shapely.geometry import LineString, Point

DATA = Path(__file__).resolve().parents[1] / "data"
CRS = "EPSG:32617"
X0, Y0, SIZE = 500_000, 4_830_000, 6_000
N_BUILDINGS = 20_000
rng = np.random.default_rng(42)


def river_y(x):
    return Y0 + SIZE / 2 + 700 * np.sin((np.asarray(x) - X0) / 900)


def make_layers():
    xs = np.linspace(X0, X0 + SIZE, 200)
    river = gpd.GeoDataFrame(
        {"name": ["Sample River"]}, geometry=[LineString(zip(xs, river_y(xs)))], crs=CRS
    )

    x = rng.uniform(X0, X0 + SIZE, N_BUILDINGS * 2)
    y = rng.uniform(Y0, Y0 + SIZE, N_BUILDINGS * 2)
    dry = np.flatnonzero(np.abs(y - river_y(x)) > 60)[:N_BUILDINGS]
    x, y = x[dry], y[dry]
    w, h = rng.uniform(8, 25, (2, len(x)))
    buildings = gpd.GeoDataFrame(
        {
            "building_id": np.arange(len(x)),
            "use": rng.choice(["residential", "commercial", "industrial"], len(x), p=[0.85, 0.1, 0.05]),
        },
        geometry=box(x - w / 2, y - h / 2, x + w / 2, y + h / 2),
        crs=CRS,
    )

    grid = np.arange(500, SIZE, 1000)
    rows = []
    for a in grid:
        for b, c in zip(grid[:-1], grid[1:]):
            rows.append(LineString([(X0 + b, Y0 + a), (X0 + c, Y0 + a)]))
            rows.append(LineString([(X0 + a, Y0 + b), (X0 + a, Y0 + c)]))
    pipes = gpd.GeoDataFrame(
        {
            "pipe_id": [f"P{i:03d}" for i in range(len(rows))],
            "diameter_mm": rng.choice([150, 200, 300, 400], len(rows)),
        },
        geometry=rows,
        crs=CRS,
    )

    # Six sites, each with three tags, spreading away from the source at the south-west corner.
    sites = [(500, 500), (2500, 1500), (4500, 500), (1500, 3500), (3500, 4500), (5500, 5500)]
    units = {"pressure": "m", "flow": "L/s", "chlorine": "mg/L"}
    sensors = gpd.GeoDataFrame(
        [
            {"tag": f"S{i}_{kind}", "site": f"S{i}", "type": kind, "unit": unit,
             "geometry": Point(X0 + sx, Y0 + sy)}
            for i, (sx, sy) in enumerate(sites, 1)
            for kind, unit in units.items()
        ],
        crs=CRS,
    )
    return {"buildings": buildings, "river": river, "pipes": pipes, "sensors": sensors}


def make_readings(sensors):
    # Spans the November clock change, to show why timestamps are stored in UTC.
    t = pd.date_range("2025-10-01", periods=60 * 96, freq="15min", tz="UTC")
    local = t.tz_convert("America/Toronto")
    hour = local.hour + local.minute / 60
    demand = 1 + 0.35 * np.exp(-((hour - 7.5) ** 2) / 4) + 0.45 * np.exp(-((hour - 19) ** 2) / 6)
    frames = []
    for s in sensors.itertuples():
        km = (abs(s.geometry.x - X0) + abs(s.geometry.y - Y0)) / 1000
        noise = rng.normal(0, 1, len(t))
        if s.type == "pressure":
            v = 62 - 1.2 * km - 9 * (demand - 1) + 0.4 * noise
        elif s.type == "flow":
            v = (60 - 4 * km) * demand + 0.8 * noise
        else:
            v = 1.2 * np.exp(-0.07 * km / demand) + 0.015 * noise
        f = pd.DataFrame({"tag": s.tag, "ts": t, "value": np.round(v, 2), "quality": "good"})
        if s.type == "chlorine":  # this kind of tag is logged only when the value changes
            f = f[f["value"].diff().ne(0)]
        if s.tag == "S3_pressure":  # a 12 hour outage
            f = f[~f["ts"].between("2025-10-20 06:00+00:00", "2025-10-20 18:00+00:00")]
        if s.tag == "S5_flow":  # a stuck sensor, flagged by the historian
            stuck = f["ts"].between("2025-11-10 00:00+00:00", "2025-11-11 00:00+00:00")
            f.loc[stuck, ["value", "quality"]] = [0.0, "bad"]
        frames.append(f)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    layers = make_layers()
    gpkg = DATA / "town.gpkg"  # editable copy for QGIS; the Parquet files are for analysis
    gpkg.unlink(missing_ok=True)
    for name, gdf in layers.items():
        gdf.to_parquet(DATA / f"{name}.parquet")
        gdf.to_file(gpkg, layer=name, driver="GPKG")
        print(f"{name:10} {len(gdf):>7,} rows")
    readings = make_readings(layers["sensors"])
    readings.to_parquet(DATA / "readings.parquet", index=False)
    print(f"{'readings':10} {len(readings):>7,} rows")
