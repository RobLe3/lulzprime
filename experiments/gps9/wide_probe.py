"""Fresh LPXI 2 readers on 1,024 recorded full-range ranks. No map generation."""

import os
import resource
import struct
import sys
import time

ROW = struct.Struct("<1024Q")


def worker(profile: str, table: str) -> None:
    if sys.platform not in ("darwin", "linux"):
        raise ValueError("Unsupported RSS units")
    start = time.perf_counter_ns()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from wide import WideIndex

    imported = time.perf_counter_ns()
    with WideIndex.open(profile=profile, path=table) as index:
        opened = time.perf_counter_ns()
        value = index.resolve(1_000_000)
        first = time.perf_counter_ns()
        if value != 15_485_863:
            raise ValueError("First answer")
        ranks = ROW.unpack(sys.stdin.buffer.read(ROW.size))
        begin = time.perf_counter_ns()
        answers = index.resolve_many(ranks)
        stop = time.perf_counter_ns()
        if ROW.pack(*answers) != sys.stdin.buffer.read(ROW.size):
            raise ValueError("Batch mismatch")
        if "lulzprime.simulator" in sys.modules:
            raise RuntimeError("OMPC import")
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(
            imported - start,
            opened - imported,
            first - opened,
            stop - begin,
            rss * (1 if sys.platform == "darwin" else 1024),
        )


def run(profile: str, table: str, source: str) -> None:
    import csv
    import subprocess
    from statistics import median

    with open(source) as f:
        rows = [
            (int(r["rank"]), int(r["prime"])) for r in csv.DictReader(f) if r["scope"] == "full"
        ]
    if len({n for n, _ in rows}) != 1024 or len(rows) != 1024:
        raise ValueError("Need distinct ranks")
    results = []
    for i in range(6):
        order = rows[173 * i :] + rows[: 173 * i]
        data = ROW.pack(*(n for n, _ in order)) + ROW.pack(*(p for _, p in order))
        line = subprocess.check_output(
            [sys.executable, "-I", "-B", __file__, profile, table], input=data
        )
        trial = list(map(int, line.split()))
        results.append(trial)
        print(profile, i, *trial, flush=True)
    print("median ns import/open/first/batch", *(median(r[i] for r in results) for i in range(4)))
    print(
        "highest peak bytes",
        max(r[4] for r in results),
        "under limit",
        sum(r[4] < 25_000_000 for r in results),
        "/6",
    )


if __name__ == "__main__":
    if len(sys.argv) == 4:
        run(*sys.argv[1:])
    elif len(sys.argv) == 3:
        worker(*sys.argv[1:])
    else:
        raise SystemExit("Pass profile, LPXI2 file, original gold CSV")
