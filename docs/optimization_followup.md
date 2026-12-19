# Testing the next general optimizations

[Plan and hypotheses](optimization_plan.md) · [Retention policy](optimization_policy.md) · [Inventory](corpus.md)

This report records the speed-only introduction of direct-call evaluation.
The [next study](optimization_next.md) tests it for size and measures three
additional speed experiments.

## Scope fixed before the trials

Start from `f594e4d`. Each experiment is independent. Use the same compiler
with that experiment alone disabled as the control. All four changes are
**general**. Require at least a 1% reduction in the geometric mean of
cycles for speed or linked bytes for size across all correct pairs,
including losses and ties. Reject any new incorrect result. The shared
`calloc` change remains deferred.

| Trial | Preset | Eligibility and cost |
|---|---|---|
| Register reuse | Speed | Keep non-escaping locals in registers over part of a function. Require valid register contents on every incoming path and charge for every added load, copy and save. |
| Typed arithmetic | Speed | Reduce constant integer arithmetic involving casts and type sizes with the target's widths and conversions. Require a known result without side effects. |
| High bytes | Size | Eliminate upper-byte work only when the discarded bits and flag effects are unobservable. Require a shorter sequence. |
| Pure calls | Speed | Evaluate direct calls with proven integer inputs, including bounded reads from known arrays. Require all observable effects to be preserved. Limit interpretation to 16,384 expressions, eight call levels and 1,024 array elements per evaluation. |

Inspect the results by family and with the two largest improvements
neutralized. Check for shared code, especially common drivers. Keep
program names, input data, profiles and expected answers out of the
compiler. After freezing the rules, sample additional independent C
implementations from at least three other projects. Choose small
self-contained functions with portable inputs and check their results
against native executions. Track these separately from the original 500.

## Decision

**Keep bounded evaluation of direct calls in the speed preset.** Against
`--no-call-eval` it saved **3.900% of cycles** and **1.742% of linked
bytes** across 500 correct pairs. Twenty programs improved and 480 were
unchanged. All size-preset binaries were identical. The other three trials
missed their thresholds and remain outside the compiler.

[Every changed executable and family breakdown](general_results.md) · [All 3,507 build records](../bench/results/general_trials.csv.gz)

| Trial | Preset | Better | Worse | Cycles saved | Image saved | Decision |
|---|---|---:|---:|---:|---:|---|
| Register reuse | Speed | 4 | 0 | 0.00127% | −0.00069% | Reject |
| Typed arithmetic | Speed | 2 | 0 | 0.56633% | 0.25344% | Reject |
| High bytes | Size | 91 | 20 | 0.00102% | 0.00395% | Reject |
| Direct calls | Speed | 20 | 0 | 3.89964% | 1.74182% | Keep |

All 501 inputs ran under both presets with evaluation enabled and
disabled. Each experimental pass also ran on all 501 inputs in its intended
preset against that same disabled control. The control matched the
[previous uc80 builds](corpus_peers.md). The known V7 `exp` output difference
was the only exclusion. Twelve programs without a passing peer still
counted. Reusing the five peers' measurements for these unchanged sources,
uc80's speed record goes from 383 wins and 105 losses to **394 wins and
94 losses**. Size stays at **375 wins and 113 losses**.

### What the gains mean

All 20 speed wins over the control are in TheAlgorithms/C. That family
improved by 13.605%. Removing it leaves **zero gain**. Replacing the two
largest improvements with ties still leaves **3.050%** across the suite.
Neither of the two extreme peer gaps identified in the plan changed.

The gain applies to calculations whose inputs are fixed when compiling.
Code that reads a stream or waits for a sensor still has to do that work
at runtime. This distinction matters when interpreting a benchmark
compiled with a constant example input.

