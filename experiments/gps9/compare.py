"""Matched cross-call cache study on an installed sparse10 core, not a memory probe."""

from __future__ import annotations

import csv
import json
import runpy
import subprocess
import sys
import time
from array import array
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import median
from typing import Any

HERE = Path(__file__).resolve().parent
LIMIT = 10_000_000
METHODS = ("base", "immediate", "second", "answers", "adaptive")
N = 64
TRIALS = 6


def workloads(size: int) -> list[str]:
    if size == 1:
        return ["scalar", "shift"]
    names = ["ordered", "cluster", "four", "duplicates", "mixed"]
    if size <= 32:
        names += ["uniform", "loop"]
    return names


def prepare(
    folder: Path, size: int, names: list[str] | None = None, seed: str = "pages-v1"
) -> None:
    names = workloads(size) if names is None else names
    sieve = runpy.run_path(str(HERE.parents[1] / "tools/build_index.py"))["independent"]
    primes = array("I", sieve(179_424_673))
    if len(primes) != LIMIT or primes[-1] != 179_424_673:
        raise ValueError("Reference length")
    width = max(size, 1024)
    with (folder / "cases.jsonl").open("x") as f:
        for split in ("study", "holdout"):
            for i in range(N):
                for name in names:
                    key = "cluster" if name in ("ordered", "loop") else name
                    rng = Random(f"{seed}:{size}:{split}:{i}:{key}")
                    starts = rng.sample(range(1, LIMIT - width + 1), 4)
                    calls: list[list[int]] = []
                    for step in range(48 if size == 1 else 4):
                        ranks = rng.sample(range(starts[0], starts[0] + width), size)
                        if name == "four":
                            ranks = [
                                n
                                for start in starts
                                for n in rng.sample(range(start, start + width), size // 4)
                            ]
                            rng.shuffle(ranks)
                        elif name == "duplicates":
                            if step:
                                ranks = calls[0].copy()
                            else:
                                ranks = rng.choices(ranks[: min(size, 16)], k=size)
                        elif name == "uniform" or (name == "shift" and 16 <= step < 32):
                            ranks = rng.sample(range(1, LIMIT + 1), size)
                        elif name == "mixed":
                            ranks[-1] = LIMIT + 1
                        calls.append(ranks)
                    if name == "ordered":
                        for ranks in calls:
                            ranks.sort()
                    expected = (
                        [[primes[n - 1] for n in ranks] for ranks in calls]
                        if name != "mixed"
                        else []
                    )
                    print(json.dumps([split, i, name, calls, expected]), file=f)


def worker(folder: Path, method: str, trial: int, path: str) -> None:
    from lulzprime import PrimeIndex

    pages = runpy.run_path(str(HERE / "sparse_pages.py"))["SparsePages"]
    reader: Any = (
        PrimeIndex.open(profile="sparse10", path=path)
        if method == "base"
        else pages.open(path=path, policy=method)
    )
    measure(reader, folder, method, trial)


def measure(
    reader: Any, folder: Path, method: str, trial: int, names: list[str] | None = None
) -> None:
    from lulzprime import CoverageError

    with (
        reader,
        (folder / "cases.jsonl").open() as source,
        (folder / f"{method}-{trial}.csv").open("x") as out,
    ):
        writer = csv.writer(out)
        for line in source:
            split, i, name, calls, oracle = json.loads(line)
            if names is not None and name not in names:
                continue
            if method != "base":
                reader.reset()
            for step, ranks in enumerate(calls):
                start = time.perf_counter_ns()
                try:
                    if name in ("scalar", "shift", "loop"):
                        result = [reader.resolve(n) for n in ranks]
                    else:
                        result = reader.resolve_many(ranks)
                except CoverageError:
                    elapsed = time.perf_counter_ns() - start
                    if name != "mixed":
                        raise
                else:
                    elapsed = time.perf_counter_ns() - start
                    if name == "mixed" or result != oracle[step]:
                        raise ValueError((method, trial, split, i, name, step))
                writer.writerow((split, i, name, step, elapsed))
            stats = reader.stats() if method != "base" else {}
            writer.writerow((split, i, name, "stats", json.dumps(stats, sort_keys=True)))


def summarize(
    folder: Path, size: int, methods: tuple[str, ...] = METHODS, names: list[str] | None = None
) -> None:
    names = workloads(size) if names is None else names
    totals: dict[tuple[str, str, str, int], list[int]] = defaultdict(list)
    counters: dict[tuple[str, str, str], dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for method in methods:
        for trial in range(TRIALS):
            by_id: dict[tuple[str, str, int], list[int]] = defaultdict(list)
            with (folder / f"{method}-{trial}.csv").open() as f:
                for split, identifier, work, step, value in csv.reader(f):
                    key = (split, work, int(identifier))
                    if step == "stats":
                        samples = by_id.pop(key)
                        if len(samples) != (48 if size == 1 else 4):
                            raise ValueError("Missing step")
                        totals[(method, *key)].append(sum(samples))
                        if not trial:
                            for field, count in json.loads(value).items():
                                counters[method, split, work][field] += count
                    else:
                        if int(step) != len(by_id[key]):
                            raise ValueError("Unexpected step")
                        by_id[key].append(int(value))
            if by_id:
                raise ValueError("Missing counters")
    if len(totals) != N * 2 * len(names) * len(methods) or any(
        len(v) != TRIALS for v in totals.values()
    ):
        raise ValueError("Incomplete pairing")
    with (folder / "summary.csv").open("x") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "split",
                "work",
                "method",
                "median_ns",
                "p95_ns",
                "ranks_s",
                "ratio",
                "low",
                "high",
                "builds",
                "hits",
                "new_offsets",
                "evictions",
                "bypasses",
                "answer_hits",
            ]
        )
        for split in ("study", "holdout"):
            for work in names:
                base = [median(totals["base", split, work, i]) for i in range(N)]
                for method in methods:
                    sample = [median(totals[method, split, work, i]) for i in range(N)]
                    ratios = [a / b for a, b in zip(base, sample, strict=True)]
                    rng = Random(f"LP-pages:{size}:{split}:{work}")
                    boot = sorted(median(rng.choices(ratios, k=N)) for _ in range(2000))
                    counts = counters[method, split, work]
                    speed = round((48 if size == 1 else 4 * size) * 1e9 / median(sample))
                    out.writerow(
                        [
                            split,
                            work,
                            method,
                            median(sample),
                            sorted(sample)[60],
                            speed if work != "mixed" else "",
                            median(ratios),
                            boot[50],
                            boot[1949],
                            *(
                                counts[k]
                                for k in (
                                    "builds",
                                    "hits",
                                    "new_offsets",
                                    "evictions",
                                    "bypasses",
                                    "answer_hits",
                                )
                            ),
                        ]
                    )


def run(folder: Path, size: int, path: str) -> None:
    if folder.resolve().is_relative_to(HERE.parents[1]):
        raise ValueError("Use external storage")
    folder.mkdir(mode=0o700)
    cmd = [sys.executable, "-I", "-B", __file__, str(folder), str(size), path]
    subprocess.run([*cmd, "prepare"], check=True)
    for trial in range(TRIALS):
        start = trial // 2
        order = METHODS[start:] + METHODS[:start]
        for name in order[:: (-1 if trial % 2 else 1)]:
            print(trial, name, flush=True)
            subprocess.run([*cmd, name, str(trial)], check=True)
    summarize(folder, size)


if __name__ == "__main__":
    target = Path(sys.argv[1])
    count = int(sys.argv[2])
    if count not in (1, 32, 256, 1024, 16384):
        raise SystemExit("Unsupported size")
    if len(sys.argv) == 4:
        run(target, count, sys.argv[3])
    elif sys.argv[4] == "prepare":
        prepare(target, count)
    else:
        worker(target, sys.argv[4], int(sys.argv[5]), sys.argv[3])
