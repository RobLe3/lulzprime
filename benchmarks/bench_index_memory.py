"""B0: compare read strategies for the verified revision 2 offset8 fixture.

Run with a path to the uncompressed file. Each worker uses a fresh interpreter.
This is a fixed-fixture experiment, not a production reader or index API.
"""

import os
import resource
import sys
import time
from io import BufferedReader

FILE_SHA = "1f370af0d0233df38d908c520931bf56313a1ead2926be0488d3a4d9ef1299b8"
# Independent odd-only sieve through 141,650,939; little-endian uint32 results.
ANSWER_SHA = "0f31afa7524cac07a260e3eb9e30d5b195ec49d9d4e46af0c9e2f0e5883c7b67"
MODES = ("bytes", "pread", "mmap")


def peak() -> int:
    """Return the process high-water mark in bytes on the two target systems."""
    if sys.platform not in {"darwin", "linux"}:
        raise RuntimeError("RSS conversion defined only for macOS and Linux")
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )


def verify_fixture(stream: BufferedReader) -> None:
    """Check the exact LPB1 fixture on the descriptor used for lookups."""
    import hashlib
    import struct
    import zlib

    fd = stream.fileno()
    header = stream.read(16)
    if os.fstat(fd).st_size != 9_000_016 or header[:12] != struct.pack(
        "<4sII", b"LPB1", 4, 8_000_000
    ):
        raise ValueError("Unexpected offset8 fixture")
    digest = hashlib.sha256(header)
    crc = 0
    while chunk := stream.read(65536):
        digest.update(chunk)
        crc = zlib.crc32(chunk, crc)
    if digest.hexdigest() != FILE_SHA or crc != int.from_bytes(header[12:], "little"):
        raise ValueError("Fixture integrity check failed")


def worker(path: str, mode: str) -> None:
    """Read the same verified file and check every result against a reference digest."""
    start = peak()
    import lulzprime

    core = peak()
    import hashlib
    import mmap
    import struct

    imports = peak()
    clock = time.perf_counter_ns
    t0 = clock()
    with open(path, "rb") as stream:
        fd = stream.fileno()
        verify_fixture(stream)
        verified = peak()
        t1 = clock()
        data: bytes | mmap.mmap = b""
        if mode == "mmap":
            data = mmap.mmap(fd, 0, access=mmap.ACCESS_READ)
        elif mode == "bytes":
            stream.seek(0)
            data = stream.read()
        elif mode != "pread":
            raise ValueError(mode)

        def lookup(n: int) -> int:
            if n == 1:
                return 2
            i = n - 1
            base_pos = 16 + 4 * (i // 32)
            pos = 1_000_016 + i
            base: int
            if mode == "pread":
                base = struct.unpack("<i", os.pread(fd, 4, base_pos))[0]
                correction = os.pread(fd, 1, pos)[0]
            else:
                base = struct.unpack_from("<i", data, base_pos)[0]
                correction = data[pos]
            return base + 18 * (i % 32) + 2 * correction

        opened = peak()
        t2 = clock()
        if lookup(1_000_000) != 15_485_863:
            raise ValueError("Incorrect first result")
        first = peak()
        ranks = [1, 2, 31, 32, 33, 1_000_000, 7_999_999, 8_000_000]
        ranks.extend(1 + ((i * 3_271_417 + 73) % 8_000_000) for i in range(1016))
        t3 = clock()
        answers = [lookup(n) for n in ranks]
        elapsed = clock() - t3
        batch = peak()
        if hashlib.sha256(struct.pack("<1024I", *answers)).hexdigest() != ANSWER_SHA:
            raise ValueError("Batch differs from independent sieve")
        if isinstance(data, mmap.mmap):
            data.close()
    print(
        lulzprime.__version__,
        mode,
        start,
        core,
        imports,
        verified,
        opened,
        first,
        batch,
        t1 - t0,
        t2 - t1,
        elapsed,
        sep=",",
    )


def main() -> None:
    """Use all six orderings so each read method appears twice in each position."""
    if len(sys.argv) == 3 and sys.argv[2] in MODES:
        worker(sys.argv[1], sys.argv[2])
        return
    if len(sys.argv) != 2:
        raise SystemExit("usage: bench_index_memory.py /path/to/offset8.bin")
    import itertools
    import subprocess

    print(
        "version,mode,start,core,imports,verified,opened,first,batch,verify_ns,open_ns,batch_ns",
        flush=True,
    )
    for order in itertools.permutations(MODES):
        for mode in order:
            subprocess.run([sys.executable, "-B", "-s", __file__, sys.argv[1], mode], check=True)


if __name__ == "__main__":
    main()
