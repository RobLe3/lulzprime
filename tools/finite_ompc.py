"""Offline R check for the installed OMPC reference. No archives or maps needed."""

import argparse
import csv
import hashlib
import io
import json
import platform
import random
import sys
from bisect import bisect_left
from collections import Counter
from importlib.metadata import distribution
from inspect import isgenerator, signature
from itertools import accumulate, pairwise
from math import isqrt, log
from pathlib import Path
from statistics import pvariance
from typing import Any

import lulzprime as lp
from lulzprime.diagnostics import simulator_diagnostics
from lulzprime.ompc import _calibration, _prefix, iter_reference, simulate_reference
from lulzprime.pi import pi
from lulzprime.reference import EXPERIMENTS, _positions, control_means, replay

# Checkpoint fixtures only: the scorer never supplies positions to the generator.
AUDIT = "afc0759ef1ce158cf2e79e3cb35f9d4c0175abb6d2e28c002c4fb789d954cf28"
HEADER = "experiment calibration_primes seed signed_gain tau steps endpoint count signed_count_error_percent".split()
LEGACY = {
    42: "cca073b3e7ce4fd60d6b7bc29e1fb7d056a23882fb626aeca36187cc3b513a1c",
    1337: "aa3ad2b2638014e8297173787e5d8c79b6f1337ee281703240180c6160393684",
    2026: "38751720bb225c6440cd316f14d0f28ec34eb3300985539c2b58aea8ecff9b99",
}
TABLE4 = [
    (100000, 1299709, 1295639, 1295640),
    (1000000, 15485863, 15441302, 15441302),
    (10000000, 179424673, 178980382, 178980382),
]
TABLE7 = {
    25000: (320417, 27646),
    100000: (1329458, 102110),
    250000: (3509714, 250779),
    375000: (5410675, 375036),
    500000: (7352301, 498942),
}
EXTRA = (1000000, 2000000, 5000000, 10000000)

# Name -> calibration size, seed, signed gain, tau, stride, expected positions.
CASES: dict[str, tuple[int, int, int, int, int, tuple[int, ...]]] = {
    "B1-V": (
        100000,
        42,
        5,
        100000,
        20000,
        (255293, 515915, 785217, 1062997, 1343486, 1628936, 1918460, 2210632, 2509628, 2808330),
    ),
    "B1-VI-1": (50000, 123, 1, 50000, 10000, (122136, 245516, 369517, 493997, 618807)),
    "B1-VI-3": (50000, 123, 3, 50000, 10000, (121094, 244554, 370049, 497615, 626885)),
    "B1-VI-5": (50000, 123, 5, 50000, 10000, (120242, 244056, 371031, 501051, 633543)),
    "B1-VI-10": (50000, 123, 10, 50000, 10000, (118760, 243856, 373719, 507747, 644935)),
    "B1-VII": (100000, 999, 5, 100000, 100000, (1343400,)),
    "B1-VIII": (50000, 777, 5, 50000, 10000, (119356, 242652, 369198, 498866, 632760)),
    "B2-VIII": (
        50000,
        12345,
        5,
        100000,
        20000,
        (242239, 495076, 757714, 1028305, 1304521, 1587037, 1870931, 2158615, 2448787, 2739997),
    ),
    "B1-VIII-reversed": (50000, 777, -5, 50000, 10000, (126370, 253082, 374096, 486988, 591592)),
    "B2-VIII-reversed": (
        50000,
        12345,
        -5,
        100000,
        20000,
        (245577, 481042, 695882, 886043, 1049494, 1189759, 1307623, 1408826, 1497174, 1575601),
    ),
    "B2-V": (
        100000,
        42,
        5,
        200000,
        25000,
        (
            320417,
            648147,
            986369,
            1329458,
            1679628,
            2035072,
            2399770,
            2767552,
            3135118,
            3509714,
            3886376,
            4261880,
            4642042,
            5025169,
            5410675,
            5796009,
            6181369,
            6572971,
            6964133,
            7352301,
            15280600,
            31597534,
            82104780,
            168742685,
        ),
    ),
}


