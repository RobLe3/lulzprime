[Documentation](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/README.md) · [Python and CLI](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/guide.md) · [Rollback](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/MIGRATION.md)

# Install lulzprime 1.1.1

The package runs offline with no third-party runtime dependencies. Use CPython 3.10 through 3.14. The macOS ARM64 and Linux x86-64 qualification results cover 1.1.0. This documentation patch changes the reported version, not the algorithms. The commands below use a POSIX shell and a fresh directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install lulzprime==1.1.1
python -I -c 'import lulzprime; print(lulzprime.__version__)'
python -I -m lulzprime resolve 10
```

Expect `1.1.1` and `29`. The isolated interpreter flag (`-I`) prevents a local checkout from shadowing the installed package. Use the [v1.1.1 tag](https://github.com/RobLe3/lulzprime/tree/v1.1.1) for a fixed source tree. The tag and the Python distributions share the same package code. The repository has updated guides and artwork. GitHub’s automatic “Source code” downloads are not the PyPI source distribution and will have different checksums.

## Download the source tools

Use the [PyPI files page](https://pypi.org/project/lulzprime/1.1.1/#files) to download `lulzprime-1.1.1.tar.gz` to the current directory. The archive contains the map builder, scientific verification scripts and source code. You do not need it for ordinary Python or CLI use.

Open the source file’s details on PyPI and copy its SHA-256 digest. In a fresh directory, run the command below and paste the digest when prompted. The archive is unpacked only if it matches.

```sh
python -I -c 'from pathlib import Path; import hashlib,sys; p=Path("lulzprime-1.1.1.tar.gz"); expected=input("PyPI SHA-256: ").strip().lower(); sys.exit(0 if hashlib.sha256(p.read_bytes()).hexdigest()==expected else "SHA-256 mismatch")' && tar -xzf lulzprime-1.1.1.tar.gz
```

The commands in the [index guide](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/indexes.md) and [OMPC replay](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/research.md) run from this directory, **one level above** `lulzprime-1.1.1/`.

## Release files

Use [PyPI file details](https://pypi.org/project/lulzprime/1.1.1/#files) or the [GitHub release](https://github.com/RobLe3/lulzprime/releases/tag/v1.1.1) for the sizes and SHA-256 digests of these two files:

- `lulzprime-1.1.1-py3-none-any.whl` for installation without build tools.
- `lulzprime-1.1.1.tar.gz` for source installation, map building and scientific checks.

For 1.1.0, use the [original checksums](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/USAGE_1_1.md#release-files).

## Install offline

Download and verify the wheel first. Compare the output of `shasum -a 256 lulzprime-1.1.1-py3-none-any.whl` on macOS or `sha256sum lulzprime-1.1.1-py3-none-any.whl` on Linux with the wheel digest on PyPI. Stop if it differs.

```sh
python3 -m venv offline
offline/bin/python -Im pip install --no-index --no-deps ./lulzprime-1.1.1-py3-none-any.whl
offline/bin/python -Im pip check
offline/bin/python -Im lulzprime resolve 100
```

Expect `541`. To install from source instead, provide local build wheels for setuptools ≥77.0.3, wheel and their dependencies in `house/`. They are build tools, not runtime requirements.

```sh
python3 -m venv source
source/bin/python -Im pip install --no-index --find-links ./house --no-deps ./lulzprime-1.1.1.tar.gz
source/bin/python -Im lulzprime pi 100
```

Expect `25`. Neither installation includes map files. [Build them only if needed](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/indexes.md).
