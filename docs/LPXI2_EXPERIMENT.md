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
