# Which optimizations may uc80 keep?

Updated 22 December 2026 after the [CRC table review](crc_tables.md).
See the [adoption review](adoption.md) for the other defaults. The earlier
[release audit](early_unix/retention.md) and [preset review](speed_review.md)
use the rules in effect at the time.

Apply the rules to each pass and each preset. Measure cycles for speed
and linked image bytes for size. Include all ties and losses.

| Condition | Decision |
|---|---|
| Incorrect result or a shortcut that recognizes a benchmark | Always reject. |
| Established, published general method | Cite the method. Verify the implementation and record both 1% tests separately. |
| Three independent applications each save at least 5% | A documented source review can qualify a specialized pass separately. |
| Other passes | Require a positive geometric mean reduction across the full program suite. If the benchmark advantage is large, also require improvements in at least 1% of the programs. |

Decide separately whether to enable a specialized pass by default.
When only the application examples qualify it and the benchmark advantage
is large, offer it as a public option. Leave it off in the standard
presets for every program. Report standard and optional measurements
separately. The [CRC table comparison](crc_tables.md) applies this rule
to the lookup and to register allocation after the lookup.

A **large benchmark advantage** occurs when either of these reductions
exceeds the reduction on the full program suite.

- The geometric mean reduction on the 13 scored Z80 Bench programs is at least 1%.
- The reduction on any one of those 13 programs is at least 5%.

The four extended workloads and the C probes check correctness only.
Use linked bytes for both suites. A tie between the benchmark gain
and the suite gain does not trigger the additional test.

**Reach** counts strict improvements. Ten wins among 1,000 pairs meet
the test. Measure the 1% geometric mean threshold as well. It gives
the scale of the gain, but it does not decide admission. A positive
mean can hide large individual losses. Inspect those programs and
the source of the wins before you enable a pass.

