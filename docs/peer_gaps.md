# Where the other Z80 compilers beat uc80

16 December 2026 · [Every program, peer and failure](early_unix/current.md) · [Optimization policy](optimization_policy.md)

**Follow-up.** The [compiler experiments](peer_passes.md) raised uc80's
speed wins from 81 to 92 and size wins from 98 to 99. The figures below
describe the original comparison that motivated those experiments.

I tested [uc80 d385b78](https://github.com/avwohl/uc80/commit/d385b78667d5acf55817796d7133113e96ae545f)
against the five peers on all 139 sources in both presets. On the 112
programs that passed all twelve builds, uc80 was fastest on **81** and
smallest on **98**. Compared with the best peer on each input, uc80
used **33.1% fewer cycles** and **54.9% fewer image bytes** by geometric
mean. The two presets produce different executables.

The [full comparison](early_unix/current.md) includes 138 programs with
a correct uc80 result and at least one correct peer. On this wider set
uc80 was fastest on **98** and smallest on **123**. Each source gets
one vote. A missing or incorrect result has no score.

V7 `exp` was the only uc80 mismatch, unchanged in both presets.
At 0.75 the V7 code on the host produces 2116.999755859375 after
scaling in 32-bit arithmetic and 2117.000016612674 in 64-bit arithmetic.
Truncation gives uc80’s 2116 in the first case and the reference
2117 in the second. The exact output check stays in place.

## Where to look first

On the 112 programs common to all builds, three patterns stand out.

* **SDCC and LLVM-Z80** won 11 and 13 speed comparisons respectively.
  SDCC shows how to keep more loop state in registers. LLVM-Z80 shows
  how to avoid repeating work and pulling in unused code. They also
  split the 14 size wins, three for SDCC and eleven for LLVM-Z80.
* **80cc and sccz80** won the other seven speed comparisons. All seven
  use uc80’s math interpreter. uc80 won size on every one, so native
  math kernels are worth exploring specifically for speed.
* **Nine programs lost on both metrics.** They were `basename`, `bcd`,
  `cat`, `getenv`, `ls-mode`, `number`, `qsort`, `strtok` and `what`.
  Different peers can lead the two metrics on the same program.

The size of the opportunity matters when choosing a pass. If uc80 tied
the best peer wherever it lost and kept all its wins unchanged, its
geometric mean would improve by **5.63% in cycles and 1.76% in bytes**
over its current results on these 112 inputs. Matching just the seven
math times would give **1.97%** across the same set. These figures
measure the gaps only. A general pass can also help programs uc80 wins.

## What could close the gaps?

The first two measurements in each row are from the **unmodified builds**.
The final measurement comes from a separate experiment on a copy of the
assembly or ported C. Each experiment reproduced the expected output.
The figures show the potential of the proposed code generation. They
do not count toward any compiler score or retention threshold.

| Speed program | uc80 cycles | Fastest peer | Peer cycles | Experimental cycles | Change tested |
|---|---:|---|---:|---:|---|
| ffs | 119,478 | SDCC | 82,279 | 47,778 | Keep a 32-bit value in registers |
| bcmp | 87,152 | SDCC | 65,550 | 33,922 | Keep both pointers and the count in registers |
| ls-mode | 194,783 | SDCC | 136,038 | 133,252 | Use HL for the cursor and fold the end address |
| fputs | 60,745 | SDCC | 45,671 | 36,945 | Keep the cursor across a call and pass the byte in E |
| qsort | 176,852 | SDCC | 151,460 | 119,549 | Propagate the width and comparison function |
| cat | 129,223 | LLVM-Z80 | 111,500 | 99,556 | Remove unreachable error handling and unused stores |
| bcd | 544,994 | LLVM-Z80 | 337,876 | 381,432 | Hoist a bit mask and simplify a range check |
| what | 79,192 | LLVM-Z80 | 57,515 | 65,248 | Propagate a pointer and reuse its loaded byte |

| Size program | uc80 bytes | Smallest peer | Peer bytes | Experimental bytes |
|---|---:|---|---:|---:|
| qsort | 1,291 | LLVM-Z80 | 1,119 | 837 |
| cat | 989 | LLVM-Z80 | 696 | 649 |
| rev | 946 | LLVM-Z80 | 809 | 738 |
| what | 868 | LLVM-Z80 | 694 | 853 |

[Trial records](../bench/results/early_trials.csv) include all 45 control
and experimental builds, intermediate steps, BSS, cycles and SHA-256
digests of each input and binary. Every rebuilt control matched the
scored executable byte for byte. Host builds of the modified C also
matched the references. These are estimates for specific inputs. A
compiler pass must establish the relevant facts in arbitrary programs.

### 1. Keep loop state in registers

The [execution profiles](../bench/results/early_profile.csv) count actual
cycles spent on each class of instruction. Indexed memory operations
consumed at least 10% of execution time on 28 of 138 passing uc80 speed
builds. They consumed at least 30% on six programs, including `memchr`,
where uc80 already wins. An expensive instruction only offers savings
if another allocation can do the same work more cheaply.

* **ffs.** SDCC holds a four-byte operand and a two-byte counter in six
  registers. uc80 already has its operand in DEHL on loop entry. It then
  reloads four bytes through IX, shifts, stores four bytes and rereads
  the low bit through IX. Indexed accesses alone cost 77,776 cycles
  against SDCC’s 20,963. The experiment retained DEHL, tested bit zero
  in L, kept BC as the counter and deleted the redundant transfers.
* **bcmp.** SDCC moves the count from the stack before the loop. uc80
  updates both bytes on the stack after every equal byte and also spills
  a pointer. The experiment kept HL and DE as advancing pointers and BC
  as the count. Load through DE into A, compare through HL, advance both
  pointers and decrement BC only on equality. Return the remaining
  count in HL, including the mismatching byte. Preserve the zero-length
  exit before the first read.
* **ls-mode.** SDCC reads consecutive words through HL. uc80 saves and
  restores registers to move the pointer into IY. Keeping the pointer in
  HL, count in BC and the next word in DE reduced the time to 148,612
  cycles. Independently folding an array bound from a constant size,
  division and scaling to one base-plus-offset relocation gave 179,423
  cycles. Both together gave 133,252. Each change needs its own test.
* **fputs.** Keeping the string pointer in BC across the ordinary
  `putchar` call gave 53,865 cycles. Passing the byte in E directly to
  [the console routine](../src/uc80/lib/lc/lc_conout.mac) and returning
  its zero-extended value gave 36,945. BC survives that particular call.
  The optimization would need a verified register-preservation summary,
  the existing newline behavior and proof that this is the bundled
  implementation.

**Compiler design.** The [current loop register pass](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/loop_regs.py)
requires a counted loop and a reload of the 32-bit value on exit.
That excludes a scan that stops on a bit test and returns a count.
Use definitions, uses and live values at each exit instead. For each natural
loop, compare the repeated cost of accesses with the cost of a load on
entry, any saves across calls and the stores required at each exit.
Prefer HL for sequential reads when it avoids indexed addressing. Reuse
a register on the next iteration only if every path delivers the same
value. Decline on possible aliases, volatile accesses, unknown clobbers
or unaccounted control flow. Keep the size and speed cost models separate.

### 2. Propagate known arguments and remove dead paths before linking

**qsort** has one caller that supplies an element width and a comparison
function. The code saves them into file statics used by recursive helpers.
In the port, no other code can change those values during the sort. The
values can be known while the array contents remain unknown.

| Facts available to the compiler | Speed cycles | Size bytes |
|---|---:|---:|
| Original | 176,852 | 1,291 |
| Direct comparator only | 170,606 | 1,271 |
| Constant element width only | 156,385 | 909 |
| Both facts | 150,061 | 875 |
| Both, then drop unused arguments | 119,549 | 837 |

For the direct-call trial I replaced indirect calls with the known
comparator and removed the unused pointer store. For width propagation,
I substituted the caller’s width in the address arithmetic and exchange
loops and removed the unused width store. The final trial removed the
two unused formal and actual arguments. The existing optimizer then
simplified the resulting arithmetic and calls.

I also fed the control and the final variant 20 records at runtime with
widths of one, two and three bytes. Each width used ascending and
descending comparison, sorted input, reverse input and eight shuffled
orders. All 120 executions matched an independent sort of the complete
records. The additional inputs count as tests of one implementation.

**what** shows the limits. LLVM-Z80 loads the input cursor directly.
All calls to the port’s reader supply the same stream address. Propagating
the address gave 75,227 cycles. Dropping the unused argument gave
72,587. Reusing the byte already read for the nonzero test gave 65,248,
still above LLVM-Z80’s 57,515. That last change also increased the size
image by five bytes relative to the preceding trial.

**cat and rev** show how a few facts determine library size. Both arms
of the historical port’s file-open expression return addresses of live
objects. Removing the null branch while preserving the assignment
reduced `rev` to 738 bytes. In `cat` it gave 944 bytes. The port’s file
metadata also proves that the input and output descriptors differ.
Removing that second error path gave 736 bytes. Removing the now unused
metadata stores gave 649. The proof comes from these particular
expressions. Real file opens can fail.

**Compiler design.** The [existing pass](../src/uc80/codegen.py)
calls `propagate_constants` after inlining. It finds common integer
arguments, then substitutes them in the callee. Compute argument facts
over the whole-program call graph before inlining as well, so a store
into a file static can carry a known value into a recursive helper.
Track constants, unique function targets, object
addresses with offsets and non-null values. Merge only facts shared by
every possible caller. Invalidate modified or escaped objects across
unknown calls. Propagate facts through non-escaping aggregate fields and
delete dead stores and branches before selecting runtime modules. Keep
argument side effects, externally visible signatures and indirect entry
points intact. Test callbacks that change a global and callers that
disagree on a parameter.

### 3. Hoist invariant work in nested loops

In **bcd**, LLVM-Z80 forms one mask per row and tests each table entry
with it. uc80 calls a signed shift routine in each of 576 cells. That
routine alone cost 81,696 cycles. The loop also materializes two Boolean
values, combines them with bitwise OR and branches on the result.

| Speed experiment | Cycles | Image bytes | BSS |
|---|---:|---:|---:|
| Original | 544,994 | 959 | 147 |
| Use one unsigned range comparison | 477,026 | 931 | 147 |
| Compute the mask once per outer iteration | 449,400 | 974 | 149 |
| Both | 381,432 | 946 | 149 |

The [loop-invariant code motion pass](licm.md) currently requires a
constant shift count. Here the count varies from row to row, and the
operand changes in every cell. Exposing the mask gives the inner loop
an invariant expression that can move.

For a pure value `v` and nonnegative bound `b`, the test
`(v < 0) | (v > b)` can use a single unsigned comparison at the
promoted width if the conversions preserve the two original comparisons.
For `(value >> k) & 1` in a condition, form an unsigned one-bit mask
once when the shift count is invariant and in range, then test for a
nonzero intersection. Preserve zero-trip behavior and avoid speculating
a shift with an invalid count. These changes still leave 43,556 cycles
to catch LLVM-Z80.

### 4. Speed up floating-point kernels without losing precision

The z88dk map for **c_exp** links native math32 routines for exponential,
sine, cosine and polynomial evaluation. uc80’s [math interpreter](libm_vm.md)
shares code among functions to save space. Its 756-byte module executes
on nine of the 138 correct uc80 speed inputs. We measured the cycles in
that module separately from the arithmetic routines it calls.

| Program | uc80 cycles | Fastest peer cycles | Interpreter cycles | Share | Fraction of interpreter cost needed to tie |
|---|---:|---:|---:|---:|---:|
| c_exp | 2,083,413 | 1,043,548 | 757,971 | 36.4% | 137.2% |
| pow | 2,328,358 | 1,446,749 | 944,437 | 40.6% | 93.3% |
| d_lg10 | 874,119 | 616,175 | 339,046 | 38.8% | 76.1% |
| c_log | 1,455,534 | 1,024,670 | 663,908 | 45.6% | 64.9% |
| tanh | 2,173,128 | 1,815,857 | 759,390 | 34.9% | 47.0% |
| asin | 1,371,432 | 1,209,971 | 374,353 | 27.3% | 43.1% |
| sinh | 1,241,802 | 1,170,074 | 411,712 | 33.2% | 17.4% |

Only common-set programs appear here. The interpreter also ran on
`c_sin` and `c_cos`. The last column divides the gap by all
cycles inside the module, including essential work. Even a hypothetical
zero-cost interpreter leaves `c_exp` 281,894 cycles behind. Its multiply
routine alone consumed another 466,418 cycles.

**Next experiment.** Measure the cost of keeping the top stack element
in registers across adjacent operations and generating native arithmetic
for frequently executed polynomial kernels in speed mode. Retain the
compact interpreter for size. Check rounding, exceptional inputs, range
reduction and the [library error bounds](libm.md) independently. A match
on a handful of printed decimal values cannot certify numerical accuracy.

## What qualifies for the compiler?

These experiments changed no compiler or runtime code. Test each
prospective pass independently against the [retention rules](optimization_policy.md).
A general pass needs a 1% geometric mean improvement across all valid
Unix pairs. A specialized rule needs at least 5% on each of three
independent non-benchmark programs. Require zero correctness regressions.
A compiler must act on proved program properties. File names, function
names from these tests, known inputs and answers cannot select a rule.

## Reproducing the comparison

The [December 16 Z80 Bench run](https://zlfn.github.io/z80-bench/data/runs/2026-12-16.json)
and its [rankings](https://zlfn.github.io/z80-bench/data/index.json)
selected the peers. Excluding uc80 and the duplicate fixed SDCC baseline,
five distinct compilers passed all 13 scored Z80 workloads in both
`speed` and `minsize`. In order of speed they were LLVM-Z80, 80cc, zsdcc,
SDCC and sccz80. ez80-clang passed seven speed workloads and no minsize
workloads. The comparison uses the published flags and local stable
toolchains. The leaderboard uses nightly builds for some compilers.
The local editable installation still reports 0.9.1 in its package
metadata. The compiler module and libraries both resolve to the
`d385b78` checkout.

| Peer | Installed version | Speed flags | Size flags |
|---|---|---|---|
| [LLVM-Z80](https://github.com/llvm-z80/llvm-z80/releases/tag/llvmz80-23.1.6-r1) | 23.1.6-r1 | `-O2` | `-Oz` |
| [80cc](https://github.com/z88dk/z88dk/releases/tag/v2.5) | z88dk 2.5 | `-O2 -fframe-pointer` | `-O2 --opt-code-size` |
| zsdcc | z88dk 2.5, SDCC 4.6.0 #16639 | `-SO2 --opt-code-speed` | `-SO3 --opt-code-size` |
| [SDCC](https://sdcc.sourceforge.net/) | 4.6.0 #16555 | `--opt-code-speed` | `--opt-code-size` |
| sccz80 | z88dk 2.5 | `-O2 --opt-code-speed` | `-O3` |

Both SDCC variants use a limit of 200,000 allocations per node. Each
toolchain links its own CP/M support. The [source recipes and test
setup](early_unix.md#retrieve-the-programs) describe the historical inputs,
host outputs, tool paths and memory limit. Timings include startup,
arithmetic, libraries and console output. A common driver can dominate
a small function. The 139 inputs are a useful comparison of complete
programs under these conditions.

### Project checks

uc80 passed 276 of 278 early Unix builds with the two known `exp`
differences. All 119 Z80 Bench snapshot checks, both Modbus presets,
52 loop IR checks and 4 compile-time loop evaluation checks passed.
The full pytest run passed 4,835 tests and skipped two comparisons
involving `__TIME__`. Building both variants in the same second
confirmed identical executable bytes and matching assembly after
removing debug markers and labels. The subsequent 46 focused tests
passed, including five new checks of the comparison and profiler.

### How much do intermittent build failures matter?

Of 1,390 peer builds, 11 differed from the [previous run](../bench/results/early_unix.csv).
All 11 were zsdcc builds that passed in one run and failed to compile
in the other. The four failures in the new run logged signal 11. They
were `strncpy` and `grep` for size and `look` and `col` for speed.

I repeated all 11 builds three times in separate directories using the
same sources, versions and flags. Every successful repeat matched the
previous successful measurement. The main results use the first attempt
throughout. Each [repeat](../bench/results/early_rechecks.csv) below
substitutes all 11 results together, holding the other 1,657 fixed.
The final row restricts the comparison to programs that passed all
twelve builds in the main run and every applicable repeat.

| Run | Common programs | uc80 fastest | uc80 smallest | Cycle ratio | Image ratio |
|---|---:|---:|---:|---:|---:|
| First attempt | 112 | 81 | 98 | 0.669 | 0.451 |
| Repeat 1 | 114 | 83 | 100 | 0.674 | 0.453 |
| Repeat 2 | 112 | 82 | 98 | 0.671 | 0.455 |
| Repeat 3 | 111 | 80 | 97 | 0.673 | 0.455 |
| Passed every time | 109 | 79 | 95 | 0.667 | 0.452 |

### Two checks on unsuccessful peer builds

The SDCC log for `uudecode` reported an implicit declaration of
`exit` and too many arguments. The port includes `stdlib.h`. Adding
only `void exit(int);` after that include in a temporary copy let
standalone SDCC build and pass both presets. The original results remain
build failures. The next revision of the ports should supply the same
declaration used by the other command ports and regenerate the source
hashes for every compiler together.

All four standalone SDCC and zsdcc builds of the C beautifier `cb`
reached the 1,800-second timeout and received no score. Both compilers
passed both presets in a separate trial with `--max-allocs-per-node`
reduced from 200,000 to 3,000.

### Commands

To check the [recorded builds](../bench/results/early_current.csv),
[profiles](../bench/results/early_profile.csv) and Markdown offline, run
`python3 bench/early_gaps.py --check`. The following commands reproduce
the original builds and profiles in the ignored work directory.

```sh
d=bench/_work/early
mkdir -p "$d"
python3 bench/early.py -j 6 -o "$d/six.csv"
python3 bench/early_report.py --current "$d/six.csv"
python3 bench/early_profile.py "$d/six.csv" -o "$d/profile.csv"
python3 bench/early_gaps.py --matrix "$d/six.csv" --profiles "$d/profile.csv" > "$d/current.md"
```

The commands above reproduce the comparison and cycle profiles. The
hand-edited trials are separate working copies. Their tables describe
the edits and preserve the measurements and hashes. The working copies
and generated third-party sources stay outside Git.

The [profiler](../bench/early_profile.py) needs a C compiler, make and
the z88dk source tree. Use `--source PATH` if the tree is separate
from `$Z88DK`. It builds a temporary copy of z88dk-ticks and sums elapsed
T-states by instruction address, combining index prefixes with their
instructions. It checks the output and total against each uninstrumented
speed run. The per-address CSVs remain under `bench/_work/early/profiles`.

The five disjoint columns in the profile CSV count indexed memory
operands, absolute-address loads and stores, pushes and pops, calls and
returns, and all other instructions. Conditional calls and returns
include untaken tests. The math interpreter column overlaps these costs.
Its bounds are the address of `__VM_RUN` and the next public symbol,
checked against the separately assembled module length. Compare
`prog.mac`, `unix.asm`, `unix.s` and the link maps under each compiler’s
build directory to inspect the generated code.
