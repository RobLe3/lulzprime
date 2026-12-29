"""Opt-in exact rank correction. No simulation or map state."""

from collections.abc import Callable
from dataclasses import dataclass
from math import log

from .forecast import forecast
from .pi import pi
from .primality import is_prime, prev_prime
from .utils import validate_index


@dataclass(frozen=True)
class Probe:
    """Bounds BEFORE a probe: pi(lower) < rank <= pi(upper)."""

    lower: int
    upper: int
    point: int
    count: int
    steered: bool


@dataclass(frozen=True)
class Trace:
    rank: int
    estimate: int
    estimate_count: int
    probes: tuple[Probe, ...]
    prime: int
    prime_count: int

    @property
    def displacement(self) -> int:
        """Signed integer distance from forecast to certified prime, not rank error."""
        return self.prime - self.estimate

    @property
    def direction(self) -> str:
        """Net movement. Even a matching count may require moving backward."""
        if self.displacement == 0:
            return "exact"
        return "forward" if self.displacement > 0 else "backward"

    @property
    def missing(self) -> int:
        """Positive means the estimate undershot; negative means it overshot."""
        return self.rank - self.estimate_count


def _correct(
    rank: int,
    estimate: int,
    count: Callable[[int], int],
    steer: bool,
    trace: list[Probe] | None = None,
) -> int:
    left = max(1, int(estimate * 0.95))
    right = max(2, int(estimate * 1.05))
    if count(left) >= rank:
        left = 1  # pi(1) = 0, even when seeking rank 1
    while count(right) < rank:
        right *= 2

    proposal = None
    attempts = 6 if steer else 0
    while right - left > 1:
        if proposal is not None and left < proposal < right:
            point, jumped = proposal, True
        else:
            point, jumped = (left + right) // 2, False
        observed = count(point)
        if trace is not None:
            trace.append(Probe(left, right, point, observed, jumped))
        delta = rank - observed
        if not delta:
            right = point
            break
        if delta > 0:
            left = point
        else:
            right = point
        proposal = None
        if attempts:
            attempts -= 1
            proposal = point + round(delta * log(max(point, 3)))

    # Equal counts describe a plateau, not necessarily its prime left edge.
    answer = prev_prime(right)
    if not is_prime(answer) or count(answer) != rank:
        raise ArithmeticError(f"Unable to certify rank {rank}")
    return answer


def resolve_steered(rank: int) -> int:
    """Explicit alternative to resolve(); never changes its dispatch."""
    validate_index(rank)
    return _correct(rank, forecast(rank), pi, True)


def explain(rank: int, *, steer: bool = True) -> Trace:
    """Trace the experimental correction. One extra pi call measures forecast error."""
    validate_index(rank)
    if type(steer) is not bool:
        raise TypeError("steer must be a bool")
    # Classic rank True denotes 1. Keep measured diagnostics numeric in JSON.
    if rank is True:
        rank = 1
    estimate = forecast(rank)
    initial_count = pi(estimate)
    probes: list[Probe] = []
    prime = _correct(rank, estimate, pi, steer, probes)
    # _correct returns only after observing pi(prime) == rank.
    return Trace(rank, estimate, initial_count, tuple(probes), prime, rank)
