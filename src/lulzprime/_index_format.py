"""LPXI v1. All lengths and offsets are derived from known profiles, not input."""

import os
import stat
import struct
from typing import BinaryIO, NamedTuple

HEADER = struct.Struct("<4sHH12I")
I32 = struct.Struct("<i")
U32 = struct.Struct("<I")
ANCHOR = struct.Struct("<II")
RESIDUES = (1, 7, 11, 13, 17, 19, 23, 29)


class IndexDataError(ValueError):
    """The selected file is incompatible, damaged or changed during use."""


class Profile(NamedTuple):
    name: str
    kind: int
    max_rank: int
    max_integer: int
    stride: int
    slope: int
    scale: int
    entries: int
    directory_bytes: int
    data_bytes: int
    sha256: str

    @property
    def length(self) -> int:
        return HEADER.size + self.directory_bytes + self.data_bytes

    @property
    def filename(self) -> str:
        return f"{self.name}-v1.lpx"

    def header(self, crc: int) -> bytes:
        return HEADER.pack(
            b"LPXI",
            1,
            self.kind,
            1,
            1,
            self.max_rank,
            self.max_integer,
            self.stride,
            self.slope,
            self.scale,
            self.entries,
            self.directory_bytes,
            self.data_bytes,
            crc,
            0,
        )


OFFSET8 = Profile(
    "offset8",
    1,
    8_000_000,
    141_650_939,
    32,
    18,
    2,
    250_000,
    1_000_000,
    8_000_000,
    "9205e4609387dfc1f2337654774e9ad38e88dba75d34d8a1684d06fc94a8b07c",
)
WHEEL32 = Profile(
    "wheel32",
    2,
    8_000_000,
    141_650_939,
    32,
    0,
    0,
    250_000,
    1_000_000,
    4_721_698,
    "08decfa5c2316181fb96ab9011f3138d1b53f2b9fe8ab0ed93471d9b66472659",
)
SPARSE10 = Profile(
    "sparse10",
    4,
    10_000_000,
    179_424_673,
    1024,
    0,
    0,
    9767,
    78136,
    0,
    "0c45732ef869e170a0c9ab4442247ca8d04bf56b8833485aec1f8495474e5638",
)
PROFILES = {spec.name: spec for spec in (OFFSET8, WHEEL32, SPARSE10)}


def identity(stream: BinaryIO) -> tuple[int, int, int]:
    """The open descriptor pins the inode. Fail closed on metadata changes."""
    info = os.fstat(stream.fileno())
    if not stat.S_ISREG(info.st_mode):
        raise IndexDataError("Expected a regular index file")
    return info.st_size, info.st_mtime_ns, info.st_ctime_ns


def verify(stream: BinaryIO, spec: Profile) -> tuple[int, int, int]:
    """Check the exact bytes before returning an identity for subsequent reads."""
    import hashlib
    import zlib

    before = identity(stream)
    if before[0] != spec.length:
        raise IndexDataError("Incorrect index length")
    header = stream.read(HEADER.size)
    if len(header) != HEADER.size or header != spec.header(HEADER.unpack(header)[-2]):
        raise IndexDataError("Incompatible index header")
    digest = hashlib.sha256(header)
    crc = 0
    while block := stream.read(65536):
        crc = zlib.crc32(block, crc)
        digest.update(block)
    if crc != HEADER.unpack(header)[-2] or digest.hexdigest() != spec.sha256:
        raise IndexDataError("Index integrity check failed")
    if identity(stream) != before:
        raise IndexDataError("Index changed during validation")
    return before
