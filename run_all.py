"""Run the whole week-1 pipeline for one student ID.

Usage: python run_all.py <ID>
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402

import common  # noqa: E402
import formats  # noqa: E402
import report  # noqa: E402
import stream_agg  # noqa: E402
import three_ways  # noqa: E402


def file_facts(sid: int) -> dict:
    """The same facts as `wc -l`, `head -5` and `du -h`, without opening the file in Excel."""
    path = common.csv_path(sid)
    with open(path, encoding="utf-8") as fh:
        lines = sum(1 for _ in fh)
    sample = pd.read_csv(path, dtype=str, usecols=["category", "store"])
    return {"lines": lines, "rows": lines - 1, "mb": path.stat().st_size / 2**20,
            "categories": sorted(sample["category"].unique()), "stores": sorted(sample["store"].unique())}


def main(sid: int):
    sys.stdout.reconfigure(encoding="utf-8")
    print("[2]", common.generate(sid))
    f = file_facts(sid)
    print(f"    {f['rows']} rows, {f['mb']:.2f} MB")
    s = stream_agg.main(sid)
    print(f"[3] generator: {s['stats']['comma']} comma amounts fixed, peak {s['peak_mb']:.2f} MB")
    fm = formats.main(sid)
    print("[4] formats:\n" + fm["table"].to_string(index=False))
    tw = three_ways.main(sid)
    print("[5] three ways:\n" + tw["table"].to_string(index=False))
    print(f"    equal after rounding: {tw['equal_rounded']} (max diff {tw['max_diff']:.2e})")

    common.RESULTS.mkdir(exist_ok=True)
    fm["table"].to_csv(common.RESULTS / f"formats_{sid}.csv", index=False)
    tw["table"].to_csv(common.RESULTS / f"three_ways_{sid}.csv", index=False)
    tw["comparison"].to_csv(common.RESULTS / f"category_store_totals_{sid}.csv", encoding="utf-8")

    desc = duckdb.sql(f"DESCRIBE SELECT * FROM read_csv('{common.csv_path(sid).as_posix()}')").fetchall()
    duck_type = dict((r[0], r[1]) for r in desc)["amount"]
    pandas_type = str(pd.read_csv(common.csv_path(sid), nrows=200_000)["amount"].dtype)
    report.write_all(ROOT, dict(sid=sid, file=f, stream=s, formats=fm, three=tw,
                                duckdb_amount_type=duck_type, pandas_amount_type=pandas_type))
    print("[6] REPORT.md, DECISIONS.md")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        sys.exit("Usage: python run_all.py <ID>")
    main(int(sys.argv[1]))
