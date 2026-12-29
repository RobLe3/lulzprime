[Documentation](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/README.md) · [Build and read a map](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/indexes.md) · [Recovery](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/MIGRATION.md)

# Optional exact indexes · LPXI 1

Use an explicit path to a locally built map. The PyPI core contains no maps. The reader verifies each file against the identity for its profile. Keep the file immutable while the reader is open.

## Public contract

`PrimeIndex.open(*, profile="offset8", path=None, on_miss="raise")` verifies
a single immutable regular file. Without a path it imports the selected profile package. For the default profile it looks for
`offset8-v1.lpx` in the installed `lulzprime_data_offset8` package. An explicit
path takes precedence and must contain exactly the same bytes. It does not search for loose files, download data, build an index or consult OMPC. Python import paths can include the current directory; use an isolated interpreter.
Use the normal module functions for data-free operation.

- Read-only properties: `profile`, `max_rank`, `max_integer`, `on_miss` and
  `closed`. For `offset8`, 8,000,000 is a rank, 141,650,939 the largest prime stored.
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

## offset8 · format and provenance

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
reader's compiled-in manifest (`_index_format.py` in the 1.1.1 source archive) is the
authority, never an adjacent JSON file or the payload CRC. It compares all
fixed fields before using any offsets, so declared sizes cannot drive allocation
or overflow length calculations.

At byte 56 store one signed 32-bit base per block. At byte 1,000,056 store
one unsigned byte per rank. Treat the very first prime as 3 for encoding only. The base is the minimum of prime minus 18 times
the zero-based slot. Each residual minus base must be even and in 0–510.
Store half this difference. Return 2 for rank 1. Otherwise use
`block, slot = divmod(rank - 1, 32)` and return
`base[block] + 18 * slot + 2 * correction[rank - 1]`.

## wheel32 · bitmap and rank directory

File `wheel32-v1.lpx`,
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

## sparse10 · 78,192 bytes

File `sparse10-v1.lpx`. Profile 4, recipe 1, first rank 1, last rank 10,000,000,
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
