"""Make a separate public primecount 9.1 oracle for the LPXI 2 memory trial."""

import csv
import ctypes
import sys
from collections.abc import Callable
from random import Random


def oracle(library: str) -> Callable[[int], int]:
    pc = ctypes.CDLL(library)
    pc.primecount_version.restype = ctypes.c_char_p
    if pc.primecount_version() != b"9.1":
        raise ValueError("Expected primecount 9.1")
    pc.primecount_set_num_threads.argtypes = [ctypes.c_int]
    pc.primecount_set_num_threads.restype = None
    pc.primecount_set_num_threads(1)
    if pc.primecount_get_num_threads() != 1:
        raise RuntimeError("One worker required")
    nth = pc.primecount_nth_prime
    nth.argtypes = [ctypes.c_int64]
    nth.restype = ctypes.c_int64
    return lambda n: int(nth(n))


def generate(profile: str, library: str, destination: str) -> None:
    stride, limit, marker = {
        "reach4": (1024, 4_554_488_833, 1_000_000_000),
        "reach100": (33554, 100_002_697_455, 100_000_000_000),
    }[profile]
    nth = oracle(library)
    ranks = {1, 2, 3, 10, 1_000_000, marker, limit - 1, limit}
    for block in (1, 255, 256, (limit - 1) // stride - 1):
        for offset in (0, 1, stride // 2, stride // 2 + 1, stride - 1):
            ranks.add(1 + block * stride + offset)
    rng = Random(f"lp2:independent:{profile}")
    while len(ranks) < 1024:
        ranks.add(rng.randint(1, limit))
    ordered = sorted(ranks)
    rng.shuffle(ordered)
    with open(destination, "x", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["scope", "rank", "prime"])
        for n in ordered:
            value = nth(n)
            if value <= 1:
                raise ValueError("Public control failure")
            writer.writerow(["full", n, value])
    print("Independent primecount sample", profile, len(ordered))


if __name__ == "__main__":
    generate(*sys.argv[1:])
