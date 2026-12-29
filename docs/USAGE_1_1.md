# LULZprime 1.1.0 · user guide and release notes

## What changes from 0.2.0

The default exact resolver and seeded legacy simulator remain separate.
The reference module replays the finite OMPC experiments. You can inspect
a guided correction or supply an optional verified local file for repeated
queries. Neither requires a network connection. Guided correction and
two-map routing are explicit experiments. There is no automatic page cache
and no public data wheel prerequisite.

The qualification targets are standard CPython 3.10, 3.11, 3.12, 3.13
and 3.14 on macOS ARM64 and Linux x86-64. The Python version requirement
alone is not evidence for other operating systems or interpreters.

## Install into a fresh environment

Verify the selected file against the approved SHA-256 separately. From a
directory containing the reviewed wheel, on either target:

```sh
python3 -m venv next
next/bin/python -I -m pip install --no-index --no-deps ./lulzprime-1.1.0-py3-none-any.whl
next/bin/python -I -m lulzprime resolve 10
next/bin/python -I -m lulzprime pi 10
```

Expect 29 and 4. Set `PY` to the absolute path of that environment's
Python. A source install instead requires local build dependencies
(setuptools ≥77.0.3 and wheel, including their dependencies). With a
reviewed build wheel directory named by `HOUSE`, use a separate environment:

```sh
python3 -m venv source
source/bin/python -I -m pip install --no-index --find-links "$HOUSE" --no-deps ./lulzprime-1.1.0.tar.gz
```

## Estimate, simulate, correct or retrieve

```python
import lulzprime as lp
from lulzprime.navigation import explain
from lulzprime.reference import control_means

assert lp.resolve_many([10, 1, 10]) == [29, 2, 29]
print(lp.forecast(10_000))                 # estimate only
print(lp.simulate(5, seed=42))            # legacy simulation, may include composites
assert control_means() == (8.582, 5.622)  # finite published procedure
trace = explain(10_000)
assert trace.missing == 40 and trace.displacement == 422
assert trace.prime == lp.resolve(10_000) == 104729
```

A forecast gives a starting point. The exact method uses prime counts,
corrects the rank and checks primality. A composite can share a prime's
count. The simulator instead draws gaps with probability proportional to
P₀(g) × g^[β(1−w)]. It favors larger gaps below a density ratio of one
and smaller gaps above one. The paper's Table 6 prints 8.574 and 5.468;
the two 1,000-draw replays reset seed 42 and give the values above.
Formula, direction and the two numerical stress cases pass Gate IV.
Why the historical means differ remains unknown. Fixed gap support does
not sustain long-term density. The short reversal misses its threshold;
the longer one diverges. Do not treat simulated positions as prime answers.

From the matching unpacked source distribution run:

```sh
"$PY" -IB tools/verify_gate_iv.py
"$PY" -IB tools/finite_ompc.py
"$PY" -IB tools/qualify_ompc.py
```

The first command checks Gate IV only. The second compares 85 finite
reference rows, including labeled extensions. The third checks exact
navigation and traces. Each must exit zero; a mismatch is not a request
to change the seed.

## Optional indexes

Run from the same directory. Choose a new writable directory for `MAPS`
and keep the previous checked data until parity succeeds:

```sh
for profile in offset8 wheel32 sparse10; do
    "$PY" -IB tools/build_index.py --profile "$profile" "$MAPS"
done
LULZPRIME_EXAMPLE_MAPS="$MAPS" "$PY" -IB -m doctest docs/EXAMPLES.md
```

Use [explicit paths](EXAMPLES.md). A successful open verifies the selected
file. Only wheel32 provides membership. Sparse10 can navigate from
either end of a waypoint interval. An out-of-coverage rank raises by
default. Select classic recovery explicitly or call the standalone exact
resolver. Never turn a corrupted file into a coverage miss.

**Performance context.** The 9f23516 private predecessor, Ubuntu x86-64,
CPython 3.12.13, 48 held ranks, four rotations, no maps: median paired
classic/guided cold query ratio 2.62 (95% interval 2.53–2.86); matched
midpoint/guided 1.94 (1.80–2.01). At rank 190,527 guidance took 913 ms,
classic 842 ms and midpoint 590 ms. These are query times, not imports.
No general speedup follows. Its largest measured reader peak was
22,970,368 bytes under the 1,024-item protocol. Construction exceeded
200 MB on the Mac. The 9,000,000-byte map-plus-cache budget is different:
offset8 alone exceeds it by 56 bytes. These measurements do not qualify a
different build. See [file sizes and limits](INDEX.md).

## Recovery

Record the previous interpreter and version, trusted wheel, file hashes
and working environment. Switch your application only after validating
the new environment. If interrupted, discard only the failed disposable
environment and repeat in a fresh one. Return to the preserved interpreter
and its compatible files. To rebuild 0.2.0, install the retained verified
`lulzprime-0.2.0-py3-none-any.whl` in a new environment with the offline
flags above. Remove references to indexes, the paper replay and guided
APIs before using the old version. Confirm rank 10 and the saved seeded
sequence. For failed map checks, close the handle, restore the matching
verified file separately, recheck its digest and replay the failing
requests and full rank verification before re-enabling it. The core
works without optional data. Do not overwrite any known-good file.

See the [API reference](PUBLIC_API.md) for all contracts and errors.