The [implementation](https://github.com/avwohl/uc_core/blob/main/src/uc_core/call_eval.py) uses the existing
[integer loop evaluator](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_eval.py). It follows the initial
declarations and a first statement in a caller. Each direct callee gets
a private frame. Its integer locals may change, including in loops or
branches, but array arguments are immutable and every index is checked.
The evaluator can return early from nested loops. A successful call
becomes a literal with the declared result's rank and signedness.

Unknown or escaping inputs, observable writes, volatile reads, unsafe
arithmetic, recursion and exhausted budgets leave the call in place.
The pass does not inspect a file path, program identity, output function,
recorded answer, input hash or profile. The control disables this step
alone. See the [option restrictions](compiler_options.md#optimize-for-speed)
and [positive and negative tests](../tests/test_call_eval.py).

### Why the other trials stopped

- **Register reuse.** Matching instruction traces to the assembler listings
  on 105 speed losses put an average of 6.16% of cycles in loads from
  automatic storage and 5.03% in IX frame loads. Much of that cost
  remains even after allocation. The [prototype](../bench/experiments/regions.py)
  looked for an unused byte register or pair throughout a loop, charged
  for entry loads and exit stores and allowed early exits for read-only
  values. Only five binaries changed. The next question is whether
  splitting a live range at a call can free a register profitably.
- **Typed arithmetic.** The [prototype](../bench/experiments/typed.py)
  resolved casts and type sizes before integer folding. `strchrnul` and
  `strchr` ran 79.04% and 72.11% faster, but they share a library
  implementation. `strcspn` shrank without getting faster. These gains
  do not qualify the general change.
- **High bytes.** All 92 size losses using the common word-output routine
  included 68 bytes in its body, a median of 11.7% of the linked image.
  The [trial](../bench/experiments/upper.py) shortened immediate pair loads
  with only one live byte and removed high shifts when a mask discarded
  their contribution. Even locally shorter sequences could change which
  code was shared elsewhere in the image. Twenty whole images grew.

## Independent checks

After freezing the candidate, the [additional runner](../bench/check_call_eval.py)
extracted six functions from five projects outside the original inventory.
The original files stay in the ignored source cache. The runner verifies
SHA-256 digests before extracting the functions, removes declaration
macros and spells the Vorbis 32-bit input type as unsigned long on CP/M.
Release references identify this historical comparison. Refresh them with
reviewed source hashes for future samples.

The table gives whole-program speed cycles **disabled → enabled**.
Every fixed example also ran with a different argument and with a volatile
first argument. Native execution and all 72 CP/M builds matched the expected
outputs. All volatile pairs and all size-preset pairs were byte-identical.

| Upstream function | First input | Changed input | Volatile input |
|---|---:|---:|---:|
| [libjpeg-turbo](https://github.com/libjpeg-turbo/libjpeg-turbo/blob/3.2.1/src/jutils.c) `jdiv_round_up` | 1,649 → 435 | 1,649 → 435 | 1,721 → 1,721 |
| libjpeg-turbo `jround_up` | 2,317 → 435 | 1,943 → 435 | 2,399 → 2,399 |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg/blob/n9.1/libavutil/common.h) `av_clip_c` | 509 → 435 | 514 → 435 | 595 → 595 |
| [Vorbis](https://github.com/xiph/vorbis/blob/v1.3.7/lib/sharedbook.c) `ov_ilog` | 2,067 → 435 | 826 → 435 | 2,139 → 2,139 |
| [SQLite](https://github.com/sqlite/sqlite/blob/version-3.55.0/src/util.c) `sqlite3AbsInt32` | 519 → 519 | 481 → 435 | 551 → 551 |
| [Ogg self-test](https://github.com/xiph/ogg/blob/v1.3.6/src/bitwise.c) `ilog` | 1,271 → 435 | 839 → 435 | 1,303 → 1,303 |

Nine of ten fixed application cases improved. The negative SQLite case
reaches a cast involving a 32-bit constant, where interpretation stops.
The Ogg self-test is diagnostic only. The [extra results](../bench/results/call_eval.csv)
test scalar evaluation on deliberately small extracts. They do not
measure whole applications or independently establish an average for
array-heavy code. These examples now run in CI and stay outside the
500-program score. Choose fresh projects if the rule is retuned.

## Does the output driver explain the improvement?

The [driver check](../bench/check_general_drivers.py) replaces the inline
definition of the common word-output routine with an external declaration.
A separate object emits all four digits in a loop. It sees the entire word.
The calling program cannot inspect or fold the output implementation.
The same object is linked to both sides of each comparison.

We reran every changed program using this driver in the direct-call and
high-byte experiments. All [226 builds](../bench/results/general_drivers.csv)
matched the original reference outputs. Of the 20 speed pairs **all 20
still improved**, saving 41.77% across that subset. Of 93 size pairs, 75
shrank, 15 grew and three tied, saving 0.0165% across that subset.
These are checks on selected programs. They do not change the official
full-suite measurements.

## Reproduce the measurements

The [compiler change](https://github.com/avwohl/uc80/commit/18980d9)
affects speed only. The archived trials are tied to this revision and
the [source inventory](corpus.md). The first command validates and
recomputes the tables offline. The remaining commands require the
[CP/M toolchain](early_unix.md) and source caches or network access.
The last command selects the affected pairs from the archived study.

```sh
python3 bench/general_trials.py --saved
python3 bench/corpus.py --check --disable call-eval
python3 bench/general_trials.py --check
python3 bench/check_call_eval.py
python3 bench/check_general_drivers.py
```

The trial runner installs each rejected experiment only in a temporary
compiler package. It does not add a switch to the shipping compiler for
those experiments. When reviewing a new optimization, compare with the
current compiler and include any new programs in the full run.
