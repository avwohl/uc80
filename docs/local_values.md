# Local value numbering in uc80

20 December 2026 · [Policy](optimization_policy.md) · [Inventory](corpus.md) · [Paired measurements](../bench/results/local_values.csv.gz)

**Keep the pass in both presets.** Across 1,000 programs, it saved
**0.173% in cycles** for speed and **0.098% in bytes** for size.
No program ran more slowly. The size preset made 161 images smaller
and 15 images larger.

In the speed preset, Partcl used 4.68% to 6.77% fewer cycles on three scripts.
The `jsondump` tool used 2.14% to 6.19% fewer cycles on three documents.
These programs read their inputs at runtime. The compiler can reuse
values in registers as it tests each character.

## What changed in real programs

The [jsmn JSON parser](https://github.com/zserge/jsmn/blob/25647e692c7906b96ffd2b05ca54c097948e879c/jsmn.h)
reads the current position from the parser, checks the bound and
examines the next character. The old assembly fetched the same position
again after the bounds check. It then repeated the address calculation
and the character read after a test for zero.

On the path that continues, the position and character are still in
registers. In the speed build of `jsmn-demo`, uc80 now removes 12
instructions from those two repeated calculations. It also reuses
the sign adjustment between two range tests.

The [Partcl interpreter](https://github.com/zserge/partcl/blob/1ed1df73907875ee770ac65e6546bd56fbc6f637/tcl.c)
tests for several command separators. The Z80 instruction `CP` sets
flags and preserves the character in A. A failed comparison can go
directly to the next test. The interpreter no longer needs to compute
the address and load the same character for every test.

## Evidence outside the corpus

The [application check](../bench/check_local_values.py) builds upstream
programs from the same verified archives as the [second group of 500](corpus.md#second-group-of-500).
The host compiler builds each program from the original C sources.
All 36 CP/M runs from 20 builds matched native output. The test runs
three inputs through each build of `jsondump` and Partcl. These checks
have no weight in the 1,000-program averages.

- `jsondump` reads the actual `library.json` manifest from the jsmn
  archive at runtime. It also reads a nested empty array and a sample
  order with two items. The CP/M console has no file end signal. The port
  replaces the POSIX header and the input call with a reader that stops
  at a null byte. The parser and output code stay intact.
- The unmodified `simple` example reads the user and group fields in
  its own JSON document. The unmodified jsmn suite runs 16 tests.
- The complete Partcl interpreter reads scripts from standard input.
  They calculate a price, sum the numbers from 1 to 8 in a loop and
  call a procedure to square 9. The interpreter accepts a null byte
  at the end.
- The [tiny-regex-c suite](https://github.com/kokke/tiny-regex-c/blob/f2632c6d9ed25272987471cdb8b70395c2460bdb/tests/test1.c)
  checks 76 patterns. The port uses `%u` for the 16-bit `size_t` counters
  in its report. The host uses `%lu`.

| Program | Preset | Cycles off | Cycles on | Bytes off | Bytes on |
| --- | --- | ---: | ---: | ---: | ---: |
| jsondump, manifest | speed | 755441 | 708699 | 5809 | 5695 |
| jsondump, nested array | speed | 21962 | 21492 | 5809 | 5695 |
| jsondump, order | speed | 324550 | 311800 | 5809 | 5695 |
| jsondump, manifest | size | 806245 | 743206 | 5469 | 5410 |
| jsondump, nested array | size | 23826 | 23221 | 5469 | 5410 |
| jsondump, order | size | 352088 | 333941 | 5469 | 5410 |
| simple | speed | 165048 | 154399 | 4632 | 4518 |
| simple | size | 182454 | 167764 | 4260 | 4201 |
| jsmn tests | speed | 1997171 | 1823937 | 12212 | 12098 |
| jsmn tests | size | 2289156 | 2044499 | 11711 | 11652 |
| Partcl, product | speed | 1530176 | 1429338 | 9939 | 9878 |
| Partcl, loop | speed | 11837807 | 11283909 | 9939 | 9878 |
| Partcl, procedure | speed | 1868720 | 1742291 | 9939 | 9878 |
| Partcl, product | size | 1622428 | 1521590 | 9581 | 9520 |
| Partcl, loop | size | 12493026 | 11939128 | 9581 | 9520 |
| Partcl, procedure | size | 1992734 | 1866305 | 9581 | 9520 |
| tiny-regex-c | speed | 1252965 | 1243701 | 6994 | 6922 |
| tiny-regex-c | size | 1323291 | 1310454 | 6787 | 6723 |

The three jsmn programs use one library. The measurements include
input and output. Different inputs to the same executable and tests
of the same library cannot establish independent wins.

### Shared parser correction

The unmodified jsmn suite exposed an existing compiler error. The C
front end interpreted `"[[]]"` as an empty C23 attribute and emitted
a string with one space. The token count test failed with the new
optimization on and off, and with `-O0`.

The [uc_core correction](https://github.com/avwohl/uc_core/commit/7ce2a2d2cf491f69e452193cc14ed1ca8a5c0e55)
protects literal and comment tokens during declaration analysis.
Real attributes can contain strings. The parser restores only the
tokens that remain after it removes the attributes. Both sides of
the final comparison use that correction. All 16 jsmn tests passed
in both presets with the optimization on and off.

The fix also restored the original string `"{{([[]]{})[{}]}}"` in
`algo-20`. The old compiler emitted `"{{( {})[{}]}}"`. The program
accepted both strings, so its output check missed the error.

With the optimization off, the correct string added three bytes and
raised speed cycles from 8,725 to 10,049. The size build went from
9,462 to 11,023 cycles. The other 2,000 control binaries matched the
[previous run](slot_optimization.md). The comparison below gives no
credit for the shorter, incorrect string.

## Published general method

Andrew Myers describes [how to eliminate redundant expressions](https://www.cs.cornell.edu/courses/cs4120/2021sp/lectures/28cse/lec28-sp19.pdf)
in Cornell CS 4120, lecture 28. The pass assigns the same number when
an expression and all its inputs match. The [Z80 pass](../src/uc80/peep_flow.py)
starts with a distinct value for each register byte. It tracks copies,
exchanges, loads, arithmetic and the two bytes of a register pair.
An indirect read uses the values of the address bytes as its key.

The pass keeps the first computation. It can copy an available byte
from a register for a later read. It also compares the current state
with up to 16 earlier states. It can remove a sequence only if all
live bytes agree and no subsequent instruction needs the flag changes.
It restores the actual values of any unused temporary registers in
its analysis after each deletion.

A conditional jump preserves known values on its fall-through path.
The pass never deletes the jump. A label, a store, a call, a stack
operation or an unknown effect ends the region. Labels surround
each volatile access. The pass skips units with interrupt
handlers, absolute objects or atomic or bit-precise types.
The [tests](../tests/test_local_values.py) cover aliases, address changes,
live flags, volatile accesses and jumps with fixed offsets.

## Results across the full inventory

The [runner](../bench/corpus.py) built and ran 1,001 programs in each
preset, with and without `--no-local-values`. All other settings
stayed fixed. The four V7 `exp` runs had the known difference of
2116 versus 2117. They earned no score. All other outputs matched.

Each program has equal weight. The reduction equals one minus the
geometric mean of the enabled value divided by the disabled value.
Wins and losses use cycles for speed and image bytes for size.
The [checker](../bench/retention_report.py) applies the 1% test to
the original integers before rounding.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 164 | 836 | 0 | 0.173% | 0.119% | No |
| Combined | size | 1,000 | 161 | 824 | 15 | 0.221% | 0.098% | No |
| Original | speed | 500 | 85 | 415 | 0 | 0.219% | 0.158% | No |
| Original | size | 500 | 85 | 410 | 5 | 0.276% | 0.128% | No |
| Added | speed | 500 | 79 | 421 | 0 | 0.127% | 0.081% | No |
| Added | size | 500 | 76 | 414 | 10 | 0.165% | 0.067% | No |

Neither of the two comparisons reached 1%. The
[policy](optimization_policy.md) permits this published general method
below that mark. The five speed gains above 5% came from `algo-125`,
`algo-917`, `ex-luhn`, `lc-388` and `lc-657`. Only `algo-125` saved
at least 5% in size. We did not count these exercises as independent
application wins.

### Tradeoffs

All images that grew ran faster. Two grew in the speed preset and
15 grew in the size preset. The table lists the increases in image bytes.

| Bytes added | Speed preset | Size preset |
|---:|---|---|
| 1 | — | `algo-142`, `fix-exp`, `head`, `rc-url-encoding` |
| 3 | — | `algo-13`, `fix-mul`, `fix-sqrt` |
| 5 | `lib-atoi` | `lc-1130`, `lib-atoi` |
| 6 | `lib-strncmp` | `fix-asin`, `fix-atan2`, `fix-div`, `fix-log2`, `fix-sin`, `lib-strncmp` |

In `lib-strncmp`, one fewer load let the loop optimizer repeat the
test at the bottom of the loop. This saved 437 cycles in each preset.
In the size build of `fix-div`, the compiler chose a shorter shared
sequence. Some callers then needed an extra load. In `head`, both the
loop test and the choice of shared sequences changed. The size build
grew from 850 to 851 bytes and saved 95 cycles.

### Effect on programs with different drivers

The initial trial used 38 Unix commands, eight embedded library
drivers and 13 C Algorithms programs. These 59 programs also appear
in the full comparison. The other 941 programs yielded 135 more speed
wins and 128 more size wins.

| Group | Pairs | Speed wins | Speed losses | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unix commands | 38 | 21 | 0 | 0.241% | 25 | 1 | 0.314% |
| Embedded libraries | 8 | 5 | 0 | 1.273% | 5 | 0 | 0.772% |
| C Algorithms | 13 | 3 | 0 | 0.025% | 3 | 0 | 0.070% |
| All three groups | 59 | 29 | 0 | 0.334% | 33 | 1 | 0.322% |
| Other programs | 941 | 135 | 0 | 0.163% | 128 | 14 | 0.084% |
| Without the three families | 719 | 145 | 0 | 0.190% | 144 | 13 | 0.101% |

The last row is a separate check on the effect of shared output code.
It omits all 136 TheAlgorithms/C programs in the original group and
the 145 DSP and raymath programs. They use common routines to print
numbers. The reduction in speed cycles rose to 0.190% on the remaining
719 programs.

The speed build of `wc` reused the sign adjustment in the test
`' '<c&&c<0177`. This removed three instructions from its loop and
saved 2.46% of total cycles. The command `look` saved 2.29% and
`cal` saved 1.13%. The corpus drivers for jsmn and Partcl saved
4.48% and 3.92%, respectively.

The counts against the best correct [archived peer](speed_review.md)
stayed at 704 speed wins in 831 comparisons and 754 size wins in 830.
Those comparisons do not affect the decision.

## Separate Z80 Bench results

The [Z80 Bench snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2)
passed all 34 workload checks and 85 C feature checks with the pass
on and off. The [local measurements](../bench/results/z80_local_values.csv)
use the harness size metric. It excludes the empty harness and input
bytes. With the pass off, all workload results matched the
[previous defaults](slot_optimization.md#separate-z80-bench-check).

| Comparison across 13 scored workloads | Speed cycles saved | Speed bytes saved | Size cycles saved | Size bytes saved |
|---|---:|---:|---:|---:|
| Local value reuse alone | 0.029% | 0.049% | 0.028% | 0.053% |
| All changes since [0.14.0](https://github.com/avwohl/uc80/tree/2642addb67b0fc6432bad3b0c10eb2e425f358ed) | 7.740% | 0.217% | 0.291% | 0.143% |

This pass saved cycles and bytes in CoreMark, Puff and `stdcbench`.
Dhrystone saved five bytes in each preset. All other workloads tied.
The [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
gave the same 34 measurements with the new defaults. All 84 of its
C feature checks passed. These local results have no weight in the
decision to keep the pass.

## Other checks

The uc80 suite passed 5,283 tests. Two tests skipped programs that
embed the build time. Eight warnings reported host differences and
one reported a deprecated pytest fixture. The separate historical Unix
check had 276 matches and the same two V7 `exp` differences.

The Modbus, loop, call evaluation and literal output checks passed.
The shared parser suite passed 651 tests. It skipped one test because the
parser cannot read `__interrupt(5)`. The uc386 suite passed 560
tests and skipped the MicroPython check because the binary was absent.

## Reproduce the checks

Use the [test setup](early_unix.md#test-every-program). The application
check needs the shared parser fix in uc_core at `7ce2a2d` or later.
The measurements used Python 3.15.3, um80 0.4.4, upeepz80 0.2.8 and
z88dk-ticks at `c16b712`. The version probe still reports old package
metadata for the editable installs. The checks used this uc80 source
tree and the corrected uc_core source tree.

Verify the stored measurements or repeat the comparison.

```sh
python3 bench/corpus.py --saved bench/results/local_values.csv.gz --disable local-values
python3 bench/corpus.py --check --disable local-values
python3 bench/check_local_values.py
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable local-values
```
