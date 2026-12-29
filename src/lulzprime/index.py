"""Verified, explicit, read-only access to optional prime navigation data."""

from __future__ import annotations

import os
from collections.abc import Iterable
from threading import Lock
from types import TracebackType
from typing import BinaryIO

from . import batch
from ._index_format import (
    HEADER,
    I32,
    PROFILES,
    RESIDUES,
    U32,
    IndexDataError,
    Profile,
    identity,
    verify,
)
from .utils import validate_index


class CoverageError(ValueError):
    """The requested rank or integer is not covered by this profile."""


def _open_nonblocking(path: str, flags: int) -> int:
    """Let verification reject a FIFO even when no writer has connected."""
    return os.open(path, flags | getattr(os, "O_NONBLOCK", 0))


def _installed(spec: Profile) -> str:
    from importlib.util import find_spec

    package = find_spec(f"lulzprime_data_{spec.name}")
    if package is None or package.origin is None:
        raise FileNotFoundError(f"No installed data for {spec.name}; supply path explicitly")
    return os.path.join(os.path.dirname(package.origin), spec.filename)


class PrimeIndex:
    """Open one immutable LPXI file with PrimeIndex.open(). No global cache."""

    _spec: Profile
    _stream: BinaryIO
    _identity: tuple[int, int, int]
    _policy: str
    _primes: tuple[int, ...]
    _lock: Lock

    def __init__(self) -> None:
        raise TypeError("Use PrimeIndex.open()")

    @classmethod
    def open(
        cls,
        *,
        profile: str = "offset8",
        path: str | os.PathLike[str] | None = None,
        on_miss: str = "raise",
    ) -> PrimeIndex:
        """Check the selected file against the core manifest before permitting reads."""
        if profile not in PROFILES:
            raise ValueError(f"Unknown index profile: {profile!r}")
        if on_miss not in ("raise", "classic"):
            raise ValueError("on_miss must be 'raise' or 'classic'")
        self = object.__new__(cls)
        self._spec = PROFILES[profile]
        self._policy = on_miss
        self._lock = Lock()
        stream = open(
            _installed(self._spec) if path is None else path, "rb", opener=_open_nonblocking
        )
        try:
            self._identity = verify(stream, self._spec)
            self._stream = stream
            if self._spec.kind == 4:
                from ._sparse import factors

                self._primes = factors(self.max_integer)
        except BaseException:
            stream.close()
            raise
        return self

    @property
    def profile(self) -> str:
        return self._spec.name

    @property
    def max_rank(self) -> int:
        return self._spec.max_rank

    @property
    def max_integer(self) -> int:
        return self._spec.max_integer

    @property
    def on_miss(self) -> str:
        return self._policy

    @property
    def closed(self) -> bool:
        return self._stream.closed

    def close(self) -> None:
        """Wait for an active read, then release the descriptor."""
        with self._lock:
            self._stream.close()

    def __enter__(self) -> PrimeIndex:
        with self._lock:
            self._check()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def _check(self) -> None:
        if self.closed:
            raise ValueError("Index is closed")
        if identity(self._stream) != self._identity:
            raise IndexDataError("Index changed after opening")

    def _read(self, pos: int, length: int) -> bytes:
        if hasattr(os, "pread"):
            data = os.pread(self._stream.fileno(), length, pos)
        else:
            self._stream.seek(pos)
            data = self._stream.read(length)
        if len(data) != length:
            raise IndexDataError("Incomplete index read")
        return data

    def contains(self, x: int) -> bool:
        """Test membership only within a bitmap's certified integer domain."""
        if not isinstance(x, int):
            raise TypeError("Membership requires an integer")
        with self._lock:
            self._check()
            if self._spec.kind != 2:
                raise NotImplementedError(f"{self.profile} has no membership bitmap")
            if not 0 <= x <= self.max_integer:
                raise CoverageError(f"{self.profile} covers integers 0 through {self.max_integer}")
            if x < 7:
                return x in (2, 3, 5)
            pos, residue = divmod(x, 30)
            if residue not in RESIDUES:
                return False
            mask = self._read(HEADER.size + self._spec.directory_bytes + pos, 1)[0]
            self._check()
            return bool(mask & (1 << RESIDUES.index(residue)))

    def _bitmap(self, rank: int) -> int:
        if rank <= 3:
            return (2, 3, 5)[rank - 1]
        block, skip = divmod(rank - 4, self._spec.stride)
        jump = U32.unpack(self._read(HEADER.size + 4 * block, 4))[0]
        pos, ordinal = divmod(int(jump), 8)
        skip += ordinal
        start = HEADER.size + self._spec.directory_bytes
        while pos < self._spec.data_bytes:
            # 64 is a read size, not an assumption about prime gaps.
            chunk = self._read(start + pos, min(64, self._spec.data_bytes - pos))
            for mask in chunk:
                count = mask.bit_count()
                if skip < count:
                    for _ in range(skip):
                        mask &= mask - 1
                    return pos * 30 + RESIDUES[(mask & -mask).bit_length() - 1]
                pos += 1
                skip -= count
        raise IndexDataError("Bitmap exhausted before requested rank")

    def _hit(self, rank: int) -> int:
        if self._spec.kind == 4:
            from ._sparse import resolve

            return resolve([rank], self._spec, self._read, self._primes)[rank]
        if self._spec.kind == 2:
            return self._bitmap(rank)
        if rank == 1:
            return 2
        block, slot = divmod(rank - 1, 32)
        base = int(I32.unpack(self._read(HEADER.size + 4 * block, 4))[0])
        delta = self._read(HEADER.size + self._spec.directory_bytes + rank - 1, 1)[0]
        return base + 18 * slot + 2 * delta

    def _cluster(self, ranks: list[int], low: int, high: int) -> list[int]:
        """Read a tight range in two bounded calls, even if ranks are shuffled."""
        start = (low - 1) // 32
        bases = self._read(HEADER.size + 4 * start, 4 * ((high - 1) // 32 - start + 1))
        data = self._read(HEADER.size + self._spec.directory_bytes + low - 1, high - low + 1)
        return [
            (
                2
                if n == 1
                else I32.unpack_from(bases, 4 * (((n - 1) >> 5) - start))[0]
                + 18 * ((n - 1) & 31)
                + 2 * data[n - low]
            )
            for n in ranks
        ]

    def _miss(self) -> CoverageError:
        return CoverageError(f"{self.profile} covers ranks 1 through {self.max_rank}")

    def resolve(self, index: int) -> int:
        """Return the exact prime at this one-based rank."""
        validate_index(index)
        with self._lock:
            self._check()
            if index <= self.max_rank:
                value = self._hit(index)
            elif self.on_miss == "classic":
                value = batch.resolve_many([index])[0]
            else:
                raise self._miss()
            self._check()
            return value

    def resolve_many(self, indices: Iterable[int]) -> list[int]:
        """Validate first, resolve distinct ranks once, and restore input order."""
        if self.closed:
            raise ValueError("Index is closed")
        ranks = []
        for pos, index in enumerate(indices):
            try:
                validate_index(index)
            except (TypeError, ValueError) as exc:
                raise type(exc)(f"Invalid index at position {pos}: {exc}") from None
            ranks.append(index)
        with self._lock:
            self._check()
            if self._spec.kind == 1 and len(ranks) >= 32:
                low, high = min(ranks), max(ranks)
                if high <= self.max_rank and high - low < 32768:
                    result = self._cluster(ranks, low, high)
                    self._check()
                    return result
            misses = list(dict.fromkeys(n for n in ranks if n > self.max_rank))
            if misses and self.on_miss == "raise":
                raise self._miss()
            values = dict(zip(misses, batch.resolve_many(misses), strict=True)) if misses else {}
            if self._spec.kind == 4:
                from ._sparse import resolve

                values.update(
                    resolve(
                        [n for n in ranks if n <= self.max_rank],
                        self._spec,
                        self._read,
                        self._primes,
                    )
                )
            else:
                for n in ranks:
                    if n not in values:
                        values[n] = self._hit(n)
            self._check()
            return [values[n] for n in ranks]
