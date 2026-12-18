"""Lesson 2: spatial SQL in DuckDB. Which buildings are within 200 m of the river?

Try in QGIS: Processing Toolbox > Buffer (river, 200 m), then Select by Location.
Then load output/near_river.parquet and compare the count.
"""
# %%
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "output"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
con.execute("INSTALL spatial; LOAD spatial;")
for name in ["buildings", "river"]:
    con.execute(f"CREATE VIEW {name} AS FROM read_parquet('{DATA}/{name}.parquet')")

# %% DuckDB reads the coordinate system from the GeoParquet file
print(con.sql("SELECT typeof(geometry) AS geometry_type FROM buildings LIMIT 1"))

# %% Count by use
con.execute("""
    CREATE TABLE near_river AS
    SELECT b.* FROM buildings b JOIN river r ON ST_DWithin(b.geometry, r.geometry, 200)
""")
print(con.sql("""
    SELECT use, count(*) AS buildings, round(sum(ST_Area(geometry))) AS area_m2
    FROM near_river GROUP BY use ORDER BY buildings DESC
"""))

# %% Save for QGIS
con.execute(f"COPY near_river TO '{OUT}/near_river.parquet' (FORMAT parquet)")
print("Saved output/near_river.parquet")
