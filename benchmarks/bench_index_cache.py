"""Compare uncached positional reads with small, per-handle page caches.

Run as a script with the path to the revision 2 offset8 file. The reference
sieve runs in a separate producer, never in the worker launcher or measured workers.
Use --holdout for a separate experiment with a bounded per-batch policy.
"""

from __future__ import annotations

import os
import struct
import sys
import time
from array import array

from bench_index_memory import peak, verify_fixture

LIMIT = 8_000_000
BATCH = struct.Struct("<1024I")
WORKLOADS = ("cluster", "duplicates", "uniform")
METHODS = ("0", "16", "64")
HOLDOUT = ("0", "16", "selective")
COUNT = 64


def reference() -> array[int]:
    """Build the reference sequence with an independent odd-number sieve."""
    from math import isqrt

    end = 141_650_939
    sieve = bytearray(b"\x01") * ((end + 1) // 2)
    sieve[0] = 0
    for p in range(3, isqrt(end) + 1, 2):
        if sieve[p // 2]:
            start = p * p // 2
            sieve[start::p] = bytes((len(sieve) - start + p - 1) // p)
    answers = array("I", [2])
    i = sieve.find(b"\x01")
    while i != -1:
        answers.append(2 * i + 1)
        i = sieve.find(b"\x01", i + 1)
    if len(answers) != LIMIT or answers[-1] != end:
        raise RuntimeError("Reference sieve has unexpected coverage")
    return answers


def corpus(holdout: bool) -> dict[str, bytes]:
    """Pair requests and reference values before launching timed workers."""
    from random import Random

    primes = reference()
    result = {}
    prefix = "lulzprime-B0-holdout" if holdout else "lulzprime-B0"
    for workload in WORKLOADS + (("mixed",) if holdout else ()):
        blocks = bytearray()
        for batch in range(COUNT):
            rng = Random(f"{prefix}:{workload}:{batch}")
            if workload == "cluster":
                span = 8192 if holdout else 4096
                start = rng.randint(1, LIMIT + 1 - span)
                ranks = rng.sample(range(start, start + span), 1024)
            elif workload == "duplicates":
                ranks = rng.sample(range(1, LIMIT + 1), 32) * 32
                rng.shuffle(ranks)
            elif workload == "mixed":
                # Stress test: the first half is repetitive; the second half is not.
                ranks = rng.sample(range(1, LIMIT + 1), 32) * 16
                rng.shuffle(ranks)
                ranks.extend(rng.sample(range(1, LIMIT + 1), 512))
            else:
                ranks = rng.sample(range(1, LIMIT + 1), 1024)
            blocks.extend(BATCH.pack(*ranks))
            blocks.extend(BATCH.pack(*(primes[n - 1] for n in ranks)))
        result[workload] = bytes(blocks)
    return result


def measure(path: str, method: str) -> None:
    """Check all answers outside the timed region. Cache lifetime is 64 batches."""
    from functools import lru_cache

    import lulzprime

    with open(path, "rb") as stream:
        verify_fixture(stream)
        fd = stream.fileno()

        selective = method == "selective"
        pages = 16 if selective else int(method)
        use_pages = bool(pages)

        @lru_cache(maxsize=pages)
        def page(number: int) -> bytes:
            return os.pread(fd, 4096, number * 4096)

        def lookup(n: int) -> int:
            if n == 1:
                return 2
            i = n - 1
            base_pos = 16 + 4 * (i // 32)
            pos = 1_000_016 + i
            base: int
            if use_pages:
                # The aligned 4-byte base never straddles a 4096-byte page.
                base = struct.unpack_from("<i", page(base_pos >> 12), base_pos & 4095)[0]
                correction = page(pos >> 12)[pos & 4095]
            else:
                base = struct.unpack("<i", os.pread(fd, 4, base_pos))[0]
                correction = os.pread(fd, 1, pos)[0]
            return base + 18 * (i % 32) + 2 * correction

        for batch in range(COUNT):
            ranks = BATCH.unpack(sys.stdin.buffer.read(BATCH.size))
            start = time.perf_counter_ns()
            # Include classification and per-batch memoization in the timer.
            # A mistaken hint changes only speed, not the ranks or output order.
            repeated = False
            if selective:
                use_pages = max(ranks) - min(ranks) < 8192
                repeated = not use_pages and len(set(ranks[:64])) <= 40
            if repeated:
                memo = lru_cache(maxsize=64)(lookup)
                values = [memo(n) for n in ranks]
                memo.cache_clear()
                del memo
            else:
                values = [lookup(n) for n in ranks]
            elapsed = time.perf_counter_ns() - start
            if BATCH.pack(*values) != sys.stdin.buffer.read(BATCH.size):
                raise ValueError(f"Incorrect batch {batch}")
            print(lulzprime.__version__, batch, elapsed, peak(), sep=",")
            del values, ranks


def main() -> None:
    """Pair the same batches across methods and balance execution order."""
    if sys.argv[1:] in (["--corpus"], ["--corpus", "--holdout"]):
        for blocks in corpus(len(sys.argv) == 3).values():
            sys.stdout.buffer.write(blocks)
        return
    if len(sys.argv) == 3 and sys.argv[2] in METHODS + HOLDOUT:
        measure(sys.argv[1], sys.argv[2])
        return
    holdout = sys.argv[2:] == ["--holdout"]
    if len(sys.argv) != 2 and not holdout:
        raise SystemExit("usage: bench_index_cache.py /path/to/offset8.bin [--holdout]")
    import itertools
    import subprocess

    # Keep the reference sieve out of the parent: on Linux its resident
    # pages at fork can set a floor on the measured child's peak.
    raw = subprocess.check_output([sys.executable, __file__, "--corpus", *sys.argv[2:]])
    names = WORKLOADS + (("mixed",) if holdout else ())
    size = COUNT * BATCH.size * 2
    if len(raw) != len(names) * size:
        raise ValueError("Incomplete corpus")
    data = {name: raw[i * size : (i + 1) * size] for i, name in enumerate(names)}
    del raw
    print("workload,trial,method,version,batch,ns,peak_bytes")
    for trial, order in enumerate(itertools.permutations(HOLDOUT if holdout else METHODS)):
        for workload in data:
            for method in order:
                output = subprocess.check_output(
                    [sys.executable, "-B", "-s", __file__, sys.argv[1], method],
                    input=data[workload],
                )
                for line in output.decode().splitlines():
                    print(workload, trial, method, line, sep=",")


if __name__ == "__main__":
    main()
