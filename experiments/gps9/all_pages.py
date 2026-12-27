"""Check both full-page builders over the sparse10 domain, outside timing and RSS."""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from matched import reader  # noqa: E402


def verify(table: Path, ps: Path) -> None:
    sieve = runpy.run_path(str(HERE.parents[1] / "tools/build_index.py"))["independent"]
    expected = iter(sieve(179_424_673))
    ranks = 0
    intervals = 0
    with (
        reader("immediate", table, ps, ps) as own,
        reader("ps_immediate", table, ps, ps) as control,
    ):
        for i in range(own._spec.entries - 1):
            lo, offsets, seen = own._build(i)
            if (lo, offsets, seen) != control._build(i):
                raise ValueError(f"Different builders at interval {i}")
            for offset in offsets:
                if lo + offset != next(expected):
                    raise ValueError(f"Incorrect rank {ranks+1}")
                ranks += 1
            intervals += 1
        last = next(expected)
        if last != own.resolve(10_000_000) or last != control.resolve(10_000_000):
            raise ValueError("Incorrect final rank")
        ranks += 1
    if next(expected, None) is not None or ranks != 10_000_000 or intervals != 9766:
        raise ValueError("Wrong range")
    print("verified intervals", intervals, "ranks", ranks)


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
