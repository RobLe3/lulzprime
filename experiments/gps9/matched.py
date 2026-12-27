"""Offline one-worker controls: change the page builder, not the cache policy."""

from __future__ import annotations

import csv
import ctypes as c
import runpy
import subprocess
import sys
from array import array
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from compare import TRIALS, measure, prepare, summarize  # noqa: E402

METHODS = ("base", "immediate", "second", "ps_immediate", "ps_second", "primecount", "primesieve")
WORK = {1: ["scalar", "shift"], 32: ["cluster", "uniform", "duplicates", "four", "loop"]}


def generator(path: Path) -> Any:
    lib = c.CDLL(str(path.resolve()))
    lib.primesieve_version.restype = c.c_char_p
    if lib.primesieve_version() != b"12.18":
        raise ValueError("Unexpected primesieve")
    lib.primesieve_set_num_threads.argtypes = [c.c_int]
    lib.primesieve_set_num_threads.restype = None
    lib.primesieve_set_num_threads(1)
    if lib.primesieve_get_num_threads() != 1:
        raise ValueError("One worker required")
    create = lib.primesieve_generate_primes
    create.argtypes = [c.c_uint64, c.c_uint64, c.POINTER(c.c_size_t), c.c_int]
    create.restype = c.POINTER(c.c_uint64)
    free = lib.primesieve_free
    free.argtypes = [c.c_void_p]
    free.restype = None

    def offsets(lo: int, hi: int, count: int) -> array[int]:
        length = c.c_size_t()
        # primesieve 12.18 public C enum UINT64_PRIMES = 13.
        ptr = create(lo, hi - 1, c.byref(length), 13)
        if not ptr:
            raise ValueError("No primesieve page")
        try:
            if length.value != count or ptr[0] != lo:
                raise ValueError("Page mismatch")
            return array("H", (p - lo for p in ptr[:count]))
        finally:
            free(ptr)

    return offsets


def reader(method: str, table: Path, pc: Path, ps: Path) -> Any:
    from lulzprime import PrimeIndex
    from lulzprime._index_format import ANCHOR, HEADER, SPARSE10

    if table.name != SPARSE10.filename:
        raise ValueError("Use the standard sparse10 filename")
    if method == "base":
        return PrimeIndex.open(profile="sparse10", path=table)
    if method in ("primecount", "primesieve"):
        public = runpy.run_path(str(HERE.parents[1] / "benchmarks/public_controls.py"))["public"]
        nth = public(method, pc if method == "primecount" else ps, table.parent)

        class Public:
            def __enter__(self) -> Public:
                return self

            def __exit__(self, *args: Any) -> None:
                pass

            def reset(self) -> None:
                pass

            def stats(self) -> dict[str, int]:
                return {}

            def resolve(self, n: int) -> int:
                return int(nth(n))

            def resolve_many(self, ranks: list[int]) -> list[int]:
                return [nth(n) for n in ranks]

        return Public()

    pages = runpy.run_path(str(HERE / "sparse_pages.py"))["SparsePages"]
    if not method.startswith("ps_"):
        return pages.open(policy=method, path=table)
    offsets = generator(ps)

    class PublicPages(pages):  # type: ignore[misc, valid-type]
        def _build(self, key: int) -> tuple[int, array[int], bytearray]:
            at = HEADER.size + key * ANCHOR.size
            first, lo = ANCHOR.unpack(self._read(at, ANCHOR.size))
            last, hi = ANCHOR.unpack(self._read(at + ANCHOR.size, ANCHOR.size))
            if (
                first != 1 + key * 1024
                or last != min(self.max_rank, first + 1024)
                or not 0 < hi - lo <= 65535
            ):
                raise ValueError("Invalid interval")
            return lo, offsets(lo, hi, last - first), bytearray((last - first + 7) // 8)

    return PublicPages.open(policy=method[3:], path=table)


def validate(folder: Path) -> None:
    for mode in ("immediate", "second"):
        for trial in range(TRIALS):

            def counts(prefix: str, mode: str = mode, trial: int = trial) -> list[list[str]]:
                with (folder / f"{prefix}{mode}-{trial}.csv").open() as f:
                    return [row for row in csv.reader(f) if row[3] == "stats"]

            observed = counts("")
            if not observed or observed != counts("ps_"):
                raise ValueError("Unequal cache behavior")


def main(folder: Path, size: int, table: Path, pc: Path, ps: Path, *args: str) -> None:
    if size not in WORK or folder.resolve().is_relative_to(HERE.parents[1]):
        raise ValueError("Expected external scratch directory and size 1 or 32")
    if args:
        if args == ("prepare",):
            prepare(folder, size)
        else:
            method, trial_number = args
            measure(reader(method, table, pc, ps), folder, method, int(trial_number), WORK[size])
        return
    folder.mkdir(mode=0o700)
    cmd = [
        sys.executable,
        "-I",
        "-B",
        __file__,
        str(folder),
        str(size),
        str(table),
        str(pc),
        str(ps),
    ]
    subprocess.run([*cmd, "prepare"], check=True)
    for trial in range(TRIALS):
        start = trial // 2
        order = METHODS[start:] + METHODS[:start]
        for method in order[:: (-1 if trial % 2 else 1)]:
            print(trial, method, flush=True)
            subprocess.run([*cmd, method, str(trial)], check=True)
    validate(folder)
    summarize(folder, size, METHODS, WORK[size])


if __name__ == "__main__":
    main(
        Path(sys.argv[1]),
        int(sys.argv[2]),
        Path(sys.argv[3]),
        Path(sys.argv[4]),
        Path(sys.argv[5]),
        *sys.argv[6:],
    )
