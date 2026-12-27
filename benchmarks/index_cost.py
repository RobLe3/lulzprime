"""Separate offline generation and validation from installed lookup cost.

Run with an installed matching core: python -I -B benchmarks/index_cost.py NEW_DIR
The output directory must be outside Git. No clocks are injected into the reader.
"""

from __future__ import annotations

import resource
import sys
import time

PROFILES = ("offset8", "wheel32", "sparse10")
TRIALS = 6


def peak() -> int:
    if sys.platform not in ("linux", "darwin"):
        raise ValueError("Unsupported peak RSS units")
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
        1 if sys.platform == "darwin" else 1024
    )


def build(folder: str, profile: str) -> None:
    import runpy
    from pathlib import Path

    from lulzprime._index_format import PROFILES as manifest

    tools = Path(__file__).resolve().parents[1] / "tools"
    builder = runpy.run_path(str(tools / "build_index.py"))
    package = runpy.run_path(str(tools / "data_wheel.py"))["package"]
    spec = manifest[profile]
    out = Path(folder)
    out.mkdir()
    target = out / spec.filename
    now = time.perf_counter_ns
    start = now()
    data = builder["generate"](spec)
    generated = now()
    target.write_bytes(data)
    written = now()
    del data
    builder["check"](target, spec)
    checked = now()
    wheel = package(target, out, spec)
    done = now()
    print(
        profile,
        generated - start,
        written - generated,
        checked - written,
        done - checked,
        peak(),
        target.stat().st_size,
        wheel.stat().st_size,
        sep=",",
    )


def probe(folder: str, profile: str) -> None:
    now = time.perf_counter_ns
    start = now()
    from lulzprime import PrimeIndex
    from lulzprime._index_format import PROFILES as manifest
    from lulzprime._index_format import verify

    imported = now()
    spec = manifest[profile]
    path = f"{folder}/{spec.filename}"
    before = now()
    index = PrimeIndex.open(profile=profile, path=path)
    opened = now()
    first = index.resolve(1_000_000)
    resolved = now()
    if first != 15_485_863:
        raise ValueError("Incorrect first result")
    # Keep query construction and oracle checking out of the timed region.
    inputs = tuple([1, 10, 1_000_000, spec.max_rank] * 256)
    expected = [2, 29, 15_485_863, spec.max_integer] * 256
    begin = now()
    values = index.resolve_many(inputs)
    end = now()
    if values != expected:
        raise ValueError("Incorrect warm batch")
    index.close()
    # Never subtract an estimated verification duration from public open:
    # this second pass sees a warm file, and measures a separate descriptor.
    with open(path, "rb") as stream:
        check = now()
        verify(stream, spec)
        verified = now()
    print(
        profile,
        imported - start,
        opened - before,
        resolved - opened,
        end - begin,
        verified - check,
        peak(),
        sep=",",
    )


def run(folder: str) -> None:
    import csv
    import itertools
    import subprocess
    from pathlib import Path
    from statistics import median

    root = Path(folder).resolve()
    if root.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Choose a private output directory outside the checkout")
    root.mkdir(mode=0o700)
    cmd = [sys.executable, "-I", "-B", __file__]
    with (root / "offline.csv").open("x") as offline:
        print(
            "profile,generate_ns,write_ns,parity_ns,package_ns,peak_bytes,file_bytes,wheel_bytes",
            file=offline,
            flush=True,
        )
        for profile in PROFILES:
            subprocess.run(
                [*cmd, "build", str(root / profile), profile], stdout=offline, check=True
            )
    with (root / "runtime.csv").open("x") as runtime:
        print(
            "profile,import_ns,open_ns,first_ns,batch_ns,verify_warm_ns,peak_bytes",
            file=runtime,
            flush=True,
        )
        for order in itertools.permutations(PROFILES):
            for profile in order:
                subprocess.run(
                    [*cmd, "probe", str(root / profile), profile], stdout=runtime, check=True
                )
    with (root / "runtime.csv").open() as f:
        rows = list(csv.DictReader(f))
    for profile in PROFILES:
        selected = [r for r in rows if r["profile"] == profile]
        if len(selected) != TRIALS:
            raise ValueError("Expected six reader processes")
        print(
            profile,
            {
                key: median(int(r[key]) for r in selected)
                for key in selected[0]
                if key.endswith("_ns")
            },
            "max_peak",
            max(int(r["peak_bytes"]) for r in selected),
        )


if __name__ == "__main__":
    if len(sys.argv) == 2:
        run(sys.argv[1])
    elif len(sys.argv) == 4 and sys.argv[1] in ("build", "probe"):
        (build if sys.argv[1] == "build" else probe)(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit("Pass one new output directory")
