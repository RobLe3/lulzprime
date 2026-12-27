"""Check fresh installed readers. The reference producer runs in a separate process."""

import resource
import struct
import sys
import time

BATCH = struct.Struct("<1024I")
WORK = ("ordered", "shuffled", "uniform", "duplicates", "edges")
TRIALS = 6


def prepare(profile: str) -> None:
    from array import array
    from math import isqrt
    from random import Random

    from lulzprime._index_format import PROFILES

    spec = PROFILES[profile]
    end = spec.max_integer
    flags = bytearray(b"\1") * ((end + 1) // 2)
    for p in range(3, isqrt(end) + 1, 2):
        if flags[p // 2]:
            start = p * p // 2
            flags[start::p] = bytes((len(flags) - 1 - start) // p + 1)
    primes = array("I", [2])
    pos = flags.find(b"\1", 1)
    while pos >= 0:
        primes.append(2 * pos + 1)
        pos = flags.find(b"\1", pos + 1)
    assert len(primes) == spec.max_rank and primes[-1] == end
    for trial in range(TRIALS):
        rng = Random(f"LPXI:installed:{profile}:{trial}")
        low = rng.randint(1, len(primes) - 8192)
        cluster = rng.sample(range(low, low + 8192), 1024)
        duplicates = rng.sample(range(1, len(primes) + 1), 32) * 32
        rng.shuffle(duplicates)
        edges = [1, 2, 31, 32, 33, 1_000_000, len(primes) - 1, len(primes)] * 128
        for ranks in (
            sorted(cluster),
            cluster,
            rng.sample(range(1, len(primes) + 1), 1024),
            duplicates,
            edges,
        ):
            sys.stdout.buffer.write(BATCH.pack(*ranks))
            sys.stdout.buffer.write(BATCH.pack(*(primes[n - 1] for n in ranks)))


def peak() -> int:
    if sys.platform not in ("darwin", "linux"):
        raise RuntimeError("RSS units not configured for this platform")
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )


def measure(profile: str, path: str | None) -> None:
    import lulzprime

    core = peak()
    now = time.perf_counter_ns
    start = now()
    with lulzprime.PrimeIndex.open(profile=profile, path=path) as index:
        opened = now()
        high = peak()
        first_start = now()
        first = index.resolve(index.max_rank)
        hit = now()
        if first != index.max_integer:
            raise ValueError("Bad final rank")
        print(core, high, opened - start, hit - first_start)
        for _ in WORK:
            ranks = BATCH.unpack(sys.stdin.buffer.read(BATCH.size))
            start = now()
            answers = index.resolve_many(ranks)
            elapsed = now() - start
            if BATCH.pack(*answers) != sys.stdin.buffer.read(BATCH.size):
                raise ValueError("Incorrect ordered answers")
            print(peak(), elapsed)
            del ranks, answers
    if "lulzprime.simulator" in sys.modules:
        raise RuntimeError("Exact navigation loaded simulation")


def main(profile: str, path: str) -> None:
    import subprocess
    from statistics import median

    cmd = [sys.executable, "-I", "-B", __file__]
    data = subprocess.check_output([*cmd, "--prepare", profile])
    size = 2 * BATCH.size
    if len(data) != size * TRIALS * len(WORK):
        raise ValueError("Incomplete inputs")
    results: dict[str, list[list[int]]] = {"installed": [], "file": []}
    times: dict[tuple[str, str], list[int]] = {}
    for trial in range(TRIALS):
        order = list(WORK)
        order = order[trial % len(WORK) :] + order[: trial % len(WORK)]
        blocks = b"".join(
            data[i * size : (i + 1) * size]
            for i in (trial * len(WORK) + WORK.index(name) for name in order)
        )
        for mode in list(results)[:: 1 if trial % 2 else -1]:
            args = [path] if mode == "file" else []
            raw = subprocess.check_output([*cmd, "--worker", profile, *args], input=blocks)
            header, *rows = [list(map(int, row.split())) for row in raw.decode().splitlines()]
            for name, (_rss, ns) in zip(order, rows, strict=True):
                times.setdefault((mode, name), []).append(ns)
            results[mode].append([*header, max(row[0] for row in rows)])
    passed = True
    for mode, measurements in results.items():
        core, high, cold, first, peaks = zip(*measurements, strict=True)
        successes = sum(x < 25_000_000 for x in peaks)
        print(
            profile,
            mode,
            "core",
            max(core),
            "verified",
            max(high),
            "peak",
            max(peaks),
            f"below_limit={successes}/{TRIALS}",
            "open_ns",
            median(cold),
            "first_ns",
            median(first),
        )
        print("batch_ns", {name: median(times[mode, name]) for name in WORK})
        passed &= successes == TRIALS
    if not passed:
        raise SystemExit("Reader memory gate failed")


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        measure(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "--prepare":
        prepare(sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2])
