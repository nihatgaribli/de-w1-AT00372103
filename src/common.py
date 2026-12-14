"""Paths and small helpers shared by all steps."""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"        # raw CSV and converted files (git-ignored)
RESULTS = ROOT / "results"  # small result files (committed)
RUNS = 3                    # every timing is the mean of 3 runs


def csv_path(sid: int) -> Path:
    return DATA / f"sales_{sid}.csv"


def generate(sid: int) -> str:
    DATA.mkdir(exist_ok=True)
    if csv_path(sid).exists():
        return f"{csv_path(sid).name} artıq var"
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, str(ROOT / "gen_w1.py"), str(sid)], cwd=DATA, check=True,
                         env=env, capture_output=True, text=True, encoding="utf-8")
    return out.stdout.strip()


def mean_time(fn, runs: int = RUNS) -> float:
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return sum(times) / len(times)


def parse_amount(text: str):
    """'12.5' -> (12.5, 'ok'); '12,5' -> (12.5, 'comma'); anything else -> (None, 'bad')."""
    try:
        return float(text), "ok"
    except ValueError:
        pass
    try:
        return float(text.replace(",", ".")), "comma"
    except ValueError:
        return None, "bad"
