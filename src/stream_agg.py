"""Task 3 - read the CSV row by row with a generator (no pandas) and sum
amount by category x store. Peak memory is measured with tracemalloc.

csv.reader is used instead of line.split(","): the store "Bakı, Nərimanov"
contains a comma, and the CSV writer put it in quotes; split(",") would
shift the columns, csv.reader respects the quotes.
"""
import csv
import sys
import time
import tracemalloc
from collections import defaultdict

from common import csv_path, parse_amount


def read_rows(path):
    """Generator: yields one row (dict) at a time, never the whole file."""
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            yield dict(zip(header, row))


def aggregate(path) -> dict:
    totals = defaultdict(float)
    stats = {"rows": 0, "ok": 0, "comma": 0, "bad": 0, "comma_sum": 0.0, "comma_examples": []}
    for row in read_rows(path):
        stats["rows"] += 1
        value, kind = parse_amount(row["amount"])
        stats[kind] += 1
        if kind == "comma":
            stats["comma_sum"] += value
            if len(stats["comma_examples"]) < 3:
                stats["comma_examples"].append(row["amount"])
        if value is not None:
            totals[(row["category"], row["store"])] += value
    return {"totals": dict(totals), "stats": stats}


def main(sid: int) -> dict:
    tracemalloc.start()
    t0 = time.perf_counter()
    result = aggregate(csv_path(sid))
    seconds = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    result["seconds"] = seconds
    result["peak_mb"] = peak / 2**20
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = main(int(sys.argv[1]))
    print(r["stats"])
    print(f"{r['seconds']:.2f} s, peak {r['peak_mb']:.2f} MB")
    for (cat, store), total in sorted(r["totals"].items()):
        print(f"{cat:12} {store:18} {total:15,.2f}")
