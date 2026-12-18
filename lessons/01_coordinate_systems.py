"""Lesson 1: coordinate systems. Why does the same distance come out three ways?

Try in QGIS: open data/town.gpkg, then compare the CRS shown at the bottom right
with Layer Properties > Source. Changing the project CRS only changes the view.
"""
# %%
from pathlib import Path

import geopandas as gpd

DATA = Path(__file__).resolve().parents[1] / "data"
sites = gpd.read_parquet(DATA / "sensors.parquet").drop_duplicates("site").set_index("site")
print("Stored in:", sites.crs.name)

# %% Measure S1 to S6 in UTM metres, in degrees, and in Web Mercator
a, b = "S1", "S6"
for label, epsg in [("UTM 17N", 32617), ("Lat/lon", 4326), ("Web Mercator", 3857)]:
    g = sites.geometry.to_crs(epsg)
    print(f"{label:13} {g[a].distance(g[b]):>12,.4f} {g.crs.axis_info[0].unit_name}")

# %% The true distance over the ground, for comparison
g = sites.geometry.to_crs(4326)
_, _, metres = g.crs.get_geod().inv(g[a].x, g[a].y, g[b].x, g[b].y)
print(f"{'Ellipsoid':13} {metres:>12,.4f} metre")

# Takeaway: measure in a suitable local projection such as UTM. Degrees are not a
# distance, and Web Mercator stretches lengths increasingly away from the equator.
