# Strength reduction in two integer loops

The speed preset can now replace a multiplication in a loop with an
address update. It does this for two operations. One computes a sum or
difference of array elements. The other processes adjacent rows of a
matrix. Neither decision applies to the size preset.

We classified each operation as **specialized** before its trial.
The [policy](optimization_policy.md) requires a cycle reduction of at
least 5% in each of three independent programs for each operation.
The general rule requires 1% across all 1,000 programs. We kept the
general trials separate.

## Integer sums and differences

For example, the [array pass](../src/uc80/array_sum.py) can compile
this loop with one address addition per byte element.

```c
for (unsigned i = 0; i < n; ++i)
    sum += a[i * stride];
```

HL holds the address. BC holds the number of elements that remain.
DE holds the low 16 bits of the result. For a 32-bit sum of words,
the compiler updates the high word in shared storage when necessary.
Sign extension can cancel a carry or a borrow.

For a variable step, the compiler saves BC and restores it.
For a small positive constant, it increments HL.

The loop must start at zero and have a single accumulator update.
The test can put the bound on either side of the comparison.
The product can put the stride on either side of the index.
The pass accepts byte and word elements, positive and negative steps
and repeated reads with a zero step.

The count controls the loop. If the count is zero or the signed
bound is negative, the loop reads no elements. An index that
survives the loop gets its final value.

A volatile object, a possible alias of the accumulator or a change
to the stride prevents the transformation. So does an early exit.
The compiler keeps the ordinary loop when it cannot prove these
conditions. Each load still uses the input supplied to the program.

## Adjacent matrix rows

For example, each iteration of this loop needs two rows. The next
iteration uses one of the same rows.

```c
for (int r = 1; r < height; ++r)
    for (int c = 0; c < width; ++c)
        a[r][c] = a[r-1][c] + c;
```

