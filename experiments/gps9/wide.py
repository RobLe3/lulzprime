"""Offline research reader and converter for the two pinned LPXI 2 experiments."""

from __future__ import annotations

import hashlib
import os
import struct
from array import array
from collections.abc import Iterable, Iterator
from math import isqrt
from threading import Lock
from typing import BinaryIO, NamedTuple

from lulzprime import IndexDataError, PrimeIndex, batch
from lulzprime._index_format import identity
from lulzprime.index import _open_nonblocking
from lulzprime.utils import validate_index

HEADER = struct.Struct("<4sHHII8Q")
MAX_U64 = (1 << 64) - 1


def checked(n: int, maximum: int = MAX_U64) -> int:
    if n < 0 or n > maximum:
        raise IndexDataError("Integer outside representation")
    return n


class Layout(NamedTuple):
    name: str
    kind: int
    width: int
    stride: int
    entries: int
    last: int
    source: str
    digest: str

    @property
    def limit(self) -> int:
        return checked(1 + (self.entries - 1) * self.stride)

    @property
    def block(self) -> int:
        return 8 + 255 * self.width

    @property
    def length(self) -> int:
        return checked(HEADER.size + self.entries // 256 * self.block, (1 << 63) - 1)

    def header(self) -> bytes:
        if self.width not in (2, 3) or self.entries % 256 or self.entries < 256 or self.stride < 1:
            raise IndexDataError("Invalid layout")
        return HEADER.pack(
            b"LPXI",
            2,
            self.kind,
            self.width,
            256,
            self.stride,
            self.entries,
            self.limit,
            checked(self.last),
            HEADER.size,
            self.length - HEADER.size,
            1,
            1,
        )


LAYOUTS = {
    "reach4": Layout(
        "reach4",
        1,
        2,
        1024,
        4447744,
        111077775527,
        "ce189b02501a4a90b58f892ded0fe973e9fde28acc20747ce99b3672a6eded9f",
        "dd2ecc20c79448e1f7cff0aa86aef6c31035698df122554e268e874235840b6c",
    ),
    "reach100": Layout(
        "reach100",
        2,
        3,
        33554,
        2980352,
        2760804562091,
        "f016b9281e82ec2f4cf6d7ccbb2b7344e5bebd58df2a267de937dbfed66a7456",
        "8c64e27156c25975bc51e386a50b10a69414619f06807dcdaa14d4f1f293a172",
    ),
}


def verify(stream: BinaryIO, layout: Layout) -> tuple[int, int, int]:
    before = identity(stream)
    if before[0] != layout.length or stream.read(HEADER.size) != layout.header():
        raise IndexDataError("Wrong LPXI 2 layout")
    digest = hashlib.sha256(layout.header())
    remaining = layout.length - HEADER.size
    while remaining:
        part = stream.read(min(65536, remaining))
        if not part:
            raise IndexDataError("Short LPXI 2 payload")
        remaining -= len(part)
        digest.update(part)
    if digest.hexdigest() != layout.digest or identity(stream) != before:
        raise IndexDataError("LPXI 2 integrity failure")
    return before


def markers(stream: BinaryIO, spec: Layout) -> Iterator[int]:
    stream.seek(HEADER.size)
    previous = 0
    for block in range(spec.entries // 256):
        data = stream.read(spec.block)
        if len(data) != spec.block:
            raise IndexDataError("Truncated block")
        value = int.from_bytes(data[:8], "little")
        for slot in range(256):
            if slot:
                at = 8 + (slot - 1) * spec.width
                value = checked(value + 2 * int.from_bytes(data[at : at + spec.width], "little"))
            elif block == 0 and value != 1:
                raise IndexDataError("Wrong encoding of first waypoint")
            prime = 2 if block == slot == 0 else value
            if prime <= previous or (previous and prime % 2 == 0):
                raise IndexDataError("Malformed waypoint")
            previous = prime
            yield prime
    if previous != spec.last:
        raise IndexDataError("Wrong final waypoint")


def convert(profile: str, source: str, target: str) -> None:
    """Stage an offline conversion, validate all markers, link only to a new name."""
    import tempfile

    spec = LAYOUTS[profile]
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(target))) as folder:
        staged = os.path.join(folder, "staged")
        with open(source, "rb", opener=_open_nonblocking) as old, open(staged, "xb") as new:
            stamp = identity(old)
            if stamp[0] != spec.length - 16:
                raise IndexDataError("Wrong source length")
            checksum = hashlib.sha256(old.read(64))
            new.write(spec.header())
            remaining = spec.length - HEADER.size
            while remaining:
                part = old.read(min(65536, remaining))
                if not part:
                    raise IndexDataError("Short GPS9 payload")
                checksum.update(part)
                new.write(part)
                remaining -= len(part)
            if checksum.hexdigest() != spec.source or identity(old) != stamp:
                raise IndexDataError("Untrusted GPS9 source")
            new.flush()
            os.fsync(new.fileno())
        with open(staged, "rb") as stream:
            verify(stream, spec)
            if sum(1 for _ in markers(stream, spec)) != spec.entries:
                raise IndexDataError("Incomplete waypoint count")
        os.link(staged, target)


