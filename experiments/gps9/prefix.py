"""Cumulative timing for the matched page study. Excludes opening the file."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import METHODS, TRIALS, N, workloads  # noqa: E402


def prefixes(folder: Path, method: str, size: int, work: str) -> list[list[float]]:
    steps = 48 if size == 1 else 4
    totals: dict[tuple[int, int], list[int]] = defaultdict(list)
    for trial in range(TRIALS):
        seen: set[int] = set()
        with (folder / f"{method}-{trial}.csv").open() as f:
            current: list[int] = []
            for split, ident, name, step, value in csv.reader(f):
                if split != "holdout" or name != work:
                    continue
                i = int(ident)
                if i != len(seen) or i >= N:
                    raise ValueError("Unpaired ID")
                if step == "stats":
                    if len(current) != steps:
                        raise ValueError("Truncated trace")
                    seen.add(i)
                    current = []
                else:
                    if int(step) != len(current) or int(value) <= 0:
                        raise ValueError("Invalid sample")
                    current.append(int(value))
                    totals[i, int(step)].append(sum(current))
        if len(seen) != N or current:
            raise ValueError("Incomplete trial")
    return [[median(totals[i, step]) for i in range(N)] for step in range(steps)]


def report(folder: Path, size: int) -> None:
    print("work,method,first_ratio,last_ratio,first_positive_prefix,final_saving_us")
    for work in workloads(size):
        if work == "mixed":
            continue
        base = prefixes(folder, "base", size, work)
        for method in METHODS[1:]:
            alt = prefixes(folder, method, size, work)
            savings = [(sum(a) - sum(b)) / N for a, b in zip(base, alt, strict=True)]
            cross = next((i for i, v in enumerate(savings, 1) if v > 0), None)
            ratios = [median(x / y for x, y in zip(base[k], alt[k], strict=True)) for k in (0, -1)]
            print(
                work,
                method,
                *[round(r, 3) for r in ratios],
                cross,
                round(savings[-1] / 1000, 3),
                sep=",",
            )


if __name__ == "__main__":
    report(Path(sys.argv[1]), int(sys.argv[2]))
