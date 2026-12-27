"""Recreate and replay the LPB1 experiment without uploading any local fixtures."""

import csv
import hashlib
import io
import itertools
import platform
import statistics
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

from bench_index_cache import COUNT, HOLDOUT, LIMIT, METHODS, WORKLOADS, reference
from bench_index_memory import FILE_SHA, MODES


def build(path: Path) -> None:
    """Reconstruct only the historic fixture, not a production distribution."""
    primes = reference()
    primes[0] = 3
    directory = bytearray()
    corrections = bytearray()
    for start in range(0, LIMIT, 32):
        block = [p - 18 * j for j, p in enumerate(primes[start : start + 32])]
        base = min(block)
        directory.extend(struct.pack("<i", base))
        corrections.extend((p - base) // 2 for p in block)
    crc = zlib.crc32(corrections, zlib.crc32(directory))
    data = struct.pack("<4sIII", b"LPB1", 4, LIMIT, crc) + directory + corrections
    if hashlib.sha256(data).hexdigest() != FILE_SHA:
        raise ValueError("Reconstruction does not match the reviewed fixture")
    with path.open("xb") as stream:
        stream.write(data)


def replay(path: Path) -> None:
    """Validate all trial and batch identities before reporting each condition."""
    for name, options in [("memory", []), ("cache", []), ("cache", ["--holdout"])]:
        script = Path(__file__).with_name(f"bench_index_{name}.py")
        raw = subprocess.check_output([sys.executable, "-B", "-s", script, path, *options])
        rows = list(csv.DictReader(io.StringIO(raw.decode())))
        if name == "memory":
            if len(rows) != 18:
                raise ValueError("Incomplete memory replay")
            for mode in MODES:
                selected = [r for r in rows if r["mode"] == mode]
                report(
                    mode,
                    [int(r["batch"]) for r in selected],
                    [int(r["batch_ns"]) for r in selected],
                )
            continue
        workloads = WORKLOADS + (("mixed",) if options else ())
        for workload, method in itertools.product(workloads, HOLDOUT if options else METHODS):
            selected = [r for r in rows if r["workload"] == workload and r["method"] == method]
            samples = {(int(r["trial"]), int(r["batch"])): r for r in selected}
            if len(selected) != 6 * COUNT or set(samples) != set(
                itertools.product(range(6), range(COUNT))
            ):
                raise ValueError("Missing or repeated batch IDs")
            peaks = [max(int(samples[t, b]["peak_bytes"]) for b in range(COUNT)) for t in range(6)]
            label = "holdout" if options else "cache"
            report(f"{label}/{workload}/{method}", peaks, [int(r["ns"]) for r in selected])


def report(label: str, peaks: list[int], times: list[int]) -> None:
    if len(peaks) != 6:
        raise ValueError("Expected six fresh workers")
    passed = sum(p < 25_000_000 for p in peaks)
    print(
        f"{label}: peak={max(peaks)} below_limit={passed}/6 median_batch_ns={statistics.median(times)}"
    )


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--build":
        build(Path(sys.argv[2]))
    else:
        print(platform.platform(), platform.python_version(), platform.machine(), FILE_SHA)
        with tempfile.TemporaryDirectory() as folder:
            fixture = Path(folder) / "offset8.bin"
            subprocess.run([sys.executable, __file__, "--build", fixture], check=True)
            replay(fixture)
