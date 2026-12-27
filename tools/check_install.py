"""Check an installed classic package against the checkout, without importing src."""

import sys
from importlib.metadata import distribution
from pathlib import Path
from zipfile import ZipFile

import lulzprime


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    src = root / "src"
    expected = {p.relative_to(src).as_posix() for p in (src / "lulzprime").glob("*.py")}
    if any(not Path(name).stem.isidentifier() for name in expected):
        raise SystemExit("Invalid module name in source tree")
    dist = distribution("lulzprime")
    origin = Path(lulzprime.__file__).resolve()
    if sys.prefix == sys.base_prefix or not origin.is_relative_to(Path(sys.prefix).resolve()):
        raise SystemExit(f"Expected a fresh virtual environment, imported {origin}")
    if origin != Path(str(dist.locate_file("lulzprime/__init__.py"))).resolve():
        raise SystemExit("Package metadata and import origin differ")
    if dist.version != lulzprime.__version__:
        raise SystemExit("Package metadata and exported version differ")
    for requirement in dist.requires or ():
        if "extra ==" not in requirement:
            raise SystemExit(f"Unexpected runtime dependency: {requirement}")

    if len(sys.argv) > 1:
        with ZipFile(sys.argv[1]) as wheel:
            files = [name for name in wheel.namelist() if not name.endswith("/")]
            if len(files) != len(set(files)):
                raise SystemExit("Duplicate wheel entries")
            payload = {name for name in files if ".dist-info/" not in name}
            if payload != expected:
                raise SystemExit(f"Unexpected or missing wheel files: {payload ^ expected}")

    actual = {
        path.relative_to(origin.parent.parent).as_posix()
        for path in origin.parent.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }
    if actual != expected:
        raise SystemExit(f"Unexpected or missing installed files: {actual ^ expected}")
    for name in expected:
        if (src / name).read_bytes() != (origin.parent.parent / name).read_bytes():
            raise SystemExit(f"Installed file differs from source: {name}")
    print(f"Verified {len(expected)} modules for {dist.version} at {origin}")


if __name__ == "__main__":
    main()
