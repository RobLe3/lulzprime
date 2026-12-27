"""Check exact diagnostic controls and report OMPC drift independently."""

import hashlib
import json
import sys
from collections.abc import Callable
from functools import partial

import lulzprime as lp
from lulzprime.diagnostics import simulator_diagnostics, verify_range, verify_resolution
from lulzprime.pi import pi


def must_reject(check: Callable[[], bool]) -> None:
    try:
        check()
    except AssertionError:
        return
    raise ValueError("Invalid diagnostic control was accepted")


def exact_controls() -> None:
    if not verify_resolution(lp.resolve(10), 10, pi, lp.is_prime):
        raise ValueError("Correct rank rejected")
    must_reject(lambda: verify_resolution(30, 10, pi, lp.is_prime))
    must_reject(lambda: verify_resolution(31, 10, pi, lp.is_prime))
    primes = lp.between(10, 20)
    if primes != [11, 13, 17, 19] or not verify_range(primes, lp.is_prime):
        raise ValueError("Interval check failed")
    for invalid in ([11, 12], [13, 11], [11, 11]):
        must_reject(partial(verify_range, invalid, lp.is_prime))


def sample() -> int:
    exact_controls()
    print("Exact controls passed", lp.__version__, sys.version.split()[0])
    failed = 0
    for seed in (42, 1337, 2026):
        seq = lp.simulate(10_000, seed=seed)
        if not isinstance(seq, list) or seq != list(
            lp.simulate(10_000, seed=seed, as_generator=True)
        ):
            raise ValueError("List and generator differ")
        print("sequence", seed, hashlib.sha256(json.dumps(seq).encode()).hexdigest())
        for size in (200, 2000, 10_000):
            obs = simulator_diagnostics(seq[:size], pi)
            ratio = pi(seq[size - 1]) / size
            acceptable = abs(1 - ratio) < 0.15
            if obs["density_ratio"] != ratio or obs["convergence_acceptable"] != acceptable:
                raise ValueError("Reported diagnostic disagrees with threshold")
            print("density", seed, size, ratio, "within" if acceptable else "outside")
            failed += int(not acceptable)
    print(f"Outside the density window: {failed}/9")
    return failed


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--require-all"]):
        raise SystemExit("Usage: diagnostic_sample.py [--require-all]")
    if sample() and "--require-all" in sys.argv:
        raise SystemExit("Not all OMPC checkpoints met the density threshold")
