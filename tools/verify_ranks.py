"""Exhaustive offline parity test of public installed batch calls, not an RSS trial."""

import sys
from itertools import compress, islice
from math import isqrt

from lulzprime import PrimeIndex


def check(profile: str, path: str) -> None:
    with PrimeIndex.open(profile=profile, path=path) as index:
        limit = index.max_integer
        flags = bytearray(b"\1") * (limit + 1)
        flags[:2] = bytes(2)
        for p in range(2, isqrt(limit) + 1):
            if flags[p]:
                flags[p * p :: p] = bytes((limit - p * p) // p + 1)
        primes = compress(range(limit + 1), flags)
        for first in range(1, index.max_rank + 1, 1024):
            ranks = range(first, min(first + 1024, index.max_rank + 1))
            expected = list(islice(primes, len(ranks)))
            if index.resolve_many(ranks) != expected:
                raise ValueError(f"{profile}: incorrect block starting at {first}")
        if next(primes, None) is not None:
            raise ValueError("Incomplete rank coverage")
        print(profile, index.max_rank, "public answers verified")


if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2])
