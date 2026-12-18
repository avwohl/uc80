# Loop addresses and linked output cost

**Update for the expanded suite.** The [1,000-program review](retention_1000.md)
makes byte extraction opt-in and keeps short literal output replacement
in size mode only. The results below describe the earlier 500-program study.

[Full results](address_results.md) · [Measurements](../bench/results/address_trials.csv.gz) · [Inventory](corpus.md)

The [next trial](region_allocation.md) measures what happens when the
compiler assigns registers before choosing instructions for a loop.

**Keep literal output in both presets.** It cut the geometric mean of
image bytes by 5.336% in size mode and cycles by 1.078% in speed mode.
All 310 changed programs use the same line-ending code. The figures
measure the effect on the whole CP/M program, including its output
driver. They provide no evidence of faster algorithms in those libraries.

| General optimization | Preset | Wins | Ties | Losses | Cycles saved | Bytes saved | Decision |
|---|---|---:|---:|---:|---:|---:|---|
| Hoist row addresses | Speed | 3 | 497 | 0 | 0.346% | 0.010% | Experiment only |
| Strength reduction | Speed | 4 | 496 | 0 | 0.380% | −0.011% | Experiment only |
| Literal output | Size | 309 | 191 | 0 | 0.946% | 5.336% | Keep |
| Literal output | Speed | 310 | 190 | 0 | 1.078% | 4.753% | Keep |

Across 488 programs with a passing competitor in the
[archived comparison](corpus_peers.md), size wins rose from 393 to
422, with one tie and 65 losses. Speed wins rose from 394 to 395, with
93 losses. Twelve programs had no passing peer. Only uc80 was rebuilt.

The archive covers 3,006 builds across 501 programs. Three thousand
outputs matched. The six runs of V7 `exp` produced the same known
mismatch and received no score. The 1,002 builds with literal output
disabled exactly reproduce the [previous compiler](runtime_results.md),
including executable hashes. Even after replacing the two largest
improvements with ties, literal output saves 1.032% of speed cycles
and 5.206% of size bytes.

## Criteria set before measurement

The three trials below are general optimizations. Apply the
[1% rule](optimization_policy.md) separately to each candidate and preset.
Use the full set of valid pairs including ties and losses. Check behavior
on every input. Keep the previous optimizations fixed during each comparison.

1. **Row addresses, speed.** Compute loop-invariant subarray addresses
   once, including when the compiler must use a saved array extent.
   Leave user-requested optimization exclusions in force.
2. **Strength reduction, speed.** Replace repeated multiplication of a
   changing induction variable by an invariant stride with addition.
   Include update and storage overhead in the measurement.
3. **Output calls, size and speed.** Select an equivalent implementation
   of constant output using the cost of the code and data that would
   remain linked. Check how much of the result comes from shared drivers.

## What changed in the compiler trials

**Row hoisting.** uc80 normally puts functions that declare variable-length
arrays on its optimization exclusion list. The [private compiler](../bench/experiments/addresses.py)
separates that automatic exclusion from explicit requests. A small pass
can then use the saved row extent without enabling other optimizations in
that function. It computes a pointer for each distinct invariant row in
a loop. The subscript can be a stable local, optionally adjusted by a
constant. Every load and store remains at its original site. Even a
zero-trip loop does no speculative element access.

Unique paths fell from 89,788 to 44,134 cycles, paths with obstacles
from 19,804 to 15,171 and knapsack from 33,613,508 to 15,803,518. The
other 497 scored programs tied. Those three gains yield only 0.346%
over the suite. The classification stays general even though all three
gains exceed 5%.

**Strength reduction.** The [second variant](../bench/experiments/address_pass.py)
recognizes both explicit products in subscripts and implicit row
multiplication in a two-dimensional variable-length array. It handles
nonzero starts, descending loops and constant offsets. It carries an
unsigned target word across iterations and converts to a pointer only
at a use. A final update therefore cannot create an out-of-bounds
pointer. The update stays in the loop's update expression so a
`continue` also runs it. Changing, address-taken or volatile induction
variables and strides prevent the rewrite. The original counter stays
available. Its register and update costs count in the results.

The four improvements were unique paths (89,788 to 40,401 cycles),
paths with obstacles (19,804 to 14,127), diamond (323,744 to 308,173)
and knapsack (33,613,508 to 16,386,383). Storing and updating extra
words grew three of those images, by 45, 30 and 7 bytes. Knapsack
shrank by 90 bytes. Neither loop pass ships in uc80.

