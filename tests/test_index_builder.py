"""Exercise offline tooling against a single complete block outside the core."""

import hashlib
import importlib.util
from array import array
from pathlib import Path

import pytest

from lulzprime._index_format import OFFSET8
from lulzprime.index import PrimeIndex

source = Path(__file__).resolve().parents[1] / "tools" / "build_index.py"
spec = importlib.util.spec_from_file_location("build_index", source)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


@pytest.mark.parametrize(
    "block",
    [
        [3] * 31,
        [2] * 32,
        [3] * 32,
        [3] + [4 + 18 * i for i in range(1, 32)],
        [2**31 + 1 + 18 * i for i in range(32)],
        [3] + [515 + 18 * i for i in range(1, 32)],
    ],
)
def test_unencodable(block):
    with pytest.raises(ValueError):
        builder.encode_block(array("q", block))


def test_reproducible_and_atomic(tmp_path, monkeypatch):
    profile = OFFSET8._replace(
        max_rank=32, max_integer=131, entries=1, directory_bytes=4, data_bytes=32
    )
    profile = profile._replace(sha256=hashlib.sha256(builder.generate(profile)).hexdigest())
    monkeypatch.setitem(builder.PROFILES, "offset8", profile)
    first, second = [builder.build(tmp_path / folder, profile) for folder in ("a", "b")]
    for ext in (".lpx", ".json"):
        assert first.with_suffix(ext).read_bytes() == second.with_suffix(ext).read_bytes()

    def interrupt(*args):
        raise OSError("interrupted")

    monkeypatch.setattr(builder.os, "replace", interrupt)
    with pytest.raises(OSError, match="interrupted"):
        builder.build(first.parent, profile)
    with PrimeIndex.open(path=first) as reader:
        assert reader.resolve_many(range(1, 33)) == list(builder.independent(131))
    first.write_bytes(b"not mine")
    with pytest.raises(FileExistsError):
        builder.build(first.parent, profile)
    assert first.read_bytes() == b"not mine"
