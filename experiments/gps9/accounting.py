"""Measure retained cache objects independently from peak RSS and latency."""

from __future__ import annotations

import runpy
import sys
from array import array
from collections import deque
from pathlib import Path
from typing import Any


def retained(*roots: object) -> int:
    """Count reachable cache objects once; refuse unrecognised containers."""
    seen: set[int] = set()

    def size(obj: object) -> int:
        if id(obj) in seen:
            return 0
        seen.add(id(obj))
        total = sys.getsizeof(obj)
        if isinstance(obj, dict):
            return total + sum(size(k) + size(v) for k, v in obj.items())
        if isinstance(obj, (tuple, deque)):
            return total + sum(size(v) for v in obj)
        if isinstance(obj, (int, str, array, bytearray)):
            return total
        raise TypeError(type(obj))

    return sum(size(r) for r in roots)


def footprint(reader: Any) -> int:
    return retained(
        reader._mode,
        reader._limit,
        reader._pages,
        reader._answers,
        reader._recent,
        reader._feedback,
        reader._counts,
    )


def measure(path: Path) -> None:
    pages = runpy.run_path(str(Path(__file__).with_name("sparse_pages.py")))["SparsePages"]
    length = path.stat().st_size
    for capacity in (1, 16, 64):
        for policy in ("immediate", "second", "answers", "adaptive", "resident"):
            with pages.open(path=path, policy=policy, capacity=capacity) as reader:
                empty = footprint(reader)
                peak = empty
                for i in range(4 * capacity):
                    start = 2 + (5000 + i) * 1024
                    ranks = range(start, start + 16)
                    first = reader.resolve_many(ranks)
                    if first != reader.resolve_many(ranks):
                        raise ValueError("Answer changed")
                    peak = max(peak, footprint(reader))
                counts = reader.stats()
                if counts["evictions"] != 3 * capacity * (16 if policy == "answers" else 1):
                    raise ValueError("Missing eviction")
                if length + peak > 9_000_000:
                    raise ValueError("Map and retained objects above budget")
                reader.reset()
                if footprint(reader) != empty:
                    raise ValueError("State not reset")
                print(capacity, policy, empty, peak, length + peak)


if __name__ == "__main__":
    measure(Path(sys.argv[1]))
