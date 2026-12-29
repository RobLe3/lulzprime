[Overview](../../.github/README.md) · [Python and CLI](guide.md) · [Research](research.md) · [Development log](development.md)

# Choose an index

For a few requests, start with [classic lookup](guide.md). For repeated requests you can trade disk space and a one-time verification cost for less work per lookup. The 1.1.1 package never fetches a map. Build only the profiles you plan to use.

## Three ways to store useful information

![On-disk index sizes. offset8 uses 9,000,056 bytes, wheel32 uses 5,721,754 bytes and sparse10 uses 78,192 bytes.](art/index-sizes.svg)

| Profile | Maximum rank | File bytes | Choose it when… | How it answers |
|---|---:|---:|---|---|
| `offset8` | 8,000,000 | 9,000,056 | You look up many positions repeatedly. | Read a block base and a small correction. |
| `wheel32` | 8,000,000 | 5,721,754 | You often ask whether an integer is prime. | Check a bit for membership or use a directory to locate a rank. |
| `sparse10` | 10,000,000 | 78,192 | Small files matter more than random lookup speed. | Start at a saved prime and sieve a nearby interval. |

The file sizes include headers. Download size, working memory and construction cost are different measurements. Keep a verified handle open across calls when measuring reuse.

### What the sparse reader saves

The file stores **9,767** exact rank and prime pairs. The first is rank 1, prime 2. Most neighbouring pairs are 1,024 ranks apart. The file also records the exact final endpoint, rank 10,000,000, prime 179,424,673.

![The sparse reader starts at the saved rank 1,025 and searches down to 1,024 or up to 1,026.](art/waypoint.svg)

The reader chooses the closer saved rank, favouring the lower one on a tie. It checks which integers between the saved primes are prime and counts in the required direction. Requests in one interval can share work. A scattered batch can touch many different intervals.

## Build sparse10

[Install 1.1.1 and verify the source archive](../USAGE_1_1.md#download-the-source-tools). From the folder containing the unpacked `lulzprime-1.1.1` directory, run:

```sh
python -IB lulzprime-1.1.1/tools/build_index.py --profile sparse10 maps
```

The builder checks the result against a separate sieve and needs considerably more memory than the reader. Keep the same working directory for the examples below.

```python
from lulzprime import PrimeIndex

with PrimeIndex.open(profile="sparse10", path="maps/sparse10-v1.lpx") as index:
    assert index.resolve_many([1026, 1024, 1025, 1026]) == [8171, 8161, 8167, 8171]
    assert index.resolve(10_000_000) == 179_424_673
```

### Direct lookup and membership

Build these files only if you want to test the other two profiles.

```bash
python -IB lulzprime-1.1.1/tools/build_index.py --profile offset8 maps
python -IB lulzprime-1.1.1/tools/build_index.py --profile wheel32 maps
```

```python
from lulzprime import CoverageError, PrimeIndex

with PrimeIndex.open(profile="offset8", path="maps/offset8-v1.lpx") as direct:
    assert direct.resolve_many([10, 8_000_000, 10]) == [29, 141_650_939, 29]

with PrimeIndex.open(profile="wheel32", path="maps/wheel32-v1.lpx") as bitmap:
    assert bitmap.contains(541)
    assert not bitmap.contains(540)
    assert bitmap.resolve(8_000_000) == 141_650_939
    try:
        bitmap.contains(141_650_940)
    except CoverageError:
        print("Outside this map")
```

The membership limit for `wheel32` is the **integer** 141,650,939. Its rank limit is **position** 8,000,000. An integer outside the map has unknown membership to that reader.

## Route across two maps

After building both files, pass the smaller-coverage reader first. Rank 10 comes from the bitmap. The sparse reader handles rank 8,000,001 twice in the output, in the order requested.

```python
from lulzprime import PrimeIndex
from lulzprime.routing import route_many

with (PrimeIndex.open(profile="wheel32", path="maps/wheel32-v1.lpx") as first,
      PrimeIndex.open(profile="sparse10", path="maps/sparse10-v1.lpx") as second):
    assert route_many([8000001, 10, 8000001], first, second) == [141650963, 29, 141650963]
```

The experimental router checks both handles and uses the first one covering each rank. Open both with the default `on_miss="raise"`. If neither covers the rank, the default is to raise `CoverageError`. To allow exact computation instead, pass `on_miss="classic"` or `on_miss="steered"` to `route_many` itself. No automatic cache is involved.

## Failures and recovery

| Event | Reader behaviour | What to do |
|---|---|---|
| File missing | `FileNotFoundError` | Supply the matching file path. Do not assume a public data package exists. |
| File damaged or incompatible | `IndexDataError` | Restore a known good copy or rebuild using the matching version. |
| Valid rank beyond coverage | `CoverageError` by default | Choose a wider map or explicitly request classic rank fallback. |
| Integer outside the membership domain | `CoverageError` | Use the classic primality function within its documented range. |
| Closed reader | `ValueError` on a new lookup | Open a fresh handle. |

To permit slow rank lookups outside a verified file, pass `on_miss="classic"` when opening the reader. A damaged file still fails verification. Opening a reader does not change `lulzprime.resolve`.

[File format and hashes](../INDEX.md) · [Examples](../EXAMPLES.md) · [Migration and recovery](../MIGRATION.md)
