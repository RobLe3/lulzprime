"""Offline LPXI builder. No table is created during import or package installation."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
import zlib
from array import array
from collections.abc import Iterator
from math import isqrt
from pathlib import Path

from lulzprime._index_format import ANCHOR, HEADER, I32, PROFILES, RESIDUES, U32, Profile, verify


def segmented(end: int) -> Iterator[int]:
    """Enumerate primes one bounded numeric interval at a time."""
    root = isqrt(end)
    small = bytearray(b"\x01") * (root + 1)
    factors = []
    for p in range(2, root + 1):
        if small[p]:
            factors.append(p)
            if p * p <= root:
                small[p * p :: p] = bytes((root - p * p) // p + 1)
    for low in range(2, end + 1, 1 << 20):
        high = min(low + (1 << 20), end + 1)
        flags = bytearray(b"\x01") * (high - low)
        for p in factors:
            if p * p >= high:
                break
            first = max(p * p, ((low + p - 1) // p) * p)
            if first < high:
                flags[first - low :: p] = bytes((high - 1 - first) // p + 1)
        i = flags.find(b"\x01")
        while i >= 0:
            yield low + i
            i = flags.find(b"\x01", i + 1)


def independent(end: int) -> Iterator[int]:
    """Full odd-only reference sieve, independent of the segmented builder."""
    flags = bytearray(b"\x01") * ((end + 1) // 2)
    for p in range(3, isqrt(end) + 1, 2):
        if flags[p // 2]:
            start = p * p // 2
            flags[start::p] = bytes((len(flags) - 1 - start) // p + 1)
    yield 2
    i = flags.find(b"\x01", 1)
    while i >= 0:
        yield 2 * i + 1
        i = flags.find(b"\x01", i + 1)


def encode_block(block: array[int]) -> tuple[bytes, bytes]:
    """The caller has already substituted 3 for the very first prime."""
    if len(block) != 32:
        raise ValueError("Incomplete offset block")
    residuals = [prime - 18 * j for j, prime in enumerate(block)]
    base = min(residuals)
    if not -(1 << 31) <= base < (1 << 31) or base % 2 == 0:
        raise ValueError("Invalid signed base")
    corrections = bytearray()
    for value in residuals:
        delta = value - base
        if not 0 <= delta <= 510 or delta % 2:
            raise ValueError("Invalid correction")
        corrections.append(delta // 2)
    return I32.pack(base), bytes(corrections)


def offset_payload(primes: array[int]) -> bytes:
    """Encode the fixed-size blocks without modifying the source sequence."""
    directory = bytearray()
    data = bytearray()
    for i in range(0, len(primes), 32):
        block = primes[i : i + 32]
        if i == 0:
            block[0] = 3
        base, corrections = encode_block(block)
        directory.extend(base)
        data.extend(corrections)
    return bytes(directory + data)


def bitmap_payload(primes: array[int], spec: Profile) -> bytes:
    """Every directory entry selects one set bit by byte and ordinal."""
    directory = bytearray()
    bitmap = bytearray(spec.data_bytes)
    masks = {r: 1 << i for i, r in enumerate(RESIDUES)}
    for i, prime in enumerate(memoryview(primes)[3:]):
        pos, residue = divmod(prime, 30)
        if i % spec.stride == 0:
            directory.extend(U32.pack(8 * pos + bitmap[pos].bit_count()))
        bitmap[pos] |= masks[residue]
    if len(directory) != spec.directory_bytes:
        raise ValueError("Wrong number of bitmap jumps")
    return bytes(directory + bitmap)


def check_bitmap(directory: bytes, data: bytes, spec: Profile) -> None:
    """Scan every set bit in order and compare its rank with the odd sieve."""
    expected = independent(spec.max_integer)
    if [next(expected) for _ in range(3)] != [2, 3, 5]:
        raise ValueError("Unexpected small prime prefix")
    count = 0
    for pos, mask in enumerate(data):
        ordinal = 0
        while mask:
            bit = (mask & -mask).bit_length() - 1
            if count % spec.stride == 0:
                jump = U32.unpack_from(directory, 4 * (count // spec.stride))[0]
                if divmod(jump, 8) != (pos, ordinal):
                    raise ValueError(f"Incorrect jump at rank {count+4}")
            if pos * 30 + RESIDUES[bit] != next(expected, None):
                raise ValueError(f"Incorrect bit at rank {count+4}")
            ordinal += 1
            count += 1
            mask &= mask - 1
    if count + 3 != spec.max_rank or next(expected, None) is not None:
        raise ValueError("Incomplete bitmap")


def sparse_payload(spec: Profile) -> bytes:
    directory = bytearray()
    last = (0, 0)
    for rank, prime in enumerate(segmented(spec.max_integer), 1):
        if (rank - 1) % spec.stride == 0 or rank == spec.max_rank:
            directory.extend(ANCHOR.pack(rank, prime))
        last = rank, prime
    if last != (spec.max_rank, spec.max_integer) or len(directory) != spec.directory_bytes:
        raise ValueError("Invalid sparse endpoints")
    return bytes(directory)


def check_sparse(directory: bytes, spec: Profile) -> None:
    """Compare every interval's length and both ends against a separate sieve."""
    anchors = iter(ANCHOR.iter_unpack(directory))
    current = next(anchors, None)
    previous = 0
    count = 0
    for prime in independent(spec.max_integer):
        count += 1
        if current is None or prime > current[1]:
            raise ValueError("Missing or composite anchor")
        if prime == current[1]:
            rank = current[0]
            target = min(1 if previous == 0 else previous + spec.stride, spec.max_rank)
            if rank != target or rank - previous != count:
                raise ValueError("Incorrect sparse interval")
            previous = rank
            count = 0
            current = next(anchors, None)
    if current is not None or previous != spec.max_rank or count:
        raise ValueError("Incorrect sparse endpoint")


