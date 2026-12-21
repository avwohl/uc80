# Fold a pair of branches into one conditional jump or return

21 December 2026 · [Policy](optimization_policy.md) · [Inventory](corpus.md) · [Paired builds](../bench/results/branch_fold.csv.gz)

Keep this pass in both presets. **All 25 scripted applications**
ran faster in both presets. On average, the speed preset saved
**0.901% in cycles** and the size preset saved **0.303% in bytes**.
The screen library accounted for most of the gain.
In 20 applications, the compiler also saved cycles in the
application code.

Across the 1,000 program pairs, the speed preset saved **0.077%
in cycles** and the size preset saved **0.062% in bytes**.
No image grew. One program, `lib-memset`, ran slower because
its buffer moved. Both builds gave the same output in every test.

## Scripted applications

I ran [all 25 applications](../bench/results/branch_fold_apps.csv)
from the [tier 3 inventory](compiler_survey.md#scripted-applications).
For both presets, the only difference between the paired compiler
commands was the switch `--no-branch-fold`. I kept the source directory
and input script fixed. All 100 configurations passed the checks
for both the test build and the timed build.

Each program ran faster in both presets. In speed mode, 19 images
got smaller and six stayed the same. In size mode, all 25 images
got smaller. The space for uninitialized data stayed the same.

| Applications | Count | Speed cycles saved | Speed bytes saved | Size cycles saved | Size bytes saved |
|---|---:|---:|---:|---:|---:|
| All | 25 | 0.901% | 0.211% | 0.858% | 0.303% |
| With tinycurses | 7 | 2.843% | 0.243% | 2.726% | 0.509% |
| Without tinycurses | 18 | 0.136% | 0.199% | 0.122% | 0.223% |

The table gives geometric means for complete executions.
I matched the [speed profiles](../bench/results/branch_fold_app_profile.csv)
to assembler listings. The profiler reproduced the output and
cycles of the normal emulator. I counted the cycles in the test
and the instruction it could skip. I then subtracted the cycles
in the new conditional instruction.

I checked the [screen library](../bench/support/tinycurses.c),
[console input](../bench/programs/stdio-glue/sglue.c), [output formatter](../bench/support/posix_shim.c)
and BSD support functions separately. The profiles identify them
by the prefixes `tc_`, `sg_`, `px_` and `bc_`. The totals for
these functions include changes outside the branch pairs.

**Twenty applications** saved cycles outside the support functions.
If I subtract the support code gains and keep all 25 programs
in the average, the speed gain falls to 0.052%. The five programs
with gains only in support code were Worm and the BSD programs
`bcd`, `morse`, `pig` and `ppt`.

### How much did the screen library save?

The [tinycurses refresh loop](../bench/support/tinycurses.c#L303)
compares each character with the one already on the terminal.
When they match, the loop continues to the next character.
The compiler replaced a jump over that `continue` with a single
jump to the loop update.

In [Robots](../bench/programs.d/games_curses.toml#L34), the loop
checked 1,737,600 characters. Of these, 1,726,485 matched.
Each match saved seven cycles. Each of the 11,115 changes
saved five. This one decision saved 12,140,970 cycles.
The whole program ran 2.70% faster.

The output formatter saved 470 more cycles. The remaining
236,328 cycles came from the game, including 227,355 in
`move_robots`. In [Worm](../bench/programs.d/games_curses.toml#L391),
the speed build ran 3.30% faster. The refresh loop accounted
for all but 22 of the 12,455,842 cycles saved. The formatter
accounted for the other 22.

In Invaders the formatter also saved 18 cycles outside the
branch pairs. An address change let the program skip one
increment of the high byte of a pointer. The increment cost
23 cycles. The jump that skipped it cost five more cycles.

### Chess and backgammon

In [chess](../bench/programs.d/games_stdio.toml#L364), three pairs of
jumps in the recursive search saved 2,525,956 cycles. The console
reader saved another 105. The speed build took 1,577,076,255
cycles, down from 1,579,602,316. Its image stayed at 9,351 bytes.

[V7 backgammon](../bench/programs.d/games_stdio.toml#L404) saved
364,944 cycles in speed mode. Of those, 178,740 came from
`getprob`, 81,543 from `movegen` and 31,400 from console input.
The size image fell from 10,828 to 10,750 bytes.

The [Mille](../bench/programs.d/games_curses.toml#L817) size build
saved the most space. The image fell from 18,493 to 18,310 bytes.
The game used 21,011,136 fewer cycles in each preset.

### Five builds without execution tests

I built the [demo](../bench/programs.d/games.toml#L41) and
[four larger programs](../bench/programs.d/games_big.toml)
from the previous review with the size preset.
All five images got smaller. Space for uninitialized data
(BSS) stayed the same. Trek and Adventure still exceed the
memory limit.

| Program | Bytes off | Bytes on | BSS | Fits with stack |
|---|---:|---:|---:|---|
| `curses-demo-size` | 4,984 | 4,954 | 4,140 | Yes |
| `monop-size` | 33,067 | 33,021 | 1,895 | Yes |
| `trek-size` | 56,073 | 55,933 | 2,691 | No |
| `adventure-size` | 31,972 | 31,817 | 64,098 | No |
| `mojozork-size` | 20,674 | 20,636 | 5,868 | Yes |

Adventure includes the path to `save.c`. The path was two
bytes longer than in the previous review. I used the same path
for both builds here.

## How branch folding works

I classified the change before the builds as a published
general method for both presets. The
[LLVM branch folder](https://llvm.org/doxygen/BranchFolding_8cpp_source.html#l01559)
reverses a condition when the true path starts at the next
block. The processor can then continue directly into that block. The [uc80 implementation](../src/uc80/looprot.py)
applies the same rule when a conditional jump skips one
unconditional jump or return.

For example, a loop can compare two bytes and skip the rest
of the iteration if they match.

| Without the pass | With the pass |
|---|---|
| `CP (HL)` | `CP (HL)` |
| `JR NZ,@change` | `JR Z,@next` |
| `JR @next` | |
| `@change:` | `@change:` |

When the bytes match, the original code takes seven cycles to
test the condition and 12 to jump. The new code takes 12.
When the bytes differ, the cost falls from 12 cycles to seven.
Both versions preserve the flags and reach the same destination.
The pair shrinks from four bytes to two.

The [Z80 timing table](https://railtron.com/files/spectrum/ZX-Z80.pdf#page=8)
also explains the other cases. Only the zero and carry tests
have a relative form. A sign or parity test needs an absolute
jump. The compiler keeps an absolute jump if the second jump
already uses one. The assembler can also extend a relative
jump if its destination is too far away.

If the second instruction is a return, the compiler emits a
[conditional return](https://railtron.com/files/spectrum/ZX-Z80.pdf#page=9).
It takes 11 cycles to return or five to continue. A conditional
return reads the stack only on the return path.

### Limits and checks

The compiler runs this pass after it rotates loops. The switch
`--no-branch-fold` disables only this step. The pass checks
the labels of generated C functions. It leaves inline assembly
and functions marked `optnone` alone. It skips builds with
interrupt handlers, absolute objects, atomic objects or bit-precise
integers. Debug markers stay in place.

The skipped instruction must have no label of its own. The
compiler also checks the assembler layout. For example, a
jump to `@start+2` could enter the second instruction directly.
The pass leaves the pair alone in that case. It does not use
program names, inputs, execution counts or timing markers.

The [tests](../tests/test_branch_fold.py) cover all eight conditions,
protected regions, alternative entry points and a loop that reads
a volatile mask. I also assembled 60 pairs of branch sequences
and ran them in the Z80 emulator. I tried each legal condition
for JR and JP with a forward JR, forward JP, backward JR,
out-of-range JR and return.

For each sequence, I tried all 256 values of the flags register.
I compared the path taken with the corresponding flag bit.
Both builds gave the expected path in all 15,360 cases.

## Programs with console input

I ran the [supplemental programs](../bench/check_local_values.py)
with both switch settings and both presets.
All 96 outputs matched the host. In each preset, eight of 11
programs got smaller. Thirteen of 24 inputs ran faster and
the other 11 tied. For example, the long chain in `tsort`
saved 1,588 cycles. The Partcl loop saved 520 cycles.

### Two Unix search commands

I also ran the [V7 grep and fgrep ports](../bench/early_unix/commands.py)
with patterns and text that the compiler could not know.
I used a private copy of each driver. The first line supplied
the pattern and the rest supplied the text. Both commands
kept the `-n` option to print line numbers. Each build of each command
read four inputs in separate runs.

All 32 outputs matched the host. In speed mode, `grep` shrank
by 40 bytes and `fgrep` by 16. In size mode, they shrank by
36 and 16 bytes. I recorded the [input results](../bench/results/branch_fold_inputs.csv)
separately from the 1,000 scored pairs.

For the build log, I numbered 66 lines from 00 through 65.
Each number had a space after it. The lines repeated the sequence
`start`, `build src/util.c`, `link util`, `build src/io.c`,
`test ok` and `done`. Each line ended with a newline.
The 869 bytes crossed the 512-byte input boundary.

| Command | Pattern | Matches | Speed cycles off | Speed cycles on | Reduction |
|---|---|---:|---:|---:|---:|
| `grep` | `build .*io` | 11 | 1,032,242 | 1,019,097 | 1.273% |
| `grep` | `^.. ` | 66 | 1,744,958 | 1,738,625 | 0.363% |
| `fgrep` | `build src/` | 22 | 1,207,009 | 1,206,793 | 0.018% |
| `fgrep` | `65 done` | 1 | 1,023,221 | 1,023,026 | 0.019% |

In the first row, `execute` saved 9,108 cycles and `advance`
saved 3,938. The other 99 came from pattern setup and output.
In the busiest pair of jumps, the program tested the condition
715 times and took the second jump 693 times. Those 693 jumps
saved seven cycles each. The other 22 saved five
each. This accounts for 4,961 cycles in `execute`.

### Searches in strings and removal of columns

The [4.3BSD library tests](../bench/early_unix/library.py) call
`strspn` and `strcspn` on successive suffixes of a string.
Both routines test each input byte against a set of characters.
On a match, the code breaks out of the inner loop. One jump is
sufficient for both paths.

In the speed build of `strspn`, the processor made 1,885
comparisons. It found 270 matches. Those matches saved seven
cycles each. Each of the other 1,615 comparisons saved five cycles.
This change accounts for the drop from 154,052 to 144,087 cycles,
or 6.47%. The same change saved 5,840 cycles in `strcspn`.

I then supplied the set and the string on two lines at runtime.
The following numbers include input, a single call and output.
The profiler found all the savings inside the library routines.

| Character set | Input | Result of strspn | Speed cycles off | Speed cycles on | Reduction |
|---|---|---:|---:|---:|---:|
| `0123456789.` | `3.14.159-rc1` | 8 | 19,969 | 19,643 | 1.63% |
| `a` | 240 copies of `a` | 240 | 128,894 | 127,214 | 1.30% |
| `/.:` | `src/code/main.c:98` | 0 | 15,114 | 15,099 | 0.10% |
| Lowercase a through z | `compiler output` | 8 | 27,940 | 27,339 | 2.15% |

I also tested `colrm 3 11` with tabs, short lines and a table
of 20 rows. The table took 237,604 cycles in speed mode,
down from 240,420. All 44 runs of the three programs matched
the host across the two presets and both switch positions.

## The 1,000 program pairs

I built all 139 historical programs and 862 modern programs
with both presets. For each build I repeated the test with
`--no-branch-fold` and kept all other settings fixed. The disabled
builds reproduced all 2,002 binaries from the
[previous pass](constant_reuse.md).

Of 4,004 runs, 4,000 gave the expected output. As before, V7
`exp` gave 2116 instead of 2117 in all four runs. I excluded
these runs from the scores. Output and BSS matched in each pair.

### Published general method

A win means fewer cycles in speed mode or fewer image bytes in
size mode. The geometric mean gives each pair the same weight.
It includes ties and losses. Neither preset reached 1% across
all 1,000 pairs. The [policy](optimization_policy.md) allows
this published general method below 1%.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 213 | 786 | 1 | 0.077% | 0.057% | No |
| Combined | size | 1,000 | 221 | 779 | 0 | 0.074% | 0.062% | No |
| Original | speed | 500 | 77 | 422 | 1 | 0.097% | 0.062% | No |
| Original | size | 500 | 84 | 416 | 0 | 0.093% | 0.065% | No |
| Added | speed | 500 | 136 | 364 | 0 | 0.058% | 0.053% | No |
| Added | size | 500 | 137 | 363 | 0 | 0.056% | 0.058% | No |

In speed mode, 170 images got smaller. Only `strspn` and
`rc-stern-brocot-sequence` saved at least 5% in cycles.
In size mode, 213 programs ran faster and one ran slower.
No image shrank by 5%.

Against the [stored peer results](../bench/corpus_peers.py),
speed wins rose from 708 to 709 in 831 comparisons. The compiler
gained a win in `ex-sieve`. Size wins rose from 758 to 759 in 830
comparisons. The compiler gained a win in `algo-110`.
These comparisons do not decide whether to keep the pass.

### Commands and libraries

| Group | Pairs | Speed wins | Speed losses | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unix commands | 38 | 27 | 0 | 0.337% | 28 | 0 | 0.268% |
| Embedded libraries | 8 | 7 | 0 | 0.089% | 7 | 0 | 0.278% |
| C Algorithms | 13 | 6 | 0 | 0.240% | 6 | 0 | 0.084% |
| All three groups | 59 | 40 | 0 | 0.282% | 41 | 0 | 0.229% |
| Other programs | 941 | 173 | 1 | 0.065% | 180 | 0 | 0.051% |
| Without three families | 719 | 199 | 1 | 0.101% | 207 | 0 | 0.078% |

### Which code got faster?

I used the [instruction profiler](../bench/early_profile.py) on
both versions of each program whose binary changed. In each preset
that gave 221 pairs. Each run reproduced the output and total cycles.
I matched the addresses in the assembler listings to the execution
counts. The [profiles](../bench/results/branch_fold_profile.csv)
show how often each program reached the tests and how many cycles
they saved. The column `second_instructions_skipped` counts
executions of the second instruction in the original pair.

In speed mode the compiler combined 353 pairs of jumps and
56 pairs that ended in a return. In size mode it combined 350
and 56 respectively. In both presets, 213 programs ran faster.
Seven more had different code but took the same time.

Of the 213 faster programs, 199 saved cycles outside `main`.
They included 27 Unix commands, seven embedded library examples
and six C Algorithms programs. The 14 gains confined to `main`
can include test setup. A gain in a library can also be small.
For example, 41 Tulip programs saved seven cycles each.
The tests for related routines do not establish independence.

The final row in the table above omits TheAlgorithms/C, DSP
and raymath. Programs in each family share test code.
I kept all of them in the full comparison.

### Buffer alignment in lib-memset

The speed build of `lib-memset` took 15,500 cycles, up from
15,205. In size mode, the cost rose from 15,274 to 15,569
cycles. The change to the branch saved two cycles. It also moved the
destination of the 17-byte fill from 0372h to 0370h in speed
mode and from 036Ah to 0368h in size mode.

The routine writes bytes at each end of the buffer. It then
advances to a four-byte boundary and writes complete words
of four bytes. The new address gave
it four words to write instead of three. The extra iteration
cost 297 cycles.

I inserted zero to three unused bytes before the data segment
in each assembly file. This let me compare all four alignments.
All 16 outputs matched. At the same alignment the new build
saved two cycles. The score includes the original 295-cycle
slowdown with no padding.

## Z80 Bench

All 17 workloads and 85 C feature tests passed on the
[snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2)
with the pass on and off. The disabled builds reproduced the
[previous results](constant_reuse.md). Among the 13 scored
workloads, five got faster and smaller in each preset.
The other eight tied. None of the 17 got slower or larger.

| Preset | Cycles saved | Adjusted bytes saved | Image bytes saved |
|---|---:|---:|---:|
| Speed | 0.016% | 0.085% | 0.042% |
| Minimum size | 0.015% | 0.089% | 0.044% |

The [runner](https://github.com/zlfn/z80-bench/blob/ca6f364870d1fd48ec6359fc0a760ad41fa114f2/bench.py#L802-L808)
subtracts the empty program and the fixed input to get the
adjusted size. The [paired results](../bench/results/z80_branch_fold.csv)
give adjusted size in `bytes` and image size in `total`.
In both presets, the puff decompressor saved 12 bytes and 5,507
cycles. CoreMark saved six bytes and 1,191 cycles.

I also ran the [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
with the pass on. All 84 C feature tests passed. The 34 workload
and preset combinations reproduced the snapshot cycle counts
and both sizes. These comparisons stay separate from the full
CP/M inventory.

## Other checks

Pytest reported 5,377 passes, two skips and nine warnings.
The debug information and IX range tests each skipped one case
because the program contains the build time. Eight warnings
came from comparisons with the host. One concerned a pytest
fixture that runs once per class.

The separate early Unix check passed 276 of 278 builds. The two
V7 `exp` results matched the full run. The Modbus, loop IR, loop
evaluation, call evaluation and literal output checks passed.
All 152 builds in the call evaluation check matched native execution.
I also verified the saved results for the presets and this pass.

## Reproduce the comparison

Use the [test setup](early_unix.md#test-every-program).
Run the first command to verify the stored results.
Run the other commands to rebuild the corpus, the 11 standard
input tests and Z80 Bench.

```sh
python3 bench/corpus.py --saved bench/results/branch_fold.csv.gz --disable branch-fold
python3 bench/corpus.py --check --disable branch-fold
python3 bench/check_local_values.py --disable branch-fold
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable branch-fold
```

Use the same input scripts and working directories for both application builds.

```sh
cut -d, -f1 bench/results/branch_fold_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_FLAGS=--no-branch-fold UC80_BENCH_RESULTS=bench/_work/branches_off.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
cut -d, -f1 bench/results/branch_fold_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_RESULTS=bench/_work/branches_on.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
```
