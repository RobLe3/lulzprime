"""Regression tests for the experimental handle, run against installed Python."""

import hashlib
import runpy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import Mock

import pytest

from lulzprime import CoverageError, IndexDataError, PrimeIndex, _sparse, batch
from lulzprime._index_format import PROFILES, SPARSE10

HERE = Path(__file__).parent
exp = runpy.run_path(str(HERE / "sparse_pages.py"))
Pages = exp["SparsePages"]
builder = runpy.run_path(str(HERE.parents[1] / "tools/build_index.py"))


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    end = 10007
    expected = list(builder["independent"](end))
    spec = SPARSE10._replace(max_integer=end, max_rank=len(expected), entries=3, directory_bytes=24)
    raw = builder["generate"](spec)
    spec = spec._replace(sha256=hashlib.sha256(raw).hexdigest())
    monkeypatch.setitem(PROFILES, "sparse10", spec)
    path = builder["build"](tmp_path, spec)
    return path, expected


@pytest.mark.parametrize("policy", exp["POLICIES"])
def test_full_fixture_and_order(tiny, policy):
    path, primes = tiny
    n = len(primes)
    with Pages.open(path=path, policy=policy, capacity=2) as reader:
        assert reader.resolve_many([]) == []
        assert reader.resolve_many(range(n, 0, -1)) == primes[::-1]
        assert reader.resolve_many(range(1, n + 1)) == primes
        assert reader.resolve_many([1, True, 2, 513, 514, 1024, 1025, n - 1, n]) == [
            2,
            2,
            3,
            primes[512],
            primes[513],
            primes[1023],
            primes[1024],
            primes[-2],
            primes[-1],
        ]
        before = reader.stats()
        with pytest.raises(CoverageError):
            reader.resolve_many([2, n + 1, 3])
        with pytest.raises(ValueError, match="position 2"):
            reader.resolve_many(iter([n + 1, 10, False]))
        with pytest.raises(TypeError, match="position 1"):
            reader.resolve_many([1, 3.0])
        assert before == reader.stats()
        reader.reset()
        assert not any(reader.stats().values())
    assert reader.closed
    reader.close()
    with pytest.raises(ValueError, match="closed"):
        reader.resolve(2)


@pytest.mark.parametrize("policy", exp["POLICIES"])
def test_miss_once(tiny, policy, monkeypatch):
    path, primes = tiny
    n = len(primes)
    spy = Mock(wraps=batch.resolve_many)
    monkeypatch.setattr(batch, "resolve_many", spy)
    with Pages.open(path=path, policy=policy, on_miss="classic") as reader:
        assert reader.resolve_many([n, n + 1, 1, n + 1, n + 2]) == [10007, 10009, 2, 10009, 10037]
        spy.assert_called_once_with([n + 1, n + 2])
        with pytest.raises(TypeError):
            reader.resolve_many([n + 1, "x"])
        assert spy.call_count == 1


def test_reuse_and_eviction(tiny):
    path, primes = tiny
    with Pages.open(path=path, policy="immediate", capacity=1) as reader:
        assert reader.resolve_many([1, 1025, len(primes)]) == [2, primes[1024], 10007]
        assert reader.stats()["builds"] == 0
        assert reader.resolve_many([2, 3, 2]) == [3, 5, 3]
        assert reader.resolve_many([2, 3, 4, 4]) == [3, 5, 7, 7]
        assert reader.stats()["new_offsets"] == 1 and reader.stats()["hits"] == 3
        assert reader.resolve(1026) == primes[1025] and reader.resolve(2) == 3
        assert reader.stats()["evictions"] == 2
        assert reader.stats()["resident"] == 1


@pytest.mark.parametrize("policy", ["second", "adaptive"])
def test_history_is_local(tiny, policy):
    path, _ = tiny
    with Pages.open(path=path, policy=policy) as a, Pages.open(path=path, policy=policy) as b:
        assert a.resolve_many([2, 3, 4]) == [3, 5, 7]
        assert a.stats()["bypasses"] == 1 and a.stats()["builds"] == 0
        assert a.resolve(5) == 11 and a.stats()["builds"] == 1
        assert a.resolve(6) == 13 and a.stats()["new_offsets"] == 1
        assert not any(b.stats().values())
        for _ in range(20):
            a.resolve(6)
        a.resolve(1026)
        assert a.stats()["builds"] == (2 if policy == "adaptive" else 1)
        a.reset()
        assert a.resolve(5) == 11 and a.stats()["builds"] == 0


def test_damaged_and_stale(tiny, tmp_path):
    path, _ = tiny
    with pytest.raises(FileNotFoundError):
        Pages.open(path=tmp_path / "missing", policy="immediate", on_miss="classic")
    with Pages.open(path=path, policy="immediate") as reader:
        assert reader.resolve(3) == 5
        path.write_bytes(b"partial")
        with pytest.raises(IndexDataError):
            reader.resolve(3)
    with pytest.raises(IndexDataError):
        Pages.open(path=path, policy="immediate", on_miss="classic")


def test_bad_page_not_admitted(tiny, monkeypatch):
    path, _ = tiny
    with Pages.open(path=path, policy="immediate") as reader:
        monkeypatch.setattr(_sparse, "sieve", lambda *_: bytearray(1))
        with pytest.raises(IndexDataError):
            reader.resolve(3)
        assert reader.stats()["resident"] == 0


def test_close_waits(tiny, monkeypatch):
    path, _ = tiny
    entered, release, started = Event(), Event(), Event()
    reader = Pages.open(path=path, policy="immediate")
    original = reader._build

    def block(key):
        entered.set()
        assert release.wait(5)
        return original(key)

    def close():
        started.set()
        reader.close()

    monkeypatch.setattr(reader, "_build", block)
    with ThreadPoolExecutor(max_workers=2) as pool:
        value = pool.submit(reader.resolve, 10)
        assert entered.wait(5)
        closing = pool.submit(close)
        assert started.wait(5)
        assert not closing.done()
        release.set()
        assert value.result(timeout=5) == 29
        closing.result(timeout=5)
    assert reader.closed and reader.stats()["resident"] == 0


def test_options(tiny):
    path, _ = tiny
    for bad in [0, True, -1, 65, 2.0]:
        with pytest.raises(ValueError):
            Pages.open(path=path, capacity=bad)
    with pytest.raises(ValueError):
        Pages.open(path=path, policy="magic")
    with pytest.raises(ValueError):
        Pages.open(path=path, profile="offset8")
    with Pages.open(path=path) as default, PrimeIndex.open(path=path, profile="sparse10") as base:
        assert default.resolve(3) == base.resolve(3) and not any(default.stats().values())


@pytest.mark.parametrize("policy,builds,hits", [("immediate", 4, 0), ("resident", 3, 1)])
def test_resident_before_eviction(tiny, policy, builds, hits):
    path, primes = tiny
    ranks = [2, 1026, 2, 1, len(primes)]
    expected = [primes[n - 1] for n in ranks]
    with Pages.open(path=path, policy=policy, capacity=1) as reader:
        assert reader.resolve_many(ranks) == expected
        assert reader.resolve_many(iter(ranks)) == expected
        stats = reader.stats()
        assert stats["builds"] == builds
        assert stats["evictions"] == builds - 1
        assert stats["hits"] == hits
        assert stats["resident"] == 1
        reader.reset()
        assert reader.stats()["resident"] == 0
