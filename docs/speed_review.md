# Speed changes and comparison with five Z80 compilers

uc80 0.12.0 won **702 of 831 speed comparisons** and
**749 of 830 size comparisons**. It gained 13 speed wins and two
size wins over the [previous local build](strength_reduction.md).

We tested the changes for this release on 18 and 19 December 2026.
Both presets can use arguments that all calls share. The speed
preset can also reuse string lengths and arithmetic that reads an
array. It updates consecutive squares by addition.

## How the comparison works

The [inventory](corpus.md) has 1,001 inputs. Each preset runs all of
them. The score uses 1,000 programs. V7 `exp` still gives the same
incorrect output. We exclude it from both scores. A peer failure gives
uc80 no credit.

The speed measure includes startup, the caller and output. For size,
we count the bytes in the linked image. We exclude uninitialized
storage (BSS). The best peer can differ between programs and between presets.
The tests use the same C source, input and expected output for each
compiler. They cannot establish correctness for other inputs.

The comparison uses the [original peer builds](../bench/results/corpus_peers.csv.gz)
for the first 501 inputs. The previous study rebuilt the best peer for
all 183 losses in that group. The binaries, outputs and cycle counts
matched. We used the same local tools and [options](corpus_peers.md)
for 5,000 new builds on the added programs. LLVM-Z80 was at
`2d65f68`, z88dk at `37960a1a59`, SDCC at 4.6.0 #16555 and zsdcc at
4.6.0 #16639. These versions keep the historical comparison reproducible.

[All six compilers](../bench/results/speed_peers.csv.gz) · [uc80 defaults](../bench/results/speed_corpus.csv.gz) · [Individual controls](../bench/results/speed_presets.csv.gz)

## What changed in uc80

In speed mode, **251 programs ran faster**. The cycle count stayed
the same for the other 749. The geometric mean fell by 1.6253%.
The image was smaller for 209 programs and larger for 8. The geometric
mean of the image size fell by 0.9447%.

| Preset | Version | Wins | Ties | Losses | No peer | uc80 failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| speed | Before | 689 | 0 | 142 | 169 | 1 |
| speed | After | 702 | 0 | 129 | 169 | 1 |
| size | Before | 747 | 1 | 82 | 170 | 1 |
| size | After | 749 | 1 | 80 | 170 | 1 |

Compared with the best correct peer on the original 488 programs,
uc80 gained 12 speed wins and two size wins. The speed count went
from 377 to 389. The size count went from 415 to 417 with one tie.
In the added group, `alg-int_to_string` changed from a loss to a
win. It took 5,379 cycles against 5,483 for LLVM-Z80.

The two presets had a correct peer on 830 of the same programs.
uc80 won both comparisons on 662 of these programs and lost both
on 42. All six compilers gave correct results with both presets
on 376 programs. Of these, uc80 beat all five peers for both
speed and size on **288 programs**.

In the Roman numeral program, uc80 used 5,220 cycles and LLVM-Z80
used 5,221. A change of one cycle could erase this lead.

The eight larger speed builds grew by 2 to 28 bytes. In 14 cases,
the speed build needed more BSS. The comparison counts each program
once even when several changes affect the result.

The [policy](optimization_policy.md) applies to each change separately.
All the other decisions stay at their defaults. A win against a peer
cannot qualify a change. The [test controls](optimization_switches.md)
stay out of public help.

### Arguments that all calls share

