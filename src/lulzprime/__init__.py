"""
lulzprime – Prime resolution and navigation library based on OMPC.

Canonical reference: https://roblemumin.com/library.html

This library provides efficient prime number resolution using analytic
forecasting + exact correction, without requiring full enumeration or sieving.

Public API (as defined in docs/0.2.0/part_2.md):
- resolve(index) -> int: Returns the exact p_index
- forecast(index) -> int: Returns an analytic estimate for p_index
- between(x, y) -> list[int]: Returns all primes in [x, y]
- next_prime(n) -> int: Returns smallest prime >= n
- prev_prime(n) -> int: Returns largest prime <= n
- is_prime(n) -> bool: Primality predicate
- simulate(...) -> list[int]: OMPC simulator (optional mode)

Batch API (efficient multi-resolution):
- resolve_many(indices) -> list[int]: Batch resolve with π(x) caching
- between_many(ranges) -> list[list[int]]: Batch range queries
"""

__version__ = "0.4.0.dev0"

from typing import TYPE_CHECKING, Any

# Public API exports
from .batch import between_many, resolve_many
from .forecast import forecast
from .index import CoverageError, IndexDataError, PrimeIndex
from .primality import is_prime
from .resolve import between, next_prime, prev_prime, resolve

if TYPE_CHECKING:
    from .simulator import simulate, simulation_to_json, simulation_to_json_string


def __getattr__(name: str) -> Any:
    """Keep simulation imports off the exact navigation path."""
    if name not in ("simulate", "simulation_to_json", "simulation_to_json_string"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from . import simulator

    value = getattr(simulator, name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()).union(__all__))


__all__ = [
    "PrimeIndex",
    "CoverageError",
    "IndexDataError",
    "resolve",
    "forecast",
    "between",
    "next_prime",
    "prev_prime",
    "is_prime",
    "simulate",
    "resolve_many",
    "between_many",
    "simulation_to_json",
    "simulation_to_json_string",
]
