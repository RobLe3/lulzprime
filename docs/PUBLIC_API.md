# Installed contract for review · private 1.0.0rc1 and 1.1.0

The private 1.0 comparison interface is frozen. The extra 1.1 interfaces
remain provisional until release review. The targets are standard CPython 3.10–3.14 on native macOS ARM64
including M3 Max, and independent Linux x86-64. Test each combination
against the exact selected files. A version string alone cannot identify
a private build.

## Core without optional files · both builds

Import from `lulzprime`. No network, companion or third-party runtime
library is required. The eleven classic functions retain the 0.2.0
signatures and defaults. Neither installing data nor running an experiment
changes classic dispatch.

| Call | Return and validation |
|---|---|
| `resolve(index)`, `resolve_many(indices)` | One exact integer or an ordered list including duplicates. Validate every batch rank before lookup. Invalid items report a zero-based position. |
| `forecast(index, refinement_level=1)` | Integer estimate only. Validate rank first. Levels other than 1, 2 and 3 raise ValueError. An equal count at a composite is not a prime hit. |
| `between(x, y)`, `between_many(ranges)` | Inclusive list of primes or ordered list of lists. Require integer bounds (TypeError), then reject y below 2 or x above y (ValueError); clamp x below 2 to 2. Batches process each tuple in turn. Non-tuples raise TypeError and wrong lengths raise ValueError. |
| `is_prime(n)` | Boolean. Non-integers raise TypeError, negatives ValueError. The deterministic guarantee covers 0 through 2⁶⁴ − 1 only. |
| `next_prime(n)`, `prev_prime(n)` | Inclusive integer neighbours. For integer n below 2 the former returns 2, the latter raises ValueError. Keep all tested candidates within the deterministic range. |
| `simulate(n_steps, *, seed=None, diagnostics=False, as_generator=False, initial_q=2, beta_initial=1.0, beta_decay=0.99, anneal_tau=None)` | Legacy list, or (list, diagnostic records) with diagnostics, or a generator. Combining diagnostics and generator raises ValueError. Use positive steps and a positive finite annealing time if set. Seeded runs use shared random state: avoid interleaved draws. |
| `simulation_to_json(sequence, ...)`, `simulation_to_json_string(sequence, ...)` | A dict or compact sorted JSON string. With a materialized sequence, supply the settings used. The `lulzprime.simulation.v0.2` schema keeps params, sequence, diagnostics and meta. Compare like runs across versions after checking and normalizing only `meta.version`. |

Ranks start at one. Non-integers raise TypeError, nonpositive integers
ValueError. Historically True is rank 1 and False is invalid. Prefer
ordinary integers. Very large ranks can exceed numeric or resource
limits. No latency guarantee applies. Python's `lulzprime.pi.pi(x)`
returns zero for 0 and 1, whereas the CLI accepts only x ≥ 2. The CLI
prints successful counts and ranks on stdout, validation errors on stderr.

## Explicit scientific imports · both builds

- `lulzprime.ompc.iter_reference(steps, *, seed=42, feedback=True)` streams
  positions starting with 2. `simulate_reference` takes the same arguments
  and returns a list. Require plain integer steps and seed, and a Boolean
  feedback flag (TypeError). Steps below one raise ValueError. Each
  stream has its own random generator.
- `lulzprime.reference.replay(name="B2-V", *, extend=False)` returns an
  iterator of observations. Require a string and a Boolean (TypeError).
  Unknown names and extensions other than B2-V raise ValueError.
  Each observation identifies the experiment and step, position, exact
  endpoint count, signal, gap counts and whether it is an extension.
  `control_means()` returns the two finite sampling means. Neither these
  experiments nor a legacy simulation certifies a prime or convergence.

## Optional maps · both builds

`PrimeIndex.open(*, profile="offset8", path=None, on_miss="raise")`
verifies one file. See [the format](INDEX.md) and [examples](EXAMPLES.md).
Both offset8 and wheel32 cover ranks through 8,000,000. Only wheel32
supports integer membership (0 through 141,650,939). Use offset8 for
direct rank lookup. Sparse10 uses bidirectional local reconstruction
through rank 10,000,000.

- `resolve(index)` validates the rank before checking the handle.
  `resolve_many(indices)` first rejects an already closed handle, validates
  all items, then rechecks the handle under its lock before coverage.
  It returns an ordered list with duplicates. Closed reads raise ValueError.
- `contains(x)` checks integer type, handle, bitmap capability and coverage,
  in that order. On a valid non-bitmap handle it raises NotImplementedError.
  Outside the bitmap it raises CoverageError, never False or fallback.
  CLI `index --contains` on an unsupported profile must fail with an
  error on stderr and no traceback.
- Uncovered ranks raise CoverageError unless `on_miss="classic"` explicitly
  requests exact computation. A missing file raises FileNotFoundError.
  An invalid digest raises IndexDataError. Both named index exceptions
  subclass ValueError. Never treat a bad or closed file as a miss.
  Use a context manager. `close()` waits for active I/O and is repeatable.

## Opt-in engineering experiments · 1.1 only

`lulzprime.navigation.explain(rank, *, steer=True)` validates rank, then
requires a Boolean steering flag. It returns a frozen Trace with integer
rank, estimate, estimate_count, prime and prime_count, plus a tuple of
bounded probes. True as a rank means integer 1 in the trace. The signed
rank error is `missing`; `displacement` and `direction` describe net
integer movement. Midpoint control retains early termination. A failed
prime or count check raises ArithmeticError. `resolve_steered(rank)`
returns only the exact prime. Neither replaces classic resolution.

`lulzprime.routing.route_many(indices, primary, secondary=None, *, on_miss="raise")`
requires strict caller-owned handles. Check the policy and rank inputs
before lookup. Use the first covering handle and check even unused handles.
Preserve order and duplicates. Only explicit `classic` or `steered` policies
compute uncovered ranks. There is no automatic page cache.

## Change policy

Before freezing, compare installed signatures, errors, diagnostics and
real behaviour per supported environment, including after downgrade.
Keep classic, legacy and reader fixtures across upgrades. A breaking
proposal needs a rationale, replacement, deprecation notice, tested
migration, owner review and rollback before removal. An experimental
label permits revision, not weaker exactness or integrity checks.
