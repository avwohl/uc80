# How to improve uc80 without tuning it to the tests

16 December 2026 · [Compiler at d9d5acd](https://github.com/avwohl/uc80/tree/d9d5acd) · [Six-compiler results](corpus_peers.md) · [Speed profiles](../bench/results/corpus_speed_profiles.csv.gz)

**Outcomes.** The [first four trials](optimization_followup.md) retained
direct-call evaluation for speed. The [next trials](optimization_next.md)
extended it to size. The [address and output trials](address_optimization.md)
retained short literal output in both presets. The loss counts and
priorities below refer to d9d5acd.

**Start with keeping local values in registers across part of a function.**
The opportunity appears in all six source families. For size, first measure
how many bytes belong to the application, the driver and the linked runtime.
These are proposed experiments. No optimization has been enabled on the
strength of a comparison with another compiler.

## 1. Keep values in registers between calls and around loops

Compare the cycles spent on IX/IY memory accesses, absolute memory accesses
and pushes/pops combined. In **48 of the 105 speed losses**, uc80's extra
cost over the fastest correct peer exceeded 10% of uc80's total runtime.
The same pattern appeared in only **12 of 383 wins**.

| Source family | Losses with this excess |
|---|---:|
| TheAlgorithms/C | 20 |
| Unix and BSD | 12 |
| Exercism C | 6 |
| raymath | 6 |
| CMSIS-DSP | 2 |
| Embedded Artistry libc | 2 |

Some of these instructions read real data. A peer might also eliminate
a calculation entirely. The first step is to trace each access back to a
local, an argument, a saved register or application data. Measure the
fraction that reloads a value already available in a register.

For a general speed trial, extend [whole-function allocation](../src/uc80/reglocals.py)
to a region with one entry. A value could stay in BC or DE for a loop even
if the pair is needed elsewhere in the function. Compare the emitted
instructions with ordinary lowering, charging for entry loads, spills,
call preservation and stores on every live exit. Use target instruction
costs and control flow alone. Check zero iterations, early exits, nested
loops, recursion and calls with unknown effects. Leave aliased, volatile
and atomic objects alone unless the access is proven safe.

## 2. Fold arithmetic using the target's integer types

In `lib-strchrnul`, `(size_t)-1 / UCHAR_MAX` became repeated divisions of
65,535 by 255. The result is always 257 on this target. The division
helper ran 57 times and accounted for 51,186 of 71,210 cycles.

Try a general speed change that carries width and signedness through
casts, promotions, `sizeof` and arithmetic before lowering. Derive values
from the target types. Test other widths, operands and expression forms,
including a runtime divisor, side effects and invalid shifts. Decline
folding where the C semantics are uncertain. Count callers of the same
library implementation only once when examining independent evidence.

## 3. Remove unnecessary high-byte work for size

The median deficit on the 113 size losses was **96 linked bytes**. A cut
of at most 10% would match the best peer in 38 cases. But **92 losses**
and **187 wins** use the same word-output helper in the driver. Presence
alone says nothing about the bytes it cost.

Use link maps and assembly to separate the costs. Repeat with a separately
compiled output routine that consumes the full result, and with different
callers. If redundant extensions recur in application code, use
[register liveness](../src/uc80/peep_flow.py) to remove high-byte work
whose result cannot be observed. Preserve carry, flags, argument widths
and return conventions. Judge this general size trial on the complete
linked image, including any helpers pulled in. Keep the original drivers
for the official comparison.

## 4. Extend bounded compile-time evaluation cautiously

Try evaluating small, pure calls over known, non-escaping arrays using
[known arguments](https://github.com/avwohl/uc_core/blob/main/src/uc_core/known_args.py) and [loop evaluation](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_eval.py).
Set fixed work and memory budgets before measuring. Require proven bounds
and preserve externally visible effects. Test changed contents, lengths,
runtime inputs, volatile reads and pointers passed to unknown calls.

**Two cases can distort the average.** Merely matching the fastest peer
on `algo-367` and `algo-2256`, leaving 498 programs unchanged, would
reduce the geometric mean by 1.67%. This is a sensitivity check. It makes
no prediction about a particular pass. The latter program even initializes
a 32-bit `long` with a value outside its range. One matching answer gives
little assurance that other inputs or integer conversions are correct.
Evaluate this as a separate general speed trial and publish how the result
changes when the two largest gains are held at zero.

## 5. Defer a stand-alone change to `calloc`

The [current zeroing loop](../src/uc80/lib/lc/lc_calloc.mac) costs 49
cycles per byte on its repeating path. A seeded `LDIR` as in
[`memset`](../src/uc80/lib/lc/lc_memset.mac) costs 21 per repeated byte.
Across the 25 programs linking `calloc`, crediting 28 cycles per executed
zero store with all other costs fixed gives **0.41% across 500 programs**.
This model ignores setup and tail differences. Seven programs would save
at least 5%, but the change would be to one general runtime routine.
It looks unlikely to clear the general 1% rule on its own.

## How to check that a change generalizes

- Before coding, record the scope, preset, eligibility, cost model and
  control. Keep the [previous unsuccessful trials](corpus_trials.md)
  visible. Revisit them only with a new reason to expect a broader effect.
- Use program semantics and Z80 costs in the compiler. Keep profiles
  diagnostic. Reject triggers based on names, source text, test data,
  expected answers, benchmark markers or driver structure.
- Run [all project checks](../AGENTS.md) and compare each change alone
  with `python3 bench/corpus.py --check --disable NAME`. Run all 501
  inputs in both presets. Include all 500 correct pairs, even ties,
  slowdowns and the 12 without a passing peer. Keep the known V7 `exp`
  discrepancy visible. Report both cycles and linked bytes.
- Apply the [existing rules](optimization_policy.md) separately for each
  enabled preset. General changes need **at least 1%** geometric mean
  reduction. Specialized changes need **at least 5% each on three
  independent non-benchmark implementations**. Allow zero correctness
  regressions. Keep the classification fixed.
- Show results by source family, then omit each family in turn as a
  diagnostic. Flag gains concentrated in one driver or implementation.
  Keep the full-suite denominator for the official decision.
- All 500 programs have already been examined. For a fresh check, freeze
  the candidate and selection criteria before drawing additional programs
  from at least three unrelated projects. Verify reference results on
  independent inputs, record source hashes and publish every outcome.
  Add admitted cases to future runs. If the rule changes after inspection,
  draw a fresh sample for the next independent check.

## Reading the measurements

The [profile archive](../bench/results/corpus_speed_profiles.csv.gz)
contains 500 correct uc80 runs and 488 fastest correct peer runs. A tie
between peers uses the first in [comparison order](../bench/corpus_peers.py).
The [instruction profiler](../bench/early_profile.py) reproduced each
output and total cycle count with a 90-second wall-clock allowance for
instrumentation. Binary hashes match the [original builds](../bench/results/corpus_peers.csv.gz).
`outcome` is uc80's speed result on both rows. The five disjoint cycle
columns sum to `cycles`. `math_vm` is a subset. `common_driver` records
whether the size source defines `static void show_word(uint16_t v)`.
`calloc_stores` counts executions of `LD (HL),0` at `_CALLOC + 76` in
these uc80 binaries, checked against the linked instruction bytes.

To reproduce the first table, group by `name`, then add `indexed`,
`direct` and `stack` for each compiler. Count a loss when ten times
the difference between those sums (uc80 minus peer) exceeds uc80's
total cycles. For the zeroing estimate take the geometric mean of
`1 − 28 × calloc_stores / cycles` over all uc80 rows and subtract it
from one.
