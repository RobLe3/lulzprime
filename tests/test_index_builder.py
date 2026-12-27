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


@pytest.fixture
def bitmap(tmp_path, monkeypatch):
    from lulzprime._index_format import WHEEL32

    # A full sieve through 1999 includes all residues,
    # nine directory boundaries and a partial final group.
    expected = list(builder.independent(1999))
    spec = WHEEL32._replace(
        max_integer=1999, max_rank=len(expected), entries=10, directory_bytes=40, data_bytes=67
    )
    raw = builder.generate(spec)
    spec = spec._replace(sha256=hashlib.sha256(raw).hexdigest())
    monkeypatch.setitem(builder.PROFILES, "wheel32", spec)
    return builder.build(tmp_path, spec), expected


def test_bitmap_domain(bitmap, monkeypatch):
    from lulzprime import CoverageError, IndexDataError

    path, expected = bitmap
    with pytest.raises(IndexDataError):
        PrimeIndex.open(path=path, profile="offset8")
    with PrimeIndex.open(path=path, profile="wheel32", on_miss="classic") as reader:
        assert reader.max_rank == 303 and reader.max_integer == 1999
        assert reader.resolve_many(range(1, 304)) == expected
        assert [reader.resolve(n) for n in range(1, 304)] == expected
        assert [n for n in range(2000) if reader.contains(n)] == expected
        assert reader.contains(True) is False
        for n in [-1, 2000, 10**5000]:
            with pytest.raises(CoverageError, match="integers"):
                reader.contains(n)
        with pytest.raises(TypeError):
            reader.contains("7")
        monkeypatch.setattr(reader, "_read", lambda pos, size: bytes(size))
        with pytest.raises(IndexDataError):
            reader.resolve(4)
    with pytest.raises(ValueError, match="closed"):
        reader.contains(2)


def test_bitmap_verification(bitmap):
    from lulzprime._index_format import HEADER

    path, _ = bitmap
    spec = builder.PROFILES["wheel32"]
    payload = path.read_bytes()[HEADER.size :]
    directory, bits = payload[:40], payload[40:]
    with pytest.raises(ValueError, match="Incorrect jump"):
        builder.check_bitmap(b"\1" + directory[1:], bits, spec)
    with pytest.raises(ValueError, match="Incorrect bit"):
        builder.check_bitmap(directory, bytes([bits[0] | 1]) + bits[1:], spec)
    with pytest.raises(ValueError, match="Incomplete"):
        builder.check_bitmap(directory, bits[:-1], spec)


def test_bitmap_cli(bitmap, monkeypatch, capsys):
    import json
    import sys

    from lulzprime.cli import main

    path, _ = bitmap
    cmd = ["lulzprime", "index", "--path", str(path), "--profile", "wheel32", "--contains"]
    monkeypatch.setattr(sys, "argv", [*cmd, "1", "2", "3", "5", "7", "1999"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out) == {
        "profile": "wheel32",
        "max_rank": 303,
        "max_integer": 1999,
        "contains": [False, True, True, True, True, True],
    }
    monkeypatch.setattr(sys, "argv", [*cmd, "2000"])
    assert main() == 1
    assert "integers" in capsys.readouterr().err


def test_bitmap_empty_byte(tmp_path, monkeypatch):
    from lulzprime._index_format import WHEEL32

    expected = list(builder.independent(11000))
    entries = (len(expected) - 3 + 31) // 32
    spec = WHEEL32._replace(
        max_integer=expected[-1],
        max_rank=len(expected),
        entries=entries,
        directory_bytes=entries * 4,
        data_bytes=1 + expected[-1] // 30,
    )
    spec = spec._replace(sha256=hashlib.sha256(builder.generate(spec)).hexdigest())
    monkeypatch.setitem(builder.PROFILES, "wheel32", spec)
    path = builder.build(tmp_path, spec)
    with PrimeIndex.open(path=path, profile="wheel32") as index:
        assert all(not index.contains(n) for n in range(10800, 10830))
        assert index.resolve_many(range(1, 1 + len(expected))) == expected
