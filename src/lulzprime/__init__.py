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

__version__ = "0.5.0.dev1"

import typing as _typing

# Public API exports
from .batch import between_many, resolve_many
from .forecast import forecast
from .index import CoverageError, IndexDataError, PrimeIndex
from .primality import is_prime
from .resolve import between, next_prime, prev_prime, resolve

if _typing.TYPE_CHECKING:
    from . import diagnostics as diagnostics
    from . import gaps as gaps
    from . import simulator as simulator
    from .simulator import simulate, simulation_to_json, simulation_to_json_string


def __getattr__(name: str) -> _typing.Any:
    """Keep simulation imports off the exact navigation path."""
    from importlib import import_module

    if name in ("diagnostics", "gaps", "simulator"):
        value = import_module(f".{name}", __name__)
    elif name in ("simulate", "simulation_to_json", "simulation_to_json_string"):
        value = getattr(import_module(".simulator", __name__), name)
    else:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()).union(__all__, ("diagnostics", "gaps", "simulator")))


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
