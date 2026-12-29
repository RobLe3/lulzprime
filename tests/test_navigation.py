"""The counter and certification, never a heuristic, determine the answer."""

from bisect import bisect_right
from math import isqrt

import pytest

from lulzprime import navigation
from lulzprime.navigation import _correct, explain, resolve_steered
from lulzprime.pi import pi

PRIMES = [n for n in range(2, 5001) if all(n % d for d in range(2, isqrt(n) + 1))]


def oracle(x):
    assert x <= 5000
    return bisect_right(PRIMES, x)


@pytest.mark.parametrize("steer", [False, True])
def test_certified_progress(steer):
    for n, p in enumerate(PRIMES[:400], 1):
        for guess in [2, p, 4000]:
            probes = []
            assert _correct(n, guess, oracle, steer, probes) == p
            width = 5001
            for b in probes:
                assert b.lower < b.point < b.upper
                assert b.lower < p <= b.upper
                assert b.upper - b.lower < width
                assert oracle(b.point) == b.count
                width = b.upper - b.lower
            assert sum(b.steered for b in probes) <= (6 if steer else 0)


def test_recover_plateau():
    t = explain(10000)
    assert (t.estimate, t.estimate_count, t.missing) == (104307, 9960, 40)
    assert t.probes[-1].point == 104733 and t.probes[-1].count == 10000
    assert t.prime == 104729 and t.prime_count == pi(t.prime) == 10000
    assert any(p.steered and p.count > t.rank for p in t.probes)
    control = explain(10000, steer=False)
    assert control.prime == t.prime and not any(p.steered for p in control.probes)


@pytest.mark.parametrize(
    "n,p",
    [
        (1, 2),
        (2, 3),
        (25, 97),
        (26, 101),
        (9592, 99991),
        (9593, 100003),
        (22044, 249989),
        (22045, 250007),
    ],
)
def test_boundaries(n, p):
    assert resolve_steered(n) == p


def test_uncertified(monkeypatch):
    for wrong in (4, 5):  # composite or prime with the wrong rank
        monkeypatch.setattr(navigation, "prev_prime", lambda x, value=wrong: value)
        with pytest.raises(ArithmeticError):
            resolve_steered(2)


def test_input():
    # Historical bool rank semantics must not leak into numeric trace data.
    trace = explain(True)
    assert (trace.rank, trace.prime, trace.prime_count) == (1, 2, 1)
    assert type(trace.rank) is type(trace.prime_count) is int
    with pytest.raises(ValueError):
        explain(False)
    with pytest.raises(ValueError):
        resolve_steered(0)
    with pytest.raises(TypeError):
        explain("2")
    with pytest.raises(TypeError):
        explain(1, steer=1)


def test_stalled_proposal_is_discarded(monkeypatch):
    # Force a zero step. Reusing the last count without narrowing could hang.
    monkeypatch.setattr(navigation, "log", lambda x: 0.0)
    probes = []
    assert _correct(100, 550, oracle, True, probes) == 541
    assert len(probes) > 1
    assert all(not b.steered and b.lower < b.point < b.upper for b in probes)
    assert len({b.point for b in probes}) == len(probes)


@pytest.mark.parametrize(
    "estimate, direction", [(2, "forward"), (541, "exact"), (542, "backward"), (760, "backward")]
)
def test_explained_destination(monkeypatch, estimate, direction):
    monkeypatch.setattr(navigation, "forecast", lambda n: estimate)
    t = explain(100)
    assert t.direction == direction
    assert t.estimate_count == oracle(estimate)
    assert t.prime == 541 and t.prime_count == 100
    assert t.missing == 100 - t.estimate_count
    assert t.displacement == t.prime - estimate
