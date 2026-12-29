"""Finite reproduction, NOT a test of asymptotic convergence."""

import random
import subprocess
import sys
from itertools import pairwise
from pathlib import Path

import pytest

from lulzprime.ompc import _calibration, _prefix, _Sampler, iter_reference, simulate_reference
from lulzprime.pi import pi

TABLE = {
    25000: (320417, 27646),
    100000: (1329458, 102110),
    250000: (3509714, 250779),
    375000: (5410675, 375036),
    500000: (7352301, 498942),
}


def test_published_annex_b2():
    seen = []
    for n, x in enumerate(iter_reference(500000), 1):
        if n in TABLE:
            assert (x, pi(x)) == TABLE[n], (sys.version, n, x)
            seen.append(n)
    assert seen == list(TABLE)


def test_prefix():
    primes = list(_prefix())
    assert len(primes) == 100000 and primes[-1] == 1299709
    gaps = [b - a for a, b in pairwise(primes)]
    assert gaps.count(1) == 1 and max(gaps) == 114 and min(gaps[1:]) == 2
    assert _calibration() == tuple((g, gaps.count(g) / 99999) for g in sorted(set(gaps)))
    assert _Sampler(((1, 0.5), (2, 0.5))).gap(0, 0.5) == 1


@pytest.mark.parametrize("seed", [42, 17, 12345, -1])
def test_private_stream(seed):
    before = random.getstate()
    a, b = iter_reference(2000, seed=seed), iter_reference(2000, seed=seed)
    assert all(x == y for x, y in zip(a, b, strict=True))
    assert simulate_reference(2000, seed=seed) == list(iter_reference(2000, seed=seed))
    assert random.getstate() == before


def test_controls():
    assert simulate_reference(1) == [2]
    assert simulate_reference(5) == [2, 16, 18, 24, 30]
    assert simulate_reference(10000)[-1] == 128488
    assert simulate_reference(10000, feedback=False) != simulate_reference(10000)


@pytest.mark.parametrize("bad", [True, None, 1.0, "1"])
def test_invalid_types(bad):
    for f in (iter_reference, simulate_reference):
        with pytest.raises(TypeError):
            f(bad)
        with pytest.raises(TypeError):
            f(2, seed=bad)
        with pytest.raises(TypeError):
            f(2, feedback=1)


@pytest.mark.parametrize("bad", [0, -1])
def test_bad_length(bad):
    with pytest.raises(ValueError):
        iter_reference(bad)


def test_opt_in_only():
    # Match the package under test, including isolated distribution runs.
    import lulzprime

    script = f"""
import sys
sys.path.insert(0, {str(Path(lulzprime.__file__).resolve().parents[1])!r})
import lulzprime as lp
assert lp.resolve(101) == 547
assert not any('lulzprime.'+m in sys.modules for m in ['ompc','navigation','routing','simulator'])
from lulzprime.navigation import resolve_steered
assert resolve_steered(101) == 547
assert not any('lulzprime.'+m in sys.modules for m in ['ompc','gaps','simulator'])
"""
    subprocess.run([sys.executable, "-IB", "-c", script], check=True)