**Output selection.** The [library call planner](../src/uc80/literal_output.py)
runs after the existing `printf` simplification. It prices ordinary
ASCII literals including concatenated strings, punctuation and newline
characters. A `puts` call includes a final newline. A `cputs` call
doesn't. The plan considers whole expression statements only. Used
results, dynamic arguments, embedded NULs, user functions, opaque
assembly and local function pointers keep their original behavior.
The compiler checks the binding in scope again at emission. This
requires a whole-program CP/M build with the standard runtime and
startup. Use `--no-literal-output` to disable this decision alone.

The cost model uses assembled Z80 code sizes. A string call costs
eight bytes for the load, push, call and pop. Each immediate character
costs five bytes for `ld e,n` and a call. An expansion that grows the
call site can spend the 28 bytes of `__puts_s` or the 30 bytes of
`_cputs` only if the sum of the extra bytes stays below the helper's
size and every reference is replaceable. Otherwise only calls that
shrink on their own qualify. For example, `puts("OK")` needs 15 bytes
of character calls. Eliminating the last string helper more than pays
for the seven extra bytes, but keeping the helper for a dynamic string
would leave a net cost.

Both string routines already require `__conout` (47 code bytes). The
compiler can use that entry directly. When it has already emitted a
reference to `__putchar_v` (40 bytes), it reuses that entry instead.
Both accept a character in E and share CR/LF state. The estimate takes
no credit for discarding a pooled literal or eliminating `__conout`.
The final measurements include those savings, register allocation,
inlining, outlining and any alignment changes.

In the first speed trial, treating direct console calls as reading
every register caused spills in two loops that had previously used
registers. The compiler now records E as the sole input when lowering
literal output. It still assumes the call may overwrite all registers.
The reported comparison uses fresh builds with that correction.

## Where the output savings came from

In both presets the linker maps show 351 programs originally linked
`__puts_s`, falling to 63. Of the 288 that dropped it, 275 also dropped
`__conout` and 13 still needed that entry. Another 22 retained
`__puts_s` for other calls. The number linking `__putchar_v` held at
308. The number linking `__conout` fell from 491 to 216. No scored
program linked `_cputs`. In size mode 269 images shrank by 79 bytes
each. One changed program, `lib-strtok`, ran faster at the same size.

The four affected source families share a final `puts("")` in their
drivers. Within these 310 programs, size builds shrank by 8.465% and
speed builds used 1.733% fewer cycles. Across the remaining 190
correct Unix and Exercism programs every binary was identical. Counting
the shared driver as one example would provide just one observation.
These 310 programs cannot demonstrate independent implementations of
an output idiom. This is why the [additional checks](#checks-outside-the-scoring-set)
use upstream programs that print their own nonempty strings.

## Checks outside the scoring set

The [external check](../bench/check_literal_output.py) fetches
[these C sources and expected outputs](https://github.com/c-testsuite/c-testsuite/tree/5c7275656d751de0e68b2d340a95b5681858ed07/tests/single-exec)
at the recorded historical revision and verifies their hashes. The four
programs have their own `main` functions. They exercise a function
printing a short message, a switch printing different lines, and two
programs with a mixture of literal and formatted output. All 16 builds
matched the upstream answers. These cases support the implementation
check and contribute zero votes to the 500-program result.

| C test | Preset | Cycles off | Cycles on | Bytes off | Bytes on |
| --- | --- | ---: | ---: | ---: | ---: |
| ct-00190 | speed | 968 | 749 | 120 | 96 |
| ct-00190 | size | 968 | 749 | 120 | 96 |
| ct-00193 | speed | 3248 | 2455 | 189 | 167 |
| ct-00193 | size | 3248 | 2455 | 189 | 167 |
| ct-00196 | speed | 28309 | 28309 | 508 | 508 |
| ct-00196 | size | 28309 | 28309 | 508 | 508 |
| ct-00199 | speed | 18263 | 18263 | 360 | 360 |
| ct-00199 | size | 18263 | 18263 | 360 | 360 |

## Reproducing the comparisons

See [setup and source recipes](early_unix.md) for the tools and the
[previous optimization study](optimization_next.md) for the baseline.
The following commands check the archive, rebuild the three trials
separately, and run the four additional C tests.

```sh
python3 bench/address_trials.py --saved --markdown /tmp/address_results.md
python3 bench/address_trials.py --check -j 6 --markdown /tmp/address_fresh.md
python3 bench/check_literal_output.py
```

For just the production comparison, run
`python3 bench/corpus.py --check --disable literal-output`. Each
[experimental compiler](../bench/experiments/addresses.py) is installed
in a private directory and uses the same libraries as its control.
Both loop variants run with literal output disabled.