def factors(end: int) -> array[int]:
    stop = isqrt(end)
    # Index i denotes 2*i+1. Keep the final table packed, not a tuple of Python ints.
    flags = bytearray(b"\1") * ((stop + 1) // 2)
    for p in range(3, isqrt(stop) + 1, 2):
        if flags[p // 2]:
            first = p * p // 2
            flags[first::p] = bytes((len(flags) - 1 - first) // p + 1)
    return array("I", (2 * i + 1 for i in range(1, len(flags)) if flags[i]))


def _windows(
    lo: int, hi: int, reverse: bool, primes: array[int]
) -> Iterator[tuple[int, bytearray]]:
    a = (lo + 1) // 2
    b = hi // 2
    while b > a:
        size = min(65536, b - a)
        start = b - size if reverse else a
        first = 2 * start + 1
        flags = bytearray(b"\1") * size
        for p in primes:
            if p * p >= first + 2 * size:
                break
            j = max((p * p - first) // 2, (-start - (p + 1) // 2) % p)
            if j < size:
                flags[j::p] = bytes(1 + (size - 1 - j) // p)
        yield first, flags
        if reverse:
            b -= size
        else:
            a += size


def select(lo: int, hi: int, k: int, reverse: bool, primes: array[int]) -> int:
    """Rank-select inside an open interval. Sieve bounded odd windows in either order."""
    for first, flags in _windows(lo, hi, reverse, primes):
        size = len(flags)
        count = flags.count(1)
        if 1 <= k <= count:
            target = count + 1 - k if reverse else k
            # Find the smallest prefix containing target primes.
            left, right = 0, size
            while right - left > 1:
                mid = (left + right) // 2
                if flags.count(1, 0, mid) < target:
                    left = mid
                else:
                    right = mid
            return checked(first + 2 * left)
        k -= count
    raise IndexDataError("Exhausted verified interval")


class WideIndex(PrimeIndex):
    """Explicit, experimental, scalar-first LPXI 2. No installed-data discovery."""

    _layout: Layout
    _divisors: array[int]

    @classmethod
    def open(
        cls,
        *,
        profile: str = "",
        path: str | os.PathLike[str] | None = None,
        on_miss: str = "raise",
    ) -> WideIndex:
        if profile not in LAYOUTS or path is None or on_miss not in ("raise", "classic"):
            raise ValueError("Specify a known wide profile, explicit file and valid policy")
        obj = object.__new__(cls)
        obj._layout = LAYOUTS[profile]
        obj._lock = Lock()
        obj._policy = on_miss
        obj._stream = open(path, "rb", opener=_open_nonblocking)
        try:
            obj._identity = verify(obj._stream, obj._layout)
            if obj._point(0) != 2 or obj._point(obj._layout.entries - 1) != obj.max_integer:
                raise IndexDataError("Wrong endpoints")
            obj._divisors = factors(obj.max_integer)
            obj._check()
        except BaseException:
            obj.close()
            raise
        return obj

    @property
    def profile(self) -> str:
        return self._layout.name

    @property
    def max_integer(self) -> int:
        return self._layout.last

    @property
    def max_rank(self) -> int:
        return self._layout.limit

    def contains(self, x: int) -> bool:
        with self._lock:
            self._check()
            raise NotImplementedError("No membership bitmap")

    def _point(self, i: int) -> int:
        spec = self._layout
        checked(i, spec.entries - 1)
        block, slot = divmod(i, 256)
        pos = checked(HEADER.size + block * spec.block, (1 << 63) - 1)
        data = self._read(pos, 8 + slot * spec.width)
        base = int.from_bytes(data[:8], "little")
        if not i:
            if base != 1:
                raise IndexDataError("Invalid first marker")
            return 2
        distance = sum(
            int.from_bytes(data[j : j + spec.width], "little")
            for j in range(8, len(data), spec.width)
        )
        return checked(base + 2 * distance, spec.last)

    def _hit(self, rank: int) -> int:
        step = self._layout.stride
        i, j = divmod(rank - 1, step)
        lo = self._point(i)
        if not j:
            return lo
        return select(lo, self._point(i + 1), min(j, step - j), 2 * j > step, self._divisors)

    def resolve_many(self, indices: Iterable[int]) -> list[int]:
        if self.closed:
            raise ValueError("Index is closed")
        ranks = []
        for pos, n in enumerate(indices):
            try:
                validate_index(n)
            except (TypeError, ValueError) as exc:
                raise type(exc)(f"Invalid index at position {pos}: {exc}") from None
            ranks.append(n)
        with self._lock:
            self._check()
            misses = list(dict.fromkeys(n for n in ranks if n > self.max_rank))
            if misses and self.on_miss == "raise":
                raise self._miss()
            answers = dict(zip(misses, batch.resolve_many(misses), strict=True)) if misses else {}
            self._fill(ranks, answers)
            self._check()
            return [answers[n] for n in ranks]

    def _fill(self, ranks: list[int], answers: dict[int, int]) -> None:
        for n in ranks:
            if n not in answers:
                answers[n] = self._hit(n)


class WideBatch(WideIndex):
    """Reuse bounded sieve windows only within a single validated call."""

    def _fill(self, ranks: list[int], answers: dict[int, int]) -> None:
        step = self._layout.stride
        groups: dict[tuple[int, bool], list[int]] = {}
        for n in dict.fromkeys(ranks):
            if n in answers:
                continue
            i, j = divmod(n - 1, step)
            if not j:
                answers[n] = self._point(i)
            else:
                groups.setdefault((i, 2 * j > step), []).append(n)
        for (i, reverse), group in groups.items():
            if len(group) == 1:
                answers[group[0]] = self._hit(group[0])
                continue
            group.sort(reverse=reverse)
            anchor = 1 + (i + int(reverse)) * step
            seen = 0
            pos = 0
            for first, flags in _windows(
                self._point(i), self._point(i + 1), reverse, self._divisors
            ):
                stop = seen + flags.count(1)
                if abs(group[pos] - anchor) > stop:
                    seen = stop
                    continue
                at = len(flags) if reverse else -1
                while pos < len(group) and abs(group[pos] - anchor) <= stop:
                    rank = group[pos]
                    target = abs(rank - anchor)
                    while seen < target:
                        at = flags.rfind(1, 0, at) if reverse else flags.find(1, at + 1)
                        if at < 0:
                            raise IndexDataError("Missing wide survivor")
                        seen += 1
                    answers[rank] = checked(first + 2 * at)
                    pos += 1
                if pos == len(group):
                    break
                seen = stop
            if pos != len(group):
                raise IndexDataError("Exhausted verified interval")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 4:
        raise SystemExit("Pass profile, verified GPS9 input and new target")
    convert(*sys.argv[1:])
