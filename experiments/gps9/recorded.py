"""Adapt reviewed GPS9 driver copies for replay with recorded ranks and method order.

Run in a NEW scratch directory. Pass path to verified GPS9 and the driver name.
Generates C++ and text inputs only. Never invoke on unreviewed sources.
"""

import csv
import hashlib
import sys
from pathlib import Path

# Hash of reviewed source, answer prefix, timing prefix, rank array, method,
# marker immediately before dispatch, and algorithm order in the driver.
DRIVERS = {
    "dual": (
        "6bcb9cbb85f85bd709c7a350c5a0e8e040c986236bed67686399c768a93747fd",
        "dual-gold",
        "dual-times",
        "q",
        "idx",
        "if(idx>=3)fine.clear();",
        ("pc", "single", "inter", "zoom", "second"),
    ),
    "final": (
        "e86d727cab2e0058cf322bcb9ee5d6aa513cc4cb832a182eca200beae600e07e",
        "gold",
        "final",
        "r",
        "k",
        "U t=ns();",
        ("pc", "near", "iter", "lower"),
    ),
    "confirm": (
        "77a8ee23a62783a9e29dd2a5db06262d7dba8476f267b5db911ccfe569daa6b0",
        "holdout",
        "confirm",
        "r",
        "k",
        "U t=ns();",
        ("pc", "near", "large", "iter"),
    ),
    "measure": (
        "8b843ae708469beb1251b1ed4568abc303c79103c5124eb15d59b7755c9d7248",
        "answers",
        "time",
        "ranks",
        "k",
        "U t=ns();",
        ("pc", "near", "lower", "iterator"),
    ),
}


def generate(root: Path, driver: str) -> None:
    digest, answers, timing, ranks, method, marker, labels = DRIVERS[driver]
    raw = (root / f"{driver}.cpp").read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Driver differs from reviewed source")
    source = raw.decode()
    loop = "for(int pos=0;"
    if source.count(marker) != 1 or source.count(loop) != 1:
        raise ValueError("Unexpected driver structure")
    # Keep warmups as generated. Move no operation across the timing boundary.
    source = source.replace(
        loop,
        f'if(g>=0)for(auto &value:{ranks})require(bool(cin>>value),"missing rank");\n   ' + loop,
    ).replace(
        marker,
        f'if(g>=0)require(bool(cin>>{method})&&unsigned({method})<{len(labels)},"method");\n    '
        + marker,
    )
    with Path(f"matched-{driver}.cpp").open("x") as f:
        f.write(source)
    for path in sorted(root.glob(answers + ("." if driver == "dual" else "-*.") + "csv")):
        suffix = path.stem[len(answers) :]
        with path.open() as f, (root / f"{timing}{suffix}.csv").open() as t:
            gold = list(csv.DictReader(f))
            times = list(csv.DictReader(t))
        pos = 0
        with Path(f"matched-{driver}{suffix}.in").open("x") as out:
            for start in range(0, len(times), len(labels)):
                rows = times[start : start + len(labels)]
                size = int(rows[0]["queries"])
                group = gold[pos : pos + size]
                pos += size
                order = [labels.index(r["method"]) for r in rows]
                if (
                    len(group) != size
                    or sorted(order) != list(range(len(labels)))
                    or any(
                        (r.get("scope"), r["set"]) != (group[0].get("scope"), group[0]["set"])
                        for r in rows + group
                    )
                    or any(
                        int(r.get("order", r.get("position", "-1"))) != i
                        for i, r in enumerate(rows)
                    )
                ):
                    raise ValueError("Mismatched timing group")
                print(*(int(r["rank"]) for r in group), *order, file=out)
            if pos != len(gold):
                raise ValueError("Incomplete workload")
        print(driver, suffix, pos)


if __name__ == "__main__":
    generate(Path(sys.argv[1]), sys.argv[2])
