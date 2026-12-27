"""Offline one-worker comparison with public primesieve and primecount C functions."""

from __future__ import annotations

import sys
import time
from array import array
from collections.abc import Callable, Iterator
from pathlib import Path

SPARSE_SIZE = 0
MODES: tuple[str, ...] = ("sparse10", "primesieve", "offset8", "primecount")
COUNT = 64


def cases() -> Iterator[tuple[str, str, int, int]]:
    for split in ("study", "holdout"):
        if SPARSE_SIZE:
            for work in (
                "cluster",
                "ordered",
                "uniform",
                "duplicates",
                "edges",
                "anchors",
                "mixed",
            ):
                for batch in range(COUNT):
                    yield split, work, SPARSE_SIZE, batch
            continue
        for workload in ("cluster", "uniform"):
            for size in (1, 32, 256):
                if workload == "uniform" and size > 32:
                    continue
                for batch in range(COUNT):
                    yield split, workload, size, batch


def prepare(folder: Path) -> None:
    from math import isqrt
    from random import Random

    end = 179_424_673
    flags = bytearray(b"\1") * ((end + 1) // 2)
    for p in range(3, isqrt(end) + 1, 2):
        if flags[p // 2]:
            start = p * p // 2
            flags[start::p] = bytes((len(flags) - 1 - start) // p + 1)
    primes = array("I", [2])
    i = flags.find(b"\1", 1)
    while i >= 0:
        primes.append(2 * i + 1)
        i = flags.find(b"\1", i + 1)
    if len(primes) != 10_000_000 or primes[-1] != end:
        raise ValueError("Invalid reference")
    for sparse in ((True,) if SPARSE_SIZE else (True, False)):
        limit = len(primes) if sparse else 8_000_000
        with (folder / f"tasks-{sparse}").open("xb") as f:
            for split, work, size, batch in cases():
                prefix = "LPXI:sparse:v1" if SPARSE_SIZE else "LPXI:control"
                label = "cluster" if work == "ordered" else work
                rng = Random(f"{prefix}:{limit}:{split}:{label}:{size}:{batch}")
                if work in ("cluster", "ordered"):
                    width = max(1024, size)
                    low = rng.randint(1, limit - width + 1)
                    ranks = rng.sample(range(low, low + width), size)
                    if work == "ordered":
                        ranks.sort()
                elif work == "duplicates":
                    ranks = rng.choices(rng.sample(range(1, limit + 1), 32), k=size)
                elif work == "edges":
                    ranks = rng.choices(
                        [1, 2, 513, 514, 1024, 1025, 1026, 9999361, 9999362, limit - 1, limit],
                        k=size,
                    )
                elif work == "anchors":
                    ranks = [1 + 1024 * rng.randrange((limit - 1) // 1024 + 1) for _ in range(size)]
                else:
                    ranks = rng.sample(range(1, limit + 1), size)
                if work == "mixed":
                    for i in rng.sample(range(size), max(1, size // 16)):
                        ranks[i] = limit + 1
                array("I", ranks).tofile(f)
                array("I", (primes[n - 1] if n <= limit else 0 for n in ranks)).tofile(f)


def public(mode: str, library: Path, folder: Path) -> Callable[[int], int]:
    import ctypes as c

    lib = c.CDLL(str(library.resolve()))
    version = getattr(lib, mode + "_version")
    version.restype = c.c_char_p
    version.argtypes = []
    set_threads = getattr(lib, mode + "_set_num_threads")
    set_threads.argtypes = [c.c_int]
    set_threads.restype = None
    get_threads = getattr(lib, mode + "_get_num_threads")
    get_threads.argtypes = []
    get_threads.restype = c.c_int
    set_threads(1)
    if get_threads() != 1:
        raise ValueError("Unexpected thread count")
    nth = getattr(lib, mode + "_nth_prime")
    if mode == "primecount":
        if version() != b"9.1":
            raise ValueError("Wrong primecount version")
        nth.argtypes = [c.c_int64]
        nth.restype = c.c_int64
        return lambda n: int(nth(n))

    if version() != b"12.18":
        raise ValueError("Wrong primesieve version")
    nth.argtypes = [c.c_int64, c.c_uint64]
    nth.restype = c.c_uint64
    from lulzprime._index_format import ANCHOR, HEADER, SPARSE10, verify

    with (folder / SPARSE10.filename).open("rb") as f:
        verify(f, SPARSE10)
        f.seek(HEADER.size)
        anchors = list(ANCHOR.iter_unpack(f.read()))

    def select(n: int) -> int:
        left, right = anchors[(n - 1) // 1024 : (n - 1) // 1024 + 2]
        rank, p = left if n - left[0] <= right[0] - n else right
        return int(p if n == rank else nth(n - rank, p))

    return select


def worker(folder: Path, mode: str, trial: int, library: Path) -> None:
    from lulzprime import CoverageError, PrimeIndex

    scalar: Callable[[int], int]
    many: Callable[[list[int]], list[int]]
    index = None
    if mode in ("sparse10", "offset8"):
        index = PrimeIndex.open(profile=mode, path=folder / f"{mode}-v1.lpx")
        scalar = index.resolve
        many = index.resolve_many
    else:
        scalar = public(mode, library, folder)

        def batch_call(ranks: list[int]) -> list[int]:
            return [scalar(n) for n in ranks]

        many = batch_call
    sparse = mode in ("sparse10", "primesieve")
    if scalar(10) != 29:
        raise ValueError("Bad positive control")
    now = time.perf_counter_ns
    with (
        (folder / f"tasks-{sparse}").open("rb") as f,
        (folder / f"{mode}-{trial}.csv").open("x") as out,
    ):
        for split, work, size, batch in cases():
            data = array("I")
            data.fromfile(f, size * 2)
            ranks = data[:size].tolist()
            if work == "mixed" and index is None:
                continue
            start = now()
            try:
                if size == 1:
                    result = scalar(ranks[0])
                    elapsed = now() - start
                    answers = [result]
                else:
                    answers = many(ranks)
                    elapsed = now() - start
            except CoverageError:
                elapsed = now() - start
                if work != "mixed":
                    raise
            else:
                if work == "mixed" or answers != data[size:].tolist():
                    raise ValueError((mode, trial, split, work, size, batch))
            print(split, work, size, batch, elapsed, sep=",", file=out)
    if index is not None:
        index.close()


def report(folder: Path) -> None:
    import csv
    from random import Random
    from statistics import median

    samples: dict[tuple[str, str, str, int, int, int], int] = {}
    for mode in MODES:
        for trial in range(6):
            with (folder / f"{mode}-{trial}.csv").open() as f:
                for split, work, z, b, elapsed in csv.reader(f):
                    key = split, work, mode, int(z), int(b), trial
                    if key in samples:
                        raise ValueError("Duplicate batch ID")
                    samples[key] = int(elapsed)
    for reader, control in zip(MODES[::2], MODES[1::2], strict=True):
        for split, work, size, batch in cases():
            if batch:
                continue
            if work == "mixed":
                rejected = [
                    median(samples[split, work, reader, size, i, j] for j in range(6))
                    for i in range(COUNT)
                ]
                print(
                    reader,
                    "strict-reject",
                    split,
                    work,
                    size,
                    median(rejected),
                    sorted(rejected)[60],
                )
                continue
            left, right = (
                [
                    median(samples[split, work, mode, size, i, j] for j in range(6))
                    for i in range(COUNT)
                ]
                for mode in (reader, control)
            )
            ratios = [a / b for a, b in zip(right, left, strict=True)]
            rng = Random(f"paired:{reader}:{split}:{work}:{size}")
            draws = sorted(median(rng.choices(ratios, k=COUNT)) for _ in range(2000))
            print(
                reader,
                control,
                split,
                work,
                size,
                median(left),
                sorted(left)[60],
                median(right),
                sorted(right)[60],
                median(ratios),
                draws[50],
                draws[1949],
            )


def run(folder: Path, pc: Path, ps: Path) -> None:
    import subprocess

    cmd = [sys.executable, "-I", "-B", __file__]
    if SPARSE_SIZE:
        cmd.extend(["--sparse-size", str(SPARSE_SIZE)])
    cmd.append(str(folder))
    subprocess.run([*cmd, "prepare"], check=True)
    for trial in range(6):
        i = trial // 2
        order = MODES[i:] + MODES[:i]
        for mode in order[:: 1 if trial % 2 == 0 else -1]:
            subprocess.run(
                [*cmd, mode, str(trial), str(ps if mode == "primesieve" else pc)], check=True
            )
    report(folder)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sparse-size", type=int, choices=(1, 32, 256, 1024, 16384))
    parser.add_argument("folder", type=Path)
    parser.add_argument("args", nargs="+")
    options = parser.parse_args()
    SPARSE_SIZE = options.sparse_size or 0
    if SPARSE_SIZE:
        MODES = ("sparse10", "primesieve")
    target = options.folder
    if options.args == ["prepare"]:
        prepare(target)
    elif len(options.args) == 3 and options.args[0] in MODES:
        worker(target, options.args[0], int(options.args[1]), Path(options.args[2]))
    elif SPARSE_SIZE and len(options.args) == 1:
        ps = Path(options.args[0])
        run(target, ps, ps)
    elif not SPARSE_SIZE and len(options.args) == 2:
        run(target, Path(options.args[0]), Path(options.args[1]))
    else:
        parser.error("Expected DIR PRIMECOUNT PRIMESIEVE or --sparse-size SIZE DIR PRIMESIEVE")
