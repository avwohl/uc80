# Optimization trials on the expanded CP/M suite

These first five experiments follow the [optimization survey](optimization_survey.md).
Later studies cover [local values and calls](optimization_followup.md),
[call evaluation for size](optimization_next.md) and [addressing and output](address_optimization.md).
See [current scores](corpus_peers.md) for the combined result.

## Classification before running the trials

Use the [retention rules](optimization_policy.md). Run every historical
input and every admitted modern input in both presets. Count ties,
losses and all correct pairs. Keep the original V7 `exp` discrepancy
visible and unscored. A changed error or a failure on another program
invalidates the comparison.

| Order | Scope | Intended preset and rule |
|---|---|---|
| 1 | Allocate the cursor, count and target of a byte search ending on a match to Z80 registers | Specialized, speed. Require 5% each in at least three independent implementations |
| 2 | Carry an array address across iterations instead of scaling a counter each time | General, speed. Require 1% across the suite |
| 3 | Constant and address facts along branches, including unreachable paths | General, size. Require 1% across the suite |
| 4 | Find invariants through a temporary definition and avoid repeating arithmetic | General, speed. Require 1% across the suite |
| 5 | Reuse the remainder already produced by a 32-bit division | Specialized, speed. Require 5% each in at least three independent implementations |

Shared drivers, helper routines and alternate calls to the same
implementation do not establish independence. A pass may only use
properties of the C program and the target machine.

## Decision

