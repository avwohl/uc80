# Size and runtime optimization trials

[Per-program results](runtime_results.md) · [Retention policy](optimization_policy.md) · [Inventory](corpus.md)

The [following study](address_optimization.md) measures loop address changes
and short literal output. The results below isolate the earlier changes.

**Keep bounded direct-call evaluation for size.** The linked image
shrank by **1.616%** across the 500 correct pairs. Twenty images shrank,
480 tied and none grew. The same size builds used **4.036% fewer cycles**.
The speed preset retains its earlier behavior. Each of its three new
experiments falls short of the 1% threshold and remains outside uc80.

| Change | Preset | Wins | Ties | Losses | Cycles saved | Bytes saved |
|---|---|---:|---:|---:|---:|---:|
| Direct-call evaluation | Size | 20 | 480 | 0 | 4.03630% | 1.61634% |
| Direct-call evaluation, recheck | Speed | 20 | 480 | 0 | 3.89964% | 1.74182% |
| Reloads | Speed | 104 | 393 | 3 | 0.10550% | 0.09645% |
| Split lifetimes | Speed | 24 | 475 | 1 | 0.01524% | 0.01675% |
| Bounds | Speed | 0 | 500 | 0 | 0% | 0% |

The [3,507 builds](../bench/results/runtime_trials.csv.gz) cover 501
programs for each build configuration. The same historical V7 `exp`
mismatch occurred seven times and received no score. All other outputs
matched. Current speed builds and size builds with call evaluation
disabled reproduce the [prior study](optimization_followup.md) exactly.

Against the best correct result among the [five archived peers](corpus_peers.md),
size wins rose from 375 to **393 of 488**, with 95 losses. Speed stayed
at **394 wins and 94 losses**. Neither preset had ties. Twelve additional
programs lacked a correct peer and one failed on uc80. The peers were
not rerun.

## How broadly did size improve?

All 20 gains were in TheAlgorithms/C. The other five families had zero
change. Replacing the two largest gains with ties still gives **1.278%**
across 500 programs. This benefit depends on calls with known inputs
where the compiler can often remove a whole function.

We [compiled the output routine separately](../bench/check_general_drivers.py)
for those 20 programs. The driver consumes the whole result and is opaque
to uc80. All [40 executions](../bench/results/size_drivers.csv) were correct.
All 20 programs still shrank, by a geometric mean of 33.06% within that
selected group. In a separate mixed-caller check the fixed call to an
integer cube folded, the call on a volatile argument kept the callee
linked, and the image went from 403 to 400 bytes. Only the full
500-program comparison determines retention.

## Criteria set before the trials

All four changes are general optimizations. For size, test bounded direct
call evaluation alone with ordinary loop evaluation still off. For speed,
test three independent changes against the shipping speed preset.

1. Forward local values across branches when all incoming paths agree.
2. Split local register lifetimes at calls and temporary register conflicts.
3. Narrow integer arithmetic where branch conditions prove the result fits.

Require at least a 1% geometric mean reduction in linked bytes for size
or cycles for speed across the full valid corpus, with zero new errors.
Use exact thresholds, retain ties and regressions, and record all exclusions.
Keep unfamiliar application sources and runtime inputs separate from the
decision. Freeze the transformations before checking them on new sources.

## What each comparison changes