The [argument analysis](https://github.com/avwohl/uc_core/blob/main/src/uc_core/known_args.py) checks all direct
calls to a function. It can replace a parameter with a shared integer,
a function designator or the address of a static object. The data at a
known address can change. The compiler keeps the parameter if a
caller can bypass the analysis. It also checks for writes, volatile
access and use of the parameter address.

For example, `refer-shell` supplies the same comparison and exchange
functions on each call. uc80 can call both functions directly.
The [inliner](../src/uc80/codegen.py) keeps the call if a local name
in the caller can hide a name that the function uses.

We count `known-args` as a **published general method**.
[GCC documents interprocedural constant propagation](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp).
The 1% test uses the exact products of the cycle counts or image
sizes. It gives equal weight to each correct pair, including ties
and losses. A displayed percentage can round to
1% on either side of the limit.

With the other changes active, the reduction was **1.00088149%**.
Of the 1,000 programs, 241 ran faster and 759 took the same number
of cycles. Before the square change, the reduction was 1.008%.
The two changes remove some of the same work. The published method
remains subject to the same correctness checks at each review.

The size preset uses the same method. It saved 0.882535% across
1,000 programs. Of these, 240 became smaller and one grew.
The image for `alg-pancake_sort` increased by two bytes. The result
remains below 1% in the separate count for published methods.

### String length in a loop

The [string analysis](https://github.com/avwohl/uc_core/blob/main/src/uc_core/string_length.py) applies to the
standard library function `strlen`. The first test of the loop must
call it. For example, `i < strlen(s) && ready` always reads the length
first. In `ready && i < strlen(s)`, a false first operand can prevent
the read. The compiler leaves that call in the loop.

The string must come from a parameter that keeps its original value.
A local array or fresh allocation can receive the output if the compiler
can prove that the write cannot change the input. Unknown calls, a
possible write through an alias and a user definition of `strlen`
prevent the change. The [tests](../tests/test_string_length.py) include
a null pointer behind a false test and a buffer that can alias the input.

We classified `string-length` as **specialized**. The reviewed programs
include Roman numeral conversion in TheAlgorithms/C and three separate
Exercism implementations. These clean a phone number, encode text and
count nucleotides. Each has its own loop and data. Multiple inputs to
one routine count once.

| Program | Cycles off | Cycles on | Reduction | Bytes off | Bytes on | Reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| algo-13 | 9103 | 5220 | 42.66% | 650 | 618 | Yes |
| algo-387 | 40618 | 34019 | 16.25% | 657 | 680 |  |
| algo-389 | 9970 | 5355 | 46.29% | 439 | 462 |  |
| ex-atbash-cipher | 641386 | 440910 | 31.26% | 2190 | 2202 | Yes |
| ex-nucleotide-count | 245430 | 128154 | 47.78% | 2647 | 2652 | Yes |
| ex-phone-number | 294553 | 195446 | 33.65% | 2550 | 2561 | Yes |
| lc-2716 | 9660 | 6570 | 31.99% | 369 | 375 |  |

### Consecutive squares

For a step of one, `(i + 1)² = i² + 2i + 1`. For a step of minus one,
`(i - 1)² = i² - 2i + 1`. The [square calculation](https://github.com/avwohl/uc_core/blob/main/src/uc_core/square_step.py)
uses unsigned arithmetic for the update. It converts the result back
to the original type at each use. This avoids signed overflow when the
loop exits before it needs the next square.

For a 16-bit counter, uc80 doubles the counter with one register
addition. For a 32-bit counter, uc80 stores the difference between
squares and adds two to it at each step. A `continue` must execute
the update. A `break` must skip it. The [tests](../tests/test_square_step.py)
cover both directions, wraparound, function arguments and a second
write to the counter.

An earlier version kept the difference in a second variable for both
widths. In `wump` that cost 151,885 cycles. The original multiplication
cost 150,165. The single variable version takes 149,005 cycles and
saves 55 bytes against multiplication.

We classified `square-step` as **specialized**. The reviewed programs
test for a perfect square, add proper divisors, count prime factors
and enumerate triangles. They come from TheAlgorithms/C, kenjin and
Rosetta Code. They use different algorithms and callers. The source
paths and hashes are in the [original inventory](../bench/modern/golden.json)
and the [added inventory](../bench/expansion/golden.json).

| Program | Cycles off | Cycles on | Reduction | Bytes off | Bytes on | Reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| algo-367 | 183398 | 58496 | 68.10% | 654 | 433 | Yes |
| lc-279 | 298334 | 221674 | 25.70% | 839 | 720 |  |
| lc-507 | 30699 | 27133 | 11.62% | 749 | 624 | Yes |
| lc-633 | 67921 | 65943 | 2.91% | 918 | 966 |  |
| rc-law-of-cosines-triples | 1322170 | 819667 | 38.01% | 784 | 810 | Yes |
| rc-semiprime | 665319 | 620996 | 6.66% | 808 | 682 | Yes |
| vec-demo | 98948 | 95866 | 3.11% | 1727 | 1736 |  |
| wump | 150165 | 149005 | 0.77% | 777 | 722 |  |

### Array loads in larger expressions

We count `invariant-load` as a **published general method**.
[LLVM describes how to move loads and calls out of a loop](https://llvm.org/docs/Passes.html#licm-loop-invariant-code-motion).
The new control isolates the extension for expressions that read an
array. The compiler already moved some individual loads and products.

The [analysis](https://github.com/avwohl/uc_core/blob/main/src/uc_core/invariant_load.py) checks the initial value
and bound of a counted loop. The body must execute at least once.
The first expression must read the element. The array and the index
must remain unchanged. A conditional read, a volatile object, a call
or a possible write through an alias can prevent the change.
The [tests](../tests/test_invariant_load.py) include a write to the
same array through a pointer.

A [separate trial](../bench/results/invariant_trial.csv.gz) preceded
the change for squares. Both sides used the same argument and string
optimizations. The cycle count for `rc-law-of-cosines-triples` fell
from 3,251,170 to 1,322,170. The linked image grew by one byte.
The other 999 programs had identical binaries. The reduction of
0.090% across the suite fell below 1%.

Only the length of the third side changes in the inner loop.
The improved compiler records the squares from the outer loops as
local variables. It can then calculate the expression for the first
two sides once. The following measurements use the final defaults.

| Program | Cycles off | Cycles on | Reduction | Bytes off | Bytes on | Reviewed |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| rc-law-of-cosines-triples | 2890120 | 819667 | 71.64% | 811 | 810 |  |

| Array expression | Squares | Cycles | Bytes |
| --- | --- | ---: | ---: |
| Off | Off | 3251170 | 783 |
| On | Off | 1322170 | 784 |
| Off | On | 2890120 | 811 |
| On | On | 819667 | 810 |

Each row uses the same compiler and input. We also checked the first
row with both controls off. The fastest result still takes more than
the 610,430 cycles of LLVM-Z80 on the same program.

### Effect on the earlier sort decision

The compiler can now simplify the caller even when the
[16-bit sort](strength_reduction.md) is off. With the sort on, the
seat assignment program `lc-2037` saves 1.38% in speed mode. It saved
12.59% in the earlier review. It no longer counts toward the three
independent speed examples. The comparison includes all eight
slowdowns and all 16 speed gains.

Ten callers saved at least 5% in speed mode. After the run we checked
two more independent implementations in the added inventory.
One uses a sorted list to maximize a sum after sign changes
(`lc-1005`, 15.79%). The other compares products from the ends of a
sorted list (`lc-628`, 32.88%).

These join the frequency test
(`algo-1207`, 31.29%) and the boat allocation algorithm
(`lc-881`, 55.06%). We counted neither extra input data nor a second
version of the same algorithm. We kept the original three callers
for the historical review.

## Full preset audit

The [audit](../bench/check_presets.py) changes one decision in each
private compiler copy. The comparison includes both presets where a
decision applies to both. The 20 decisions give 24 comparisons.
The two defaults and 24 disabled builds each run 1,001 inputs and
five separate applications. The audit gives 26,156 results.

We rebuilt the 2,002 defaults with the command line tools. For each
new control, we also used the corresponding test switch on every
program whose binary changed. All 504 disabled builds and both sets
of defaults matched the audit. The check included the program output,
binary, cycles, linked bytes and BSS.

The five extra applications cannot change the geometric mean.
They can supply independent evidence for a specialized operation.
For `loop-ir`, the [three independent applications](loop_ir.md)
supply all the evidence for the 5% rule. This control saved no cycles
in the 1,000 programs that contribute to the mean.

For published general methods, the audit reports the 1% result
separately. A publication does not excuse an incorrect result or
a shortcut specific to a benchmark. Other general methods must save
at least 1% in cycles for speed or image bytes for size.

The specialized threshold is 5% on each of at least three
independent programs outside benchmarks. The combined table gives the
decision. The other two tables show the effect of each group of 500.
A negative value means an increase.

All 12 other general comparisons reached 1%. Each of the nine
specialized comparisons qualified on independent programs. One of the three
published comparisons reached 1%. The other two are the size result
for known arguments and the speed result for the array expression.

The audit covers only the listed decisions. A source review is still
necessary to detect rules that recognize a particular benchmark.

### Combined programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | Reviewed ≥5% | Decision |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| outline-blocks | size | 1000 | 769 | 3 | -3.158% | 2.658% | — | Meets |
| compact-fmul | size | 1000 | 229 | 0 | -9.472% | 1.124% | — | Meets |
| fast-fadd | speed | 1000 | 253 | 0 | 4.933% | -1.495% | — | Meets |
| fast-fdiv | speed | 1000 | 165 | 0 | 1.279% | -0.009% | — | Meets |
| int-to-float | speed | 1000 | 153 | 20 | 2.415% | 0.358% | — | Meets |
| fast-fmul | speed | 1000 | 228 | 0 | 6.308% | -11.504% | — | Meets |
| native-math | speed | 1000 | 49 | 0 | 2.018% | -0.855% | — | Meets |
| small-printf | speed | 1000 | 372 | 0 | 9.503% | 27.648% | — | Meets |
| small-printf | size | 1000 | 372 | 0 | 8.989% | 28.329% | — | Meets |
| call-eval | speed | 1000 | 38 | 0 | 3.731% | 1.782% | — | Meets |
| call-eval | size | 1000 | 38 | 0 | 3.968% | 1.973% | — | Meets |
| literal-output | size | 1000 | 314 | 0 | 0.482% | 2.685% | — | Meets |
| byte-transfer | speed | 1000 | 6 | 0 | 0.251% | -0.016% | 3 | Meets |
| scan-loops | speed | 1000 | 4 | 0 | 0.165% | -0.027% | 3 | Meets |
| loop-ir | speed | 1000 | 0 | 0 | 0.000% | 0.000% | 3 | Meets |
| row-reuse | speed | 1000 | 6 | 0 | 0.224% | 0.006% | 4 | Meets |
| array-sum | speed | 1000 | 5 | 0 | 0.029% | 0.003% | 3 | Meets |
| qsort-wr | speed | 1000 | 16 | 8 | 0.209% | 0.578% | 4 | Meets |
| qsort-wr | size | 1000 | 24 | 0 | 0.216% | 0.611% | 5 | Meets |
| string-length | speed | 1000 | 7 | 0 | 0.317% | -0.006% | 4 | Meets |
| square-step | speed | 1000 | 8 | 0 | 0.218% | 0.090% | 4 | Meets |

#### Published general methods

1 of 3 comparisons reached 1%.

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [known-args](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp) | speed | 1000 | 241 | 0 | 1.001% | 0.852% | Yes |
| [known-args](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp) | size | 1000 | 240 | 1 | 1.088% | 0.883% | No |
| [invariant-load](https://llvm.org/docs/Passes.html#licm-loop-invariant-code-motion) | speed | 1000 | 1 | 0 | 0.126% | 0.00012% | No |

### Original programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| outline-blocks | size | 500 | 410 | 2 | -3.360% | 3.321% |
| compact-fmul | size | 500 | 136 | 0 | -15.222% | 1.795% |
| fast-fadd | speed | 500 | 140 | 0 | 7.402% | -1.992% |
| fast-fdiv | speed | 500 | 68 | 0 | 1.246% | -0.010% |
| int-to-float | speed | 500 | 64 | 2 | 2.923% | 0.249% |
| fast-fmul | speed | 500 | 136 | 0 | 10.619% | -16.992% |
| native-math | speed | 500 | 39 | 0 | 3.197% | -1.300% |
| small-printf | speed | 500 | 124 | 0 | 3.914% | 14.821% |
| small-printf | size | 500 | 124 | 0 | 3.165% | 16.076% |
| call-eval | speed | 500 | 20 | 0 | 3.919% | 1.691% |
| call-eval | size | 500 | 20 | 0 | 4.231% | 2.119% |
| literal-output | size | 500 | 309 | 0 | 0.954% | 5.283% |
| byte-transfer | speed | 500 | 6 | 0 | 0.502% | -0.031% |
| scan-loops | speed | 500 | 4 | 0 | 0.330% | -0.055% |
| loop-ir | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| row-reuse | speed | 500 | 3 | 0 | 0.366% | 0.005% |
| array-sum | speed | 500 | 2 | 0 | 0.013% | 0.001% |
| qsort-wr | speed | 500 | 6 | 2 | 0.041% | 0.761% |
| qsort-wr | size | 500 | 8 | 0 | 0.046% | 0.825% |
| string-length | speed | 500 | 6 | 0 | 0.556% | -0.009% |
| square-step | speed | 500 | 2 | 0 | 0.230% | 0.097% |

#### Published general methods

0 of 3 comparisons reached 1%.

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [known-args](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp) | speed | 500 | 66 | 0 | 0.838% | 0.594% | No |
| [known-args](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp) | size | 500 | 66 | 0 | 0.875% | 0.638% | No |
| [invariant-load](https://llvm.org/docs/Passes.html#licm-loop-invariant-code-motion) | speed | 500 | 0 | 0 | 0.000% | 0.000% | No |

### Added programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| outline-blocks | size | 500 | 359 | 1 | -2.956% | 1.990% |
| compact-fmul | size | 500 | 93 | 0 | -4.009% | 0.449% |
| fast-fadd | speed | 500 | 113 | 0 | 2.399% | -1.001% |
| fast-fdiv | speed | 500 | 97 | 0 | 1.312% | -0.008% |
| int-to-float | speed | 500 | 89 | 18 | 1.905% | 0.466% |
| fast-fmul | speed | 500 | 92 | 0 | 1.789% | -6.274% |
| native-math | speed | 500 | 10 | 0 | 0.825% | -0.412% |
| small-printf | speed | 500 | 248 | 0 | 14.767% | 38.544% |
| small-printf | size | 500 | 248 | 0 | 14.462% | 38.793% |
| call-eval | speed | 500 | 18 | 0 | 3.542% | 1.873% |
| call-eval | size | 500 | 18 | 0 | 3.704% | 1.827% |
| literal-output | size | 500 | 5 | 0 | 0.008% | 0.017% |
| byte-transfer | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| scan-loops | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| loop-ir | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| row-reuse | speed | 500 | 3 | 0 | 0.083% | 0.007% |
| array-sum | speed | 500 | 3 | 0 | 0.045% | 0.004% |
| qsort-wr | speed | 500 | 10 | 6 | 0.377% | 0.393% |
| qsort-wr | size | 500 | 16 | 0 | 0.386% | 0.396% |
| string-length | speed | 500 | 1 | 0 | 0.077% | -0.003% |
| square-step | speed | 500 | 6 | 0 | 0.206% | 0.083% |

#### Published general methods

2 of 3 comparisons reached 1%.

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [known-args](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp) | speed | 500 | 175 | 0 | 1.164% | 1.109% | Yes |
| [known-args](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html#index-fipa-cp) | size | 500 | 174 | 1 | 1.301% | 1.126% | Yes |
| [invariant-load](https://llvm.org/docs/Passes.html#licm-loop-invariant-code-motion) | speed | 500 | 1 | 0 | 0.252% | 0.00025% | No |

## Best peer on each program

| Preset | Comparison | Inputs | Wins | Ties | Losses | No peer | uc80 failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| speed | Best passing peer | 1001 | 702 | 0 | 129 | 169 | 1 |
| speed | Early Unix | 139 | 105 | 0 | 33 | 0 | 1 |
| speed | Modern C | 362 | 284 | 0 | 66 | 12 | 0 |
| speed | Added | 500 | 313 | 0 | 30 | 157 | 0 |
| speed | All six pass this preset | 381 | 320 | 0 | 61 | 0 | 0 |
| speed | All six pass both presets | 376 | 315 | 0 | 61 | 0 | 0 |
| size | Best passing peer | 1001 | 749 | 1 | 80 | 170 | 1 |
| size | Early Unix | 139 | 121 | 0 | 17 | 0 | 1 |
| size | Modern C | 362 | 296 | 1 | 53 | 12 | 0 |
| size | Added | 500 | 332 | 0 | 10 | 158 | 0 |
| size | All six pass this preset | 387 | 332 | 1 | 54 | 0 | 0 |
| size | All six pass both presets | 376 | 321 | 1 | 54 | 0 | 0 |

## Head to head

Each row uses all inputs on which both compilers returned the expected output. A program can contribute up to five comparisons to the aggregate.

| Preset | Peer | Pairs | Wins | Ties | Losses | Unscored |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| speed | LLVM-Z80 | 779 | 679 | 0 | 100 | 222 |
| speed | 80cc | 451 | 431 | 0 | 20 | 550 |
| speed | zsdcc | 549 | 536 | 0 | 13 | 452 |
| speed | SDCC | 703 | 652 | 0 | 51 | 298 |
| speed | sccz80 | 507 | 489 | 0 | 18 | 494 |
| speed | **All pairings** | 2989 | 2787 | 0 | 202 | 2016 |
| size | LLVM-Z80 | 779 | 701 | 1 | 77 | 222 |
| size | 80cc | 452 | 452 | 0 | 0 | 549 |
| size | zsdcc | 545 | 545 | 0 | 0 | 456 |
| size | SDCC | 700 | 679 | 1 | 20 | 301 |
| size | sccz80 | 507 | 507 | 0 | 0 | 494 |
| size | **All pairings** | 2983 | 2884 | 2 | 97 | 2022 |

## Coverage

Build includes compile and link failures. Wrong means the program produced different output. A failure here can reflect the dialect, target data types, runtime library or driver. The measurements alone do not identify the cause.

| Preset | Compiler | Pass | Build | Build timeout | No map | Too big | Run timeout | Wrong |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| speed | uc80 | 1000 | 0 | 0 | 0 | 0 | 0 | 1 |
| speed | LLVM-Z80 | 779 | 102 | 0 | 0 | 0 | 0 | 120 |
| speed | 80cc | 452 | 423 | 0 | 0 | 0 | 7 | 119 |
| speed | zsdcc | 549 | 360 | 1 | 0 | 0 | 3 | 88 |
| speed | SDCC | 703 | 256 | 1 | 0 | 0 | 0 | 41 |
| speed | sccz80 | 508 | 387 | 0 | 0 | 0 | 4 | 102 |
| size | uc80 | 1000 | 0 | 0 | 0 | 0 | 0 | 1 |
| size | LLVM-Z80 | 779 | 103 | 0 | 0 | 0 | 0 | 119 |
| size | 80cc | 453 | 424 | 0 | 0 | 0 | 8 | 116 |
| size | zsdcc | 545 | 363 | 1 | 0 | 0 | 3 | 89 |
| size | SDCC | 700 | 257 | 1 | 0 | 0 | 0 | 43 |
| size | sccz80 | 508 | 387 | 0 | 0 | 0 | 4 | 102 |

## Largest relative losses

| Preset | Program | Best peer | uc80 | Peer | Gap | Saving to tie |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| speed | algo-367 | LLVM-Z80 | 58496 | 1532 | 56964 | 97.38% |
| speed | algo-2256 | LLVM-Z80 | 51442 | 1470 | 49972 | 97.14% |
| speed | ray-Vector3Length | LLVM-Z80 | 19322 | 1494 | 17828 | 92.27% |
| speed | lib-strchrnul | LLVM-Z80 | 71747 | 10647 | 61100 | 85.16% |
| speed | rand | LLVM-Z80 | 274381 | 46641 | 227740 | 83.00% |
| speed | ex-all-your-base | sccz80 | 3166511 | 552224 | 2614287 | 82.56% |
| speed | algo-1207 | SDCC | 8254293 | 1540128 | 6714165 | 81.34% |
| speed | lib-strchr | LLVM-Z80 | 55713 | 11173 | 44540 | 79.95% |
| speed | ex-space-age | LLVM-Z80 | 81805 | 17197 | 64608 | 78.98% |
| speed | ray-Vector2CrossProduct | LLVM-Z80 | 5287 | 1428 | 3859 | 72.99% |
| size | algo-2256 | LLVM-Z80 | 1159 | 152 | 1007 | 86.89% |
| size | lib-strchrnul | LLVM-Z80 | 867 | 456 | 411 | 47.40% |
| size | lib-strchr | LLVM-Z80 | 883 | 473 | 410 | 46.43% |
| size | alg-lexicographic_permutations | LLVM-Z80 | 1298 | 759 | 539 | 41.53% |
| size | algo-274 | LLVM-Z80 | 1277 | 749 | 528 | 41.35% |
| size | rc-long-multiplication | LLVM-Z80 | 1195 | 797 | 398 | 33.31% |
| size | algo-1524 | LLVM-Z80 | 663 | 450 | 213 | 32.13% |
| size | algo-9 | LLVM-Z80 | 533 | 367 | 166 | 31.14% |
| size | cat | LLVM-Z80 | 989 | 696 | 293 | 29.63% |
| size | algo-62 | LLVM-Z80 | 834 | 610 | 224 | 26.86% |

The 209 losses involve 167 programs. LLVM-Z80 leads in 87 speed
comparisons and 69 size comparisons. SDCC leads in 26 speed
comparisons and 11 size comparisons. The other speed leads are
eight for sccz80, six for 80cc and two for zsdcc.

The gap is the number of cycles or bytes that uc80 must save to tie.
The percentage uses the current uc80 measurement as its denominator.
Large percentages on small programs can reflect startup or output.
A trace of the repeated instructions helps identify the cause.

## Two large losses with fixed inputs

These diagnostic builds used copies of the C sources. We kept the
scored programs, expected outputs and comparisons unchanged.

### An integer outside the target range

In `algo-2256`, the program initializes a `long` with
`9223372036854775807`. This value fits the host type. It exceeds the
maximum of a 32-bit `long` on these Z80 targets. The original data
gives index 0 on the host and both targets. The assembly for LLVM-Z80
writes the fixed answer. It does not run the array calculations.

We changed the input to `{2, 5, 3, 9, 5, 3}`. The host returned index
3. Both targets still returned 0 in both presets. uc80 also returned
0 with the array sum optimization off. In separate copies, we included
`<limits.h>` and used `LONG_MAX` for that initial value. Both targets
then agreed with the host on both inputs.

| Input | Initial value | uc80 cycles | LLVM-Z80 cycles | uc80 bytes | LLVM-Z80 bytes |
|---|---|---:|---:|---:|---:|
| Original | Original | 51,442 | 1,470 | 1,159 | 152 |
| Original | `LONG_MAX` | 51,462 | 70,067 | 1,141 | 929 |
| Second | Original | Wrong index | Wrong index | — | — |
| Second | `LONG_MAX` | 22,748 | 30,627 | 1,093 | 913 |

With `LONG_MAX` and the array sum optimization off, uc80 used 54,459
and 24,017 cycles. The optimization saved 5.50% and 5.28%.
These are two checks of the same program. They add no votes to
the [array sum review](strength_reduction.md). The large speed gap on
the original program gives little information about the cost of a
general array sum.

### A Boolean return type

In `algo-367`, the caller asks whether 12,769 is a perfect square.
LLVM-Z80 supplies the answer to the output routine directly. uc80
calculates it at runtime. The [integer evaluator](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_eval.py)
does not accept a Boolean return type.

In a copy, we changed the return type of `isPerfectSquare` from
`bool` to `int`. We replaced `true` and `false` with 1 and 0.
A third copy read the same argument from a volatile integer. All
six speed builds gave the expected answer.

| Return type | Input | uc80 cycles | LLVM-Z80 cycles |
|---|---|---:|---:|
| `bool` | Constant | 58,496 | 1,532 |
| `int` | Constant | 1,978 | 246,097 |
| `int` | Volatile | 64,414 | 246,155 |

The result points to type support in the evaluator. A general change
must preserve Boolean conversion and the type of the return value.
The test with a volatile input must still read that input at runtime.

## Verification

The final project run passed 5,211 tests. Two tests skip a source
that contains `__TIME__`. We compiled it with and without debug
information in the same second. The binaries and the assembly without
the debug labels matched. Pytest reported eight differences from the
host in the generated test family and one fixture warning.

The Unix run had 276 correct outputs and the two known V7 `exp`
differences. The full run had 2,000 correct outputs and the same
two differences. The Modbus, loop, call evaluation and literal output
checks passed. The call check compared 152 CP/M builds with native
execution.

The [Z80 Bench snapshot](benchmark_behavior.md) matched the prior
local run, including all 85 feature tests. These CP/M results do
not give a score for the live benchmark site.

## Reproduce the results

The [setup instructions](early_unix.md) describe the compiler tools.
These commands verify the saved measurements.

```sh
python3 bench/corpus.py --saved
python3 bench/check_presets.py --saved
python3 bench/corpus_peers.py --full --saved --gaps 10
```

These commands rebuild the programs. The last one also runs the five
peer compilers. The historical comparison without `--full` still
uses the original 501 inputs.

```sh
python3 bench/corpus.py --check
python3 bench/check_presets.py --check
python3 bench/corpus_peers.py --full --check --gaps 10
```
