"""Rebuild pinned LPXI 2 directly from a one-pass, uncompressed waypoint stream."""

from __future__ import annotations

import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import IO

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wide import HEADER, LAYOUTS, Layout, verify  # noqa: E402

BLOCK = struct.Struct("<256Q")


def encode(source: IO[bytes], out: IO[bytes], spec: Layout) -> None:
    out.write(spec.header())
    last = 0
    for offset in range(0, spec.entries, 256):
        raw = source.read(BLOCK.size)
        if len(raw) != BLOCK.size:
            raise ValueError("Incomplete oracle block")
        values = BLOCK.unpack(raw)
        coded = bytearray()
        for i, value in enumerate(values):
            if (not offset and not i and value != 2) or value <= last or (last and value % 2 == 0):
                raise ValueError("Invalid waypoint order or parity")
            stored = 1 if value == 2 else value
            if i:
                gap = stored - last
                if gap % 2 or gap // 2 >= 1 << (8 * spec.width):
                    raise ValueError("Gap outside selected width")
                coded.extend((gap // 2).to_bytes(spec.width, "little"))
            else:
                coded.extend(stored.to_bytes(8, "little"))
            last = stored
        # Read back the representation before accepting each block.
        decoded = int.from_bytes(coded[:8], "little")
        for i, value in enumerate(values):
            if i:
                at = 8 + (i - 1) * spec.width
                decoded += 2 * int.from_bytes(coded[at : at + spec.width], "little")
            if (2 if not offset and not i else decoded) != value:
                raise ValueError("Encoded waypoint mismatch")
        if len(coded) != spec.block:
            raise ValueError("Block length")
        out.write(coded)
    if last != spec.last or source.read(1):
        raise ValueError("Final waypoint or length mismatch")
    if out.tell() != spec.length or HEADER.size != 80:
        raise ValueError("Incorrect file length")


def regenerate(profile: str, executable: Path, target: Path) -> None:
    spec = LAYOUTS[profile]
    if target.exists():
        raise FileExistsError(target)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / "candidate"
        with (
            staged.open("xb") as out,
            subprocess.Popen(
                [str(executable.resolve()), profile], stdout=subprocess.PIPE
            ) as process,
        ):
            if process.stdout is None:
                raise RuntimeError("Missing source")
            try:
                encode(process.stdout, out, spec)
            except BaseException:
                if process.poll() is None:
                    process.terminate()
                raise
            if process.wait() != 0:
                raise ValueError("Reference producer failed")
            out.flush()
            os.fsync(out.fileno())
        with staged.open("rb") as f:
            verify(f, spec)
        os.link(staged, target)
    print(profile, spec.entries, spec.limit, spec.digest)


if __name__ == "__main__":
    regenerate(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
