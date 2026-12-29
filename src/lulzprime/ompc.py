"""Opt-in OMPC v1.33.7lulz Annex B.2 replay. Outputs are NOT primes."""

from bisect import bisect_left
from collections import Counter
from collections.abc import Iterator
from functools import lru_cache
from itertools import pairwise
from math import exp, isqrt, log
from random import Random


def _prefix() -> Iterator[int]:
    """Odd-only Eratosthenes; position i represents 2*i+1."""
    limit = 1_299_709
    composite = bytearray((limit + 1) // 2)
    for p in range(3, isqrt(limit) + 1, 2):
        if not composite[p // 2]:
            start = p * p // 2
            composite[start::p] = b"\1" * len(range(start, len(composite), p))
    yield 2
    for i in range(1, len(composite)):
        if not composite[i]:
            yield 2 * i + 1


@lru_cache(maxsize=1)
def _calibration() -> tuple[tuple[int, float], ...]:
    counts = Counter(b - a for a, b in pairwise(_prefix()))
    total = sum(counts.values())
    if (total, counts[1], max(counts)) != (99_999, 1, 114):
        raise RuntimeError("Unexpected Annex calibration prefix")
    return tuple((g, counts[g] / total) for g in sorted(counts))


class _Sampler:
    """Inverse CDF with stable log weights and the Annex's inclusive boundary."""

    def __init__(self, base: tuple[tuple[int, float], ...]) -> None:
        self.gaps = tuple(g for g, _ in base)
        self.terms = tuple((log(g), log(p)) for g, p in base)
        self.neutral = self._cdf(0.0)

    def _cdf(self, power: float) -> list[float]:
        scores = [intercept + power * slope for slope, intercept in self.terms]
        peak = max(scores)
        running = 0.0
        result = []
        for score in scores:
            running += exp(score - peak)
            result.append(running)
        return result

    def gap(self, power: float, uniform: float) -> int:
        cumulative = self._cdf(power) if power else self.neutral
        return self.gaps[bisect_left(cumulative, cumulative[-1] * uniform)]


def _replay(steps: int, seed: int, feedback: bool) -> Iterator[int]:
    q = 2
    yield q
    if steps == 1:
        return
    sampler = _Sampler(_calibration())
    rng = Random(seed)
    for destination in range(2, steps + 1):
        power = 0.0
        if feedback and q >= 3:
            density = (q / log(q)) / destination
            gain = 5.0 * (1.0 - exp(-destination / 200_000.0))
            power = gain * (1.0 - density)
        q += sampler.gap(power, rng.random())
        yield q


def iter_reference(steps: int, *, seed: int = 42, feedback: bool = True) -> Iterator[int]:
    """Stream simulated positions starting at 2; feedback=False is a control."""
    if type(steps) is not int or type(seed) is not int or type(feedback) is not bool:
        raise TypeError("steps and seed must be integers; feedback must be a bool")
    if steps < 1:
        raise ValueError("steps must be positive")
    return _replay(steps, seed, feedback)


def simulate_reference(steps: int, *, seed: int = 42, feedback: bool = True) -> list[int]:
    """Materialize iter_reference; these positions are not exact prime lookups."""
    return list(iter_reference(steps, seed=seed, feedback=feedback))
