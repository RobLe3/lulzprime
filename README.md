<p align="center">
  <img src="https://raw.githubusercontent.com/RobLe3/lulzprime/main/lulzprime.jpg" alt="LULZprime logo" width="320">
</p>

# LULZprime

**Prime resolution and navigation library based on OMPC**

LULZprime finds the prime at a given rank, counts primes and lists primes in an interval. The classic resolver checks an analytic estimate using exact counts and correction. The optional index reads verified data. The separate OMPC simulator generates statistical sequences, not exact answers.

## Which operation do you need?

- Get the nth prime: `lulzprime.resolve(10)` returns 29. Ranks start at 1.
- Count primes up to an integer: `python -m lulzprime pi 10` prints 4. The argument is a bound, not a rank.
- Resolve several ranks: `lulzprime.resolve_many([10, 1, 10])` returns `[29, 2, 29]`. It validates the full iterable, works serially with a per-call prime-count cache, then restores input order and duplicates.
- List primes in an inclusive interval: `lulzprime.between(10, 20)` returns `[11, 13, 17, 19]`.
- Get an estimate or a statistical sequence: use `forecast` or `simulate`. Neither is a substitute for exact resolution.

The classic Python package has no runtime dependencies and needs no index files. It is not a cryptographic primitive or a factorization tool.

## Counting configuration

The classic resolver forecasts a starting point, uses exact prime counts to refine it, and checks the result. Counting π(x) and resolving the nth prime are different workloads. The thresholds below apply to **x**, not the requested rank.

| Bound x | Default counting method |
|---|---|
| Below 2 | Return zero for 0 and 1 |
| 2 through 99,999 | Simple sieve |
| 100,000 through 249,999 | Segmented sieve |
| 250,000 and above | Meissel |

Since the 0.2.1 development fix, changing either setting affects the next count without reimporting. Version 0.2.0 captured both values at import, so the same code could return the right count through the wrong backend.

```python
import lulzprime.config as config
from lulzprime.pi import pi

previous = config.ENABLE_LEHMER_PI
try:
    config.ENABLE_LEHMER_PI = False
    assert pi(250_000) == 22_044  # Segmented sieve
finally:
    config.ENABLE_LEHMER_PI = previous
```

With Meissel enabled, `config.LEHMER_PI_THRESHOLD` sets its lower bound. Inputs below 100,000 still take the small-input path. Both settings are process-wide; coordinate changes with other callers.

## Limits

Response time depends on rank, backend, interpreter and hardware. Neither a fixed maximum latency nor a universal rank limit has been established. The 25 MB target refers to measured whole-process peak resident memory for a specified workload, not a guarantee for every installation. See the [API contracts](docs/0.2.0/part_2.md) and [release plan](docs/RELEASE_PLAN.md) for what has been tested and what remains experimental.

## Installation

For a development build with optional profiles, use the [installed walkthrough](docs/EXAMPLES.md). A previously published package or the default branch may not include those features.

For the classic package from a package index, use `python -m pip install lulzprime`. To install from a checkout instead:

```bash
git clone https://github.com/RobLe3/lulzprime.git
cd lulzprime
pip install -e .
```

## CLI Quickstart

LULZprime provides a command-line interface for common operations:

```bash
# Resolve: Find the exact nth prime
python -m lulzprime resolve 100000
# Output: 1299709

# Pi: Count primes <= x
python -m lulzprime pi 1000000
# Output: 78498

# Simulate: Generate pseudo-primes (Tier C: statistical, deterministic with seed)
python -m lulzprime simulate 1000 --seed 42
# Output: 1000 pseudo-prime values, one per line

# Simulate with generator mode (low memory, streaming)
python -m lulzprime simulate 1000000 --seed 42 --generator
# Streams values without accumulating in memory

# Simulate with annealing (reduced early variance)
python -m lulzprime simulate 50000 --seed 1337 --anneal-tau 10000
# Changes the early feedback schedule. It does not guarantee convergence.

# Export simulation to JSON
python -m lulzprime simulate 100 --seed 42 --json output.json
# Creates output.json with full params, sequence, and metadata
```

Run `python -m lulzprime --help` for full command reference.

## Python API Quickstart