def generate(spec: Profile) -> bytes:
    if spec.kind == 4:
        payload = sparse_payload(spec)
        return spec.header(zlib.crc32(payload)) + payload
    primes = array("I", segmented(spec.max_integer))
    if len(primes) != spec.max_rank or primes[-1] != spec.max_integer:
        raise ValueError("Reference endpoints do not agree")
    if spec.kind == 1:
        payload = offset_payload(primes)
    elif spec.kind == 2:
        payload = bitmap_payload(primes, spec)
    else:
        raise ValueError("Unknown format")
    return spec.header(zlib.crc32(payload)) + payload


def check(path: Path, spec: Profile) -> None:
    """Verify provenance, then check every decoded value independently."""
    with path.open("rb") as stream:
        verify(stream, spec)
        stream.seek(HEADER.size)
        directory = stream.read(spec.directory_bytes)
        data = stream.read()
    if spec.kind == 4:
        check_sparse(directory, spec)
        return
    if spec.kind == 2:
        check_bitmap(directory, data, spec)
        return
    count = 0
    for i, prime in enumerate(independent(spec.max_integer)):
        base = I32.unpack_from(directory, 4 * (i // 32))[0]
        decoded = 2 if not i else base + 18 * (i % 32) + 2 * data[i]
        if decoded != prime:
            raise ValueError(f"Incorrect rank {i + 1}: {decoded} != {prime}")
        count += 1
    if count != spec.max_rank:
        raise ValueError("Incomplete verification")


def build(folder: Path, spec: Profile) -> Path:
    """Stage both outputs on the target filesystem; never overwrite unrelated files."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / spec.filename
    manifest = target.with_suffix(".json")
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        staged = Path(temp) / target.name
        staged.write_bytes(generate(spec))
        check(staged, spec)
        record = dict(
            spec._asdict(),
            filename=target.name,
            length=spec.length,
            format=1,
            recipe=1,
            first_rank=1,
            byte_order="little",
        )
        metadata = Path(temp) / manifest.name
        metadata.write_text(json.dumps(record, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != spec.sha256:
            raise FileExistsError(f"Refusing to overwrite unknown file {target}")
        if manifest.exists() and manifest.read_bytes() != metadata.read_bytes():
            raise FileExistsError(f"Refusing to overwrite unknown manifest {manifest}")
        if not manifest.exists():
            os.replace(metadata, manifest)
        os.replace(staged, target)
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--profile", choices=PROFILES, default="offset8")
    args = parser.parse_args()
    spec = PROFILES[args.profile]
    result = build(args.folder, spec)
    print(f"Verified {spec.max_rank:,} ranks: {result.name} {spec.sha256}")


if __name__ == "__main__":
    main()