[All changed binaries](corpus_changes.md) · [Baseline for each program](corpus_results.md) · [Original priorities](optimization_survey.md#what-to-try-first)

Keep **register allocation for early-exit byte searches** in the speed
preset. Four programs ran faster, none ran slower, and three independent
implementations saved at least 5% each. Across 500 programs the geometric
mean saving was **0.298% in cycles**, at a cost of **0.049% in image
bytes**. The size preset is unchanged. This is a specialized result.
It does not establish a general improvement in register allocation.

### 1. Byte searches

| Implementation | Search | Cycles before | Cycles after | Saved | Extra bytes |
|---|---|---:|---:|---:|---:|
| [V7 `index`](early_unix/builds.md#index) | Forward until a matching byte or NUL | 21,599 | 19,099 | 11.575% | 12 |
| [BSD `memchr`](early_unix/builds.md#memchr) | Forward with a signed bound | 61,249 | 20,289 | 66.875% | 26 |
| [Embedded Artistry `memrchr`](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/memrchr.c) | Backward with an unsigned count | 9,019 | 7,240 | 19.725% | 32 |
| [Embedded Artistry `strrchr`](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strrchr.c) | Calls the same reverse search | 6,059 | 5,784 | 4.539% | 32 |

**Independence review.** The first two use similar callers. The new
instructions occur in different upstream functions with different
termination conditions. In V7 the comparison precedes the NUL test. In
BSD a signed countdown guards a forward pointer increment. The third
is a musl-derived implementation using reverse indexing. Only those
three count. The fourth calls the third and is also below 5%.

The [code generator](../src/uc80/scan.py) checks the loop, types,
side effects and exits. It keeps the pointer in HL, the target byte
in E and a remaining count in BC. A bounded search can use `CPIR` or
`CPDR`. It must check for zero first, because the CPU interprets a
zero count as 65,536 iterations. For an integer target it also checks
the high byte after C promotion. A search for 256 cannot match zero.
The unbounded form keeps the NUL test in the loop. Both paths write
back the C pointer and count as appropriate before a return or break.

The rule needs no names, source file checks, input values or library
substitutions. The [tests](../tests/test_scan_loops.py) cover empty and
multi-page searches, signed and unsigned values, out-of-range targets,
reversed operands, both exits, aliases, volatile access and atomic
qualifiers. The compiler conservatively avoids this rule in a compilation
containing atomic declarations because its legacy types lose that qualifier.

### 2. Strength reduction

The [prototype](../bench/experiments/stride.py) replaced an index
multiplication with a running integer offset, updated alongside the
counter. It needs a zero start, an unchanged stride and a loop without
a second write to the index. A separate integer offset can preserve
wrapping and avoid forming an invalid pointer on a zero-trip loop.

Only `ex-diamond` ran faster, from 323,744 to 308,173 cycles, at a cost
of seven bytes. **0.010%** across the suite falls short. On the
[separate examples](early_unix/optimization_survey.md#equivalent-c-loops)
the runtime-stride case improved from 14,302 to 7,170 cycles, while the
constant-stride case improved from 6,352 to 6,030. Neither enters the
score. More work would need to cover other address forms and eliminate
an otherwise redundant counter.

### 3. Branch facts and dead paths

The [prototype](../bench/experiments/paths.py) tracked scalar constants,
null pointers, addresses and facts shared by callers. It discarded facts
on writes, kept agreements across branch joins and removed proven dead
arms while preserving condition evaluation. This experiment covered
constants and nullness. General interval analysis remains open.

Thirteen images shrank and none grew. `fortune` saved 160 bytes and
`cat` saved 41. The overall saving was **0.093%**. The three apparent
size regressions in the initial run disappeared when all builds used
the same filename for assertions. The result remains below 1%.

### 4. Hoisting through an intermediate assignment

The [prototype](../bench/experiments/invariants.py) followed unique
leading definitions in the loop body. It exposed an expression to the
existing invariant, type and cost checks, leaving the original assignment
in place. This reduced the `dependent` example from 13,831 to 7,030 cycles.
**No scored binary changed.** Guarded hoisting of potentially trapping
operations and more general control-flow analysis remain open.

### 5. Reuse across calls

The [prototype](../bench/experiments/__init__.py) saved the remainder
already computed during a 32-bit division. A private temporary preserves
it across a following call. In `od` this cut cycles from 654,061 to
464,504 (28.982%) and image size from 2,998 to 2,953 bytes. The
[earlier hand edit](early_unix/optimization_survey.md#three-assembly-experiments)
was cheaper. A compiler must also account for signs, operand changes,
recursive calls and temporary storage.

Only `od` improved among the 500 measured programs. The geometric
mean saving was **0.068%**. The rule requires three independent
implementations, so this experiment stays out. Reusing a general
memory load across a call needs its own alias and clobber analysis.

## Reproduce and check the decisions

The [source recipes](corpus.md) and measurements preceded evaluation of
any new optimization. For the first trial, the compiler with
`--no-scan-loops` reproduced the baseline. Each of the other trials
used the compiler with the accepted search optimization as the control.
The candidate alone was added in an isolated copy. The three general
trials used their declared preset, as did the division experiment.
The search control also ran in size mode to verify that it had no effect.

The [compressed results](../bench/results/corpus_trials.csv.gz) contain
4,008 records. They cover the 501 inputs under eight configurations,
including eight matching `exp` failures. The report calculates
`1 − geometric_mean(enabled / disabled)` over the other 500 in each
comparison. It includes ties and losses. All changed programs were
also checked with separate command-line builds. Use the archive
offline or repeat the builds with the compiler and tools from this study.

```sh
python3 bench/corpus_trials.py --saved --markdown docs/corpus_changes.md
python3 bench/corpus.py --check --disable scan-loops -j 4
python3 bench/corpus_trials.py --check -j 4 -o bench/_work/trials.csv.gz
```

The [experiment scripts](../bench/experiments/) are for reproducing these
measurements only. They apply to temporary copies and check their edit
sites. They do not provide compiler options or enter the installed
package. Matching these inputs alone would be insufficient to establish
their safety on arbitrary C.

## Validation

The final `bench/corpus.py --check` run matched every field in the
1,002 production records, including binary hashes. A separate rebuild
also matched. The 278 historical results agreed with `bench/early.py`.
Three runs in the first paired comparison hit the old six-second
wall-clock limit. Running all 2,004 binaries again with the extended
allowance verified the outputs, including the known `exp` differences.

Modbus, all 52 loop checks, the four loop-evaluation cases and all 119
Z80 Bench checks passed. The project test run passed 4,874 tests with
nine warnings. Two checks of `__TIME__` were skipped by design.
Synchronized builds of the affected program with and without debug
information produced matching normalized assembly and identical COM
files. A subsequent 63-test run covered the finished inventory, archives,
controls and byte-search tests, including cases added during the full run.
