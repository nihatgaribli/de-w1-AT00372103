"""Task 5 - the same category x store aggregation three ways:
pure Python generator, pandas with chunksize, and DuckDB.
Results are compared; time and memory are measured for each.

Memory: tracemalloc only sees Python allocations, so for DuckDB (C++) the
peak process memory (RSS) growth is measured with psutil as well.
"""
import sys
import threading
import time
import tracemalloc

import duckdb
import pandas as pd
import psutil

import stream_agg
from common import csv_path

CHUNKSIZE = 100_000


def pandas_chunks(path) -> dict:
    totals = {}
    for chunk in pd.read_csv(path, dtype={"amount": str}, chunksize=CHUNKSIZE):
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype(float)
        part = chunk.groupby(["category", "store"])["amount"].sum()
        for key, value in part.items():
            totals[key] = totals.get(key, 0.0) + value
    return totals


def duckdb_sql(path) -> dict:
    con = duckdb.connect()
    rows = con.execute("""
        SELECT category, store, SUM(CAST(replace(amount, ',', '.') AS DOUBLE)) AS total
        FROM read_csv(?, all_varchar = true)
        GROUP BY category, store
    """, [str(path)]).fetchall()
    con.close()
    return {(c, s): t for c, s, t in rows}


def python_generator(path) -> dict:
    return stream_agg.aggregate(path)["totals"]


class PeakRSS:
    """Samples the process RSS every 5 ms and keeps the maximum."""
    def __enter__(self):
        self.proc = psutil.Process()
        self.start = self.peak = self.proc.memory_info().rss
        self.running = True
        self.thread = threading.Thread(target=self._watch, daemon=True)
        self.thread.start()
        return self

    def _watch(self):
        while self.running:
            self.peak = max(self.peak, self.proc.memory_info().rss)
            time.sleep(0.005)

    def __exit__(self, *exc):
        self.running = False
        self.thread.join()
        self.growth_mb = (self.peak - self.start) / 2**20


def measure(fn, path):
    tracemalloc.start()
    with PeakRSS() as rss:
        t0 = time.perf_counter()
        result = fn(path)
        seconds = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, seconds, peak / 2**20, rss.growth_mb


def main(sid: int) -> dict:
    path = csv_path(sid)
    methods = {"Python generator": python_generator, "pandas chunksize": pandas_chunks, "DuckDB": duckdb_sql}
    results, rows = {}, []
    for name, fn in methods.items():
        res, sec, py_peak, rss = measure(fn, path)
        results[name] = res
        rows.append({"method": name, "time_s": round(sec, 3),
                     "tracemalloc_peak_mb": round(py_peak, 2), "rss_growth_mb": round(rss, 1)})
    keys = sorted(results["Python generator"])
    cmp = pd.DataFrame({name: [results[name][k] for k in keys] for name in methods},
                       index=pd.MultiIndex.from_tuples(keys, names=["category", "store"]))
    max_diff = float((cmp.max(axis=1) - cmp.min(axis=1)).max())
    same_keys = all(set(r) == set(keys) for r in results.values())
    return {"table": pd.DataFrame(rows), "comparison": cmp, "max_diff": max_diff,
            "equal_rounded": same_keys and bool((cmp.round(2).nunique(axis=1) == 1).all()),
            "same_keys": same_keys}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = main(int(sys.argv[1]))
    print(r["table"].to_string(index=False))
    print(f"max difference: {r['max_diff']:.10f}, equal after rounding: {r['equal_rounded']}")