```python
import lulzprime

# Example 1: Get the exact 100th prime (Tier A: Exact)
p_100 = lulzprime.resolve(100)
print(f"The 100th prime is {p_100}")  # Output: 541 (exact, deterministic)

# Example 2: Get all primes in a range (Tier B: Verified)
primes = lulzprime.between(10, 30)
print(f"Primes from 10 to 30: {primes}")
# Output: [11, 13, 17, 19, 23, 29] (all verified primes)

# Example 3: Check primality (Tier B: Verified, deterministic for n < 2^64)
print(lulzprime.is_prime(541))  # True
print(lulzprime.is_prime(540))  # False

# Example 4: Navigate primes (Tier B: Verified)
next_p = lulzprime.next_prime(100)   # 101 (smallest prime >= 100)
prev_p = lulzprime.prev_prime(100)   # 97 (largest prime <= 100)

# Example 5: Forecast with refinement (Tier C: Estimate only, NOT exact)
# Request an additional approximation term
estimate = lulzprime.forecast(100000000, refinement_level=2)

# Example 6: Batch resolution for efficiency (Tier A: Exact, with π(x) caching)
indices = [1, 10, 100, 50, 25]
primes = lulzprime.resolve_many(indices)
# Returns: [2, 29, 541, 229, 97] (input order preserved)

# Example 7: Simulation with generator mode (Tier C: statistical)
# Memory-efficient streaming for large sequences
for q in lulzprime.simulate(5, seed=42, as_generator=True):
    print(q)

# Example 8: Simulation with annealing
# Reduces early transient variance
seq = lulzprime.simulate(10000, seed=1337, anneal_tau=5000)

# Example 9: Export simulation to JSON
seq = lulzprime.simulate(100, seed=42)
json_data = lulzprime.simulation_to_json(seq, n_steps=100, seed=42)
json_str = lulzprime.simulation_to_json_string(seq, n_steps=100, seed=42)
# JSON schema: lulzprime.simulation.v0.2
```

