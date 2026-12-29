# Optional exact index · LPXI 1

The private 1.0.0rc1 and staged 1.1.0 readers accept all three verified
LPXI 1 profiles. Earlier versions in the headings below identify when
each format arrived, not a requirement to install old software.

| Profile | Last rank | File bytes | Membership |
|---|---:|---:|---|
| offset8 | 8,000,000 | 9,000,056 | No |
| wheel32 | 8,000,000 | 5,721,754 | Yes, integers 0–141,650,939 |
| sparse10 | 10,000,000 | 78,192 | No |

Use `--contains` only with wheel32. Unsupported membership raises
NotImplementedError in Python. The CLI reports an index error on stderr,
leaves stdout empty and exits 1. No reader downloads or enables a map.
After installing the matching core, run the builder from the corresponding
unpacked source distribution or checkout. Use a fresh output directory.
Readers older than 0.3.0 have no LPXI support. The original 0.3.0 reader
accepts offset8 only. LPB1 is not an LPXI input.

Reject any unlisted format, profile, recipe, length or digest, including future
versions. A new approved payload requires a new trusted manifest entry.
The target systems are CPython 3.10–3.14 on Linux x86-64 and macOS arm64;
format compatibility alone does not establish support.

## Public contract

`PrimeIndex.open(*, profile="offset8", path=None, on_miss="raise")` verifies
a single immutable regular file. Without a path it imports the selected profile package. For the default profile it looks for
`offset8-v1.lpx` in the installed `lulzprime_data_offset8` package. An explicit
path takes precedence and must contain exactly the same bytes. It does not search for loose files, download data, build an index or consult OMPC. Python import paths can include the current directory; use an isolated interpreter.
Use the normal module functions for data-free operation.

- Read-only properties: `profile`, `max_rank`, `max_integer`, `on_miss` and
  `closed`. Here 8,000,000 is a rank, 141,650,939 the largest prime stored.
  This profile has no membership operation.
- `resolve(index)` returns one exact integer. `resolve_many(indices)` validates
  the iterable before doing lookups, returns a list in input order and preserves
  duplicates. As in the classic API, True means rank 1, False is invalid.
  Non-integers raise TypeError and nonpositive integers ValueError. Batch
  errors include the zero-based input position.
- A higher rank raises `CoverageError` by default. Explicit `on_miss="classic"`
  sends distinct uncovered ranks to one classic batch. This can be much slower
  and consume more memory. It never conceals invalid inputs or data failures.
- Missing data raise FileNotFoundError; file access failures propagate OSError.
  Unknown options and closed handles raise ValueError. Incompatible, changed
  or damaged bytes raise `IndexDataError`. Both named exceptions subclass
  ValueError. Reads on one handle serialize; `close()` waits for current I/O,
  releases the descriptor and is safe to repeat. Iterating user input occurs
  before locking. Closing during iteration prevents dispatch. A context
  manager closes on exit, including exceptions.

## Format and provenance

All integers are little-endian, without padding. Header: 56 bytes,
`<4sHH12I`. Magic ASCII LPXI, unsigned 16-bit version 1 and profile 1,
then twelve unsigned 32-bit words in order:

| Word | Meaning | offset8 |
|---|---|---:|
| 1 | recipe | 1 |
| 2 | first rank | 1 |
| 3 | last rank | 8,000,000 |
| 4 | last prime | 141,650,939 |
| 5 | block size | 32 |
| 6 | slope | 18 |
| 7 | correction scale | 2 |
| 8 | directory entries | 250,000 |
| 9 | directory bytes | 1,000,000 |
| 10 | correction bytes | 8,000,000 |
| 11 | CRC-32 of directory then corrections | computed |
| 12 | reserved | 0 |

