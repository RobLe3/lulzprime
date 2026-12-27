"""Opt-in experiment on an installed sparse10 reader. Not part of the core wheel."""

from __future__ import annotations

import os
from array import array
from collections import OrderedDict, deque
from collections.abc import Iterable
from typing import cast

from lulzprime import IndexDataError, PrimeIndex, _sparse, batch
from lulzprime._index_format import ANCHOR, HEADER
from lulzprime.utils import validate_index

POLICIES = ("off", "immediate", "second", "answers", "adaptive", "resident")
WINDOW = 16


class SparsePages(PrimeIndex):
    """Experimental LPXI 1 sparse10 reader. One admission decision per interval per call."""

    @classmethod
    def open(
        cls,
        *,
        profile: str = "sparse10",
        path: str | os.PathLike[str] | None = None,
        on_miss: str = "raise",
        policy: str = "off",
        capacity: int = 16,
    ) -> SparsePages:
        if profile != "sparse10":
            raise ValueError("This experiment requires sparse10")
        if policy not in POLICIES:
            raise ValueError("Unsupported policy")
        if type(capacity) is not int or not 1 <= capacity <= 64:
            raise ValueError("Capacity must be 1 through 64")
        reader = cast(SparsePages, super().open(profile=profile, path=path, on_miss=on_miss))
        reader._mode = policy
        reader._limit = capacity
        reader._clear()
        return reader

    _mode: str
    _limit: int
    _pages: OrderedDict[int, tuple[int, array[int], bytearray]]
    _answers: OrderedDict[int, int]
    _recent: deque[int]
    _feedback: deque[bool]

    def _clear(self) -> None:
        self._pages = OrderedDict()
        self._answers = OrderedDict()
        self._recent = deque(maxlen=WINDOW)
        self._feedback = deque(maxlen=WINDOW)
        self._counts = dict.fromkeys(
            ("builds", "evictions", "hits", "new_offsets", "bypasses", "answer_hits"), 0
        )

    def reset(self) -> None:
        with self._lock:
            self._check()
            self._clear()

    def close(self) -> None:
        with self._lock:
            self._stream.close()
            self._clear()

    def stats(self) -> dict[str, int]:
        with self._lock:
            return dict(
                self._counts,
                resident=len(self._pages),
                answers=len(self._answers),
                recent_repeats=sum(self._feedback),
            )

    def _admit(self, key: int) -> bool:
        repeated = key in self._recent
        self._recent.append(key)
        # Decide from earlier groups, never from later requests.
        eager = self._mode in ("immediate", "resident") or (
            self._mode == "adaptive" and sum(self._feedback) >= WINDOW // 2
        )
        self._feedback.append(repeated)
        return eager or repeated

    def _build(self, key: int) -> tuple[int, array[int], bytearray]:
        at = HEADER.size + key * ANCHOR.size
        first, lo = ANCHOR.unpack(self._read(at, ANCHOR.size))
        last, hi = ANCHOR.unpack(self._read(at + ANCHOR.size, ANCHOR.size))
        stride = self._spec.stride
        if (
            first != 1 + key * stride
            or last != min(self.max_rank, first + stride)
            or not 0 < last - first <= 1024
            or not 0 < hi - lo <= 65535
        ):
            raise IndexDataError("Invalid sparse interval")
        flags = _sparse.sieve(lo + 1, hi, self._primes)
        if flags.count(1) != last - first - 1:
            raise IndexDataError("Incorrect sparse page count")
        offsets = array("H", [0])
        pos = flags.find(1)
        while pos >= 0:
            offsets.append(1 + pos)
            pos = flags.find(1, pos + 1)
        return lo, offsets, bytearray((len(offsets) + 7) // 8)

    def _raw(self, ranks: list[int]) -> dict[int, int]:
        return _sparse.resolve(ranks, self._spec, self._read, self._primes)

    def _covered(self, ranks: list[int]) -> dict[int, int]:
        values: dict[int, int] = {}
        pending: list[int] = []
        if self._mode == "answers":
            for n in dict.fromkeys(ranks):
                if n in self._answers:
                    values[n] = self._answers[n]
                    self._answers.move_to_end(n)
                    self._counts["answer_hits"] += 1
                else:
                    pending.append(n)
            for n, value in self._raw(pending).items():
                if len(self._answers) >= self._limit * 16:
                    self._answers.popitem(last=False)
                    self._counts["evictions"] += 1
                values[n] = self._answers[n] = value
            return values
        stride = self._spec.stride
        groups: dict[int, list[int]] = {}
        for n in dict.fromkeys(ranks):
            key, offset = divmod(n - 1, stride)
            if n == self.max_rank or not offset:
                pending.append(n)
            else:
                groups.setdefault(key, []).append(n)
        # Only immediate admission can disregard encounter order. Read
        # cached offsets before a miss in this batch can evict them.
        keys: Iterable[int] = groups
        if (
            self._mode == "resident"
            and self._pages
            and len(groups) + len(self._pages) > self._limit
        ):
            keys = sorted(groups, key=lambda k: k not in self._pages)
        for key in keys:
            group = groups[key]
            admit = self._admit(key)
            hit = key in self._pages
            if hit:
                self._pages.move_to_end(key)
                self._counts["hits"] += len(group)
            elif admit:
                page = self._build(key)
                if len(self._pages) == self._limit:
                    self._pages.popitem(last=False)
                    self._counts["evictions"] += 1
                self._pages[key] = page
                self._counts["builds"] += 1
            else:
                pending.extend(group)
                self._counts["bypasses"] += 1
                continue
            base, offsets, seen = self._pages[key]
            for n in group:
                offset = n - 1 - key * stride
                slot, bit = divmod(offset, 8)
                if hit and not seen[slot] & (1 << bit):
                    self._counts["new_offsets"] += 1
                seen[slot] |= 1 << bit
                values[n] = base + offsets[offset]
        if pending:
            values.update(self._raw(pending))
        return values

    def _hit(self, rank: int) -> int:
        if self._mode == "off":
            return super()._hit(rank)
        return self._covered([rank])[rank]

    def resolve_many(self, indices: Iterable[int]) -> list[int]:
        if self._mode == "off":
            return super().resolve_many(indices)
        if self.closed:
            raise ValueError("Index is closed")
        ranks: list[int] = []
        for pos, index in enumerate(indices):
            try:
                validate_index(index)
            except (TypeError, ValueError) as exc:
                raise type(exc)(f"Invalid index at position {pos}: {exc}") from None
            ranks.append(index)
        with self._lock:
            self._check()
            misses = list(dict.fromkeys(n for n in ranks if n > self.max_rank))
            if misses and self.on_miss == "raise":
                raise self._miss()
            values = dict(zip(misses, batch.resolve_many(misses), strict=True)) if misses else {}
            values.update(self._covered([n for n in ranks if n <= self.max_rank]))
            self._check()
            return [values[n] for n in ranks]
