"""Finite regressions; neither paper scores nor a convergence waiver."""

import random
from dataclasses import FrozenInstanceError
from math import log

import pytest

from lulzprime import forecast
from lulzprime.ompc import _Sampler, simulate_reference
from lulzprime.reference import EXPERIMENTS, _positions, control_means, replay


def test_table4_rounding():
    for n, paper, core in [
        (100000, 1295639, 1295640),
        (1000000, 15441302, 15441302),
        (10000000, 178980382, 178980382),
    ]:
        assert int(n * (log(n) + log(log(n)) - 1)) == paper
        assert forecast(n) == core


def test_table6_direction_not_printed_numbers():
    before = random.getstate()
    low, high = control_means()
    assert low > high and (low, high) == (8.582, 5.622)
    assert (low, high) != (8.574, 5.468)
    assert random.getstate() == before
    s = _Sampler(((2, 0.1), (4, 0.15), (6, 0.25), (8, 0.2), (10, 0.15), (12, 0.15)))
    for w in (0.1, 2):
        assert s.gap(10 * (1 - w), 0.7) in s.gaps


@pytest.mark.parametrize(
    "name,endpoint,count",
    [
        ("B1-VIII", 632760, 51549),
        ("B1-VIII-reversed", 591592, 48461),
        ("B2-VIII", 2739997, 199321),
        ("B2-VIII-reversed", 1575601, 119458),
    ],
)
def test_sign_controls(name, endpoint, count):
    rows = list(replay(name))
    last = rows[-1]
    assert len(rows) == last.experiment.steps // last.experiment.stride
    assert (last.position, last.prime_count) == (endpoint, count)
    assert last.signed_error_percent == 100 * (count - last.step) / last.step
    assert sum(k for g, k in last.gap_counts) == last.step - 1
    assert last.experiment.gain == (-5 if name.endswith("reversed") else 5)


def test_reference_diagnostics():
    row = next(replay())
    values = simulate_reference(25000)
    assert row.step == 25000 and row.position == values[-1] == 320417
    assert row.signal == (values[-2] / log(values[-2])) / row.step
    assert not row.extension and row.prime_count == 27646
    assert row.experiment.edition == "OMPC v1.33.7lulz"
    with pytest.raises(FrozenInstanceError):
        row.step = 0


def test_gate_x():
    case = EXPERIMENTS["B1-X"]
    state = random.getstate()
    assert list(_positions(case, 10000)) == list(_positions(case, 10000))
    assert state == random.getstate()


def test_experiment_selection():
    with pytest.raises(TypeError):
        replay(5)
    with pytest.raises(TypeError):
        replay(extend=1)
    with pytest.raises(ValueError):
        replay("invalid")
    with pytest.raises(ValueError):
        replay("B1-VIII", extend=True)
    with pytest.raises(TypeError):
        EXPERIMENTS["B2-V"] = None
