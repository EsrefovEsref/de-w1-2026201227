import time, tracemalloc
import pandas as pd
import duckdb
from collections import defaultdict
from step3_generator import main as generator_main

SRC = "sales_2026201227.csv"

def with_generator():
    return dict(generator_main(SRC))

def with_pandas():
    totals = defaultdict(float)
    for chunk in pd.read_csv(SRC, chunksize=200_000, dtype=str):
        chunk["amount"] = pd.to_numeric(chunk["amount"].str.strip().str.replace(",", "."), errors="coerce")
        g = chunk.groupby(["category", "store"])["amount"].sum()
        for k, v in g.items():
            totals[k] += v
    return dict(totals)

def with_duckdb():
    rows = duckdb.sql(f"""
        SELECT category, store, SUM(TRY_CAST(REPLACE(amount, ',', '.') AS DOUBLE))
        FROM read_csv('{SRC}', all_varchar=true)
        GROUP BY 1, 2
    """).fetchall()
    return {(c, s): v for c, s, v in rows}

results = {}
for name, fn in [("generator", with_generator), ("pandas", with_pandas), ("duckdb", with_duckdb)]:
    tracemalloc.start()
    t = time.perf_counter()
    results[name] = fn()
    elapsed = time.perf_counter() - t
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(name, "müddət:", round(elapsed, 2), "s | yaddaş:", round(peak/1024/1024, 1), "MB")

def rounded(d):
    return {k: round(v, 2) for k, v in d.items()}

a, b, c = rounded(results["generator"]), rounded(results["pandas"]), rounded(results["duckdb"])
print("Generator == Pandas:", a == b)
print("Generator == DuckDB:", a == c)