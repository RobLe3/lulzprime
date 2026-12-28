# LPXI 2 draft · experimental only

This is a research contract for testing wider rank coverage, not an
accepted production format. LPXI 1 stays byte-for-byte unchanged. No
normal reader opens this file. No implicit downloads, generation or
format guessing. Use one explicit experimental handle per verified file.

## Proposed encoding

Use an 80-byte little-endian header, no padding, Python struct
`<4sHHII8Q`. At offsets 0, 4 and 6 store ASCII LPXI, unsigned 16-bit
version 2 and unsigned 16-bit profile ID. At offsets 8 and 12 store
unsigned 32-bit delta width in bytes and block size 256. At offsets
16 through 72 store eight unsigned 64-bit words: stride, waypoint
count, final rank, final prime, payload start (80), payload length,
first rank (1) and recipe (1). Reject arithmetic beyond unsigned
64-bit range. File offsets must also fit signed 64-bit positional I/O.
Never allocate using untrusted header fields. Require exact total
length, fixed header, pinned full-file digest and matching endpoints.

Each block begins with the absolute value as an unsigned 64-bit integer.
Each of the next 255 waypoints adds twice an unsigned little-endian
delta. Encode the first 2 as 1 for gap arithmetic only. Zero-based
waypoint i represents rank 1 + i × stride. All blocks are complete in
these two profiles. A final partial block, a different spacing or a
different recipe needs its own review. The LPXI 1 sparse10 partial
interval remains a separate tested case.

| ID / profile | Width | Stride | Markers | Final rank | Final prime | Total bytes |
|---|---:|---:|---:|---:|---:|---:|
| 1 / reach4 | 2 | 1,024 | 4,447,744 | 4,554,488,833 | 111,077,775,527 | 8,999,812 |
| 2 / reach100 | 3 | 33,554 | 2,980,352 | 100,002,697,455 | 2,760,804,562,091 | 8,999,346 |

## Identity and acceptance

Recipe 1 converts only the two reviewed full [GPS9 inputs](GPS9_REPLAY.md).
Keep payload bytes unchanged and replace the 64-byte GPS9 header offline.
The following full-file digests were calculated before implementing
the reader. Require identical results from the independently regenerated
Linux arm64 files, not just two conversions of the same input.

- reach4: `dd2ecc20c79448e1f7cff0aa86aef6c31035698df122554e268e874235840b6c`
- reach100: `8c64e27156c25975bc51e386a50b10a69414619f06807dcdaa14d4f1f293a172`

Stage privately on the destination filesystem, check every waypoint
for order and encoding, verify the completed file and never overwrite
a previous version. Use immutable files. Verify descriptor identity
around reads and close before switching. Failed verification is an
error, not a miss. Default to strict coverage. If explicitly selected,
classic fallback is for valid out-of-domain ranks only, not membership
or corruption. It can be impractical at these ranks.

The single maps leave only 188 and 654 bytes respectively under the
9,000,000-byte map allowance. Do not combine them with a page cache.
The separate native coarse-map experiment is not an LPXI 2 profile.
Check whole-process memory separately. No release decision follows
from file size alone.

## Reproduce from a verified file

Use a fresh destination outside the checkout. For reach100 substitute
the name reach100 and stride 33554. These are local development commands,
not package installation or format negotiation.

```sh
python -I experiments/gps9/wide.py reach4 "$source/gps-1024.bin" "$work/reach4.lpx"
python -I -B experiments/gps9/wide_probe.py reach4 "$work/reach4.lpx" "$source/gold-1024.csv"
python -I -m pytest -q --import-mode=importlib experiments/gps9/test_wide.py
```

The converter refuses a different source digest, stages the result in
the target directory, validates the completed bytes and all marker
encodings, and creates a new hard link without replacing an existing
name. Filesystems without hard-link support will fail. This does not
guarantee crash durability of a directory entry. Keep previous files
untouched until the selected replacement passes validation.

## Regeneration without GPS9 input

