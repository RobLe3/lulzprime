"""Package one verified LPXI payload. Standard library only, no install hooks."""

import argparse
import base64
import hashlib
import os
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from lulzprime._index_format import PROFILES, Profile, verify

DATA_VERSION = "1.0.0rc1"  # LPXI v1, recipe 1. Independent of the reader version.


def package(source: Path, destination: Path, profile: Profile) -> Path:
    version = DATA_VERSION
    name = f"lulzprime_data_{profile.name}"
    stem = f"{name}-{version}"
    info = f"{stem}.dist-info"
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / f"{stem}-py3-none-any.whl"
    with source.open("rb") as stream:
        verify(stream, profile)
        stream.seek(0)
        data = stream.read(profile.length + 1)
    if hashlib.sha256(data).hexdigest() != profile.sha256:
        raise ValueError("File changed during packaging")

    files = {
        f"{name}/__init__.py": b"",
        f"{name}/{profile.filename}": data,
        f"{info}/METADATA": (
            "Metadata-Version: 2.4\n"
            f"Name: {name.replace('_', '-')}\nVersion: {version}\n"
            f"Summary: Optional LPXI v1 data for {profile.name}\n"
            "License-Expression: MIT\nLicense-File: LICENSE\n"
            "Requires-Python: >=3.10\n"
            "Description-Content-Type: text/plain; charset=UTF-8\n\n"
            f"Verified LPXI v1 {profile.name} index for use with LULZprime. "
            "Install the Python core separately. Select this profile explicitly "
            "with PrimeIndex.open(). No automatic activation or downloads.\n"
        ).encode(),
        f"{info}/licenses/LICENSE": (Path(__file__).resolve().parents[1] / "LICENSE").read_bytes(),
        f"{info}/WHEEL": (
            b"Wheel-Version: 1.0\nGenerator: lulzprime\n"
            b"Root-Is-Purelib: true\nTag: py3-none-any\n"
        ),
    }
    record = []
    for path, content in files.items():
        digest = base64.urlsafe_b64encode(hashlib.sha256(content).digest()).rstrip(b"=")
        record.append(f"{path},sha256={digest.decode()},{len(content)}\n")
    record.append(f"{info}/RECORD,,\n")
    files[f"{info}/RECORD"] = "".join(record).encode()
    with tempfile.TemporaryDirectory(dir=destination) as folder:
        temp = Path(folder) / target.name
        with ZipFile(temp, "w") as archive:
            for path, content in files.items():
                entry = ZipInfo(path)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, content, compress_type=ZIP_DEFLATED)
        with ZipFile(temp) as archive:
            if archive.namelist() != list(files) or any(
                archive.read(path) != content for path, content in files.items()
            ):
                raise ValueError("Data wheel verification failed")
        if target.exists() and target.read_bytes() != temp.read_bytes():
            raise FileExistsError(target)
        os.replace(temp, target)
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--profile", choices=PROFILES, default="offset8")
    args = parser.parse_args()
    wheel = package(args.source, args.destination, PROFILES[args.profile])
    print(wheel.name, wheel.stat().st_size, hashlib.sha256(wheel.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
