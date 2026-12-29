"""Exact local navigation strictly between consecutive verified waypoints."""

from __future__ import annotations

from collections.abc import Callable
from math import isqrt

from ._index_format import ANCHOR, HEADER, IndexDataError, Profile

SEGMENT = 32768


def factors(end: int) -> tuple[int, ...]:
    limit = isqrt(end)
    flags = bytearray(b"\1") * (limit + 1)
    for p in range(2, isqrt(limit) + 1):
        if flags[p]:
            flags[p * p :: p] = bytes((limit - p * p) // p + 1)
    return tuple(i for i in range(2, limit + 1) if flags[i])


def sieve(low: int, high: int, primes: tuple[int, ...]) -> bytearray:
    """Mark primes in [low, high), excluding both anchors by construction."""
    flags = bytearray(b"\1") * (high - low)
    for p in primes:
        if p * p >= high:
            break
        first = max(p * p, low + (-low) % p)
        if first < high:
            flags[first - low :: p] = bytes((high - 1 - first) // p + 1)
    return flags


def interval(
    left: tuple[int, int],
    right: tuple[int, int],
    ranks: list[int],
    primes: tuple[int, ...],
    values: dict[int, int],
) -> None:
    """Walk from the closer endpoint, sharing a segment even across directions."""
    a, lo = left
    b, hi = right
    low, high = lo + 1, hi
    forward = [n for n in ranks if n - a <= b - n]
    backward = [n for n in ranks if n - a > b - n]
    # Process each segment once. If both directions meet, scan the final
    # flags from either end. Neither estimated gaps nor fixed windows bound
    # the number of segments used to reach a requested rank.
    upper = max(forward, default=a)
    lower = min(backward, default=b)
    shared = None
    while a < upper:
        if low >= high:
            raise IndexDataError("Exhausted sparse interval")
        stop = min(low + SEGMENT, high)
        flags = sieve(low, stop, primes)
        i = flags.find(b"\1")
        while i >= 0 and a < upper:
            a += 1
            if a in values:
                values[a] = low + i
            i = flags.find(b"\1", i + 1)
        if a == upper and b > lower:
            shared = (low, flags)
        low = stop

    while b > lower:
        if high > low:
            start = max(low, high - SEGMENT)
            flags = sieve(start, high, primes)
        elif shared is not None:
            start, flags = shared
            shared = None
        else:
            raise IndexDataError("Exhausted sparse interval")
        i = flags.rfind(b"\1")
        while i >= 0 and b > lower:
            b -= 1
            if b in values:
                values[b] = start + i
            i = flags.rfind(b"\1", 0, i)
        high = start


def resolve(
    ranks: list[int], spec: Profile, read: Callable[[int, int], bytes], primes: tuple[int, ...]
) -> dict[int, int]:
    values = dict.fromkeys(ranks, 0)
    groups: dict[int, list[int]] = {}
    for n in values:
        block = (n - 1) // spec.stride if n != spec.max_rank else spec.entries - 1
        groups.setdefault(block, []).append(n)
    for block, requested in groups.items():
        pos = HEADER.size + block * ANCHOR.size
        left = ANCHOR.unpack(read(pos, ANCHOR.size))
        if left[0] in values:
            values[left[0]] = left[1]
        between = [n for n in requested if n != left[0]]
        if between:
            right = ANCHOR.unpack(read(pos + ANCHOR.size, ANCHOR.size))
            interval(left, right, between, primes, values)
    if not all(values.values()):
        raise IndexDataError("Unresolved sparse rank")
    return values
