"""C2 matched 1,024-item pilot. The wheel8 control is not registered in the core."""

from __future__ import annotations

import struct
import sys
import time

N = 8_000_000
END = 141_650_939
BLOCK = struct.Struct("<1024I")
METHODS = ("offset8", "wheel32", "wheel8", "contains", "is_prime")
RANKS = ("cluster", "uniform", "duplicates")
INTEGERS = ("integer", "prime")
COUNT = 64
SPLITS = ("study", "holdout")
CONTROL_SHA = "88a87e86334fba71d353941bbcb862a81f49dbb88372ca223767adf5643c3f77"


def prepare(folder: str) -> None:
    from array import array
    from math import isqrt
    from random import Random

    flags = bytearray(b"\1") * (END + 1)
    flags[:2] = bytes(2)
    for p in range(2, isqrt(END) + 1):
        if flags[p]:
            flags[p * p :: p] = bytes((END - p * p) // p + 1)
    primes = array("I")
    i = flags.find(b"\1")
    while i >= 0:
        primes.append(i)
        i = flags.find(b"\1", i + 1)
    if len(primes) != N:
        raise ValueError("Reference mismatch")
    import hashlib
    import zlib

    from lulzprime._index_format import RESIDUES, WHEEL32

    control = WHEEL32._replace(stride=8, entries=1_000_000, directory_bytes=4_000_000)
    jumps = bytearray()
    bits = bytearray(control.data_bytes)
    for i, prime in enumerate(memoryview(primes)[3:]):
        pos, residue = divmod(prime, 30)
        if i % 8 == 0:
            jumps.extend(struct.pack("<I", pos * 8 + bits[pos].bit_count()))
        bits[pos] |= 1 << RESIDUES.index(residue)
    payload = jumps + bits
    data = control.header(zlib.crc32(payload)) + payload
    if hashlib.sha256(data).hexdigest() != CONTROL_SHA:
        raise ValueError("Unexpected wheel8 control")
    with open(f"{folder}/wheel8-v1.lpx", "xb") as f:
        f.write(data)
    with open(f"{folder}/tasks", "xb") as f:
        for split in SPLITS:
            for work in RANKS + INTEGERS:
                for batch in range(COUNT):
                    rng = Random(f"LPXI:C2:{split}:{work}:{batch}")
                    if work == "integer":
                        items = rng.sample(range(END + 1), 1024)
                    elif work == "prime":
                        items = rng.sample(primes, 1024)
                    elif work == "cluster":
                        start = rng.randint(1, N - 8191)
                        items = rng.sample(range(start, start + 8192), 1024)
                    elif work == "duplicates":
                        items = rng.choices(rng.sample(range(1, N + 1), 32), k=1024)
                    else:
                        items = rng.sample(range(1, N + 1), 1024)
                    expected = [flags[n] if work in INTEGERS else primes[n - 1] for n in items]
                    f.write(BLOCK.pack(*items))
                    f.write(BLOCK.pack(*expected))


def worker(folder: str, mode: str, trial: int) -> None:
    import resource

    import lulzprime as lp
    from lulzprime._index_format import PROFILES, WHEEL32

    if mode == "wheel8":
        # Private worker only: the control uses the same select algorithm,
        # with four times as many directory entries.
        PROFILES["wheel8"] = WHEEL32._replace(
            name="wheel8",
            kind=2,
            stride=8,
            entries=1_000_000,
            directory_bytes=4_000_000,
            sha256=CONTROL_SHA,
        )
    name = "wheel32" if mode == "contains" else mode
    index = None
    if mode != "is_prime":
        index = lp.PrimeIndex.open(profile=name, path=f"{folder}/{name}-v1.lpx")
    values: list[int] | list[bool]
    now = time.perf_counter_ns
    with open(f"{folder}/tasks", "rb") as f, open(f"{folder}/{mode}-{trial}.csv", "x") as out:
        for split in SPLITS:
            for work in RANKS + INTEGERS:
                if (mode in ("contains", "is_prime")) != (work in INTEGERS):
                    f.seek(2 * COUNT * BLOCK.size, 1)
                    continue
                for batch in range(COUNT):
                    items = list(BLOCK.unpack(f.read(BLOCK.size)))
                    start = now()
                    if index is None:
                        values = [lp.is_prime(x) for x in items]
                    elif mode == "contains":
                        values = [index.contains(x) for x in items]
                    else:
                        values = index.resolve_many(items)
                    elapsed = now() - start
                    if BLOCK.pack(*values) != f.read(BLOCK.size):
                        raise ValueError((mode, trial, split, work, batch))
                    print(split, work, batch, elapsed, sep=",", file=out)
    if index is not None:
        index.close()
    print(
        mode,
        trial,
        resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        * (1 if sys.platform == "darwin" else 1024),
        flush=True,
    )


def report(folder: str) -> None:
    import csv
    from random import Random
    from statistics import median

    raw: dict[tuple[str, str, str, int, int], int] = {}
    for mode in METHODS:
        for trial in range(6):
            with open(f"{folder}/{mode}-{trial}.csv") as f:
                for split, work, batch, elapsed in csv.reader(f):
                    key = split, work, mode, trial, int(batch)
                    if key in raw:
                        raise ValueError("Duplicate batch")
                    raw[key] = int(elapsed)
    for split in SPLITS:
        for work in RANKS + INTEGERS:
            modes = METHODS[:3] if work in RANKS else METHODS[3:]
            times = {
                m: [median(raw[split, work, m, t, b] for t in range(6)) for b in range(COUNT)]
                for m in modes
            }
            for m, values in times.items():
                print(split, work, m, "median_ns", median(values), "p95_ns", sorted(values)[60])
            reference = "wheel32" if work in RANKS else "contains"
            for m in modes:
                if m == reference:
                    continue
                ratios = [a / b for a, b in zip(times[m], times[reference], strict=True)]
                rng = Random(f"C2:{split}:{work}:{m}")
                draws = sorted(median(rng.choices(ratios, k=COUNT)) for _ in range(2000))
                print(split, work, m + "/" + reference, median(ratios), draws[50], draws[1949])


def run(folder: str) -> None:
    import subprocess

    cmd = [sys.executable, "-I", "-B", __file__, folder]
    subprocess.run([*cmd, "prepare"], check=True)
    for trial in range(6):
        i = trial // 2
        order = METHODS[i:] + METHODS[:i]
        for mode in order[:: 1 if trial % 2 == 0 else -1]:
            subprocess.run([*cmd, mode, str(trial)], check=True)
    report(folder)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        run(sys.argv[1])
    elif sys.argv[2] == "prepare":
        prepare(sys.argv[1])
    else:
        worker(sys.argv[1], sys.argv[2], int(sys.argv[3]))