The starting point is [85f364b](https://github.com/avwohl/uc80/tree/85f364b).
The size experiment reuses the [existing interpreter](optimization_followup.md)
with its original restrictions and work limits. It changes only the preset
gate in [main.py](../src/uc80/main.py). It leaves ordinary loop evaluation
in speed mode. A whole-program build with an embedded runtime is required
for the size preset. Compare with `--no-call-eval` to keep everything
else, including ordinary speed-mode loop evaluation, fixed.

For speed, keep call evaluation enabled on both sides and install each
experiment alone in a temporary compiler package. None of these trials
takes profiles, file names, input values or answers as configuration.

- **Reloads.** Track which register bytes hold each private local across
  control flow. Intersect the facts at joins and discard them on calls.
  Forward a value only when all routes agree. A backward analysis drops
  full stores whose value cannot reach a read before the next write or exit.
- **Split lifetimes.** Borrow a register for part of a basic block, up to
  a call, label, branch or conflicting use. Charge for entry, copies and
  any writeback needed by a successor. Select disjoint intervals that
  reduce estimated T-states. This also applies inside loops where a
  register is busy during part of each iteration.
- **Bounds.** Use guards, early returns, loop conditions and integer types
  to prove nonnegative operand and result ranges. Only narrow a 32-bit
  calculation when a 16-bit unsigned operation preserves its result.
  Restore the original type. For example, `a < 60000UL` on an unsigned
  long can make `a / 17UL` a word division in the true arm. The other
  arm can still need the long division helper.

The [installation code](../bench/experiments/runtime.py) loads
[local storage](../bench/experiments/locals_trial.py) or
[range analysis](../bench/experiments/bounds.py) only for these experiments.

## Independent sources

After freezing all four changes, select four additional projects with
self-contained integer operations. The [runner](../bench/check_call_eval.py)
downloads digest-checked historical snapshots into the ignored work
directory. The fixed revisions reproduce these measurements. To refresh,
review the new upstream functions, update paths and SHA-256 values, and
rerun both the native and CP/M checks. Use fresh projects after retuning.

The table gives linked size in bytes with call evaluation off and on.
The two fixed inputs use separate builds. Each runtime pair reads a byte
from standard input to select between the same two values. The two runs
must produce distinct expected results with identical binary hashes.

| Upstream code | Adaptation | First fixed input | Second fixed input |
|---|---|---:|---:|
| [FreeType `FT_MSB`](https://github.com/freetype/freetype/blob/VER-2-15-0/src/base/ftcalc.c) | Expand integer and export macros | 278 → 85 | 278 → 85 |
| [zlib `compressBound_z`](https://github.com/madler/zlib/blob/v1.4/compress.c) | Expand export and use unsigned long for length | 270 → 270 | 270 → 270 |
| [OpenBSD `abs`](https://github.com/openbsd/src/blob/0d943ef019900239de431dfc98899a9f48f183de/lib/libc/stdlib/abs.c) | Rename to avoid builtins | 99 → 99 | 91 → 91 |
| [GSL `max`](https://github.com/ampl/gsl/blob/cf180cd7fbd06039a577f9c9ff0b428784765ac1/statistics/minmax_source.c) | Instantiate integer template with unsigned int indices | 177 → 177 | 178 → 178 |

FreeType's branch and shift operations are supported. The zlib and
OpenBSD functions have conditional expressions with arms beyond the
interpreter's simple literal or identifier cases. GSL uses an array
parameter and qualified scalars outside its supported signatures. The
unchanged builds count. The [earlier examples](optimization_followup.md)
had nine smaller images in ten fixed application cases. Ogg's self-test
remains diagnostic. On all ten functions the volatile control must be
byte-identical. These checks cover small extracts and cannot establish
typical savings for complete applications.

The [independent runs](../bench/results/call_eval_size.csv) include
152 CP/M builds for the two presets with and without call evaluation.
Sixty more cover the three speed experiments on the four fresh extracts.
Every build agreed with the native output. Only the reload trial changed
code on these extra speed comparisons. GSL's maximum used 48 fewer cycles
with a volatile stride and with each of the two runtime strides.

## Where the speed trials lost cycles

These checks explain the measured losses. No adjustments enter the score.
The reload trial made the following three programs slower.

| Program | Control cycles | Trial cycles | Diagnostic observation |
|---|---:|---:|---|
| `lib-memset` | 14,770 | 15,058 | Shorter return paths shifted the buffer used by the alignment-sensitive loop. Three unused bytes before `_main` restored the original BSS address and 14,770 cycles. |
| `dsp-selection_sort` | 142,773 | 143,013 | A shorter load brought a backward branch into relative range. Restoring the absolute jump returned the count to 142,773. |
| `fgrep` | 521,822 | 522,177 | Restoring the absolute conditional jump gave 521,678 cycles. |

For each diagnostic, first reassemble the unmodified trial and verify the
COM hash. Then reassemble with only the stated layout change, relink with
the same libraries and rerun the output check. These edits were confined
to temporary assembly. A shorter jump can cost more when taken.

The split trial slowed `awk-fields` from 1,461,283 to 1,461,292 cycles.
It traded slot accesses for register copies but also displaced an exchange
with a push and pop. The estimate before the final peephole pass missed
that interaction.

The bounds trial produced the intended narrow divide in a
[focused test](../tests/test_runtime_trials.py) but did not change
any executable on the full suite.

## Other checks

The separate historical check passed 276 of 278 runs with the two
expected V7 `exp` mismatches. Modbus, the independent loop checks and
the constant and volatile loop comparisons passed. The Z80 Bench
snapshot passed all 17 workloads in both presets and all 85 feature
probes. These checks add no votes to the retention calculation.

## Reproduction

Use the [CP/M toolchain](early_unix.md) in the project root.
The first command validates the archived sources, results and comparisons
by digest without downloading test programs. The second measures all
seven builds per program and writes a fresh archive under `bench/_work`.
The third isolates just call evaluation. The last two commands run the
independent inputs and the alternate output driver. The driver selects the
changed size cases from the published archive.

```sh
python3 bench/runtime_trials.py --saved
python3 bench/runtime_trials.py --check
python3 bench/corpus.py --check --disable call-eval
python3 bench/check_call_eval.py --with-trials
python3 bench/check_general_drivers.py --size-calls
```
