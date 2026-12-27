"""Fresh process probe. Generate the 1.0 reference stream in its own interpreter."""

import os
import resource
import struct
import sys
import time

BATCH = struct.Struct("<1024I")
POLICIES = ("base", "immediate", "second", "answers", "adaptive", "resident")


def worker(policy: str, path: str) -> None:
    if sys.platform not in ("darwin", "linux"):
        raise ValueError("Unknown RSS units")
    start = time.perf_counter_ns()
    from lulzprime import PrimeIndex

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from sparse_pages import SparsePages

    before = time.perf_counter_ns()
    if policy == "base":
        reader = PrimeIndex.open(profile="sparse10", path=path)
    else:
        reader = SparsePages.open(policy=policy, path=path)
    with reader:
        opened = time.perf_counter_ns()
        value = reader.resolve(1_000_000)
        first = time.perf_counter_ns()
        if value != 15_485_863:
            raise ValueError("First answer")
        # Populate every slot, including policies which need a repeat.
        for _ in range(2):
            for i in range(16):
                reader.resolve(2 + 1024 * i)
        for _ in range(5):
            ranks = BATCH.unpack(sys.stdin.buffer.read(BATCH.size))
            expected = sys.stdin.buffer.read(BATCH.size)
            if BATCH.pack(*reader.resolve_many(ranks)) != expected:
                raise ValueError("Batch")
        if "lulzprime.simulator" in sys.modules:
            raise RuntimeError("OMPC import")
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(
            before - start,
            opened - before,
            first - opened,
            rss * (1 if sys.platform == "darwin" else 1024),
        )


def run(path: str) -> None:
    import subprocess
    from statistics import median

    cmd = [sys.executable, "-I", "-B"]
    script = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../benchmarks/installed_index.py")
    )
    corpus = subprocess.check_output([*cmd, script, "--prepare", "sparse10"])
    step = 10 * BATCH.size
    if len(corpus) != 6 * step:
        raise ValueError("Reference corpus")
    results: dict[str, list[list[int]]] = {p: [] for p in POLICIES}
    for trial in range(6):
        order = POLICIES[trial // 2 :] + POLICIES[: trial // 2]
        for name in order[:: (-1 if trial % 2 else 1)]:
            line = subprocess.check_output(
                [*cmd, __file__, path, name], input=corpus[trial * step : (trial + 1) * step]
            )
            results[name].append(list(map(int, line.split())))
    for name, rows in results.items():
        print(
            name,
            "import/open/first median ns",
            *(median(row[i] for row in rows) for i in range(3)),
            "max bytes",
            max(row[3] for row in rows),
            "under limit",
            sum(row[3] < 25_000_000 for row in rows),
            "/6",
        )


if __name__ == "__main__":
    if len(sys.argv) == 2:
        run(sys.argv[1])
    else:
        worker(sys.argv[2], sys.argv[1])
