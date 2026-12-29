"""Tests use tiny trusted profiles; never install a test digest into the library."""

import hashlib
import os
import struct
import threading
import zlib
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

import pytest

import lulzprime as lp
from lulzprime import batch
from lulzprime._index_format import HEADER, OFFSET8, PROFILES
from lulzprime.index import CoverageError, IndexDataError, PrimeIndex

PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


@pytest.fixture
def table(tmp_path, monkeypatch):
    bases = struct.pack("<i", -135)
    data = bytes((p + 135 - 18 * i) // 2 for i, p in enumerate([3, *PRIMES[1:]]))
    payload = bases + data
    spec = OFFSET8._replace(
        max_rank=10, max_integer=29, entries=1, directory_bytes=4, data_bytes=10
    )
    raw = spec.header(zlib.crc32(payload)) + payload
    monkeypatch.setitem(PROFILES, "offset8", spec._replace(sha256=hashlib.sha256(raw).hexdigest()))
    path = tmp_path / "test.lpx"
    path.write_bytes(raw)
    return path


def test_exact(table, monkeypatch):
    assert lp.resolve(10) == 29

    def forbidden(*args):
        pytest.fail("Classic work on covered rank")

    for route in [
        "batch.resolve_many",
        "batch.resolve_internal_with_pi",
        "lookup.forecast",
        "lookup.pi",
        "lookup.is_prime",
        "resolve",
        "resolve_many",
    ]:
        monkeypatch.setattr("lulzprime." + route, forbidden)
    table.chmod(0o444)
    with PrimeIndex.open(path=table) as reader:
        assert (reader.profile, reader.max_rank, reader.max_integer, reader.on_miss) == (
            "offset8",
            10,
            29,
            "raise",
        )
        assert reader.resolve_many([]) == []
        assert reader.resolve_many(iter(range(10, 0, -1))) == PRIMES[::-1]
        assert reader.resolve_many([True, 5, 1, 7, 10, 7]) == [2, 11, 2, 17, 29, 17]
        assert [reader.resolve(i) for i in range(1, 11)] == PRIMES
        with pytest.raises(CoverageError, match="ranks"):
            reader.resolve(10**5000)
        with pytest.raises(CoverageError):
            reader.resolve_many([2, 11])
    assert reader.closed
    reader.close()
    with pytest.raises(ValueError, match="closed"):
        reader.resolve(1)
    with pytest.raises(ValueError, match="closed"):
        reader.resolve_many([])
    with pytest.raises(ValueError, match="closed"):
        reader.__enter__()


def test_explicit_misses(monkeypatch, table):
    classic = Mock(wraps=batch.resolve_many)
    monkeypatch.setattr(batch, "resolve_many", classic)
    with PrimeIndex.open(path=table, on_miss="classic") as reader:
        assert reader.resolve_many([10, 11, 1, 11, 12]) == [29, 31, 2, 31, 37]
        classic.assert_called_once_with([11, 12])
        assert reader.resolve(11) == 31


@pytest.mark.parametrize(
    ("invalid", "error"),
    [(False, ValueError), (-1, ValueError), (1.5, TypeError), ("1", TypeError)],
)
def test_validate_first(monkeypatch, table, invalid, error):
    with PrimeIndex.open(path=table, on_miss="classic") as reader:
        monkeypatch.setattr(reader, "_hit", lambda n: pytest.fail("early hit"))
        monkeypatch.setattr(batch, "resolve_many", lambda ns: pytest.fail("early miss"))
        with pytest.raises(error, match="position 2"):
            reader.resolve_many(iter([1, 11, invalid]))
        with pytest.raises(error):
            reader.resolve(invalid)


def test_open_errors(monkeypatch, table):
    with pytest.raises(TypeError):
        PrimeIndex()
    with pytest.raises(ValueError, match="Unknown"):
        PrimeIndex.open(profile="unknown")
    with pytest.raises(ValueError, match="on_miss"):
        PrimeIndex.open(path=table, on_miss="auto")
    monkeypatch.setattr("importlib.util.find_spec", lambda name: None)
    with pytest.raises(FileNotFoundError):
        PrimeIndex.open(on_miss="classic")
    with pytest.raises(FileNotFoundError):
        PrimeIndex.open(path=table.with_suffix(".missing"), on_miss="classic")


def test_tampering(table):
    good = table.read_bytes()
    with PrimeIndex.open(path=table) as index:
        assert index.resolve(10) == 29
    payload = good[HEADER.size :]
    swapped = payload[:-2] + payload[-2:][::-1]
    forged = PROFILES["offset8"].header(zlib.crc32(swapped)) + swapped
    for bad in [
        good[:-1],
        good + b"x",
        b"LPB1" + good[4:],
        good[:4] + b"\x02" + good[5:],
        good[:40] + b"\xff" * 4 + good[44:],
        good[:44] + bytes(4) + good[48:],
        good[:-1] + b"x",
        forged,
    ]:
        table.write_bytes(bad)
        with pytest.raises(IndexDataError):
            PrimeIndex.open(path=table, on_miss="classic")


@pytest.mark.parametrize("change", ["replace", "truncate", "in_place"])
def test_open_file_mutation(table, change):
    with PrimeIndex.open(path=table, on_miss="classic") as reader:
        if change == "replace":
            other = table.with_suffix(".other")
            other.write_bytes(b"bad")
            os.replace(other, table)
            try:
                assert reader.resolve(10) == 29  # pinned descriptor
            except IndexDataError:
                pass  # unlink changed descriptor metadata
            with pytest.raises(IndexDataError):
                PrimeIndex.open(path=table)
        else:
            if change == "truncate":
                table.write_bytes(b"")
            else:
                before = table.stat().st_mtime_ns
                table.write_bytes(table.read_bytes()[:-1] + b"x")
                os.utime(table, ns=(before, before + 10**9))
            with pytest.raises(IndexDataError):
                reader.resolve(10)
            with pytest.raises(IndexDataError):
                reader.resolve_many([11])


def test_serialized_close(monkeypatch, table):
    entered, release = threading.Event(), threading.Event()
    with PrimeIndex.open(path=table) as reader, ThreadPoolExecutor(max_workers=4) as pool:
        assert list(pool.map(reader.resolve, range(1, 11))) == PRIMES
        hit = reader._hit

        def delayed(rank):
            entered.set()
            assert release.wait(5)
            return hit(rank)

        monkeypatch.setattr(reader, "_hit", delayed)
        active = pool.submit(reader.resolve, 3)
        assert entered.wait(5)
        closing = pool.submit(reader.close)
        assert not closing.done()
        release.set()
        assert active.result(timeout=5) == 5
        closing.result(timeout=5)
        assert reader.closed


def test_clustered_covered_and_short_read(table, monkeypatch):
    with lp.PrimeIndex.open(path=table) as reader:
        assert reader.resolve_many([1, 10, 4, 3] * 256) == [2, 29, 7, 5] * 256
        if hasattr(os, "pread"):
            monkeypatch.setattr(os, "pread", lambda *args: b"")
            with pytest.raises(lp.IndexDataError):
                reader.resolve_many([1, 10] * 16)


def test_closed_during_iteration(table):
    with PrimeIndex.open(path=table) as reader:

        def ranks():
            yield 1
            reader.close()
            yield 2

        with pytest.raises(ValueError, match="closed"):
            reader.resolve_many(ranks())


def test_index_cli(table, monkeypatch, capsys):
    import json
    import sys

    from lulzprime.cli import main

    monkeypatch.setattr(sys, "argv", ["lulzprime", "index", "--path", str(table), "1", "10", "1"])
    assert main() == 0
    assert json.loads(capsys.readouterr().out) == {
        "profile": "offset8",
        "max_rank": 10,
        "max_integer": 29,
        "on_miss": "raise",
        "misses": 0,
        "values": [2, 29, 2],
    }
    monkeypatch.setattr(sys, "argv", ["lulzprime", "index", "--path", str(table), "11"])
    assert main() == 1
    assert "ranks 1 through 10" in capsys.readouterr().err
    monkeypatch.setattr(
        sys, "argv", ["lulzprime", "index", "--path", str(table), "--contains", "2"]
    )
    assert main() == 1
    msg = capsys.readouterr()
    assert msg.out == ""
    assert msg.err == "Index error: offset8 has no membership bitmap\n"


def test_offset_has_no_bitmap(table):
    with PrimeIndex.open(path=table) as reader, pytest.raises(NotImplementedError):
        reader.contains(2)


def _run_isolated(script, *args):
    """Use the interpreter under test, never the source of a different build."""
    import subprocess
    import sys
    from pathlib import Path

    root = Path(lp.__file__).resolve().parents[1]
    command = "import sys; sys.path.insert(0,sys.argv[1])\n" + script
    subprocess.run([sys.executable, "-I", "-c", command, str(root), *args], check=True, timeout=8)


def test_lazy_legacy_module_attributes():
    _run_isolated("""
import lulzprime as lp
import importlib
for name in ("diagnostics","simulator","gaps"):
    assert name in dir(lp)
    assert f"lulzprime.{name}" not in sys.modules
assert lp.resolve(10)==29
assert "lulzprime.simulator" not in sys.modules
for name in ("diagnostics","simulator","gaps"):
    assert getattr(lp,name) is importlib.import_module(f"lulzprime.{name}")
assert lp.simulate is lp.simulator.simulate
assert lp.simulation_to_json is lp.simulator.simulation_to_json
assert lp.simulation_to_json_string is lp.simulator.simulation_to_json_string
assert not hasattr(lp,"missing_function")
""")


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX FIFO")
def test_fifo_without_writer_is_rejected(tmp_path):
    fifo = tmp_path / "not-a-file.lpx"
    os.mkfifo(fifo)
    _run_isolated(
        """
import lulzprime as lp
try:
    lp.PrimeIndex.open(path=sys.argv[2],on_miss="classic")
except lp.IndexDataError as exc:
    assert "regular" in str(exc)
else:
    raise AssertionError("Unexpected successful open")
""",
        str(fifo),
    )


def test_explicit_routing(table, monkeypatch):
    from lulzprime.routing import route_many

    with PrimeIndex.open(path=table) as first, PrimeIndex.open(path=table) as second:
        classic = Mock(wraps=batch.resolve_many)
        monkeypatch.setattr(batch, "resolve_many", classic)
        assert not route_many([], first, second)
        with pytest.raises(CoverageError):
            route_many([2, 10**5000], first, second)
        with pytest.raises(TypeError, match="position 1"):
            route_many([11, "bad"], first, second, on_miss="classic")
        classic.assert_not_called()
        assert route_many(iter([11, 1, 11, 10]), first, second, on_miss="classic") == [
            31,
            2,
            31,
            29,
        ]
        classic.assert_called_once_with([11])
        with pytest.raises(ValueError):
            route_many([1], first, on_miss="other")
        second.close()
        with pytest.raises(ValueError, match="closed"):
            route_many([11], first, second, on_miss="classic")
    with PrimeIndex.open(path=table, on_miss="classic") as implicit:
        with pytest.raises(ValueError, match="strict"):
            route_many([11], implicit)


def test_routing_cannot_skip_changed_map(table, tmp_path, monkeypatch):
    from lulzprime.routing import route_many

    other = tmp_path / "other.lpx"
    other.write_bytes(table.read_bytes())
    monkeypatch.setattr(batch, "resolve_many", Mock(side_effect=AssertionError))
    with PrimeIndex.open(path=table) as first, PrimeIndex.open(path=other) as second:
        other.write_bytes(b"changed")
        for ranks in ([1], [11]):
            with pytest.raises(IndexDataError):
                route_many(ranks, first, second, on_miss="classic")
    with pytest.raises(IndexDataError):
        PrimeIndex.open(path=other)


def test_explicit_steered_recovery(table, monkeypatch):
    from lulzprime import navigation
    from lulzprime.routing import route_many

    guided = Mock(wraps=navigation.resolve_steered)
    monkeypatch.setattr(navigation, "resolve_steered", guided)
    monkeypatch.setattr(batch, "resolve_many", Mock(side_effect=AssertionError))
    with PrimeIndex.open(path=table) as reader:
        assert route_many([10, 1, 1], reader, on_miss="steered") == [29, 2, 2]
        with pytest.raises(CoverageError):
            route_many([11], reader)
        with pytest.raises(TypeError, match="position 1"):
            route_many([11, "bad"], reader, on_miss="steered")
        guided.assert_not_called()
        assert route_many([11, 1, 11, 10], reader, on_miss="steered") == [31, 2, 31, 29]
        guided.assert_called_once_with(11)
        table.write_bytes(b"damaged")
        with pytest.raises(IndexDataError):
            route_many([11], reader, on_miss="steered")
        guided.assert_called_once_with(11)
