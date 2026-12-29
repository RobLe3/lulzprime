"""Opt-in OMPC experiments. Simulated positions are not prime answers.

Use replay() for published checkpoints and the true counts through them.
No benchmark controls, external fixtures or reference outputs are imported.
"""

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import islice, pairwise
from math import exp, log
from random import Random
from types import MappingProxyType

from .ompc import _prefix, _Sampler, iter_reference
from .pi import pi


@dataclass(frozen=True)
class Experiment:
    name: str
    calibration: int
    seed: int
    gain: int
    tau: int
    steps: int
    stride: int
    edition: str = "OMPC v1.33.7lulz"


EXPERIMENTS = MappingProxyType(
    {
        case.name: case
        for case in (
            Experiment("B1-V", 100000, 42, 5, 100000, 200000, 20000),
            *(Experiment(f"B1-VI-{g}", 50000, 123, g, 50000, 50000, 10000) for g in (1, 3, 5, 10)),
            Experiment("B1-VII", 100000, 999, 5, 100000, 100000, 100000),
            Experiment("B1-VIII", 50000, 777, 5, 50000, 50000, 10000),
            Experiment("B1-VIII-reversed", 50000, 777, -5, 50000, 50000, 10000),
            Experiment("B2-VIII", 50000, 12345, 5, 100000, 200000, 20000),
            Experiment("B2-VIII-reversed", 50000, 12345, -5, 100000, 200000, 20000),
            Experiment("B1-X", 10000, 12345, 5, 200000, 10000, 10000),
            Experiment("B2-V", 100000, 42, 5, 200000, 500000, 25000),
        )
    }
)


@dataclass(frozen=True)
class Observation:
    experiment: Experiment
    step: int
    position: int
    prime_count: int
    signal: float
    gap_counts: tuple[tuple[int, int], ...]
    extension: bool

    @property
    def signed_error_percent(self) -> float:
        return 100 * (self.prime_count - self.step) / self.step


def control_means() -> tuple[float, float]:
    """Gate IV, p. 52: reset the same private seed for each 1,000-draw group."""
    sampler = _Sampler(((2, 0.1), (4, 0.15), (6, 0.25), (8, 0.2), (10, 0.15), (12, 0.15)))

    def sample(w: float) -> float:
        rng = Random(42)
        return sum(sampler.gap(5 * (1 - w), rng.random()) for _ in range(1000)) / 1000

    return sample(0.8), sample(1.2)


def _signal(q: int, n: int) -> float:
    return (q / log(q)) / n if q >= 3 else 1.0


def _positions(case: Experiment, stop: int) -> Iterator[int]:
    if case.name == "B2-V":
        yield from iter_reference(stop, seed=case.seed)
        return
    pairs = pairwise(islice(_prefix(), case.calibration))
    counts = Counter(b - a for a, b in pairs)
    sampler = _Sampler(tuple((g, counts[g] / (case.calibration - 1)) for g in sorted(counts)))
    rng = Random(case.seed)
    q = 2
    yield q
    for n in range(2, stop + 1):
        gain = case.gain * (1 - exp(-n / case.tau))
        q += sampler.gap(gain * (1 - _signal(q, n)), rng.random())
        yield q


def replay(name: str = "B2-V", *, extend: bool = False) -> Iterator[Observation]:
    """Yield named reference diagnostics. Only B2-V allows the post-paper extension.

    The signal uses the previous position and destination rank. Exact counts
    evaluate the newly simulated position; they never guide the simulation.
    """
    if not isinstance(name, str) or type(extend) is not bool:
        raise TypeError("name must be a string and extend must be a bool")
    if name not in EXPERIMENTS:
        raise ValueError(f"Unknown experiment: {name}")
    if extend and name != "B2-V":
        raise ValueError("Only B2-V has extension checkpoints")
    return _observe(EXPERIMENTS[name], extend)


def _observe(case: Experiment, extend: bool) -> Iterator[Observation]:
    extras = (1000000, 2000000, 5000000, 10000000) if extend else ()
    stop = extras[-1] if extras else case.steps
    gaps: Counter[int] = Counter()
    for n, (prev, q) in enumerate(pairwise(_positions(case, stop)), 2):
        gaps[q - prev] += 1
        if (n <= case.steps and n % case.stride == 0) or n in extras:
            yield Observation(
                case, n, q, pi(q), _signal(prev, n), tuple(sorted(gaps.items())), n > case.steps
            )