The offline control in [map-regeneration.yml](../.github/workflows/map-regeneration.yml)
pins the primecount 9.1 source commit and builds its bundled primesieve
12.18. Neither is a runtime dependency. Follow its build steps in an
empty scratch directory. From this checkout with an installed core:

```sh
profile=reach4  # repeat with reach100
python -I -B experiments/gps9/regenerate.py "$profile" "$work/waypoints" "$work/$profile.lpx"
python -I -B experiments/gps9/reference.py "$profile" "$library" "$work/$profile.csv"
python -I -B experiments/gps9/wide_probe.py "$profile" "$work/$profile.lpx" "$work/$profile.csv"
```

Set library to the absolute path of the new libprimecount.so or
libprimecount.dylib. The C++ control enumerates primes once from 2
without using archived markers or sharded starting ranks. The Python
builder checks order, parity, representability and round-trip equality
for **every** marker, then checks the exact length and pinned digest
before linking a new name. The enumeration uses the same upstream sieve
as the original builder. Agreement rules out many implementation errors,
not shared upstream errors. The independent single-thread nth-prime API
is a separate sample check run outside the memory workers.

## M3 Max, CPython 3.12.8 · 28 December 2026

Both single-stream builds matched the conversions byte for byte. All
1,024 new public reference ranks per profile matched, including endpoints,
ties, block boundaries and seeded random ranks. The six fresh readers
below instead used the recorded 1,024 distinct full-range ranks in rotated
order. First lookup is rank 1,000,000. Build is one elapsed run; other
times are medians, RSS is the worst whole-process peak, not map size.

| Profile | Build s | Import ms | Verified open ms | First µs | Batch of 1,024 s | Peak bytes | Below 25 MB |
|---|---:|---:|---:|---:|---:|---:|---:|
| reach4 | 16.53 | 13.72 | 8.63 | 385 | 6.230 | 20,463,616 | 6/6 |
| reach100 | 473.59 | 13.94 | 26.89 | 625 | 70.150 | 21,905,408 | 6/6 |

The wider map trades very substantial lookup time for reach. Keep both
as explicit experiments. These trials do not qualify other platforms,
interpreter versions, cache combinations or an installed data package.

## Hosted Linux x86-64, CPython 3.12 · f137211

