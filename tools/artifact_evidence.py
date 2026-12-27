"""Check two clean development builds. No network, installation or publication."""

import argparse
import csv
import hashlib
import io
import json
import platform
import runpy
import sys
import tarfile
from base64 import urlsafe_b64encode
from email.parser import BytesParser
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import lulzprime
from lulzprime._index_format import PROFILES

ROOT = Path(__file__).resolve().parents[1]
DATA_VERSION = runpy.run_path(str(ROOT / "tools/data_wheel.py"))["DATA_VERSION"]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def wheel(path: Path, name: str, release: str, payload: dict[str, bytes]) -> None:
    info = f"{name}-{release}.dist-info"
    record = f"{info}/RECORD"
    expected = {*payload, record, f"{info}/METADATA", f"{info}/WHEEL", f"{info}/licenses/LICENSE"}
    if name == "lulzprime":
        expected.add(f"{info}/top_level.txt")
    with ZipFile(path) as archive:
        require(sorted(archive.namelist()) == sorted(expected), f"Unexpected inventory: {path}")
        meta = BytesParser().parsebytes(archive.read(f"{info}/METADATA"))
        require(meta["Name"] == name.replace("_", "-") and meta["Version"] == release, "Identity")
        require(meta["License-Expression"] == "MIT", "License metadata")
        require(meta.get_all("License-File") == ["LICENSE"], "License filename")
        for dep in meta.get_all("Requires-Dist", []):
            require(name == "lulzprime" and "extra ==" in dep, f"Unexpected requirement: {dep}")
        require(
            archive.read(f"{info}/licenses/LICENSE") == (ROOT / "LICENSE").read_bytes(), "Notice"
        )
        for member, data in payload.items():
            require(archive.read(member) == data, f"Changed wheel file: {member}")
        rows = list(csv.reader(io.StringIO(archive.read(record).decode())))
        require(sorted(row[0] for row in rows) == sorted(expected), "RECORD inventory")
        for member, digest, length in rows:
            if member == record:
                require(not digest and not length, "RECORD self entry")
                continue
            data = archive.read(member)
            encoded = urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
            require((digest, length) == (f"sha256={encoded}", str(len(data))), f"RECORD: {member}")


def contents(path: Path, stem: str) -> str:
    """Compare names, modes and file bytes, not timestamps or build-machine owners."""
    members: dict[str, tuple[int, str]] = {}
    with tarfile.open(path, "r:gz") as archive:
        for entry in archive:
            require(entry.name not in members, "Duplicate sdist member")
            relative = Path(entry.name).relative_to(stem)
            require(".." not in relative.parts, "Unexpected sdist path")
            if entry.isdir():
                members[entry.name] = (entry.mode, "dir")
                continue
            require(entry.isfile(), "Only regular files expected")
            stream = archive.extractfile(entry)
            if stream is None:
                raise ValueError(entry.name)
            data = stream.read()
            if relative == Path("PKG-INFO"):
                meta = BytesParser().parsebytes(data)
                require(
                    meta["Name"] == "lulzprime" and meta["Version"] == lulzprime.__version__,
                    "PKG-INFO",
                )
            elif relative == Path("setup.cfg") or relative.parts[:2] == (
                "src",
                "lulzprime.egg-info",
            ):
                pass  # Generated metadata; included in the comparison.
            else:
                require((ROOT / relative).read_bytes() == data, f"Source mismatch: {relative}")
            members[entry.name] = (entry.mode, sha(data))
    required = [
        "PKG-INFO",
        "LICENSE",
        "pyproject.toml",
        "README.md",
        "docs/INDEX.md",
        "tools/build_index.py",
        "tools/data_wheel.py",
        "tools/check_install.py",
        "tools/verify_ranks.py",
    ]
    required.extend(str(p.relative_to(ROOT)) for p in (ROOT / "src/lulzprime").glob("*.py"))
    for item in required:
        require(
            f"{stem}/{item}" in members and members[f"{stem}/{item}"][1] != "dir", f"Missing {item}"
        )
    return sha(json.dumps(members, sort_keys=True).encode())


def inspect(folder: Path) -> dict[str, str]:
    release = lulzprime.__version__
    stem = f"lulzprime-{release}"
    core = folder / f"{stem}-py3-none-any.whl"
    source = folder / f"{stem}.tar.gz"
    files = [source, core]
    payload = {f"lulzprime/{p.name}": p.read_bytes() for p in (ROOT / "src/lulzprime").glob("*.py")}
    wheel(core, "lulzprime", release, payload)
    for spec in PROFILES.values():
        name = f"lulzprime_data_{spec.name}"
        package = folder / f"{name}-{DATA_VERSION}-py3-none-any.whl"
        table = folder / spec.filename
        manifest = table.with_suffix(".json")
        data = table.read_bytes()
        require(sha(data) == spec.sha256 and len(data) == spec.length, f"Identity: {table}")
        expected = dict(
            spec._asdict(),
            filename=table.name,
            length=spec.length,
            format=1,
            recipe=1,
            first_rank=1,
            byte_order="little",
        )
        require(json.loads(manifest.read_bytes()) == expected, f"Manifest: {manifest}")
        wheel(
            package, name, DATA_VERSION, {f"{name}/__init__.py": b"", f"{name}/{table.name}": data}
        )
        files.extend([table, manifest, package])
    require(set(folder.iterdir()) == set(files), "Unexpected staged artifacts")
    hashes = {p.name: sha(p.read_bytes()) for p in files}
    hashes["sdist_members"] = contents(source, stem)
    return hashes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    args = parser.parse_args()
    require(not args.first.samefile(args.second), "Pass two distinct builds")
    a, b = inspect(args.first), inspect(args.second)
    archive = f"lulzprime-{lulzprime.__version__}.tar.gz"
    archives = [a.pop(archive), b.pop(archive)]
    require(a == b, "Rebuild mismatch")
    print(
        json.dumps(
            {
                "revision": args.revision,
                "core": lulzprime.__version__,
                "data": DATA_VERSION,
                "platform": platform.platform(),
                "machine": platform.machine(),
                "python": sys.version.split()[0],
                "build_tools": {p: version(p) for p in ("build", "setuptools", "wheel")},
                "sha256": a,
                "sdist": archive,
                "sdist_sha256": archives,
            },
            sort_keys=True,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
