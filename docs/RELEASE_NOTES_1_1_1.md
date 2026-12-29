# lulzprime 1.1.1 · Documentation patch

If you use 1.1.0, you can keep your installation. Version 1.1.1 updates the package description and guides. It changes the version reported by Python and in simulation exports, but leaves the API, algorithms, random streams, dependencies and map formats unchanged.

The [illustrated guide](navigation/how-it-works.md) uses three consecutive primes to explain the difference between simulating a gap, estimating a position and checking an exact answer. The [research notes](navigation/research.md) explain the two unresolved Table 6 differences and why the finite replay does not demonstrate convergence. The [measurements](navigation/performance.md) are from 1.1.0.

## Install

```sh
python -m pip install lulzprime==1.1.1
python -I -m lulzprime resolve 10
```

Expect `29`. No map is required. See [downloads and checksums](USAGE_1_1.md#release-files), [offline installation](USAGE_1_1.md#install-offline) and [rollback](MIGRATION.md).