[Both jobs](https://github.com/RobLe3/lulzprime/actions/runs/52187188888)
passed 351/351 tests each, regenerated the pinned file from scratch and
checked six rotations of a separate 1,024-rank primecount sample per
profile. All answers matched. This is the new seeded sample, not the
recorded batch used for the Mac memory table. No matched platform speed
claim follows from the differences.

| Profile | Build s | Import ms | Verified open ms | First µs | Batch of 1,024 s | Peak bytes | Below 25 MB |
|---|---:|---:|---:|---:|---:|---:|---:|
| reach4 | 21.80 | 18.66 | 17.17 | 783 | 13.070 | 17,993,728 | 6/6 |
| reach100 | 581.02 | 14.14 | 43.61 | 923 | 96.732 | 19,533,824 | 6/6 |

## Sharing inside one validated call

The scalar-first prototype already resolves duplicates only once, but
otherwise starts a new sieve for each rank. WideBatch instead groups
distinct non-anchor ranks by interval and direction. Ties still use the
lower waypoint. It walks each required direction once, skipping entire
odd-number windows when possible. A single rank still uses scalar
selection. The reader restores input order after resolving the groups.
Nothing survives the call except the original handle state. This uses
temporary working memory, not an added persistent cache.

```sh
python -I -B experiments/gps9/wide_probe.py "$profile" "$work/$profile.lpx" "$work/$profile.csv" --shared
python -I -B experiments/gps9/wide_trial.py "$work/test-$profile" "$profile" "$work/$profile.lpx" "$library"
```

The timing driver uses a fresh one-worker primecount process before any
measurement. For each profile it draws 64 study IDs and 64 holdouts per
workload. Sample without replacement in a random 1,024-rank window or
across the whole profile. Both methods time the public resolve_many
call, excluding opening and oracle work, alternating order across six
fresh processes per method. Use the per-ID median, then median and 61st
ordered time across the 64 IDs. Bootstrap paired time ratios with 2,000
ID resamples. Use 32 ranks for reach4 and **four** for reach100, fixed
before timing because the earlier wide 1,024-rank trials took over
a minute each. Compare methods within each condition, not across
profiles. Neither is a public installed profile. The 1,024-request
memory probe is separate.

### Local verification before comparing speed

M3 Max, CPython 3.12.8. WideBatch on separately rebuilt files and
the independent primecount CSVs returned all 1,024 answers in all
six rotations on each profile. The median full batch took 5.684 s
on reach4 and 60.773 s on reach100; maximum peak RSS was 20,905,984
and 22,036,480 bytes respectively. These samples differ from the
earlier archived ranks. Do not infer a speedup by comparing the two
memory tables.

The regression suite also checked every rank in the first two
33,554-spacing intervals against a separate odd sieve: 67,109 ranks
including both endpoints. It exercised both directions across 65,536-odd
windows and required just four directional traversals. Repeating work
in a later call triggers a new traversal, not a persistent page hit.
Both tiny formats passed all-rank, fallback, concurrent close and
mid-call truncation checks. This is not exhaustive wide-map coverage.

### Paired results · b37593c · M3 Max, CPython 3.12.8

All 3,072 calls per profile matched the separately generated public
reference. Input SHA-256 values for the local JSONL files, which include
the expected answers:

- reach4: `86d16fb82d5403ffce999f05d1617a0b325622552d839a9c9df55c642aed4513`
- reach100: `3aefa6ef22e785687a9750579e6c4d332741c31d36d091a113b2ec02e5201f23`

Holdouts only, elapsed ms per batch. Other jobs shared the machine.
The numerator is the scalar-first **experimental** resolve_many, not
the installed sparse10 reader, classic resolver or public primecount.

| Profile / size | Input | Scalar-first median / p95 | Shared median / p95 | Shared ranks/s | Paired ratio [95%] |
|---|---|---:|---:|---:|---:|
| reach4 / 32 | Nearby | 204.605 / 260.256 | 17.551 / 24.759 | 1,823 | 10.628 [10.594, 10.692] |
| reach4 / 32 | Uniform | 189.340 / 206.295 | 190.358 / 209.055 | 168 | 0.992 [0.990, 0.995] |
| reach100 / 4 | Nearby | 191.475 / 530.959 | 48.718 / 134.783 | 82 | 3.975 [3.956, 4.007] |
| reach100 / 4 | Uniform | 219.813 / 340.916 | 222.200 / 341.572 | 18 | 0.997 [0.994, 1.001] |

Nearby groups amortize the cost of each window. Isolated requests do
not. The smaller map had a small measured uniform regression. The
wider map's uniform interval included parity. Do not extrapolate its
four-rank result to 32 or 1,024 requests. Keep both options experimental.

### Hosted replication · b37593c · Linux x86-64, CPython 3.12

[Rebuild and trial jobs](https://github.com/RobLe3/lulzprime/actions/runs/52190984390)
build each profile separately. Do not combine the counts from these
jobs with the earlier scalar-first measurements.

The reach4 job passed 364/364 tests, regenerated the expected digest
and passed 6/6 shared-reader memory probes (maximum 18,251,776 bytes).
At 32 nearby ranks, median time fell from 276.866 to 23.606 ms, p95
from 354.046 to 33.155 ms, 1,356 ranks/s. The paired ratio was
10.656 [10.645, 10.663]. Uniform time increased from 254.267 to
255.685 ms at the median, paired 0.9946 [0.9944, 0.9950].

The reach100 job passed 364/364 tests, regenerated the expected digest
and passed 6/6 shared-reader memory probes (maximum 19,550,208 bytes).
At four nearby ranks, median time fell from 271.393 to 68.324 ms, p95
from 747.559 to 187.016 ms, 59 ranks/s. The paired ratio was 4.002
[3.997, 4.009]. Uniform time increased from 310.395 to 310.755 ms at
the median, paired 0.9976 [0.9972, 0.9983]. Both studies support local
batch sharing, not a general speed gain or a persistent wide cache.