For a published method, explain how the implementation applies the
method. For example, [LLVM describes loop-invariant code motion](https://llvm.org/docs/Passes.html#licm-loop-invariant-code-motion).
The compiler must still prove that it can move an operation safely.
See the [review of published methods](speed_review.md) for examples.

## Checking the audited presets

Run `python3 bench/check_presets.py --check` to measure the
[active controls](../bench/retention.py). Each comparison uses a
private compiler copy. The same copy runs the program suite and
Z80 Bench. Add `-o bench/_work/presets.csv.gz` to save both sets of
measurements. Keep the adjacent `.z80.csv.gz` file with the archive.
The checker verifies the archive checksum and the full inventory
when you use `--saved bench/_work/presets.csv.gz`.

Run `python3 bench/check_presets.py --saved` without a path to verify
the historical preset audit under its original rules. Add new defaults
and their presets to `LIVE_SPECS`. This also updates `LIVE_CONTROLS`. Source review
must check for missing controls and benchmark shortcuts.

## What counts as benchmark-specific?

Judge the decision the compiler makes. A benchmark can expose a missed
optimization, inspire its implementation and appear in a comment or a
regression test. None of that disqualifies the change. A narrow pattern
can implement a valid operation yet still lack evidence of useful coverage.

For example, evaluating a side-effect-free call from its known arguments
can legitimately eliminate all the work in a fixed-input test. Substituting
a stored answer selected by the fixture is a shortcut. Change the input
so the expected result changes, then supply both inputs to one executable
at runtime. Report where the savings persist. For a source pattern, try
renaming, equivalent expressions and nearby cases with different results.
Measure how much each rewrite costs and which decision accounts for it.
Keep those diagnostics separate from the scored programs.

The [Z80 Bench review](benchmark_behavior.md) applies these checks to
the CRC, byte reduction, array store and call evaluation examples.

## How to review a change

1. State the optimization, intended scope and preset **before** measuring.
   General changes apply broadly, for example to inlining, register use
   or an arithmetic runtime routine. Record a published general method
   and its source separately. Specialized changes recognize a
   particular operation or idiom, for example a CRC recurrence or a
   forward copy. Keep this classification fixed when reading results.
2. Review what triggers it. Reject decisions keyed to a benchmark name,
   file, timing marker, fixture, known answer or an exact source sequence
   that substitutes an implementation for a particular test. An idiom
   needs a semantic explanation, tests of variants and tests of similar
   cases that must keep their original behavior. Renaming functions or
   changing unrelated statements must not decide eligibility.
3. Build and run every program with the optimization on and off. Keep
   the compiler revision, other options, libraries, tools, source, data
   and measurement boundaries fixed. Disable just that decision. Never
   substitute a whole preset, an older release or a different compiler
   for the disabled build. Report interactions, including fallback
   optimizations that take over.
4. Compare **cycles** for the speed preset and **image bytes** for the
   size preset. Evaluate the presets separately wherever a rule applies.
   Report both quantities to expose tradeoffs. Do not combine a speed
   result from one program with a size result from another.
5. Run the [project checks](../AGENTS.md) as well. Check runtime output,
   compile and link failures, memory fit, timeouts and any other observed
   regressions. A new failure blocks acceptance. A broken control makes
   the comparison inconclusive. A green numeric result alone cannot
   establish correctness or independence.
6. Record the input provenance, control, complete results and conclusion
   in Markdown. Flag anything that remains unverified. Keep the
   development benchmark results separate. A win against a peer is never
   an admission requirement.

## Counting programs and gains

The [full CP/M suite](corpus.md) includes 139 historical Unix inputs
and 862 modern C programs. Run `python3 bench/corpus.py --check --disable NAME`
for a paired comparison using a single `--no-NAME` switch. The expanded
suite currently gives 1,000 correct pairs per preset. Split out the original
500 and the 500 additions for interpretation. Apply the general threshold
to all pairs together, including unchanged and slower cases. Report
this result separately for published general methods. Keep all
admitted programs in the comparison when removing a failed optimization
and rechecking the remaining defaults. Historical reports
retain their original denominators and do not qualify new changes.
Always run the complete inventory, including programs on which another
compiler failed. The intersection of successful builds is only for
comparisons between compilers. It covered 111 programs in the release
study and 112 in the [six-compiler rerun](peer_gaps.md).
Include additions to the suite in future runs.

For each correctly executing pair divide the enabled measurement by
the disabled measurement. The percentage reduction is
`100 × (1 − geometric_mean(enabled / disabled))`. Give each program
one vote. Include ties and slowdowns. Test the inclusive 1% boundary
using the original integers, before rounding. A known incorrect result
is never timed or credited. The identical recorded V7 `exp`
mismatch leaves 138 correct pairs in the Unix subset. Report the denominator
and the missing measurement explicitly. A different failure must not
silently shrink the comparison.

For runtime code, also report the bytes in the routine, the cost of any
helpers it pulls in, how many programs link it, and the effect on those
programs. See the [floating-point multiply example](early_unix/multiply.md).
These measurements explain the full-suite result. They do not replace it.

For a specialized rule count a program when
`100 × enabled <= 95 × disabled`. Check independence by inspecting the
original implementations and their provenance. Multiple fixtures, forks,
ports, extracted copies of the same algorithm, or repeated runs of a
single implementation count at most once. Additional independent
applications can demonstrate a specialized benefit. Keep them separate
from the general-purpose average. The [ModbusMaster driver](../bench/check_modbus.py)
exercises one library implementation, so it can provide at most one
example. Z80 Bench, other development benchmarks and synthetic regression
tests cannot supply those three examples.

The [integer loop review](loop_ir.md) records three independent examples
from Sensirion, Betaflight and Teensy. Every fresh audit also runs an
STM32 bootloader that repeats the Betaflight CRC16 algorithm. The review
counts that algorithm once. Run `python3 bench/check_loop_ir.py` to
compare the application extracts and equivalent ModbusMaster variants
in both presets.

The [peer comparison](peer_improvements.md) reviews three additional
optimizations. It counts only one BSD libc driver toward the three
independent examples of byte transfers. The fixed and volatile inputs
in `bench/check_loop_eval.py` are two experiments on the same program.
Only the original driver enters the full-suite calculation.

## Checking a new decision

Use the [test setup](early_unix.md#test-every-program) and the compiler
from this checkout. The scripts use Python 3.11 or later, the local uc80
library build, um80, ul80 and z88dk-ticks. Run `uc80 --build-libs` after
an editable install if the library files are missing.

Give each new optimization its own `--no-NAME` switch. Record the scope
and preset before measuring. Use the [expanded runner](../bench/corpus.py)
with that switch, for example

```sh
python3 bench/corpus.py --check --disable scan-loops -o bench/_work/search.csv.gz
python3 bench/corpus.py --saved bench/_work/search.csv.gz --disable scan-loops
```

The runner checks coverage, output, memory and both metrics in both
presets. Check both the mean and the fraction of programs that
improve. Use the full preset check for the Z80 comparison. For a
specialized result with three qualifying candidates, record the
independence review and list the distinct implementations in
`INDEPENDENT` in [the checker](../bench/retention_report.py). Only
qualifying programs in that list enter the reviewed count. Check the
scope, trigger, test results and [project checks](../AGENTS.md) as well.
The [byte-search trial](corpus_trials.md) illustrates the independence
review for a specialized change. The [literal output trial](address_optimization.md)
shows how to report a general improvement when many programs share
a driver. Report the common code and its contribution to the score.

## Reproducing earlier Unix studies

The commands below use the historical Unix inventory and supplemental
checks. The report applies the previous thresholds. Use it to compare
results with the old reports. For a decision about a current preset,
run `python3 bench/check_presets.py --check` on the full inventory.

```sh
python3 bench/retention.py -j 6
python3 bench/retention_report.py --check
```

The first command builds an enabled reference and each control in an
isolated copy of the Python compiler. It verifies which compiler was
loaded. Source archives and build products remain under
`bench/_work/early/`. The second checks full input coverage, source and
output hashes, and paired measurements. It rejects incomplete runs and
local results older than the compiler sources or libraries. Rerun both
sides after changing tools or control definitions. It exits unsuccessfully if any
selected result falls short, needs independence review or is invalid.
To check one current default on the Unix inventory, run both commands below.

```sh
python3 bench/retention.py on byte-transfer
python3 bench/retention_report.py --check byte-transfer
```

The [older controls](../bench/retention.py) use a unique source edit
that disables just one optimization.

To inspect the recorded 0.10.4 audit offline run
`python3 bench/retention_report.py --saved --check`. A failing exit
status is expected when the report shows unmet criteria. To check the
subsequent loop optimization separately, run
`python3 bench/retention_report.py --saved --check loop-ir`.

For a new comparison, use the [CRC table commands](crc_tables.md#repeat-the-comparison).
For a full audit, `python3 bench/retention_report.py --write` writes
`docs/early_unix/retention_current.md` and
`bench/results/retention_current.csv.gz`. This preserves the historical
release comparison. Review the source revision and tool versions before
you publish another snapshot.

For the [three decisions from the peer comparison](early_unix/peer_improvements.md),
the following command checks the recorded pairs offline.

```sh
python3 bench/retention_report.py --saved --check loop-eval byte-transfer small-printf
```

For fresh measurements run `python3 bench/retention.py on loop-eval byte-transfer small-printf`
and omit `--saved` from the check. Adding `--write` records all three
controls together and regenerates their Markdown tables.

For the [six-compiler follow-up](early_unix/peer_passes.md), check its
separate snapshot with the following command.

```sh
python3 bench/retention_report.py --saved --check resident-loops known-args native-math
```

The [experimental results](peer_passes.md#experiments-and-controls)
also show why 23 programs using the same input routine count as just
one example for a specialized byte optimization.
