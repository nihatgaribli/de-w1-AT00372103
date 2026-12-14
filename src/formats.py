"""Task 4 - convert the CSV to JSON Lines, Parquet (snappy) and Parquet (zstd),
and measure size, write time, full read time and amount-only read time.
Every time is the mean of RUNS runs on this computer.
The comma decimals are fixed before writing, so all formats hold the same clean data.
"""
import sys

import pandas as pd
import pyarrow.parquet as pq

from common import DATA, csv_path, mean_time


def load_clean(sid: int) -> pd.DataFrame:
    df = pd.read_csv(csv_path(sid), dtype={"amount": str})
    df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype(float)
    return df


def main(sid: int) -> dict:
    df = load_clean(sid)
    src = csv_path(sid)
    paths = {
        "CSV": src,
        "JSON Lines": DATA / f"sales_{sid}.jsonl",
        "Parquet (snappy)": DATA / f"sales_{sid}_snappy.parquet",
        "Parquet (zstd)": DATA / f"sales_{sid}_zstd.parquet",
    }
    writers = {
        "CSV": lambda: df.to_csv(DATA / f"sales_{sid}_rewrite.csv", index=False),
        "JSON Lines": lambda: df.to_json(paths["JSON Lines"], orient="records", lines=True, force_ascii=False),
        "Parquet (snappy)": lambda: df.to_parquet(paths["Parquet (snappy)"], compression="snappy", index=False),
        "Parquet (zstd)": lambda: df.to_parquet(paths["Parquet (zstd)"], compression="zstd", index=False),
    }
    readers_full = {
        "CSV": lambda: pd.read_csv(src, dtype={"amount": str}),
        "JSON Lines": lambda: pd.read_json(paths["JSON Lines"], lines=True),
        "Parquet (snappy)": lambda: pd.read_parquet(paths["Parquet (snappy)"]),
        "Parquet (zstd)": lambda: pd.read_parquet(paths["Parquet (zstd)"]),
    }
    readers_amount = {
        "CSV": lambda: pd.read_csv(src, usecols=["amount"], dtype={"amount": str}),
        # JSON Lines has no columns on disk: the whole file must be parsed anyway.
        "JSON Lines": lambda: pd.read_json(paths["JSON Lines"], lines=True)[["amount"]],
        "Parquet (snappy)": lambda: pd.read_parquet(paths["Parquet (snappy)"], columns=["amount"]),
        "Parquet (zstd)": lambda: pd.read_parquet(paths["Parquet (zstd)"], columns=["amount"]),
    }
    rows = []
    for name in paths:
        write_s = mean_time(writers[name])
        rows.append({
            "format": name,
            "size_mb": round(paths[name].stat().st_size / 2**20, 2),
            "write_s": round(write_s, 3),
            "read_full_s": round(mean_time(readers_full[name]), 3),
            "read_amount_s": round(mean_time(readers_amount[name]), 3),
        })
    (DATA / f"sales_{sid}_rewrite.csv").unlink(missing_ok=True)
    table = pd.DataFrame(rows)
    meta = pq.ParquetFile(paths["Parquet (zstd)"]).metadata
    amount_stats = meta.row_group(0).column(list(df.columns).index("amount")).statistics
    return {"table": table, "parquet_row_groups": meta.num_row_groups,
            "parquet_amount_min": amount_stats.min, "parquet_amount_max": amount_stats.max,
            "csv_mb": src.stat().st_size / 2**20}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(main(int(sys.argv[1]))["table"].to_string(index=False))