The [row pass](https://github.com/avwohl/uc_core/blob/main/src/uc_core/row_reuse.py) keeps the addresses of
consecutive rows in local words. At each update, it copies the
addresses that the next iteration can use again. It advances only
the last address by one row. Reverse loops subtract the row size.
The size comes from the dimension that the compiler saved when it
allocated the array. A later change to the width variable has no effect.

This operation needs an automatic array with a variable row size and a
private 16-bit counter. A single row reference cannot qualify. The
counter and the original condition stay in place. The updates run on
`continue` and stop on `break`.

Address arithmetic uses unsigned words
so a skipped or final iteration cannot create an invalid C pointer.
The conversion to a pointer occurs at the original access. The other
optimizations that exclude functions with variable-length arrays keep
that exclusion. An explicit request to skip a function takes precedence.

## General trials

The broad version keeps a separate address for each scaled subscript.
Each update can cost more than the calculation it replaces. For example, the
Z80 can double a word index with one `ADD HL,HL`. If a call uses HL,
the loop can need several loads and stores to keep the address.
The loop can also need the original index for its exit test.

We tested a second change that counts down to zero when the loop
has no other use for the index. We used the 0.11.0 compiler and the
corrected library for both sides of each speed comparison.

| Change | Faster | Tied | Slower | Cycles saved | Image size change |
|---|---:|---:|---:|---:|---:|
| Increment addresses | 54 | 819 | 127 | 0.092% | +0.312% |
| Count down | 8 | 970 | 22 | 0.013% | −0.006% |
| Both | 94 | 793 | 113 | 0.292% | +0.172% |

Neither change meets the 1% rule. Both stay out of the presets.
The last row shows how the changes interact. It cannot qualify either
change. See also the [earlier general trials](address_optimization.md).

### Why the first result was wrong

Rosetta Code's largest concatenated integer program sorts the array
before it prints the elements. The first address trial printed
`924643644543431` instead of `998764543431`. When `qsort` returned,
two values in the array were wrong. The changed loop had yet to run.

After a swap, the [16-bit sort](../src/uc80/lib/lc/lc_qsort_w.mac)
could continue after the two positions crossed. It passed the comparison
function an address before the first element. A change in the program
layout changed which values the comparison function read.
The [regression test](../tests/test_la_qsort_wr.py) detects this error
even when the three elements in the result are in the correct order.

The sort now checks the positions before it resumes the scan.
We also tested the correction with the original addresses unchanged.
Both versions of the program printed the correct values.

The original control took 371,345,717 cycles on this program.
The corrected control took 570,901 cycles. The address change alone
took 571,069 cycles. The earlier estimate of 0.697% across
1,000 programs included the effect of the sort error. The table above
replaces that estimate.

## Check of the 16-bit sort

First, we compared the corrected library with the original library.
In each preset, 24 programs used the routine. Nineteen ran faster
and five took the same number of cycles.

The bounds check increased the routine from 336 to 340 bytes.
Each of those 24 images grew by four bytes. The check needs no extra
helper or data.

We also checked all 3,280 arrays of length zero through seven with
values from the set −1, 0, 1. Both presets gave the correct order
and counts. The comparator never received the address of either
guard element. This separate test has no weight in the policy review.

Second, we tested the decision to select the 16-bit sort.
We classified it as **specialized** in both presets. The compiler
checks the element size and how the program uses the comparator.
See the [selection rules](family_l.md#qsort-of-16-bit-elements).
We disabled only this decision and kept the corrected library in
both builds. The fallback can use the small sort or the generic sort.

Of the 24 programs, 17 ran faster with the 16-bit sort and seven
ran slower in each preset. All 24 images shrank by 105 to 563 bytes.
The largest relative speed loss was in the concatenation example.
In speed mode, it took 570,901 cycles with the 16-bit sort and
450,290 with the fallback. The comparison includes this loss.

Across all 1,000 programs the 16-bit sort saved 0.337% of cycles in
speed mode and 0.990% of image bytes in size mode. Both results fall
below 1%. The sort qualifies under the specialized rule.

We reviewed three independent implementations from the
[inventory](corpus.md). TheAlgorithms 1207 sorts frequency counts
to find duplicates. LeetCode 2037 sorts two arrays to match students
with seats. LeetCode 881 groups people into boats by weight.
Each program saved at least 5% in cycles with the speed preset
and at least 5% in bytes with the size preset.

| Program | Speed cycles off | Speed cycles on | Cycles saved | Size bytes off | Size bytes on | Bytes saved |
|---|---:|---:|---:|---:|---:|---:|
| `algo-1207` | 12,012,586 | 8,254,293 | 31.29% | 1,578 | 1,033 | 34.54% |
| `lc-2037` | 13,813 | 12,074 | 12.59% | 1,367 | 810 | 40.75% |
| `lc-881` | 11,156 | 5,050 | 54.73% | 1,292 | 742 | 42.57% |

## Diagnostic examples

These examples use 32 elements and a count read at runtime.
Each pair uses the same C source. The control disables only the
array pass. A runtime stride has the value three in this example.
These tests have no weight in the program scores.

| Array expression | Cycles off | Cycles on | Cycles saved | Bytes off | Bytes on |
|---|---:|---:|---:|---:|---:|
| Byte `a[d*i]` | 14,032 | 4,299 | 69.4% | 441 | 298 |
| Byte `a[3*i]` | 6,352 | 3,211 | 49.4% | 312 | 294 |
| Word `a[i]` | 6,064 | 3,019 | 50.2% | 406 | 388 |
| Byte `a[i]` | 4,102 | 2,827 | 31.1% | 292 | 292 |

The [tests](../tests/test_strength_reduction.py) check the order
of the factors, negative steps, a zero stride, negative
bounds, signed bytes, word overflow and wide carries. The matrix
tests cover changes to the width, reverse order, an early exit,
counter aliases and a local declaration that hides the counter.

## Independent programs

We inspected the implementations in the [frozen inventory](corpus.md).
We excluded development benchmarks, synthetic tests and duplicate
drivers from the count.

* TheAlgorithms 2256 totals the input for a comparison of prefix
  and suffix averages. It uses a 32-bit accumulator.
* LeetCode 467 adds the lengths of distinct substrings by final
  character. Rosetta Code's equilibrium index totals an array before
  it compares the sums on either side of an index. Both use 16-bit
  accumulators.
* TheAlgorithms 62 counts paths through a grid. Exercism knapsack
  selects items subject to a weight limit. URI 1478 constructs a
  patterned matrix. LeetCode 410 finds the smallest possible maximum
  sum of contiguous groups. These four implementations use adjacent
  rows for different algorithms. We counted only one path algorithm
  and one URI matrix generator.

## Programs with a change

The table includes every speed-mode executable that changed when
we enabled either loop optimization. Both builds use the same library.
The array pass reduced cycles by at least 5% in three independent
programs. Row reuse did so in four. Both meet the specialized rule.
Neither meets the general 1% rule.

| Decision | Program | Cycles off | Cycles on | Cycles saved | Bytes off | Bytes on |
|---|---|---:|---:|---:|---:|---:|
| Array sum | `algo-2256` | 54,439 | 51,442 | 5.51% | 1,262 | 1,259 |
| Array sum | `ex-dnd-character` | 269,728 | 267,117 | 0.97% | 3,891 | 3,883 |
| Array sum | `lc-416` | 17,482 | 16,815 | 3.82% | 919 | 904 |
| Array sum | `lc-467` | 15,746 | 13,971 | 11.27% | 603 | 601 |
| Array sum | `rc-equilibrium-index` | 11,099 | 10,242 | 7.72% | 918 | 915 |
| Adjacent rows | `algo-62` | 87,090 | 40,878 | 53.06% | 918 | 925 |
| Adjacent rows | `algo-63` | 19,488 | 13,858 | 28.89% | 1,036 | 1,029 |
| Adjacent rows | `ex-knapsack` | 34,148,609 | 16,383,721 | 52.02% | 3,807 | 3,707 |
| Adjacent rows | `lc-410` | 40,774 | 33,680 | 17.40% | 2,650 | 2,655 |
| Adjacent rows | `uri-1478` | 312,345 | 273,713 | 12.37% | 3,632 | 3,539 |
| Adjacent rows | `uri-1557` | 307,392 | 280,562 | 8.73% | 5,642 | 5,593 |

For the other 989 programs, each executable stayed the same.
Together the changes reduced the geometric mean cycle count by
0.255% compared with the same compiler with both changes off.
No program ran slower. The speed
images grew by seven bytes for `algo-62` and five for `lc-410`.
The other nine changed images got smaller. Neither loop optimization
changed the output, cycles or image size in the size preset.

Each matrix needs two bytes of local storage for each row address
that the loop keeps. The image measurements exclude the stack.
The array sum uses the existing variables. A dynamic stride and
some updates to a wide sum each need a temporary push of two bytes.

## Interaction with compile-time evaluation

In `algo-2270` and `lc-724`, the compiler already evaluates the
calls at compile time. The enabled programs still take 2,342 and
1,737 cycles. They count as ties for the array pass.

With call evaluation disabled, these programs must compute the sums
at runtime. The new compiler reduced the cycle counts from 14,122
to 11,535 and from 4,631 to 3,813 in those builds. This reduces the
measured benefit of call evaluation in speed mode from 3.999% to
3.961%. It still meets the general rule.

## Full preset audit

The [previous audit](retention_1000.md) records the release baseline.
The [new enabled builds](../bench/results/strength_corpus.csv.gz) and
[paired measurements](../bench/results/strength_presets.csv.gz)
use the same sources, inputs and expected outputs. Each control
disables one decision. The other options stay fixed.

Before the library correction, we used a separate compiler copy for
each control. We repeated the two loop comparisons with the internal
switches in both presets. For each switch, all 4,004 records matched,
including the executable hashes, cycle counts, sizes and output hashes.

After the correction, we checked the compiler sources, program inputs
and executable hashes for all 19,114 original records. We linked each
program that used the 16-bit sort with the corrected library.
We ran every program again in the emulator, including those whose
executables stayed the same.

We also rebuilt all 1,001 programs from source with each preset.
All 2,002 records matched the updated measurements exactly.
We measured the 16-bit sort separately with its test switch.
The workers could reuse an object file only when the complete
assembly text matched. Each program ran with the same input.
The audit now contains 21,126 records.

The checks cover 1,001 programs in each preset. The only output
difference from the reference was V7 `exp`. It gave the same
incorrect value of 2116 instead of 2117 as before. We excluded
its timing in every comparison. The five supplemental applications
have no weight in the geometric mean.

### Combined programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | Reviewed ≥5% | Decision |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| outline-blocks | size | 1000 | 769 | 5 | -3.170% | 2.678% | — | Meets |
| compact-fmul | size | 1000 | 229 | 0 | -9.469% | 1.123% | — | Meets |
| fast-fadd | speed | 1000 | 253 | 0 | 4.932% | -1.504% | — | Meets |
| fast-fdiv | speed | 1000 | 165 | 0 | 1.277% | -0.009% | — | Meets |
| int-to-float | speed | 1000 | 153 | 20 | 2.422% | 0.355% | — | Meets |
| fast-fmul | speed | 1000 | 228 | 0 | 6.307% | -11.496% | — | Meets |
| native-math | speed | 1000 | 49 | 0 | 2.018% | -0.855% | — | Meets |
| small-printf | speed | 1000 | 372 | 0 | 9.355% | 27.415% | — | Meets |
| small-printf | size | 1000 | 372 | 0 | 8.848% | 28.112% | — | Meets |
| call-eval | speed | 1000 | 38 | 0 | 3.961% | 1.967% | — | Meets |
| call-eval | size | 1000 | 38 | 0 | 4.223% | 2.176% | — | Meets |
| literal-output | size | 1000 | 314 | 0 | 0.479% | 2.673% | — | Meets |
| byte-transfer | speed | 1000 | 6 | 0 | 0.250% | -0.016% | 3 | Meets |
| scan-loops | speed | 1000 | 4 | 0 | 0.165% | -0.027% | 3 | Meets |
| loop-ir | speed | 1000 | 0 | 0 | 0.000% | 0.000% | 3 | Meets |
| row-reuse | speed | 1000 | 6 | 0 | 0.224% | 0.006% | 4 | Meets |
| array-sum | speed | 1000 | 5 | 0 | 0.031% | 0.003% | 3 | Meets |
| qsort-wr | speed | 1000 | 17 | 7 | 0.337% | 0.956% | 3 | Meets |
| qsort-wr | size | 1000 | 24 | 0 | 0.341% | 0.990% | 3 | Meets |

### Original programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| outline-blocks | size | 500 | 412 | 2 | -3.364% | 3.326% |
| compact-fmul | size | 500 | 136 | 0 | -15.222% | 1.794% |
| fast-fadd | speed | 500 | 140 | 0 | 7.401% | -1.997% |
| fast-fdiv | speed | 500 | 68 | 0 | 1.244% | -0.010% |
| int-to-float | speed | 500 | 64 | 2 | 2.922% | 0.254% |
| fast-fmul | speed | 500 | 136 | 0 | 10.619% | -16.989% |
| native-math | speed | 500 | 39 | 0 | 3.197% | -1.300% |
| small-printf | speed | 500 | 124 | 0 | 3.885% | 14.782% |
| small-printf | size | 500 | 124 | 0 | 3.140% | 16.041% |
| call-eval | speed | 500 | 20 | 0 | 3.979% | 1.733% |
| call-eval | size | 500 | 20 | 0 | 4.287% | 2.177% |
| literal-output | size | 500 | 309 | 0 | 0.949% | 5.259% |
| byte-transfer | speed | 500 | 6 | 0 | 0.500% | -0.031% |
| scan-loops | speed | 500 | 4 | 0 | 0.330% | -0.055% |
| loop-ir | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| row-reuse | speed | 500 | 3 | 0 | 0.366% | 0.005% |
| array-sum | speed | 500 | 2 | 0 | 0.013% | 0.001% |
| qsort-wr | speed | 500 | 6 | 2 | 0.042% | 0.755% |
| qsort-wr | size | 500 | 8 | 0 | 0.047% | 0.819% |

### Added programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| outline-blocks | size | 500 | 357 | 3 | -2.977% | 2.025% |
| compact-fmul | size | 500 | 93 | 0 | -4.003% | 0.447% |
| fast-fadd | speed | 500 | 113 | 0 | 2.397% | -1.013% |
| fast-fdiv | speed | 500 | 97 | 0 | 1.310% | -0.007% |
| int-to-float | speed | 500 | 89 | 18 | 1.919% | 0.455% |
| fast-fmul | speed | 500 | 92 | 0 | 1.786% | -6.260% |
| native-math | speed | 500 | 10 | 0 | 0.825% | -0.412% |
| small-printf | speed | 500 | 248 | 0 | 14.513% | 38.176% |
| small-printf | size | 500 | 248 | 0 | 14.220% | 38.446% |
| call-eval | speed | 500 | 18 | 0 | 3.942% | 2.200% |
| call-eval | size | 500 | 18 | 0 | 4.159% | 2.175% |
| literal-output | size | 500 | 5 | 0 | 0.008% | 0.017% |
| byte-transfer | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| scan-loops | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| loop-ir | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| row-reuse | speed | 500 | 3 | 0 | 0.083% | 0.007% |
| array-sum | speed | 500 | 3 | 0 | 0.048% | 0.005% |
| qsort-wr | speed | 500 | 11 | 5 | 0.630% | 1.157% |
| qsort-wr | size | 500 | 16 | 0 | 0.635% | 1.162% |

## Further checks

The Z80 Bench snapshot passed all 119 checks. All 118 tests in the
[previous comparison](../bench/results/z80_1000_replay.csv) gave the
same cycle counts and linked image sizes. The remaining test covers
C2y void expressions. Z80 Bench has no weight in the retention test.

## How to repeat the checks

1. Use the [test setup](early_unix.md#test-every-program).
2. Run `python3 bench/check_presets.py --saved` to check the archived measurements.
3. Run these commands to build and execute each pair again.

   ```sh
   python3 bench/corpus.py --check --disable array-sum
   python3 bench/corpus.py --check --disable row-reuse
   python3 bench/corpus.py --check --disable qsort-wr
   ```

4. Check the number of independent programs for each applicable preset.
5. Run `python3 bench/check_presets.py --check` to test all the audited decisions.
