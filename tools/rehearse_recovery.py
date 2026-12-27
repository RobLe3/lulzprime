"""Offline upgrade rehearsal. Use only locally built, reviewed wheels in a new directory."""

from __future__ import annotations

import hashlib
import subprocess
import sys
import venv
from pathlib import Path
from zipfile import ZipFile

PROFILES = ("offset8", "wheel32", "sparse10")
VERIFY = Path(__file__).with_name("verify_ranks.py").resolve()

# Each check starts in a fresh isolated interpreter. Block network use in the
# runtime probes independently of the offline installer configuration.
COMMON = """
import inspect, json, sys

def offline(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
        raise RuntimeError("Runtime attempted network use")

sys.addaudithook(offline)
import lulzprime as lp
assert lp.__file__.startswith(sys.prefix)
"""

CLASSIC = """
import importlib.metadata
assert lp.__version__ == importlib.metadata.version("lulzprime")
assert lp.__version__ == sys.argv[1]
assert lp.resolve(10)==29 and lp.resolve_many([10,1,10])==[29,2,29]
assert lp.between(10,20)==[11,13,17,19]
assert lp.resolve(True)==2
names = ("resolve","forecast","between","next_prime","prev_prime","is_prime",
         "simulate","resolve_many","between_many","simulation_to_json","simulation_to_json_string")
print(json.dumps([[str(inspect.signature(getattr(lp,n))) for n in names],lp.simulate(16,seed=774)]))
"""

CHECK = """
profile, state = sys.argv[1:3]
options = dict(profile=profile, on_miss="classic")
if len(sys.argv)>3:
    options["path"]=sys.argv[3]
errors = {"missing": FileNotFoundError, "invalid":lp.IndexDataError,"unsupported":ValueError}
if state in errors:
    try:
        with lp.PrimeIndex.open(**options):
            raise AssertionError("Unexpected successful open")
    except errors[state]:
        assert lp.resolve(10)==29
else:
    assert state=="valid"
    with lp.PrimeIndex.open(**options) as p:
        assert p.resolve_many([10,1,10])==[29,2,29]
        assert p.resolve(p.max_rank)==p.max_integer
        if profile=="wheel32":
            assert p.contains(141650939) and not p.contains(1)
        if profile=="sparse10":
            assert p.resolve(8000001)==141650963
"""


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rehearse(work: Path, cores: list[Path], data: list[Path]) -> None:
    if len(cores) != 4 or len(data) != 3:
        raise ValueError("Expected 0.2.0, 0.3, 0.4, target core and three data wheels")
    saved = {p: digest(p) for p in cores + data}
    work.mkdir()
    venv.EnvBuilder(with_pip=True).create(work / "env")
    py = work / "env" / "bin" / "python"

    def pip(*args: str) -> None:
        subprocess.run(
            [py, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check", *args],
            cwd=work,
            check=True,
            stdout=subprocess.DEVNULL,
        )

    def install(wheel: Path) -> None:
        pip("install", "--no-index", "--no-deps", str(wheel))
        pip("check")

    def probe(code: str, *args: str) -> bytes:
        return subprocess.check_output([py, "-I", "-c", COMMON + code, *args], cwd=work)

    def classic(core: Path) -> bytes:
        return probe(CLASSIC, core.name.split("-")[1])

    install(cores[0])
    reference = classic(cores[0])
    print("0.2.0 baseline checked", flush=True)
    retained = {}
    for i, profile in enumerate(PROFILES, 1):
        install(cores[i])
        if classic(cores[i]) != reference:
            raise ValueError("Signature or seeded simulation drift")
        for old in PROFILES[: i - 1]:
            probe(CHECK, old, "valid")
        probe(CHECK, profile, "missing")
        install(data[i - 1])
        probe(CHECK, profile, "valid")
        if i < len(PROFILES):
            probe(CHECK, PROFILES[i], "unsupported")
        with ZipFile(data[i - 1]) as wheel:
            raw = wheel.read(f"lulzprime_data_{profile}/{profile}-v1.lpx")
        good = work / f"{profile}-retained.lpx"
        good.write_bytes(raw)
        retained[profile] = good, digest(good)
        print("Upgraded", cores[i].name, profile, flush=True)

    for profile, (good, fingerprint) in retained.items():
        raw = good.read_bytes()
        staged = work / f"{profile}-staging.lpx"
        for bad in (
            raw[: len(raw) // 2],
            raw[:4] + bytes([255]) + raw[5:],
            raw[:-1] + bytes([raw[-1] ^ 1]),
        ):
            staged.write_bytes(bad)
            probe(CHECK, profile, "invalid", str(staged))
            probe(CHECK, profile, "valid", str(good))
        if digest(good) != fingerprint:
            raise ValueError("Previous file changed")
        subprocess.run([py, "-I", VERIFY, profile, good], cwd=work, check=True)
        print("Rejected partial, incompatible and damaged staging; replayed", profile, flush=True)

    # Roll back just the core. Newer data must not alter earlier supported readers.
    for i in (2, 1, 0):
        install(cores[i])
        if classic(cores[i]) != reference:
            raise ValueError("Downgrade changed public behaviour")
        if i:
            for j, profile in enumerate(PROFILES):
                probe(CHECK, profile, "valid" if j < i else "unsupported")
    install(cores[-1])
    for profile in PROFILES:
        probe(CHECK, profile, "valid")
        pip("uninstall", "-y", f"lulzprime-data-{profile}")
        probe(CHECK, profile, "missing")
        probe(CHECK, profile, "valid", str(retained[profile][0]))
    if classic(cores[-1]) != reference:
        raise ValueError("Core-only behaviour changed")
    if any(digest(path) != sha for path, sha in saved.items()):
        raise ValueError("Input artifact changed")
    print("Downgrade, re-upgrade, independent removal, retained files and core-only checks passed")


if __name__ == "__main__":
    paths = [Path(a).resolve() for a in sys.argv[1:]]
    rehearse(paths[0], paths[1:5], paths[5:])