def same(label: str, actual: object, expected: object) -> None:
    if actual != expected:
        raise ValueError(f"{label}: observed {str(actual)[:180]}, expected {str(expected)[:180]}")


def prime_oracle() -> tuple[list[int], dict[int, int]]:
    """Full-integer sieve for calibration; segment later counts independently of lp.pi."""
    high = 1299709
    flags = bytearray(b"\1") * (high + 1)
    flags[:2] = bytes(2)
    for p in range(2, isqrt(high) + 1):
        if flags[p]:
            flags[p * p :: p] = bytes((high - p * p) // p + 1)
    primes = [i for i, v in enumerate(flags) if v]
    same("independent prefix", (len(primes), primes[-1]), (100000, high))
    targets = {v for *_, points in CASES.values() for v in points}
    targets.update(x for _, p, _, __ in TABLE4 for x in (p - 1, p))
    counts = {}
    pos = total = 0
    for target in sorted(targets):
        while pos <= target:
            end = min(pos + 1000000, target + 1)
            block = bytearray(b"\1") * (end - pos)
            if pos == 0:
                block[:2] = bytes(2)
            for p in primes:
                if p * p >= end:
                    break
                first = max(p * p, pos + (-pos) % p)
                if first < end:
                    block[first - pos :: p] = bytes((end - 1 - first) // p + 1)
            total += block.count(1)
            pos = end
        counts[target] = total
    return primes, counts


def calibration(primes: list[int]) -> Counter[int]:
    stream = _prefix()
    for rank, p in enumerate(primes, 1):
        same(f"calibration rank {rank}", next(stream, None), p)
    same("prefix exhausted", next(stream, None), None)
    gaps = Counter(y - x for x, y in pairwise(primes))
    same("calibration gaps", (gaps.total(), gaps[1], max(gaps)), (99999, 1, 114))
    same("calibration weights", _calibration(), tuple((g, gaps[g] / 99999) for g in sorted(gaps)))
    return gaps


def legacy() -> dict[int, list[int]]:
    params = signature(lp.simulate).parameters
    same(
        "legacy defaults",
        tuple(p.default for p in list(params.values())[1:]),
        (None, False, False, 2, 1.0, 0.99, None),
    )
    output: dict[int, list[int]] = {}
    failed = 0
    for seed, expected in LEGACY.items():
        seq = lp.simulate(10000, seed=seed)
        stream = lp.simulate(10000, seed=seed, as_generator=True)
        if not isinstance(seq, list) or not isgenerator(stream):
            raise TypeError("Legacy list or generator changed")
        for i, v in enumerate(seq, 1):
            same(f"legacy seed={seed} step={i}", next(stream, None), v)
        same("legacy length", (len(seq), next(stream, None)), (10000, None))
        same(
            f"0.2.0 fingerprint seed={seed}",
            hashlib.sha256(json.dumps(seq).encode()).hexdigest(),
            expected,
        )
        equivalent = random.Random(seed)
        for _ in range(9999):
            equivalent.random()
        if equivalent.getstate() != random.getstate():
            raise ValueError(f"Legacy shared RNG state changed for seed={seed}")
        result = lp.simulate(200, seed=seed, diagnostics=True)
        if not isinstance(result, tuple) or len(result) != 2 or not isinstance(result[1], list):
            raise TypeError("Legacy diagnostic result changed")
        same("diagnostic positions", result[0], seq[:200])
        output[seed] = []
        for n in (200, 2000, 10000):
            count = pi(seq[n - 1])
            within = 85 * n < 100 * count < 115 * n
            obs = simulator_diagnostics(seq[:n], pi)
            same(
                f"legacy diagnostic seed={seed} n={n}",
                (obs["density_ratio"], obs["convergence_acceptable"]),
                (count / n, within),
            )
            failed += int(not within)
            output[seed].append(count)
    # Synthetic boundary probes exercise both sides of the retained threshold.
    for count, within in (
        (849, False),
        (850, False),
        (851, True),
        (1149, True),
        (1150, False),
        (1151, False),
    ):
        observed = simulator_diagnostics([2] * 1000, lambda _q, c=count: c)
        same(f"legacy diagnostic ratio {count}/1000", observed["convergence_acceptable"], within)
    same("legacy outside density window", failed, 6)
    return output


def direct_mean(w: float) -> float:
    # Gate IV: direct powers, not the package's log-domain sampler.
    gaps = (2, 4, 6, 8, 10, 12)
    weights = (10, 15, 25, 20, 15, 15)
    cdf = list(accumulate(p * g ** (5 * (1 - w)) for p, g in zip(weights, gaps, strict=True)))
    rng = random.Random(42)
    return sum(gaps[bisect_left(cdf, rng.random() * cdf[-1])] for _ in range(1000)) / 1000


def controls(counts: dict[int, int]) -> None:
    for rank, p, printed, rounded in TABLE4:
        paper = int(rank * (log(rank) + log(log(rank)) - 1))
        same(
            f"Table 4 n={rank}",
            (paper, lp.forecast(rank), counts[p - 1], counts[p]),
            (printed, rounded, rank - 1, rank),
        )
    observed = control_means()
    same("Table 6 direct power", observed, (direct_mean(0.8), direct_mean(1.2)))
    same("Table 6 measured (not printed)", observed, (8.582, 5.622))
    x = EXPERIMENTS["B1-X"]
    same("Gate X repeat", list(_positions(x, 10000)), list(_positions(x, 10000)))
    same("Gate X endpoint", list(replay("B1-X"))[-1].position, 103959)
    for seed in (42, 17, 12345):
        same(
            f"B2 list vs stream seed={seed}",
            simulate_reference(10000, seed=seed),
            list(iter_reference(10000, seed=seed)),
        )
    same("Annex start", simulate_reference(5), [2, 16, 18, 24, 30])


def audit(counts: dict[int, int], base: Counter[int]) -> dict[str, Any]:
    rows: list[list[int | str]] = []
    summary: dict[str, Any] = {}
    published = simulate_reference(500000)
    same("B.2 list length", len(published), 500000)
    for name, (size, seed, gain, tau, stride, expected) in CASES.items():
        b2 = name == "B2-V"
        length = 500000 if b2 else len(expected) * stride
        steps = tuple(range(stride, length + 1, stride)) + (EXTRA if b2 else ())
        stream = replay(name, extend=b2)
        ratios = []
        for n, q in zip(steps, expected, strict=True):
            where = f"{name} seed={seed} gain={gain} tau={tau} n={n}"
            obs = next(stream, None)
            if obs is None:
                raise ValueError(f"{where}: missing observation")
            e = obs.experiment
            same(
                where + " settings",
                (e.name, e.calibration, e.seed, e.gain, e.tau, e.stride, e.steps, e.edition),
                (name, size, seed, gain, tau, stride, length, "OMPC v1.33.7lulz"),
            )
            same(where + " position", (obs.step, obs.position, obs.extension), (n, q, n > length))
            count = counts[q]
            same(where + " independent count", obs.prime_count, count)
            same(where + " signed error", obs.signed_error_percent, 100 * (count - n) / n)
            hist = dict(obs.gap_counts)
            same(
                where + " histogram",
                (sum(hist.values()), sum(g * k for g, k in hist.items())),
                (n - 1, q - 2),
            )
            if not any((q - g) / log(q - g) / n == obs.signal for g in hist):
                raise ValueError(f"{where}: invalid prior-position signal {obs.signal}")
            if b2 and not obs.extension:
                prev = published[n - 2]
                same(
                    where + " public list vs replay",
                    (obs.position, obs.signal),
                    (published[n - 1], prev / log(prev) / n),
                )
            if b2 and n in TABLE7:
                same(where + " Table 7", (q, count), TABLE7[n])
            if name == "B1-VII":
                top = max(
                    (abs(hist.get(g, 0) - base[g]), g) for g in (2, 4, 6, 8, 10, 12, 14, 18, 20)
                )
                same("Gate VII", top, (721, 2))
                summary["selected_max_pp"] = 100 * top[0] / (n - 1)
            label = name.removesuffix("-reversed")
            if name.startswith("B1-VI-"):
                label = "B1-VI"
            if obs.extension:
                label = "extension"
            rows.append(
                [
                    label,
                    e.calibration,
                    e.seed,
                    e.gain,
                    e.tau,
                    obs.step,
                    obs.position,
                    obs.prime_count,
                    f"{obs.signed_error_percent:.7f}",
                ]
            )
            ratios.append(count / n)
        same(name + " unexpected trailing observation", next(stream, None), None)
        summary[name] = {
            "last_signed_pct": float(rows[-1][-1]),
            "population_variance": pvariance(ratios),
        }
        if name == "B1-V":
            summary["max_abs_pct"] = max(abs(r - 1) * 100 for r in ratios)
    same("audit rows", len(rows), 85)
    summary["drift_pct"] = {r[5]: float(r[-1]) for r in rows[-5:]}
    same(
        "post-paper drift",
        summary["drift_pct"],
        {
            500000: -0.2116,
            1000000: -1.2317,
            2000000: -2.47515,
            5000000: -4.29572,
            10000000: -5.63362,
        },
    )
    for gate, normal, reverse in (("B1-VIII", 3.098, -3.078), ("B2-VIII", -0.3395, -40.271)):
        same(
            gate + " signs",
            (summary[gate]["last_signed_pct"], summary[gate + "-reversed"]["last_signed_pct"]),
            (normal, reverse),
        )
    short, reverse = (
        abs(summary[key]["last_signed_pct"]) for key in ("B1-VIII", "B1-VIII-reversed")
    )
    summary["B1-VIII_decision"] = "pass" if reverse > 1.5 * short else "partial"
    same("Gate VIII p. 56 verdict", summary["B1-VIII_decision"], "partial")
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows([HEADER, *rows])
    canonical = text.getvalue().encode("ascii")
    same("canonical checks.csv SHA-256", hashlib.sha256(canonical).hexdigest(), AUDIT)
    return {"columns": HEADER, "rows": rows, "audit_sha256": AUDIT, "controls": summary}


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--csv", type=Path, help="Also write verified checks.csv to a new file")
    args = cli.parse_args()
    same("isolated interpreter", sys.flags.isolated, 1)
    dist = distribution("lulzprime")
    origin = Path(lp.__file__).resolve()
    same("installation", origin, Path(str(dist.locate_file("lulzprime/__init__.py"))).resolve())
    same("core version", lp.__version__, dist.version)
    if not origin.is_relative_to(Path(sys.prefix).resolve()):
        raise ValueError("Core imported outside interpreter prefix")
    legacy_counts = legacy()
    state = random.getstate()
    primes, counts = prime_oracle()
    base = calibration(primes)
    controls(counts)
    report = audit(counts, base)
    if state != random.getstate():
        raise ValueError("Reference mode modified shared random state")
    report.update(
        {
            "result": "finite replay passed",
            "scientific_convergence": "not established",
            "python": sys.version,
            "machine": platform.machine(),
            "system": platform.system(),
            "core": dist.version,
            "origin": str(origin),
            "module_sha256": {
                m: hashlib.sha256((origin.parent / m).read_bytes()).hexdigest()
                for m in ("simulator.py", "reference.py", "ompc.py", "diagnostics.py")
            },
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "legacy_counts_200_2000_10000": legacy_counts,
            "legacy_outside_window": 6,
            "calibration_primes": len(primes),
            "model": EXPERIMENTS["B2-V"].edition,
            "table4_rank_prime_truncated_rounded": TABLE4,
            "table6_observed": control_means(),
            "table6_printed": [8.574, 5.468],
            "table7": TABLE7,
            "audit_rows": len(report["rows"]),
            "legacy_fingerprints": LEGACY,
            "private_rng_unchanged": True,
            "b2_grid_points": 20,
        }
    )
    if args.csv:
        with args.csv.open("x", encoding="ascii", newline="") as fp:
            csv.writer(fp, lineterminator="\n").writerows([HEADER, *report["rows"]])
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            f"Finite verification failed: {exc}; Python {sys.version}; {platform.system()} {platform.machine()}; core {lp.__version__}; Random(seed), binary64, bisect_left, seven CSV decimal places",
            file=sys.stderr,
        )
        raise
