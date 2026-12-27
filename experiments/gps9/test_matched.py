"""The offline control must reject diverging admission metrics."""

import runpy
from pathlib import Path

import pytest

api = runpy.run_path(str(Path(__file__).with_name("matched.py")))


def test_control_pairing(tmp_path):
    for mode in ("immediate", "second", "ps_immediate", "ps_second"):
        for trial in range(6):
            (tmp_path / f"{mode}-{trial}.csv").write_text("study,0,shift,stats,{}\n")
    api["validate"](tmp_path)
    (tmp_path / "ps_second-5.csv").write_text("study,0,shift,stats,unequal\n")
    with pytest.raises(ValueError, match="Unequal"):
        api["validate"](tmp_path)


def test_no_implicit_library_load(tmp_path):
    with pytest.raises(ValueError, match="filename"):
        api["reader"]("ps_immediate", tmp_path / "wrong", None, None)
    with pytest.raises(ValueError, match="external"):
        api["main"](tmp_path, 256, None, None, None)
