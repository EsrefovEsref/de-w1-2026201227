import os, json, time
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

SRC = "sales_2026201227.csv"

def to_jsonl():
    with open("out.jsonl", "w", encoding="utf-8") as out:
        for chunk in pd.read_csv(SRC, chunksize=200_000):
            for rec in chunk.to_dict("records"):
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")

def to_parquet(path, codec):
    writer = None
    for chunk in pd.read_csv(SRC, chunksize=200_000, dtype=str):
        chunk["amount"] = pd.to_numeric(chunk["amount"], errors="coerce")
        table = pa.Table.from_pandas(chunk, preserve_index=False)
        if writer is None:
            writer = pq.ParquetWriter(path, table.schema, compression=codec)
        writer.write_table(table)
    writer.close()

def avg_time(fn, n=3):
    times = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t)
    return sum(times) / n

print("JSONL yazma:", avg_time(to_jsonl))
print("Snappy yazma:", avg_time(lambda: to_parquet("out_snappy.parquet", "snappy")))
print("Zstd yazma:", avg_time(lambda: to_parquet("out_zstd.parquet", "zstd")))

print("JSONL tam oxuma:", avg_time(lambda: pd.read_json("out.jsonl", lines=True)))
print("Snappy tam oxuma:", avg_time(lambda: pq.read_table("out_snappy.parquet")))
print("Zstd tam oxuma:", avg_time(lambda: pq.read_table("out_zstd.parquet")))

print("Snappy amount oxuma:", avg_time(lambda: pq.read_table("out_snappy.parquet", columns=["amount"])))
print("Zstd amount oxuma:", avg_time(lambda: pq.read_table("out_zstd.parquet", columns=["amount"])))

for f in ["out.jsonl", "out_snappy.parquet", "out_zstd.parquet"]:
    print(f, round(os.path.getsize(f) / 1024 / 1024, 2), "MB")