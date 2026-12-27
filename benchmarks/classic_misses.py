"""Check real misses separately from strict rejection. Use installed data wheels."""

import resource
import sys
import time

# Previously verified endpoints. Derive their successors independently below.
BOUNDS = {
    "offset8": (8_000_000, 141_650_939),
    "wheel32": (8_000_000, 141_650_939),
    "sparse10": (10_000_000, 179_424_673),
}


def measure(profile: str) -> None:
    from math import isqrt

    from lulzprime import CoverageError, PrimeIndex

    if sys.platform not in ("darwin", "linux"):
        raise ValueError("Unknown RSS units")
    limit, last = BOUNDS[profile]
    successor = last + 2
    while any(successor % d == 0 for d in range(3, isqrt(successor) + 1, 2)):
        successor += 2
    ranks = [limit, limit + 1, 1, limit + 1, 10, 1_000_000, 2, limit] * 128
    expected = [last, successor, 2, successor, 29, 15_485_863, 3, last] * 128

    with PrimeIndex.open(profile=profile) as strict:
        start = time.perf_counter_ns()
        try:
            strict.resolve_many(ranks)
        except CoverageError:
            rejected = time.perf_counter_ns() - start
        else:
            raise ValueError("Strict misses must not fall through")
    with PrimeIndex.open(profile=profile, on_miss="classic") as explicit:
        start = time.perf_counter_ns()
        actual = explicit.resolve_many(ranks)
        resolved = time.perf_counter_ns() - start
        if actual != expected:
            raise ValueError("Incorrect fallback results")
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(profile, successor, rejected, resolved, peak * (1024 if sys.platform == "linux" else 1))


def run() -> None:
    import itertools
    import subprocess
    from statistics import median

    results: dict[str, list[list[int]]] = {name: [] for name in BOUNDS}
    print("profile successor strict_ns fallback_ns peak_bytes", flush=True)
    for order in itertools.permutations(BOUNDS):
        for profile in order:
            line = subprocess.check_output(
                [sys.executable, "-I", "-B", __file__, profile], text=True, timeout=600
            )
            print(line.strip(), flush=True)
            name, *numbers = line.split()
            results[name].append(list(map(int, numbers)))
    for profile, rows in results.items():
        if len(rows) != 6:
            raise ValueError("Missing trials")
        print(
            profile,
            "strict median ns",
            median(r[1] for r in rows),
            "fallback median ns",
            median(r[2] for r in rows),
            "max bytes",
            max(r[3] for r in rows),
        )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        run()
    elif len(sys.argv) == 2:
        measure(sys.argv[1])
    else:
        raise SystemExit("Run without arguments for the six-process study")
