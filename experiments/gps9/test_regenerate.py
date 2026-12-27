"""Tiny reference-stream cases, including interrupted input and unencodable deltas."""

import io
import runpy
from pathlib import Path

import pytest

driver = runpy.run_path(str(Path(__file__).with_name("regenerate.py")))
encode = driver["encode"]
block = driver["BLOCK"]
tiny = driver["LAYOUTS"]["reach4"]._replace(entries=256, last=511)
values = [2, *range(3, 512, 2)]


def test_encoding_order():
    out = io.BytesIO()
    encode(io.BytesIO(block.pack(*values)), out, tiny)
    assert out.getvalue() == tiny.header() + bytes([1]) + bytes(7) + bytes([1, 0]) * 255


@pytest.mark.parametrize(
    "data",
    [
        b"",
        block.pack(*values)[:-1],
        block.pack(*values) + b"x",
        block.pack(3, *values[1:]),
        block.pack(2, 2, *values[2:]),
        block.pack(2, 131073, *values[2:]),
        block.pack(2, 4, *values[2:]),
    ],
)
def test_bad_stream(data):
    with pytest.raises(ValueError):
        encode(io.BytesIO(data), io.BytesIO(), tiny)