Exact length: 9,000,056 bytes. SHA-256 of header and payload:
`9205e4609387dfc1f2337654774e9ad38e88dba75d34d8a1684d06fc94a8b07c`.
This identity was derived from the independently checked revision 2 payload
with the LPXI header, then reproduced by an offline segmented sieve. The
reader's [compiled-in manifest](../src/lulzprime/_index_format.py) is the
authority, never an adjacent JSON file or the payload CRC. It compares all
fixed fields before using any offsets, so declared sizes cannot drive allocation
or overflow length calculations.

At byte 56 store one signed 32-bit base per block. At byte 1,000,056 store
one unsigned byte per rank. For each block set the first prime of the entire
table to 3 for encoding only. The base is the minimum of prime minus 18 times
the zero-based slot. Each residual minus base must be even and in 0–510.
Store half this difference. Return 2 for rank 1. Otherwise use
`block, slot = divmod(rank - 1, 32)` and return
`base[block] + 18 * slot + 2 * correction[rank - 1]`.

Build from a checkout with `PYTHONPATH=src python -m tools.build_index /new/directory`.
The builder verifies the staged table against a separate odd-only sieve before
atomic file replacement. JSON is descriptive, not an activation pointer.
Keep the previous version in its own directory. Do not edit an active file:
the descriptor pins the original even on rename, but changes to size, mtime
or ctime before or after a read cause rejection, including some unlinks.
These checks detect ordinary changes, not a hostile writer able to hide them.
Use trusted, immutable storage. Since 0.5.0.dev1, POSIX readers open with O_NONBLOCK so an accidental named pipe with no writer cannot hang the regular-file check. Close and reopen a verified previous file on
error or explicitly use classic resolution. Never change a manifest to make
a failing file load.

## Build, use and remove the optional data wheel

From a clean checkout with a disposable environment containing the matching
core, pick a new empty directory outside the repository. For example:

```sh
out=$(mktemp -d)
python -I tools/build_index.py "$out"
python -I tools/data_wheel.py "$out/offset8-v1.lpx" "$out"
python -I -m pip install --no-index --no-deps "$out"/*.whl
python -I -m lulzprime index 10 1 8000000
```

The optional distribution `lulzprime-data-offset8` carries a single table
and an empty package marker. Its own version (1.0.0rc1) tracks data, not
a LULZprime 1.0 release. The three data wheels retain the project notice introduced in dev1
and the verified LPXI bytes from dev0. To use the file without installing a data package,
add `--path "$out/offset8-v1.lpx"` to the index command. Either way the
JSON reports profile, max_rank, max_integer, on_miss, misses (including
duplicates) and values `[29, 2, 141650939]`. Add `--on-miss classic` only if
you want to compute ranks above the limit.

```python
from lulzprime import PrimeIndex

with PrimeIndex.open(profile="offset8") as primes:
    assert primes.resolve(10) == 29
    assert primes.resolve_many([10, 1, 8_000_000]) == [29, 2, 141_650_939]
```

Close all readers before uninstalling. Keep the separately verified file and
wheel outside the environment. Run
`python -I -m pip uninstall lulzprime-data-offset8` to remove only the optional
package. In a new process, `python -I -m lulzprime resolve 10` still returns
29. A default index open now fails. Use the retained path to check the original
case before reinstalling a verified wheel. Never substitute unverified bytes.

On the first M3 Max study, keeping one
handle open worked best for clusters and repeated ranks. Dispersed batches
were slower than the in-memory gap control. A single uncovered rank took
about 30 seconds with classic fallback. Keep the default strict policy if
you need bounded lookup work.

## 0.4.0 development: wheel32 membership

Use this profile when storage and exact bounded membership matter. It does
not need an installed offset8. From the matching source tree with the core
installed in a new environment:

```sh
out=$(mktemp -d)
python -I tools/build_index.py --profile wheel32 "$out"
python -I tools/data_wheel.py --profile wheel32 "$out/wheel32-v1.lpx" "$out"
python -I -m pip install --no-index --no-deps "$out"/*.whl
python -I -m lulzprime index --profile wheel32 --contains 0 1 2 3 5 7 141650939
```

