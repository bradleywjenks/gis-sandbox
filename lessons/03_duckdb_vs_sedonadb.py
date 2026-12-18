"""Lesson 3: the same queries in DuckDB and SedonaDB.

Checks that the answers match, then times each engine. The data is small, so treat
the timings as a starting point and rerun with a larger N_BUILDINGS in make_data.py.
"""
# %%
from pathlib import Path
from statistics import median
from time import perf_counter

import duckdb
import sedonadb

DATA = Path(__file__).resolve().parents[1] / "data"
LAYERS = ["buildings", "river", "pipes"]

duck = duckdb.connect()
duck.execute("INSTALL spatial; LOAD spatial;")
sedona = sedonadb.connect()
for name in LAYERS:
    duck.execute(f"CREATE VIEW {name} AS FROM read_parquet('{DATA}/{name}.parquet')")
    sedona.read_parquet(DATA / f"{name}.parquet").to_view(name)

engines = {
    "DuckDB": lambda q: duck.execute(q).fetchall()[0][0],
    "SedonaDB": lambda q: sedona.sql(q).to_pandas().iloc[0, 0],
}

# %% Identical SQL in both engines
queries = {
    "Buildings within 200 m of river": """
        SELECT count(*) AS n FROM buildings b
        JOIN river r ON ST_DWithin(b.geometry, r.geometry, 200)""",
    "Building-pipe pairs within 50 m": """
        SELECT count(*) AS n FROM buildings b
        JOIN pipes p ON ST_DWithin(b.geometry, p.geometry, 50)""",
}
for title, sql in queries.items():
    print(f"\n{title}")
    answers = set()
    for engine, run in engines.items():
        run(sql)  # warm up
        times = []
        for _ in range(7):
            start = perf_counter()
            n = int(run(sql))
            times.append(perf_counter() - start)
        answers.add(n)
        print(f"  {engine:9} {n:>7,} rows  median {median(times) * 1000:7.1f} ms")
    assert len(answers) == 1, "The engines disagree"

# %% Both engines refuse to mix coordinate systems
print("\nDistance between a UTM point and a lat/lon point:")
mixed = {
    "DuckDB": "SELECT ST_Distance(ST_SetCRS(ST_Point(0, 0), 'EPSG:32617'), ST_SetCRS(ST_Point(0, 0), 'EPSG:4326')) AS d",
    "SedonaDB": "SELECT ST_Distance(ST_SetSRID(ST_Point(0, 0), 32617), ST_SetSRID(ST_Point(0, 0), 4326)) AS d",
}
for engine, sql in mixed.items():
    try:
        engines[engine](sql)
        print(f"  {engine:9} allowed it")
    except Exception as e:
        print(f"  {engine:9} refused: {str(e).splitlines()[0]}")
