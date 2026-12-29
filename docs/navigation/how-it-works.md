[Overview](../../.github/README.md) · [Run the experiments](research.md) · [Python and CLI](guide.md) · [Index guide](indexes.md)

# How LULZprime works

The primes **521, 523 and 541** are neighbours. The first gap is 2. The next is 18. Over much longer stretches, the average spacing follows a regular trend. How much of that combination of local variation and global order can a random process reproduce?

Roble Mumin asked this question in [*The Optimus Markov Prime Conjecture: A Probabilistic Model for Approximating Prime Sequences*](https://doi.org/10.5281/zenodo.22083856) (OMPC, December 2025, v1.33.7lulz). LULZprime grew out of that investigation.

The paper explores two related ideas. A simulator can use a density estimate to adjust the odds of its **next gap**. An exact search can use an estimate of a prime's location to choose **where to start counting**. The second method works independently of how well the first one models the primes. The question of how much work to save between searches came later.

[The model](#the-model) · [The executable replay](#the-executable-replay) · [Exact navigation](#exact-navigation) · [Reusable indexes](#reusable-indexes) · [Paper and software](#paper-and-software)

## The model

### What is random?

The primes themselves are fixed. OMPC investigates whether a process that draws gaps at random can reproduce features of their distribution, including local spacing, overall density and fluctuations around that density. Matching a statistic says nothing about whether a particular draw will land on a prime.

Write **pₙ** for the actual nth prime, **qₙ** for the simulated position at step n and **π(x)** for the number of primes at or below x. All logarithms here are natural. The Prime Number Theorem gives a large-scale approximation to the count. The symbol ∼ means the ratio tends to 1. The simulator advances by one sampled gap **gₙ** at a time.

![As x grows, π(x) is asymptotic to x divided by ln x. The model advances by qₙ₊₁ = qₙ + gₙ.](art/ompc-density.svg)

The Markov idea enters in the choice of the next gap. Given the current position, step, calibration and feedback settings, the model can make the next draw without retaining the whole sequence. The step matters because the target and the strength of the feedback change with it.

### How does the model know which way to move?

Section 3.3 divides the approximate number of primes through the simulated position by the number of positions generated so far. The result is a density signal **w**. It uses an approximation, so even a value of 1 does not certify the actual prime count.

![Section 3.3 density signal w(qₙ) = qₙ / (n ln qₙ).](art/ompc-signal.svg)

| Signal | Interpretation relative to the model's target | Effect on the next draw |
|---|---|---|
| w < 1 | Too many simulated positions in the distance covered | Larger gaps gain weight |
| w = 1 | The estimate agrees with the step number | Keep the original probabilities |
| w > 1 | Too few simulated positions in the distance covered | Smaller gaps gain weight |

This is negative feedback. It shifts the odds. A large gap can still occur when the model favours small ones.

### How much do the odds change?

Let **G** be the available gaps and **P₀(g)** the initial probability of drawing gap g. The gain **β** sets the strength of the correction. Section 3.4 multiplies each probability by a power of its gap, then divides by the sum of all the new weights.

![P(g given w) equals P₀(g) times g to the power β(1 − w), divided by the sum of P₀(h) times h to that same power over h in G.](art/ompc-tilt.svg)

For example, set β to 5. At w = 0.8 the exponent is +1, so the odds of drawing 12 versus 2 increase **sixfold**. At w = 1.2 the exponent is −1 and the relative odds change by a factor of one sixth.

![Gate IV probabilities for gaps 2, 4, 6, 8, 10 and 12. For w values 0.8, 1 and 1.2 respectively, gap 2 has probabilities 2.8%, 10% and 27.5%.](art/ompc-gap-weights.svg)

The chart shows the calculated probabilities **before sampling**. The six baseline probabilities are the ones used by the paper's Gate IV control. For example, with w = 0.8 the baseline probability of drawing 12 rises from 15% to 25%, while the probability of drawing 2 falls from 10% to about 2.8%.

| Density signal w | Gap 2 | Gap 4 | Gap 6 | Gap 8 | Gap 10 | Gap 12 |
|---|---:|---:|---:|---:|---:|---:|
| 0.8 | 2.8% | 8.3% | 20.8% | 22.2% | 20.8% | 25.0% |
| 1.0 | 10.0% | 15.0% | 25.0% | 20.0% | 15.0% | 15.0% |
| 1.2 | 27.5% | 20.6% | 22.9% | 13.8% | 8.3% | 6.9% |

Rows are rounded. The [Table 6 experiment](research.md#what-table-6-tests) measures the mean of 1,000 actual draws at each of two settings.

## The executable replay

### Which version should I run?

Section 3 sketches a warm start using the first ten primes and an even-gap distribution. Section 6 and the executable Annex B start at 2. To reproduce a table, follow the corresponding executable experiment, including its initial conditions.

| Entry point | What it runs |
|---|---|
| `lulzprime.simulate` | Legacy model with synthetic even-gap weights, a default decaying gain and shared random state |
| `lulzprime.ompc.iter_reference` | Stream of Annex B.2 Gate V positions, with a private random generator |
| `lulzprime.ompc.simulate_reference` | The same reference positions collected into a list |
| `lulzprime.reference.replay` | Named experiments with diagnostics at selected steps |
| `lulzprime.reference.control_means` | The separate six-gap test used to check feedback direction |

```python
import lulzprime as lp
from lulzprime.ompc import simulate_reference

assert lp.simulate(5, seed=42) == [2, 8, 10, 12, 14]
assert simulate_reference(5, seed=42) == [2, 16, 18, 24, 30]
assert lp.resolve_many([1, 2, 3, 4, 5]) == [2, 3, 5, 7, 11]
```

The same seed selects different sequences because the models use different distributions and schedules. The last line asks a different question altogether.

### What changes in Annex B.2?

In `B2-V` the starting position is 2 and the calibration comes from the **99,999 gaps between the first 100,000 primes**. It includes the gap of 1 from 2 to 3. The largest observed gap is 114. This is a different distribution from the six-gap control above.

For seed 42 the executable loop starts a private random stream. It uses the **destination** step k and the **previous** position qₖ₋₁. The first draw uses w = 1 because the previous position is below 3. Otherwise the loop uses the signal below. The gain rises towards 5 with a time constant of 200,000 steps.

![Start at q₁ = 2. For qₖ₋₁ at least 3 use wₖ = qₖ₋₁ / (k ln qₖ₋₁), otherwise use 1. Gain βₖ = 5 times (1 − exp(−k / 200000)).](art/ompc-replay.svg)

After drawing a gap, the simulator adds it to the previous position. At a checkpoint the replay counts real primes through the **new** position. This exact count measures the outcome. It never selects the next gap.

![Signed count error equals 100 times (π(qₖ) / k − 1) percent.](art/ompc-error.svg)

| Run | Step | Simulated position | Actual prime count | Signed count error |
|---|---:|---:|---:|---:|
| Last published Table 7 checkpoint | 500,000 | 7,352,301 | 498,942 | −0.2116% |
| Software extension, same seed | 10,000,000 | 168,742,685 | 9,436,638 | −5.63362% |

At step 500,000 the count is 1,058 short. That measures how far the sequence has travelled. It tells us nothing about how many simulated values happen to be prime.

### What would count against the model?

The paper proposes reversing the feedback direction as a control. If feedback is doing useful work, reversing it should worsen agreement under the tested conditions. The short reversal gave mixed evidence. The longer comparison showed a clearer separation, with a different seed and gain schedule. [Inspect the two experiments and the unresolved Table 6 discrepancy](research.md#what-happens-over-longer-runs).

There is also a mathematical limit. With a fixed maximum gap of 114, even drawing the largest gap every time gives only linear growth. The true nth prime eventually outgrows any fixed multiple of its rank.

![For this fixed calibration qₖ ≤ 2 + 114(k − 1), while the kth prime pₖ is asymptotic to k ln k.](art/ompc-bound.svg)

This particular calibration cannot sustain the target density indefinitely. A model that enlarges its gap distribution as it runs would require a separate experiment. The exact resolver has no such gap ceiling.

## Exact navigation

### Where should the search start?

The paper's second idea is to approach the nth prime analytically. A forecast gives a useful first location without generating a simulated sequence or listing all preceding primes.

![Default forecast for n above 25 is the floor of n times (ln n + ln ln n − 1) plus one half.](art/prime-forecast.svg)

The default level 1 forecast in LULZprime 1.1.1 uses a small table for ranks 1 through 25. Above that range it rounds the positive estimate to the nearest integer, with ties rounded up. The Annex B.1 listing truncates it. A forecast can land on a composite number.

For rank 100 the forecast is **513**. There are **97** primes through 513. The three primes that account for the difference are 521, 523 and 541. The missing rank count is 3, while the distance to the answer is 28 integers.

![Prime 509 has rank 97. The forecast 513 falls before primes 521, 523 and 541 at ranks 98, 99 and 100.](art/rank-100.svg)

### What makes the answer exact?

The classic resolver brackets the desired rank and uses binary search with exact counts. It corrects the candidate if needed and checks primality and rank. The diagram above illustrates the distance to the answer. The search can skip over the intervening primes.

![The nth prime is the smallest positive integer x with π(x) at least n. At that prime the count jumps from n − 1 to n.](art/prime-rank.svg)

For example, 541 and 542 both have a count of 100. The count first reaches 100 at **541**.

```python
from lulzprime import forecast, resolve
from lulzprime.pi import pi

assert (forecast(100), pi(513)) == (513, 97)
assert (pi(540), pi(541), pi(542)) == (99, 100, 100)
assert resolve(100) == 541
```

### How does guided correction differ?

LULZprime adds an optional experiment. At a probe x, the signed difference **Δ** tells us how many ranks the search missed. Multiplying by the approximate local spacing gives a proposed distance in integers.

![Δ = n − π(x). The proposed point is x + round(Δ ln(max(x, 3))).](art/prime-steering.svg)

The first probe is a midpoint. The search makes at most six steering proposals. A proposal must fall strictly inside the updated bracket. Otherwise the next probe uses the midpoint. This feedback uses an exact integer count and draws no random gaps.

```python
from lulzprime.navigation import explain

t = explain(10_000)
assert (t.estimate, t.estimate_count, t.missing) == (104_307, 9_960, 40)
assert [(p.point, p.count) for p in t.probes] == [
    (104_306, 9_960), (104_768, 10_003), (104_733, 10_000)
]
assert (t.prime, t.displacement) == (104_729, 422)
```

The last probe has the right count, yet 104,733 is divisible by 3. Moving back to 104,729 gives the prime at the start of that run of equal counts. The [timing study](performance.md) includes rank 190,527, where steering took longer than either alternative. Classic lookup remains the default.

## Reusable indexes

Once a search can start near its destination, a practical question follows. **How many known positions should we keep for the next search?** Compact storage emerged from that question. An index stores verified information about real primes. A simulated position never serves as a trusted reference point.

For example, `sparse10` saves rank 1,025 and its prime 8,167. To answer a nearby request the reader can sieve the interval and count in either direction. Several requests in the same interval can share that work.

![From rank 1,025 at 8,167 the reader can reach rank 1,024 at 8,161 or rank 1,026 at 8,171.](art/waypoint.svg)

Most saved positions are 1,024 ranks apart. The reader also needs the final endpoint. In total the file contains 9,767 pairs of 32-bit integers and a 56-byte header.

![56 header bytes plus 9,767 pairs of four-byte integers equals 78,192 bytes.](art/sparse-size.svg)

That is the **file size** for coverage through the ten-millionth prime, 179,424,673. Building the file, verifying it, holding a Python process in memory and answering a request each have their own costs. [Compare the three profiles](indexes.md) before choosing one.

## Paper and software

| Idea | Origin | Where to inspect it |
|---|---|---|
| Gap sampling, density signal and gain | OMPC §§2–3 | [Reference sampler](../../src/lulzprime/ompc.py) |
| Analytic forecast and exact search | OMPC §§4–5 and Annex B.1 | [Forecast](../../src/lulzprime/forecast.py) · [Classic lookup](../../src/lulzprime/lookup.py) |
| Feedback controls and finite observations | OMPC §§6–9, Annexes A and B | [Experiment definitions](../../src/lulzprime/reference.py) · [Replay results](research.md) |
| Guided probes and traces | LULZprime extension | [Implementation](../../src/lulzprime/navigation.py) · [Worked example](guide.md#inspect-a-correction) |
| Compact indexes and two-map routing | LULZprime extensions | [Index format](../INDEX.md) · [Routing](indexes.md#route-across-two-maps) |

The paper's Annex C calls its weighted verification score the **Lulz Factor**. It describes which checks passed. It gives no probability that the conjecture is true. That distinction matters a great deal for a paper with an ASCII robot battle.

[Read the paper](https://doi.org/10.5281/zenodo.22083856) · [Repeat the experiments](research.md) · [Try a lookup](guide.md)
