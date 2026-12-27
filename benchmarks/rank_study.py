"""Matched single-worker trials. Run with an installed core outside the checkout."""

from __future__ import annotations

import sys
import time
from array import array
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path

N = 8_000_000
SIZES = (1, 32, 256, 1024, 16384)
WORK = ("ordered", "shuffled", "uniform", "duplicates", "edges", "mixed", "small")
SPLITS = ("study", "holdout")
COUNT = 64
TRIALS = 6


def cases() -> Iterator[tuple[str, int, str, int]]:
    for split in SPLITS:
        for size in SIZES:
            for name in WORK:
                if name == "small" and size > 32:
                    continue
                for batch in range(COUNT):
                    yield split, size, name, batch


def prepare(folder: Path) -> None:
    """Materialize common inputs and answers in an independent process."""
    from math import isqrt
    from random import Random

    end = 141_650_963
    flags = bytearray(b"\1") * (end + 1)
    for p in range(2, isqrt(end) + 1):
        if flags[p]:
            flags[p * p :: p] = bytes((end - p * p) // p + 1)
    primes = array("I")
    pos = flags.find(b"\1", 2)
    while pos != -1:
        primes.append(pos)
        pos = flags.find(b"\1", pos + 1)
    if len(primes) != N + 1 or primes[N - 1] != 141_650_939 or primes[-1] != end:
        raise ValueError("Reference endpoints")
    with (folder / "dense").open("xb") as f:
        primes[:N].tofile(f)
    with (folder / "gaps").open("xb") as f:
        anchors = primes[:N:128]
        anchors.append(primes[N - 1])
        anchors.tofile(f)
        f.write(bytes(primes[i] - primes[i - 1] for i in range(1, N)))
    with (folder / "tasks").open("xb") as f:
        for split, size, name, batch in cases():
            seed = "cluster" if name in ("ordered", "shuffled") else name
            rng = Random(f"LPXI:B5:v1:{split}:{size}:{seed}:{batch}")
            if name in ("ordered", "shuffled"):
                width = max(512, 2 * size)
                low = rng.randrange(1, N + 2 - width)
                ranks = rng.sample(range(low, low + width), size)
                if name == "ordered":
                    ranks.sort()
            elif name == "edges":
                edge = [1, 2, 31, 32, 33, 1_000_000, N - 1, N]
                ranks = rng.choices(edge, k=size)
            elif name == "duplicates":
                pool = rng.sample(range(1, N + 1), min(32, max(1, size // 8)))
                ranks = rng.choices(pool, k=size)
            elif name == "small":
                ranks = rng.choices(range(1, 33), k=size)
            else:
                ranks = rng.sample(range(1, N + 1), size)
                if name == "mixed":
                    for i in rng.sample(range(size), max(1, size // 16)):
                        ranks[i] = N + 1
            array("I", ranks).tofile(f)
            array("I", (primes[n - 1] for n in ranks)).tofile(f)


def worker(folder: Path, mode: str, trial: int, path: str) -> None:
    import resource

    import lulzprime as lp

    now = time.perf_counter_ns
    start = now()
    scalar: Callable[[int], int]
    many: Callable[[Iterable[int]], list[int]]
    index = None
    if mode == "gap128":
        anchors = array("I")
        with (folder / "gaps").open("rb") as f:
            anchors.fromfile(f, N // 128 + 1)
            gaps = f.read()

        def gap(rank: int) -> int:
            if not isinstance(rank, int) or not 1 <= rank <= N:
                raise ValueError(rank)
            pos = rank - 1
            j = pos >> 7
            low = j << 7
            high = min(low + 128, N - 1)
            if pos == low:
                return anchors[j]
            if pos == high:
                return anchors[j + 1]
            if pos - low <= high - pos:
                return anchors[j] + sum(gaps[low:pos])
            return anchors[j + 1] - sum(gaps[pos:high])

        scalar = gap
    elif mode == "dense":
        dense = array("I")
        with (folder / "dense").open("rb") as f:
            dense.fromfile(f, N)

        def from_array(n: int) -> int:
            return dense[n - 1]

        scalar = from_array
    elif mode == "classic":
        scalar = lp.resolve
    else:
        index = lp.PrimeIndex.open(profile=mode, path=path)
        scalar = index.resolve
    opened = now()
    if index is not None:
        many = index.resolve_many
    elif mode == "classic":
        many = lp.resolve_many
    else:

        def from_scalar(ranks: Iterable[int]) -> list[int]:
            return [scalar(n) for n in ranks]

        many = from_scalar
    first = now()
    if scalar(10) != 29:
        raise ValueError("Incorrect first rank")
    hit = now() - first
    with (folder / f"{mode}-{trial}.csv").open("x") as out, (folder / "tasks").open("rb") as tasks:
        for split, size, name, batch in cases():
            if (mode == "classic" and name != "small") or (index is None and name == "mixed"):
                tasks.seek(size * 8, 1)
                continue
            data = array("I")
            data.fromfile(tasks, 2 * size)
            ranks = data[:size].tolist()
            answers = data[size:].tolist()
            start_ns = now()
            try:
                if size == 1:
                    value = scalar(ranks[0])
                    elapsed = now() - start_ns
                    result = [value]
                else:
                    result = many(ranks)
                    elapsed = now() - start_ns
            except lp.CoverageError:
                elapsed = now() - start_ns
                if name != "mixed":
                    raise
            else:
                if name == "mixed" or result != answers:
                    raise ValueError((mode, split, size, name, batch))
            print(split, size, name, batch, mode, trial, elapsed, sep=",", file=out)
    if index is not None:
        index.close()
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )
    print(mode, trial, opened - start, hit, peak, sep=",", flush=True)


def summarize(folder: Path, modes: list[str]) -> None:
    import csv
    from collections import defaultdict
    from math import ceil
    from random import Random
    from statistics import mean, median

    raw: dict[tuple[str, int, str, str], dict[tuple[int, int], int]] = defaultdict(dict)
    for mode in modes:
        for trial in range(TRIALS):
            with (folder / f"{mode}-{trial}.csv").open() as f:
                for split, raw_size, name, batch, m, t, ns in csv.reader(f):
                    key = (split, int(raw_size), name, m)
                    pair = (int(batch), int(t))
                    if m != mode or int(t) != trial or pair in raw[key]:
                        raise ValueError("Mismatched or duplicate trial")
                    raw[key][pair] = int(ns)
    expected = {
        (s, z, w, m)
        for s, z, w, _ in cases()
        for m in modes
        if not (m == "classic" and w != "small")
        and not (w == "mixed" and m in ("classic", "gap128", "dense"))
    }
    if set(raw) != expected:
        raise ValueError("Missing or unexpected conditions")
    times = {}
    for key, samples in raw.items():
        if len(samples) != COUNT * TRIALS:
            raise ValueError("Incomplete pairing")
        times[key] = [median(samples[i, j] for j in range(TRIALS)) for i in range(COUNT)]
    with (folder / "cold.csv").open() as f:
        costs = defaultdict(list)
        remaining = {(mode, trial) for mode in modes for trial in range(TRIALS)}
        for mode, trial_id, ns, _first, _peak in csv.reader(f):
            slot = (mode, int(trial_id))
            if slot not in remaining:
                raise ValueError("Unexpected or duplicate cold trial")
            remaining.remove(slot)
            costs[mode].append(int(ns))
        if remaining:
            raise ValueError("Missing cold trial")
    with (folder / "summary.csv").open("x") as out:
        print(
            "split,size,workload,method,median_ns,p95_ns,requests_per_s,control,ratio,lo,hi,break_even",
            file=out,
        )
        for (split, size, name, mode), values in sorted(times.items()):
            mid = median(values)
            row = [
                split,
                size,
                name,
                mode,
                mid,
                sorted(values)[ceil(0.95 * COUNT) - 1],
                round(size * 1e9 / mid) if name != "mixed" else "",
            ]
            if mode != "offset8" or name == "mixed":
                print(*row, "", "", "", "", "", sep=",", file=out)
                continue
            for other in modes:
                ref = times.get((split, size, name, other))
                if other == mode or not ref:
                    continue
                ratios = [a / b for a, b in zip(ref, values, strict=True)]
                rng = Random(f"LPXI:paired:{split}:{size}:{name}:{other}")
                resampled = sorted(median(rng.choices(ratios, k=COUNT)) for _ in range(2000))
                saved = (mean(ref) - mean(values)) / size
                # Charge the entire verified open cost, even against a preloaded control.
                amortize = ceil(mean(costs[mode]) / saved) if saved > 0 else ""
                print(
                    *row,
                    other,
                    median(ratios),
                    resampled[50],
                    resampled[1949],
                    amortize,
                    sep=",",
                    file=out,
                )


def run(folder: Path, path: str) -> None:
    import platform
    import subprocess

    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise RuntimeError("Expected a little-endian 32-bit unsigned array")
    folder.mkdir()
    cmd = [sys.executable, "-I", "-B", __file__, str(folder)]
    print(platform.platform(), platform.python_version(), platform.machine(), flush=True)
    subprocess.run([*cmd, "prepare"], check=True)
    modes = ["offset8", "gap128", "dense", "classic"]
    with (folder / "cold.csv").open("x") as out:
        for trial in range(TRIALS):
            # Each adjacent pair reverses order. Rotate the first method.
            i = trial // 2
            order = modes[i:] + modes[:i]
            for mode in order[:: 1 if trial % 2 == 0 else -1]:
                print("trial", trial, mode, flush=True)
                subprocess.run([*cmd, mode, str(trial), path], stdout=out, check=True)
    summarize(folder, modes)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    if sys.argv[2] == "prepare":
        prepare(folder)
    elif len(sys.argv) > 3:
        worker(folder, sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        run(folder, sys.argv[2])
