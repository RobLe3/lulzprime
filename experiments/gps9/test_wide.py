"""LPXI 2 synthetic fixtures. No archives, large tables or benchmark dependencies."""

import hashlib
import runpy
from pathlib import Path
from unittest.mock import Mock

import pytest

from lulzprime import CoverageError, IndexDataError, PrimeIndex, batch

here = Path(__file__).parent
module = runpy.run_path(str(here / "wide.py"))
Wide = module["WideIndex"]
layouts = module["LAYOUTS"]
convert = module["convert"]
builder = runpy.run_path(str(here.parents[1] / "tools/build_index.py"))


@pytest.fixture(params=["reach4", "reach100"])
def tiny(request, tmp_path, monkeypatch):
    spec = layouts[request.param]._replace(stride=4, entries=512)
    primes = list(builder["independent"](20000))
    spec = spec._replace(last=primes[spec.limit - 1])
    payload = bytearray()
    last = 0
    for i, p in enumerate(primes[: spec.limit : 4]):
        x = 1 if i == 0 else p
        payload.extend(
            x.to_bytes(8, "little")
            if i % 256 == 0
            else ((x - last) // 2).to_bytes(spec.width, "little")
        )
        last = x
    old = tmp_path / "old"
    old.write_bytes(bytes(64) + payload)
    spec = spec._replace(
        source=hashlib.sha256(old.read_bytes()).hexdigest(),
        digest=hashlib.sha256(spec.header() + payload).hexdigest(),
    )
    monkeypatch.setitem(layouts, spec.name, spec)
    path = tmp_path / "new"
    convert(spec.name, old, path)
    return spec, path, old, primes


def test_all_ranks(tiny):
    spec, path, _, primes = tiny
    with Wide.open(profile=spec.name, path=path) as w:
        assert (w.profile, w.max_integer, w.max_rank) == (spec.name, spec.last, spec.limit)
        assert [w.resolve(n) for n in range(1, spec.limit + 1)] == primes[: spec.limit]
        assert w.resolve_many(iter([1025, 1024, 1026, 1, 1024, True])) == [
            primes[1024],
            primes[1023],
            primes[1025],
            2,
            primes[1023],
            2,
        ]
        with pytest.raises(CoverageError):
            w.resolve_many([1, spec.limit + 1])
        with pytest.raises(ValueError, match="position 1"):
            w.resolve_many([spec.limit + 1, 0])
        with pytest.raises(TypeError):
            w.resolve(2.0)
        with pytest.raises(NotImplementedError):
            w.contains(2)
        assert w.resolve_many([]) == []
    w.close()
    with pytest.raises(ValueError, match="closed"):
        w.resolve(1)
    with pytest.raises(IndexDataError):
        PrimeIndex.open(profile="sparse10", path=path)


def test_one_fallback(tiny, monkeypatch):
    spec, path, _, primes = tiny
    spy = Mock(wraps=batch.resolve_many)
    monkeypatch.setattr(batch, "resolve_many", spy)
    with Wide.open(profile=spec.name, path=path, on_miss="classic") as w:
        n = spec.limit + 1
        assert w.resolve_many([n, 10, n, 1]) == [primes[n - 1], 29, primes[n - 1], 2]
        spy.assert_called_once_with([n])


def test_corrupt_missing_and_changed(tiny):
    spec, path, _, _ = tiny
    raw = path.read_bytes()
    for data in [
        raw[:-1],
        raw + b"x",
        raw[:16] + bytes([255]) * 8 + raw[24:],
        raw[:-1] + bytes([raw[-1] ^ 1]),
    ]:
        path.write_bytes(data)
        with pytest.raises(IndexDataError):
            Wide.open(profile=spec.name, path=path, on_miss="classic")
    path.write_bytes(raw)
    with Wide.open(profile=spec.name, path=path) as w:
        path.write_bytes(b"partial")
        with pytest.raises(IndexDataError):
            w.resolve(1)
    with pytest.raises(FileNotFoundError):
        Wide.open(profile=spec.name, path=path.with_suffix(".missing"))
    with pytest.raises(ValueError):
        Wide.open(profile=spec.name)


def test_staging(tiny, monkeypatch):
    spec, path, old, _ = tiny
    original = path.read_bytes()
    with pytest.raises(FileExistsError):
        convert(spec.name, old, path)
    other = path.with_suffix(".other")
    with monkeypatch.context() as m:
        m.setattr(module["os"], "link", Mock(side_effect=OSError("interrupted")))
        with pytest.raises(OSError, match="interrupted"):
            convert(spec.name, old, other)
    assert not other.exists() and path.read_bytes() == original
    old.write_bytes(bytes(old.stat().st_size))
    with pytest.raises(IndexDataError):
        convert(spec.name, old, other)
    assert not other.exists()
    with Wide.open(profile=spec.name, path=path) as w:
        assert w.resolve(10) == 29


def test_checked_widths():
    for value in [-1, 1 << 64]:
        with pytest.raises(IndexDataError):
            module["checked"](value)
    spec = layouts["reach100"]
    with pytest.raises(IndexDataError):
        spec._replace(stride=1 << 63).header()
    with pytest.raises(IndexDataError):
        spec._replace(entries=1 << 62).header()
    with pytest.raises(IndexDataError):
        spec._replace(entries=1).header()


def test_single_call_windows(tiny, monkeypatch):
    spec, path, _, primes = tiny
    cls = module["WideBatch"]
    with cls.open(profile=spec.name, path=path, on_miss="classic") as reader:
        # Exercise every offset including all ties and both block boundaries.
        ranks = list(range(spec.limit, 0, -1))
        assert reader.resolve_many(ranks) == primes[: spec.limit][::-1]
        assert reader.resolve_many([1, True, 10, 2, 10, spec.limit + 1]) == [
            2,
            2,
            29,
            3,
            29,
            primes[spec.limit],
        ]
        assert reader.resolve_many([]) == []
        with pytest.raises(ValueError, match="position 1"):
            reader.resolve_many([spec.limit + 1, 0])
        assert not hasattr(reader, "_pages")
    with pytest.raises(ValueError, match="closed"):
        reader.resolve_many([1])


def test_window_crossing_and_directions(monkeypatch):
    cls = module["WideBatch"]
    spec = layouts["reach100"]
    values = list(builder["independent"](1300000))
    reader = object.__new__(cls)
    reader._layout = spec
    reader._divisors = module["factors"](1300000)
    monkeypatch.setattr(reader, "_point", lambda i: values[i * spec.stride])
    source = cls._fill.__globals__
    probe = Mock(wraps=source["_windows"])
    monkeypatch.setitem(source, "_windows", probe)
    ranks = list(range(1, 2 * spec.stride + 2))
    from random import Random

    Random(155).shuffle(ranks)
    result = {}
    reader._fill(ranks + ranks, result)
    assert [result[n] for n in ranks] == [values[n - 1] for n in ranks]
    assert probe.call_count == 4
    assert sorted(c.args[2] for c in probe.call_args_list) == [False, False, True, True]
    reader._fill([3, 5], {})
    assert probe.call_count == 5
    monkeypatch.setitem(source, "_windows", lambda *args: iter(()))
    with pytest.raises(IndexDataError):
        reader._fill([2, 4], {})


def test_close_and_integrity_during_batch(tiny, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    spec, path, _, primes = tiny
    cls = module["WideBatch"]
    reader = cls.open(profile=spec.name, path=path)
    entered, release, closing = Event(), Event(), Event()
    fill = reader._fill

    def blocked(ranks, answers):
        entered.set()
        assert release.wait(5)
        fill(ranks, answers)

    def close():
        closing.set()
        reader.close()

    monkeypatch.setattr(reader, "_fill", blocked)
    with ThreadPoolExecutor(max_workers=2) as pool:
        value = pool.submit(reader.resolve_many, [2, 3, 2])
        try:
            assert entered.wait(5)
            finish = pool.submit(close)
            assert closing.wait(5)
            assert not finish.done()
        finally:
            release.set()
        assert value.result(5) == [primes[1], primes[2], primes[1]]
        finish.result(5)
    assert reader.closed
    with cls.open(profile=spec.name, path=path, on_miss="classic") as other:
        original = other._fill

        def truncate(ranks, answers):
            original(ranks, answers)
            path.write_bytes(b"partial")

        monkeypatch.setattr(other, "_fill", truncate)
        with pytest.raises(IndexDataError):
            other.resolve_many([2, 3, 2])
