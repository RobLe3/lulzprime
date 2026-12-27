"""Checks for the independent cost probes."""

import runpy
import sys
from array import array
from pathlib import Path

import pytest

HERE = Path(__file__).parent
retained = runpy.run_path(str(HERE / "accounting.py"))["retained"]
prefixes = runpy.run_path(str(HERE / "prefix.py"))["prefixes"]


def test_repeated_objects():
    values = array("H", range(1024))
    item = (values, values)
    assert retained(item, values) == sys.getsizeof(item) + sys.getsizeof(values)
    with pytest.raises(TypeError):
        retained(object())


def test_cost_pairing(tmp_path):
    for trial in range(6):
        with (tmp_path / f"base-{trial}.csv").open("x") as f:
            for i in range(64):
                for step in range(4):
                    print("holdout", i, "cluster", step, trial + 1, sep=",", file=f)
                print("holdout", i, "cluster", "stats", "{}", sep=",", file=f)
    assert prefixes(tmp_path, "base", 32, "cluster") == [[3.5 * i] * 64 for i in range(1, 5)]
    with (tmp_path / "base-5.csv").open("a") as out:
        print("holdout,0,cluster,0,10", file=out)
    with pytest.raises(ValueError, match="Unpaired"):
        prefixes(tmp_path, "base", 32, "cluster")