A fixed seed allows repeatable simulation with the same settings and implementation. Simulated values can be composite. Longer runs missed the [density diagnostic](docs/DEVELOPMENT_MANUAL.md#5-simulation) in both 0.2.0 and the development core. Forecasting uses floating-point logarithms. Classic lookup uses the forecast as a starting point, never as the final evidence of rank.

## Public API

**Core Functions:**
- **`resolve(index)`** → Returns the exact p_index (Tier A: Exact)
- **`forecast(index, refinement_level=1)`** → Returns an analytic estimate for p_index (Tier C: Estimate)
- **`between(x, y)`** → Returns all primes in [x, y] (Tier B: Verified)
- **`next_prime(n)`** → Returns smallest prime >= n (Tier B: Verified)
- **`prev_prime(n)`** → Returns largest prime <= n (Tier B: Verified)
- **`is_prime(n)`** → Primality predicate (Tier B: Verified)
- **`simulate(n_steps, *, seed, diagnostics, as_generator, anneal_tau, ...)`** → OMPC simulator for pseudo-prime sequences (Tier C: statistical)

**Batch API (efficient multi-resolution):**
- **`resolve_many(indices)`** → Batch resolve with π(x) caching (Tier A: Exact)
- **`between_many(ranges)`** → Batch range queries (Tier B: Verified)

**Optional local indexes (development):**

- `PrimeIndex.open(profile="offset8")` verifies one installed data package. Pass `path=` to use the same verified file directly.
- `index.resolve(n)` and `index.resolve_many(ranks)` return exact answers. Use a context manager so the file closes after your last query.
- `index.contains(x)` requires wheel32. Outside its integer domain it raises `CoverageError`, not False.
- `IndexDataError` reports incompatible or damaged data. An explicit `on_miss="classic"` only covers valid ranks above the limit, never failed opens.

**JSON Export (simulation results):**
- **`simulation_to_json(sequence, ...)`** → Returns JSON-serializable dict (schema: lulzprime.simulation.v0.2)
- **`simulation_to_json_string(sequence, ...)`** → Returns deterministic JSON string

See [Part 2](docs/0.2.0/part_2.md) for input validation and error behaviour.

## Core Concepts

LULZprime inherits from the OMPC approach:

1. **Analytic navigation**: Use refined Prime Number Theorem approximations to jump close to desired prime locations (O(1) estimates)
2. **Exact correction**: Use prime counting π(x) and primality tests to correct estimates and guarantee correctness
3. **Controlled stochastic modeling**: Optional simulator for validation and testing (not for truth generation)

This reframes primes from a brute-force enumeration problem into a navigable space.

**Canonical reference**: [OMPC Paper at roblemumin.com](https://roblemumin.com/library.html)

## Documentation

- **Development:** [Current manual](docs/DEVELOPMENT_MANUAL.md) and [tested examples](docs/EXAMPLES.md)
- **Classic 0.2.0 manual**: `docs/0.2.0/part_0.md` through `part_9.md`
- **Development manual (historical)**: `docs/0.1.2/part_0.md` through `part_9.md`
- **Developer guide**: `docs/autostart.md` and `docs/defaults.md`
- **Canonical paper**: [OMPC at roblemumin.com](https://roblemumin.com/library.html)

**Key Documentation:**
- Part 0: Foundation and invariants
- Part 2: Contracts and guarantees (Tier A/B/C definitions)
- Part 6: Forecasting and approximation (refinement_level usage)
- Part 8: Extensions and usability (CLI, JSON export)
- Part 9: Historical and maintenance (phase tracking)

## Development status

The core has no runtime dependencies or bundled tables. The development
branches preserve classic resolution and let callers opt in to a local
index. No 1.0 release candidate has been qualified.

| Profile | What it provides | Exact rank limit | File bytes |
|---|---|---:|---:|
| [offset8](docs/INDEX.md) | Repeated rank lookup | 8,000,000 | 9,000,056 |
| [wheel32](docs/INDEX.md#040-development-wheel32-membership) | Rank lookup and membership for 0–141,650,939 | 8,000,000 | 5,721,754 |
| [sparse10](docs/INDEX.md#050-development-sparse10-navigation) | Wider coverage with local sieving | 10,000,000 | 78,192 |

See the [qualification ledger](docs/QUALIFICATION.md) for measured limits,
the [current checks](docs/GOAL.md) for outstanding work and the
[upgrade and rollback guide](docs/MIGRATION.md) before changing an installation.

## How to Support

If you leverage this library in a production environment and it helps you save money—whether through reduced computational costs, faster processing, or more efficient resource usage—I would appreciate it if you donated 1% of the budget it saves you to homeless people or local homelessness support organizations.

**Ways to help:**
- Donate to local homeless shelters, food banks, or support services
- Support organizations working on homelessness prevention
- Contribute to housing-first initiatives in your community

This request is entirely voluntary and comes with no obligation. The library remains freely available under the MIT license regardless of whether you choose to donate.

## Development

### Setup

```bash
# Clone repository
git clone https://github.com/RobLe3/lulzprime.git
cd lulzprime

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=src/lulzprime --cov-report=html
```

### Project Structure

```
lulzprime/
├── src/lulzprime/      # Core deterministic implementation
├── tests/              # Source and installed-package tests
├── docs/               # Design decisions, validation, release notes
│   ├── 0.2.0/          # Classic manual
│   ├── 0.1.2/          # Development manual (v0.1.2, historical)
│   ├── adr/            # Architecture Decision Records
│   ├── autostart.md    # Startup procedure and consultation order
│   └── defaults.md     # Repository rules and defaults
├── benchmarks/         # Local and CI studies
└── experiments/        # One-off validation scripts
```

### Contributing

See `CONTRIBUTING.md` for contribution guidelines.

**Scope:** Bug fixes and documentation improvements are welcome. Discuss new features or algorithm changes before implementation.

## Non-Goals

LULZprime explicitly does **NOT** claim or implement:
- Factorization acceleration
- Cryptographic breaks (RSA/ECC/discrete log)
- "Predicting primes" as deterministic truth
- Replacement for cryptographic entropy sources

This library is an efficiency and navigation toolkit, consistent with the paper's scope.

## License

MIT License - See `LICENSE` file for details.

## Citation

If you use LULZprime in academic work, please cite the canonical OMPC paper available at:
https://roblemumin.com/library.html

## Support & Issues

- **Issues**: https://github.com/RobLe3/lulzprime/issues
- **Documentation**: https://github.com/RobLe3/lulzprime/tree/main/docs
- **Repository**: https://github.com/RobLe3/lulzprime