```python
from lulzprime import PrimeIndex

with PrimeIndex.open(profile="wheel32") as primes:
    assert primes.contains(2) and not primes.contains(1)
    assert primes.resolve(8_000_000) == 141_650_939
```

Membership covers integers **0 through 141,650,939**, not ranks. Both −1
and 141,650,940 raise CoverageError even in classic miss mode. Non-integers
raise TypeError. Calling `contains` on offset8 raises NotImplementedError.
Rank limits, lifetime and fallback policies remain unchanged. As with offset8,
an explicit file works without the data wheel. Close readers before removing
`lulzprime-data-wheel32` and retain the working table for rollback.

**LPXI matrix extension:** the 0.4.0 development reader introduced the
following approved profile to the 0.3.0 contract. File `wheel32-v1.lpx`,
5,721,754 bytes, SHA-256
`08decfa5c2316181fb96ab9011f3138d1b53f2b9fe8ab0ed93471d9b66472659`.
Header profile 2, recipe 1, same rank and integer bounds, stride 32,
slope and scale zero, 250,000 entries, 1,000,000 directory bytes and
4,721,698 bitmap bytes. CRC and reserved fields follow the common format.
Each unsigned little-endian 32-bit directory word selects rank 4 + 32i
for zero-based entry i. Divide it by eight: the quotient is the byte
position and the remainder is the number of earlier **set** bits in that
byte. Skip empty bytes until the requested ordinal is reached, never
reading beyond the profile. A bitmap byte j represents numbers 30j + r
for residues 1, 7, 11, 13, 17, 19, 23 and 29 from low bit to high. Integer 1
is clear. The first three primes (2, 3, 5) are handled separately.

The smaller file does not imply a faster lookup. Measure against your own request mix.

## 0.5.0 development: sparse10 navigation

Use `sparse10` to navigate up to rank **10,000,000** with a 78,192-byte
file. This trades more computation per non-anchor lookup for less storage
and wider coverage. It doesn't load offset8 or wheel32. It doesn't offer
membership. The endpoint 179,424,673 is a prime, not a rank limit.

```sh
out=$(mktemp -d)
python -I tools/build_index.py --profile sparse10 "$out"
python -I tools/data_wheel.py --profile sparse10 "$out/sparse10-v1.lpx" "$out"
python -I -m pip install --no-index --no-deps "$out"/*.whl
python -I -m lulzprime index --profile sparse10 1 8000001 10000000
```

```python
from lulzprime import PrimeIndex

with PrimeIndex.open(profile="sparse10") as primes:
    assert primes.resolve_many([1, 8_000_001, 10_000_000]) == [2, 141_650_963, 179_424_673]
```

The same context manager, validation, strict miss and explicit file rules
apply. Retain the verified file, close all readers and remove only
`lulzprime-data-sparse10` to return to a core-only environment if no other
data packages are installed.

**LPXI matrix extension:** 0.5.0.dev0 accepts both earlier profiles and
`sparse10-v1.lpx`. Profile 4, recipe 1, first rank 1, last rank 10,000,000,
last prime 179,424,673, stride 1,024, slope and scale zero, 9,767 entries,
78,136 directory bytes, zero further payload bytes. SHA-256:
`0c45732ef869e170a0c9ab4442247ca8d04bf56b8833485aec1f8495474e5638`.
Each entry is an unsigned little-endian 32-bit rank followed by an unsigned
little-endian 32-bit prime. Start at rank 1 and advance by 1,024. Add the
final endpoint exactly once. The last interval starts at rank 9,999,361.

Return exact anchors directly. Within an interval, start at the closer
anchor by rank, lower on ties, excluding the anchor itself. Mark composites
in segments of at most 32,768 integers and continue until the requested
rank is reached. The segment size isn't an assumption about gaps. A batch
shares marked segments for repeated intervals and restores original order.
This is exact enumeration, not extrapolation. Uniform requests can touch
nearly as many intervals as there are ranks requested. Compare like workloads before changing profiles.
