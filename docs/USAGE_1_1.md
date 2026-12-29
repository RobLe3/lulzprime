[Documentation](README.md) · [Python and CLI](navigation/guide.md) · [Rollback](MIGRATION.md)

# Install lulzprime 1.1.0

The package runs offline with no third-party runtime dependencies. The release was tested on CPython 3.10 through 3.14 on macOS ARM64 and Linux x86-64. The commands below use a POSIX shell and a fresh directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install lulzprime==1.1.0
python -I -c 'import lulzprime; print(lulzprime.__version__)'
python -I -m lulzprime resolve 10
```

Expect `1.1.0` and `29`. The isolated interpreter flag (`-I`) prevents a local checkout from shadowing the installed package. Use the [v1.1.0 tag](https://github.com/RobLe3/lulzprime/tree/v1.1.0) for a fixed source tree. The tag and the Python distributions share the same package code. The repository has updated guides and artwork. GitHub’s automatic “Source code” downloads are not the PyPI source distribution and will have different checksums.

## Download the source tools

Use the [PyPI files page](https://pypi.org/project/lulzprime/1.1.0/#files) to download `lulzprime-1.1.0.tar.gz` to the current directory. The archive contains the map builder, scientific verification scripts and source code. You do not need it for ordinary Python or CLI use.

Verify the archive before unpacking it. Use a fresh directory with no existing `lulzprime-1.1.0` folder.

```sh
python -I -c 'from pathlib import Path; import hashlib,sys; p=Path("lulzprime-1.1.0.tar.gz"); sys.exit(0 if hashlib.sha256(p.read_bytes()).hexdigest()=="075c6e86ee4b5ba8fd7182b4973d4843fc100633bb5cff294b7aac06f540e127" else "SHA-256 mismatch")' && tar -xzf lulzprime-1.1.0.tar.gz
```

The commands in the [index guide](navigation/indexes.md) and [OMPC replay](navigation/research.md) run from this directory, **one level above** `lulzprime-1.1.0/`. The original guide inside the archive runs from the unpacked folder instead.

## Release files

| Download | Bytes | SHA-256 |
|---|---:|---|
| [Python wheel](https://files.pythonhosted.org/packages/7b/88/e76f4ecad4435d90502fb98416d4b44b2f731ee49eefdaf81bbde3d8f79c/lulzprime-1.1.0-py3-none-any.whl) | 53,825 | `07264278ca04451a9c665d19d821b4357bc510c5f060ea6dca7cd43d180c5bef` |
| [Source archive](https://files.pythonhosted.org/packages/0e/7f/7f552e9f615b3913e249a936133cc2c31074c77f3faedbcec799b614ee93/lulzprime-1.1.0.tar.gz) | 104,786 | `075c6e86ee4b5ba8fd7182b4973d4843fc100633bb5cff294b7aac06f540e127` |

## Install offline

Download and verify the wheel first. Compare the output of `shasum -a 256 lulzprime-1.1.0-py3-none-any.whl` on macOS or `sha256sum lulzprime-1.1.0-py3-none-any.whl` on Linux with the wheel digest above. Stop if it differs.

```sh
python3 -m venv offline
offline/bin/python -Im pip install --no-index --no-deps ./lulzprime-1.1.0-py3-none-any.whl
offline/bin/python -Im pip check
offline/bin/python -Im lulzprime resolve 100
```

Expect `541`. To install from source instead, provide local build wheels for setuptools ≥77.0.3, wheel and their dependencies in `house/`. They are build tools, not runtime requirements.

```sh
python3 -m venv source
source/bin/python -Im pip install --no-index --find-links ./house --no-deps ./lulzprime-1.1.0.tar.gz
source/bin/python -Im lulzprime pi 100
```

Expect `25`. Neither installation includes map files. [Build them only if needed](navigation/indexes.md).
