[Documentation](README.md) · [Release files](USAGE_1_1.md#release-files) · [Release notes](RELEASE_NOTES_1_1_1.md)

# Upgrade and roll back

## From 1.1.0

No data conversion or map rebuild is needed. The documentation and reported version change. If you check the version in simulation JSON, expect `1.1.1`. To roll back, reactivate your original environment or install `lulzprime==1.1.0` in a fresh one.

## Upgrade from 0.2.0 and roll back

## Before switching

Keep your working interpreter, settings and original files. [Install 1.1.1 in a separate environment](USAGE_1_1.md). Run these checks there before redirecting your application:

```python
import lulzprime as lp
assert lp.__version__ == "1.1.1"
assert lp.resolve_many([10, 1, 10]) == [29, 2, 29]
assert lp.simulate(5, seed=42) == [2, 8, 10, 12, 14]
```

- **Counting:** 1.1.1 reads the backend flag and threshold for each call. 0.2.0 captured both at import. See [the configuration example](navigation/guide.md#counting-methods).
- **Simulation:** seeded legacy sequences are preserved. The diagnostic now rejects exactly ±15% drift. Its last reported digits can change because the integer difference is divided only once. The separate OMPC replay does not replace legacy simulation.
- **Optional features:** imports for maps, guided correction and two-map routing need 1.1.0 or later. No automatic migration or download occurs. Use a separate directory for each verified map set.

## Recover

If installation is interrupted, keep the old environment active. Start a fresh environment from the [verified wheel](USAGE_1_1.md#install-offline) rather than repairing a partial installation in place.

If a map fails verification, close the handle. Select the classic `resolve` or `resolve_many` function without a map, or restore a known-good file in a new directory. Compare its digest with the [LPXI identities](INDEX.md), reopen it and check the boundary examples before using it again. A coverage policy does not repair corruption.

## Return to 0.2.0

Point the application back to its previous interpreter. If it is unavailable, create a separate environment for the [historical release](https://pypi.org/project/lulzprime/0.2.0/).

```sh
python3 -m venv previous
previous/bin/python -Im pip install lulzprime==0.2.0
previous/bin/python -Im lulzprime resolve 10
```

Expect `29`. Remove 1.1-only imports from the application path used with 0.2.0. Retain the LPXI files separately: 0.2.0 cannot read them. To return to 1.1.1, reactivate the verified 1.1.1 environment, repeat the checks above and reopen any maps.

The public 1.1.0 → 0.2.0 → 1.1.0 wheel sequence was verified on macOS ARM64 with CPython 3.12.8. This does not guarantee recovery of application data outside the library.
