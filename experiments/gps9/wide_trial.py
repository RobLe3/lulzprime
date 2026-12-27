"""Single-call LPXI 2 study, including full public call cost on both readers."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import time
from pathlib import Path
from random import Random
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from wide import LAYOUTS, WideBatch, WideIndex  # noqa: E402

SIZES = {"reach4": 32, "reach100": 4}
READERS = {"scalar_first": WideIndex, "shared": WideBatch}
WORK = ("cluster", "uniform")
SPLITS = ("study", "holdout")
COUNT = 64
TRIALS = 6


def generate(folder: Path, name: str, library: str) -> None:
    from reference import oracle

    nth = oracle(library)
    spec = LAYOUTS[name]
    with (folder / "inputs.jsonl").open("x") as f:
        for split in SPLITS:
            for i in range(COUNT):
                for work in WORK:
                    rng = Random(f"lp2:share:{name}:{split}:{i}:{work}")
                    if work == "cluster":
                        start = rng.randint(1, spec.limit - 1023)
                        population = range(start, start + 1024)
                    else:
                        population = range(1, spec.limit + 1)
                    ranks = rng.sample(population, SIZES[name])
                    expected = [nth(n) for n in ranks]
                    if min(expected) < 2:
                        raise ValueError("Invalid reference")
                    print(json.dumps([split, i, work, ranks, expected]), file=f)


def worker(folder: Path, name: str, table: str, method: str, trial: int) -> None:
    with (
        READERS[method].open(profile=name, path=table) as reader,
        (folder / "inputs.jsonl").open() as f,
        (folder / f"{method}-{trial}.csv").open("x") as g,
    ):
        out = csv.writer(g)
        for line in f:
            split, i, work, ranks, expected = json.loads(line)
            start = time.perf_counter_ns()
            values = reader.resolve_many(ranks)
            elapsed = time.perf_counter_ns() - start
            if values != expected:
                raise ValueError((name, method, split, i, work))
            out.writerow([split, i, work, elapsed])


def summarize(folder: Path, name: str) -> None:
    observations: dict[tuple[str, int, str, int, str], int] = {}
    for method in READERS:
        for trial in range(TRIALS):
            with (folder / f"{method}-{trial}.csv").open() as f:
                for split, identifier, work, ns in csv.reader(f):
                    key = method, trial, split, int(identifier), work
                    if key in observations or int(ns) <= 0:
                        raise ValueError("Repeated or invalid measurement")
                    observations[key] = int(ns)
    if len(observations) != len(READERS) * TRIALS * len(SPLITS) * COUNT * len(WORK):
        raise ValueError("Incomplete matrix")
    with (folder / "summary.csv").open("x") as g:
        writer = csv.writer(g)
        writer.writerow(
            [
                "profile",
                "size",
                "split",
                "work",
                "base_ns",
                "base_p95",
                "shared_ns",
                "shared_p95",
                "shared_ranks_per_s",
                "ratio",
                "low",
                "high",
            ]
        )
        for split in SPLITS:
            for work in WORK:
                a, b = (
                    [
                        median(observations[method, j, split, i, work] for j in range(TRIALS))
                        for i in range(COUNT)
                    ]
                    for method in READERS
                )
                ratios = [x / y for x, y in zip(a, b, strict=True)]
                rng = Random(f"LPXI2:{name}:{split}:{work}")
                boot = sorted(median(rng.choices(ratios, k=COUNT)) for _ in range(2000))
                writer.writerow(
                    [
                        name,
                        SIZES[name],
                        split,
                        work,
                        median(a),
                        sorted(a)[60],
                        median(b),
                        sorted(b)[60],
                        round(SIZES[name] * 1e9 / median(b)),
                        median(ratios),
                        boot[50],
                        boot[1949],
                    ]
                )


def main(folder: Path, name: str, table: str, library: str, *args: str) -> None:
    if name not in SIZES or folder.resolve().is_relative_to(HERE.parents[1]):
        raise ValueError("Use a known profile and external scratch")
    if args:
        if args == ("prepare",):
            generate(folder, name, library)
        else:
            worker(folder, name, table, args[0], int(args[1]))
        return
    folder.mkdir(mode=0o700)
    cmd = [sys.executable, "-I", "-B", __file__, str(folder), name, table, library]
    subprocess.run([*cmd, "prepare"], check=True)
    for trial in range(TRIALS):
        for method in list(READERS)[:: (-1 if trial % 2 else 1)]:
            print(trial, method, flush=True)
            subprocess.run([*cmd, method, str(trial)], check=True)
    summarize(folder, name)


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
