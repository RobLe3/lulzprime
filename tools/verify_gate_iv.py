"""Audit an installed reference against the published finite Gate IV, without external inputs."""

import hashlib
import json
import math
import platform
import random
import sys
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
from typing import Any

import lulzprime
from lulzprime import ompc, reference

GAPS = (2, 4, 6, 8, 10, 12)
BASE = (2, 3, 5, 4, 3, 3)


def require(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(label)


def verify() -> dict[str, Any]:
    files = [Path(m.__file__ or "").resolve() for m in (reference, ompc)]
    require(all(p.is_relative_to(Path(sys.prefix).resolve()) for p in files), "not installed")
    global_state = random.getstate()
    for q, n in ((100, 10), (1000, 100), (10000, 1000)):
        require(abs(reference._signal(q, n) - q / math.log(q) / n) <= 1e-10, "density")
    require(sum(BASE) == 20, "prior")
    sampler = ompc._Sampler(tuple((g, b / 20) for g, b in zip(GAPS, BASE, strict=True)))
    counts = []
    means = []
    extremes = []
    expected = []
    worst = 0.0
    rng = random.Random(42)
    for w, beta, power in ((0.8, 5, 1), (1.0, 5, 0), (1.2, 5, -1), (0.1, 10, 9), (2.0, 10, -10)):
        weights = [b * Fraction(g) ** power for g, b in zip(GAPS, BASE, strict=True)]
        exact = list(accumulate(weights))
        exponent = beta * (1 - w)
        actual = sampler._cdf(exponent)
        require(all(math.isfinite(x) and x > 0 for x in actual), "finite weights")
        for a, e in zip(actual, exact, strict=True):
            worst = max(worst, abs(a / actual[-1] - float(e / exact[-1])))
        require(worst < 1e-14, "cumulative probabilities")
        if beta == 5:
            expected.append(
                float(sum(g * b for g, b in zip(GAPS, weights, strict=True)) / exact[-1])
            )
        if w == 1:
            continue
        if beta == 5:
            rng = random.Random(42)
        samples = []
        for i in range(1000 if beta == 5 else 1):
            u = rng.random()
            target = Fraction(u) * exact[-1]
            ideal = next(g for g, end in zip(GAPS, exact, strict=True) if target <= end)
            observed = sampler.gap(exponent, u)
            require(observed == ideal, f"w={w}, draw={i + 1}")
            samples.append(observed)
        if beta == 5:
            counts.append([samples.count(g) for g in GAPS])
            means.append(sum(samples) / len(samples))
        else:
            extremes.extend(samples)
    require(expected[0] > expected[1] > expected[2] and means[0] > means[1], "feedback")
    require(reference.control_means() == tuple(means) == reference.control_means(), "public replay")
    require(random.getstate() == global_state, "global random state changed")
    return {
        "version": lulzprime.__version__,
        "python": platform.python_version(),
        "machine": platform.machine(),
        "modules": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
        "formula_cases": 3,
        "max_cdf_error": worst,
        "counts": counts,
        "finite": means,
        "printed": [8.574, 5.468],
        "expected": expected,
        "extremes": extremes,
        "status": "Gate IV only: passed",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
