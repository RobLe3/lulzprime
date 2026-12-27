"""Fresh capacity and eviction-order study following a 17-interval scan regression."""

from __future__ import annotations

import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from compare import TRIALS, measure, prepare, summarize  # noqa: E402

METHODS = ("base", "immediate", "resident", "extra")
WORK = {32: ["cluster", "uniform"], 16384: ["ordered", "cluster"]}


def main(folder: Path, size: int, table: Path, *args: str) -> None:
    if size not in WORK or folder.resolve().is_relative_to(HERE.parents[1]):
        raise ValueError("Use size 32 or 16384 in fresh external storage")
    if args:
        if args == ("prepare",):
            prepare(folder, size, WORK[size], "resident-v1")
            return
        from lulzprime import PrimeIndex

        pages = runpy.run_path(str(HERE / "sparse_pages.py"))["SparsePages"]
        method, number = args
        reader: Any
        if method == "base":
            reader = PrimeIndex.open(profile="sparse10", path=table)
        elif method == "extra":
            reader = pages.open(path=table, policy="immediate", capacity=17)
        else:
            reader = pages.open(path=table, policy=method)
        measure(reader, folder, method, int(number), WORK[size])
        return
    folder.mkdir(mode=0o700)
    cmd = [sys.executable, "-I", "-B", __file__, str(folder), str(size), str(table)]
    subprocess.run([*cmd, "prepare"], check=True)
    for trial in range(TRIALS):
        start = trial // 2
        order = METHODS[start:] + METHODS[:start]
        for name in order[:: (-1 if trial % 2 else 1)]:
            print(trial, name, flush=True)
            subprocess.run([*cmd, name, str(trial)], check=True)
    summarize(folder, size, METHODS, WORK[size])


if __name__ == "__main__":
    main(Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3]), *sys.argv[4:])
