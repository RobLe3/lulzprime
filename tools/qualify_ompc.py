"""Portable development canary: run with python -IB after installing the core."""

import json
import random
import sys
from bisect import bisect_right
from hashlib import sha256
from importlib.metadata import distribution
from inspect import signature
from math import isqrt
from pathlib import Path

import lulzprime as lp
from lulzprime.navigation import explain, resolve_steered
from lulzprime.routing import route_many

TABLE7 = {
    25000: (320417, 27646),
    100000: (1329458, 102110),
    250000: (3509714, 250779),
    375000: (5410675, 375036),
    500000: (7352301, 498942),
}


def require(ok: object, detail: object) -> None:
    if not ok:
        raise ValueError(detail)


def navigation() -> int:
    # Build small independent truth after importing the installed code.
    size = 3000000
    flags = bytearray(b"\1") * size
    flags[:2] = bytes(2)
    for k in range(2, isqrt(size - 1) + 1):
        if flags[k]:
            flags[k * k :: k] = bytes(len(range(k * k, size, k)))
    primes = [i for i, v in enumerate(flags) if v]

    def count(x: int) -> int:
        require(0 <= x < size, x)
        return bisect_right(primes, x)

    ranks = [1, 2, 25, 26, 28, 5278, 9592, 9593, 10000, 22044, 22045, 123113, 190527]
    for n in ranks:
        p = primes[n - 1]
        require(count(p - 1) == n - 1 and count(p) == n and lp.is_prime(p), n)
        require(lp.resolve(n) == resolve_steered(n) == p, n)
        for enabled in (False, True):
            t = explain(n, steer=enabled)
            require(t.rank == n and t.prime == p and t.prime_count == n, n)
            require(t.estimate == lp.forecast(n) and t.missing == n - count(t.estimate), n)
            width = size
            for b in t.probes:
                require(b.lower < p <= b.upper and b.lower < b.point < b.upper, b)
                require(b.upper - b.lower < width and b.count == count(b.point), b)
                require(enabled or not b.steered, b)
                width = b.upper - b.lower
    for name in ("simulator", "ompc", "reference"):
        require("lulzprime." + name not in sys.modules, name)
    return len(ranks)


def main() -> None:
    require(sys.flags.isolated, "Use python -IB")
    dist = distribution("lulzprime")
    origin = Path(lp.__file__).resolve()
    require(origin == Path(str(dist.locate_file("lulzprime/__init__.py"))).resolve(), "origin")
    require(lp.__version__ == dist.version, "version")
    total = navigation()
    state = random.getstate()
    from lulzprime.ompc import iter_reference, simulate_reference
    from lulzprime.reference import control_means, replay

    require(control_means() == (8.582, 5.622), "Gate IV")
    points = list(replay())
    require([p.step for p in points] == list(range(25000, 500001, 25000)), "B.2 grid")
    for p in points:
        if p.step in TABLE7:
            require(TABLE7[p.step] == (p.position, p.prime_count), p)
        require(not p.extension and sum(v for _, v in p.gap_counts) == p.step - 1, p)
    signs = {}
    for case, expected in {
        "B1-VIII": 51549,
        "B1-VIII-reversed": 48461,
        "B2-VIII": 199321,
        "B2-VIII-reversed": 119458,
    }.items():
        signs[case] = list(replay(case))[-1].prime_count
        require(signs[case] == expected, case)
    require(state == random.getstate(), "private RNG changed global state")
    functions = (
        explain,
        resolve_steered,
        route_many,
        iter_reference,
        simulate_reference,
        control_means,
        replay,
    )
    signatures = {f.__name__: str(signature(f)) for f in functions}
    print(
        json.dumps(
            {
                "core": dist.version,
                "initializer_sha256": sha256(origin.read_bytes()).hexdigest(),
                "exact_ranks": total,
                "traces": total * 2,
                "table7": len(TABLE7),
                "reversals": signs,
                "signatures": signatures,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
