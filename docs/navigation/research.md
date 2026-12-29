[Overview](../../.github/README.md) · [How it works](how-it-works.md) · [Python and CLI](guide.md) · [Indexes](indexes.md) · [Development log](development.md)

# What the feedback experiment measures

Prime gaps vary. Between 521 and 523 the gap is 2. Between 523 and 541 it is 18. Can a model reproduce some features of such uneven spacing by observing whether its own sequence has become too dense or too sparse?

Roble Mumin's [Optimus Markov Prime Conjecture](https://doi.org/10.5281/zenodo.22083856), or OMPC, investigates this question. The library separates three tasks.

| Task | Where the result comes from | What it tells you |
|---|---|---|
| `forecast` | An estimate based on how primes are distributed | Where to start looking |
| `resolve` | Counts of actual primes followed by a rank check | Which prime occupies a particular position |
| `simulate` | A model that samples gaps and adjusts their probabilities | How a simulated sequence behaves |

For example, the legacy simulator can produce 8 as its second value. The second actual prime is 3. The library keeps simulation separate from the exact answer path.

## Reproduce the paper

For the distinction between the model in Section 3 and the indexing convention in Annex B.2, see [the executable replay](how-it-works.md#the-executable-replay).

Install [1.1.1](../USAGE_1_1.md) and use the explicit reference functions. The legacy simulator uses shared random state. Each reference stream uses its own generator.

```python
from lulzprime.ompc import iter_reference, simulate_reference
from lulzprime.reference import control_means, replay

assert list(iter_reference(5, seed=42)) == simulate_reference(5, seed=42)
assert control_means() == (8.582, 5.622)
rows = list(replay("B2-V"))
assert len(rows) == 20
sample = {r.step: (r.position, r.prime_count) for r in rows}
assert sample[500_000] == (7_352_301, 498_942)
```

The second value in each pair counts **actual primes** up to the simulated endpoint. Table 7 reports five of the 20 replay checkpoints.

| Step | Simulated endpoint | Prime count through endpoint |
|---:|---:|---:|
| 25,000 | 320,417 | 27,646 |
| 100,000 | 1,329,458 | 102,110 |
| 250,000 | 3,509,714 | 250,779 |
| 375,000 | 5,410,675 | 375,036 |
| 500,000 | 7,352,301 | 498,942 |

For the full checks, [download and verify the matching source tools](../USAGE_1_1.md#download-the-source-tools). Run these commands from the parent of the unpacked folder. The extended runs take longer than the example.

```sh
python -IB lulzprime-1.1.1/tools/verify_gate_iv.py
python -IB lulzprime-1.1.1/tools/finite_ompc.py
python -IB lulzprime-1.1.1/tools/qualify_ompc.py
```

## What Table 6 tests

If the simulated sequence is packed too tightly, the model should favour larger gaps. If it is spread too widely, the model should favour smaller gaps. The executable test holds gain β at 5 and varies the density signal w. It uses six possible gaps, resetting the random generator to seed 42 before each group of 1,000 draws. [See the probabilities before sampling](how-it-works.md#how-much-do-the-odds-change).

| Density signal w | Expected direction | Printed mean gap | Independent replay |
|---|---|---:|---:|
| 0.8 | Larger gaps | 8.574 | 8.582 |
| 1.2 | Smaller gaps | 5.468 | 5.622 |

Both sets of results show the expected direction. The replay on CPython 3.12.16 and 3.13.5 on the same Linux x86-64 host gave identical averages. Neither printed number matched exactly. The original run record needed to explain the difference remains unavailable.

The paper's Gate IV checks the density formula, the feedback direction and numerical stability under two extreme inputs. These checks passed in the replay. Matching the two printed averages is a separate question.

To reproduce the test, see Table 6 on page 34, the sampler on pages 46–47 and the control test on pages 51–52 of [the paper](https://doi.org/10.5281/zenodo.22083856). Page 64 lists the seeds. Calling `simulate` in 1.1.1 runs the library's legacy model. It does not execute this specific test.

## What happens over longer runs?

The reference replay of Annex B.2 matched all five published Table 7 observations. The signed count error was −0.2116% at 500,000 steps. Extending the same seeded run to ten million steps gave −5.63362%. The short reversed-feedback experiment in Gate VIII was partial, while the longer experiment reproduced the expected separation.

A successful replay establishes what the specified program did over that interval. With a maximum gap of 114, [the simulated position grows at most linearly](how-it-works.md#what-would-count-against-the-model). This calibration cannot sustain the required density indefinitely. Long-run convergence of an improved model remains an open question. These percentages concern simulated endpoints. They do not measure wrong answers from `resolve`.

The independent audit covers 85 observations, including extensions. The short reversal ended at count-to-step ratios of 1.03098 (normal) and 0.96922 (reversed). The longer pair ended at 0.996605 and 0.59729. The seed and schedule also changed, so duration alone cannot explain the difference. See the [1.1.1 replay instructions](../USAGE_1_1.md).

## Does feedback make exact lookup faster?

The [guided search](guide.md#inspect-a-correction) uses the observed error in an **exact count** to choose its next probe. It does not sample the simulator. [Timing results](performance.md) show where that strategy helped and where it lost.

## Citation

Mumin, R. (2025). [*Optimus Markov Prime Conjecture*](https://doi.org/10.5281/zenodo.22083856), v1.33.7lulz. Zenodo. When reporting software results, include the package version or commit and identify any optional index used.
