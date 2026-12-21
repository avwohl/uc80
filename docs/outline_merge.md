# Share longer instruction sequences in size mode

21 December 2026 · [Policy](optimization_policy.md) · [Inventory](corpus.md) · [Paired builds](../bench/results/outline_merge.csv.gz)

Keep the second search for repeated instructions in size mode.
Of 25 scripted applications, **17 had smaller images** and **12 ran faster**.
The largest changes were 1,138 fewer bytes in Empire and 2.07%
fewer cycles in the chess program.

Across 1,000 scored programs, the geometric mean fell by **0.088%
in bytes** and **0.048% in cycles** in size mode. In speed mode, all
binaries were identical. Neither preset reached 1%. The policy
permits this published general method below that threshold.
The 13 scored Z80 Bench workloads used 0.811% fewer bytes in
size mode.

## Scripted applications

I ran the [25 applications](../bench/results/outline_merge_apps.csv)
from the [tier 3 inventory](compiler_survey.md#scripted-applications)
with both presets and both switch settings. Each pair used the
same source directory and input script. All 100 configurations
passed the checks for the test build and the timed build.
The counts include the entire execution.

In size mode, the number of calls to shared sequences in the
assembly fell from 4,299 to 3,975. No application grew or took
more cycles. All 25 speed builds tied on both measures.

| Size builds | Programs | Smaller | Faster | Bytes saved | Cycles saved |
|---|---:|---:|---:|---:|---:|
| All applications | 25 | 17 | 12 | 0.254% | 0.128% |
| With tinycurses | 7 | 6 | 5 | 0.160% | 0.126% |
| Without tinycurses | 18 | 11 | 7 | 0.291% | 0.128% |
| Without Empire | 24 | 16 | 11 | 0.166% | 0.132% |

### Where the time went

In [the chess program](../bench/programs.d/games_stdio.toml#L364),
the recursive search in `D` had six fewer calls in the assembly.
For example, the compiler combined two calls and the next two
instructions into one routine of 20 instructions. Over the game,
`D` made 1,496,851 fewer calls. That accounts for all 40,414,977
cycles saved, or 2.07%. The image fell from 5,627 to 5,594 bytes.

[Empire](../bench/programs.d/games_stdio.toml#L320) saved the most
space. Its image fell from 48,498 to 47,360 bytes. The game made
5,461 fewer calls, which saved 147,447 cycles. The computer player
accounted for 3,418 of those calls. In [Super Star Trek](../bench/programs.d/games_stdio.toml#L423),
the game saved 117 bytes and 1,215 cycles. All 45 calls removed
came from combat and the setup of a new quadrant.

[Invaders](../bench/programs.d/games_curses.toml#L1272) saved
3,666,159 cycles. The shared screen library accounted for
3,654,720 of them. It made 111,648 fewer calls to write
characters and 23,712 fewer calls to refresh the screen.
The timer and the output formatter saved another 11,421 cycles.
I could not attribute the last 18 cycles to calls.

In Robots, the same library accounted for all 955,260 cycles saved.
The table also shows the results for the other 18 applications.

I used a [copy of the emulator with instruction counters](../bench/early_profile.py)
to check all 12 faster programs. Its output and total cycles
matched the normal emulator. I counted calls at the addresses
in the assembler listings. The figures in the results file
come from the normal emulator.

### Programs that only check size

I selected the [demo](../bench/programs.d/games.toml#L41) and
[four larger programs](../bench/programs.d/games_big.toml) that
had produced a linked file in the local work directory.
I built each one with the size preset and both switch settings.
The table shows the linked image and the space for data without
initial values (BSS). BSS and the sizes of separately compiled
objects stayed the same.

| Program | Bytes off | Bytes on | BSS | Fits with stack |
|---|---:|---:|---:|---|
| `curses-demo-size` | 5,009 | 5,009 | 4,140 | Yes |
| `monop-size` | 33,345 | 33,098 | 1,895 | Yes |
| `trek-size` | 56,390 | 56,115 | 2,691 | No |
| `adventure-size` | 32,433 | 32,279 | 64,098 | No |
| `mojozork-size` | 20,816 | 20,694 | 5,868 | Yes |

These builds have no execution check. Trek and Adventure still
exceed the memory limit. None of these results enters the averages.

## How the compiler selects shared code

I classified this change as a **published general method** for the
size preset before the tests. The [machine outliner in LLVM](https://llvm.org/docs/doxygen/MachineOutliner_8cpp_source.html)
finds identical sequences of instructions. It removes copies that
overlap and checks the savings again. [Cooper and McIntosh](https://www.cs.rice.edu/~keith/Publications/EMBED.pdf#page=16)
also describe how to account for overlaps in the cost of shared code.
The choice of limits and the Z80 cost calculation are specific to uc80.

The [uc80 outliner](../src/uc80/outline.py) first selects groups of
three to ten instructions. With `--no-outline-merge`, it stops there.
When a prefix occurs twice or more, the compiler can now extend
the search to 32 instructions.
It also checks shorter alternatives that lost to an earlier choice.
The limit bounds the search on long runs of identical instructions.

For a sequence of `s` bytes with `n` copies, the compiler saves
`(s - 3) × n - s - 1` bytes. Each CALL takes three bytes. The shared
code needs one copy of the instructions and a one-byte RET.
The compiler subtracts the savings it would lose if it removed
old calls. If the other calls no longer save space,
it puts those copies back inline and removes the old routine.

Each new call must cover the start of a different old call in
the same straight line of code. This limits the number of calls
on each path without a profile. The compiler accepts the
change if it saves bytes, or if the size stays the same and the
call count falls. It makes this decision before loop rotation
and final jump selection. The measurements use the linked images.

The search uses the same instructions and operands in every
copy. It excludes labels, control transfers, stack operations,
references to the program counter, fixed jump targets and protected
regions. The compiler does not inspect program names, test data
or expected output. In speed mode, the compiler skips both searches.

The [tests](../tests/test_outline_merge.py) cover copies that overlap,
the cost of extra code at other sites, protected regions and
array stores with volatile inputs. In a separate check, I compared
4,096 generated cases with the original search. Each replacement
preserved the instruction order and operands. No run gained a call.

## Why the Huffman encoder ran faster

The [Huffman program](../bench/expansion/rc.py) compares the
frequencies of two symbols each time it checks a pair in the heap.
To read one frequency, the Z80 reads the symbol index, multiplies
it by four and reads a 32-bit word from the frequency table.

The first search shared the index calculation and the load in
separate routines. The second search combined those two routines
and the addition between them into one sequence of 20 instructions.
The program reads both values on each comparison.

The size build fell from 1,964 to 1,952 bytes. It took 970,935
cycles, down from 995,802. I matched the addresses from the
[profiler](../bench/early_profile.py) to the assembler listings.
The heap sort made 882 fewer calls and `main` made 39 fewer.
At 17 cycles for CALL and 10 for RET, those 921 calls account
for all 24,867 cycles saved. The profiler reproduced the regular
emulator’s output and cycle count.

For a separate test, I removed the fixed string from a private
copy of the program. I replaced the input loop with the code below
and declared `ch` as an `int`. The encoder and the output loop
stayed the same.

```c
while ((ch = getchar()) > 0 && ch != '\n' && ch != '\r') freqs[ch]++;
```

I used each size build for four runs. All eight outputs matched
the host. Both builds gave the same code for each character on
the same input. The image fell from 1,943 to 1,931 bytes. These
runs do not contribute to the scores.

| Console input | Cycles off | Cycles on | Calls removed in the sort | Calls removed in total |
|---|---:|---:|---:|---:|
| `this is an example for huffman encoding` | 1,000,595 | 975,728 | 882 | 921 |
| `abcabcabcabc` | 371,320 | 370,780 | 8 | 20 |
| `hello world` | 489,655 | 485,848 | 130 | 141 |
| 128 A, 64 B, 32 C, 16 D, 8 E, 4 F, 2 G, 1 H | 597,686 | 588,155 | 98 | 353 |

## Full program inventory

I built all 139 Unix and 862 modern inputs in both presets with
and without `--no-outline-merge`. The compiler, tools, libraries,
source and input stayed the same. The control reproduced all
2,002 binaries from the [previous pass](stack_exchange.md).

Of 4,004 runs, 4,000 gave the expected output. The four V7 `exp`
runs gave the same known difference, 2116 versus 2117. I excluded
them from the scores. Each pair had identical output and BSS.

### Published general method

Neither of the two comparisons reached 1%. Wins and losses refer
to cycles in speed mode and image bytes in size mode. The means
include ties and losses. In size mode, 108 programs also ran
faster, 891 tied and one ran slower.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 0 | 1,000 | 0 | 0.000% | 0.000% | No |
| Combined | size | 1,000 | 268 | 731 | 1 | 0.048% | 0.088% | No |
| Original | speed | 500 | 0 | 500 | 0 | 0.000% | 0.000% | No |
| Original | size | 500 | 124 | 376 | 0 | 0.053% | 0.094% | No |
| Added | speed | 500 | 0 | 500 | 0 | 0.000% | 0.000% | No |
| Added | size | 500 | 144 | 355 | 1 | 0.043% | 0.082% | No |

In the [Unix commands](../bench/early_unix/commands.py), 11 of 38
images shrank. The `expand` command used 157,645 cycles, down from
164,179. I also checked the eight embedded library examples and
13 C Algorithms programs. Across these 59 programs, 18 images
shrank and none grew. The mean reduction was 0.089% in bytes
and 0.104% in cycles.

TheAlgorithms/C, DSP and raymath share drivers within each family.
After I excluded those three families, 719 programs remained.
Of these, 204 had smaller images and one had a larger image.
The mean reduction was 0.102% in bytes and 0.057% in cycles.

Against the [stored peer results](../bench/corpus_peers.py),
size mode gained one win in `rc-cantor-set`. Of the 830 programs
with a correct peer result and a correct uc80 result, uc80 won
756, tied one and lost 73. This comparison does not determine
whether to keep the change.

### Two costs from later changes to jumps

One size build grew. In `rc-wordle-comparison` the new choice
removed a call in a loop. The [loop optimizer](../src/uc80/looprot.py)
then selected a faster jump. With `--no-loop-rotate`, both images
used 2,360 bytes and the second search saved 675 cycles.
With the normal preset, the image grew from 2,360 to 2,361 bytes
and the program saved 700 cycles.

The Unix formatter `cb` was the only slower program in size mode.
It saved 21 bytes.
That put the target of a conditional jump within range of a
relative jump. The assembler listings showed JP NZ before the
change and JR NZ after it.

The profiler recorded three jumps to the target in both runs.
They took 30 cycles before the change
and 36 after it. This accounts for the change from 137,991 to
137,997 cycles.

## Interaction with register exchanges

After the [previous pass](stack_exchange.md), 19 programs in size
mode took more cycles. I rebuilt these programs and the one
that grew with all [four switch combinations](../bench/results/outline_merge_interaction.csv).
These are additional runs of the same programs. In the CSV, `ex`
means register exchanges and `merge` means the second search.

With both changes, ten of the 19 ran faster than with both off.
For three of those ten, the effect of register exchanges also
changed direction. The table shows the cycle counts.

| Program | Both off | Exchanges only | Second search only | Both on |
|---|---:|---:|---:|---:|
| `rc-averages-median` | 195,390 | 195,430 | 193,500 | 193,432 |
| `rc-huffman-coding` | 988,703 | 995,802 | 988,703 | 970,935 |
| `tulip-mfi` | 1,377,266 | 1,377,496 | 1,375,754 | 1,375,606 |

The second search left the cycle counts of the other nine
unchanged. The largest earlier costs remain in `lib-strchr`
(4,312 cycles) and `rc-sorting-algorithms-permutation-sort`
(1,510 cycles). The four extra bytes remain in
`dsp-mat_cmplx_mult`. The separate jsmn tests still take
1,520 extra cycles.

## Complete programs with different inputs

The [application check](../bench/check_local_values.py) compared 68
executions from 36 builds with the host. All outputs matched.
The table shows each size build that changed in either measure.
For programs with several inputs, it gives each cycle count in
the order of the inputs. The two inih programs, `factor` and
`bcd` tied. All speed builds tied.

| Program and inputs | Bytes off | Bytes on | Cycles saved |
|---|---:|---:|---:|
| jsmn jsondump, manifest, nested array, order | 5,407 | 5,384 | 0, 0, 0 |
| jsmn simple | 4,197 | 4,186 | 0 |
| jsmn tests | 11,565 | 11,540 | 0 |
| Partcl, product, loop, procedure | 9,402 | 9,365 | 1539, 1539, 1620 |
| tiny-regex-c | 6,722 | 6,722 | 378 |

## Z80 Bench

I compared both switch settings on the [project snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2).
All 85 feature tests passed in both runs. The [34 paired results](../bench/results/z80_outline_merge.csv)
cover 17 workloads. In size mode, nine images shrank and five
programs ran faster. No program grew or ran slower. The
[upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
gave the same 34 measurements with the change on and passed
its 84 feature tests.

| Comparison over 13 scored workloads | Speed cycles saved | Speed bytes saved | Size cycles saved | Size bytes saved |
|---|---:|---:|---:|---:|
| Only the second search | 0.000% | 0.000% | 0.475% | 0.811% |
| Since [uc80 0.14.0](https://github.com/avwohl/uc80/tree/2642addb67b0fc6432bad3b0c10eb2e425f358ed) | 8.652% | 0.308% | 1.043% | 1.249% |

CoreMark saved 111 bytes and 185,571 cycles. The `puff` decompressor
saved 17 bytes and 365,688 cycles. Dhrystone saved 126 bytes
with no change in cycles. These results stay separate from
the 1,000 program pairs.

## Other checks

The project suite passed 5,331 tests. Pytest skipped two tests
because the programs contain the build time. Eight warnings
reported known differences from the host. One concerned a pytest
fixture.

The separate early Unix run gave the same 278 results as the
enabled builds, including the two V7 `exp` differences. The
Modbus, loop IR, loop evaluation, call evaluation, literal output
and stored preset checks passed.

## Reproduce the comparison

Use the [test setup](early_unix.md#test-every-program).
Run the first command to verify the stored results.
Run the other commands to rebuild the programs.

```sh
python3 bench/corpus.py --saved bench/results/outline_merge.csv.gz --disable outline-merge
python3 bench/corpus.py --check --disable outline-merge
python3 bench/check_local_values.py --disable outline-merge
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable outline-merge
```

Use the same input scripts and working directories for both application builds.

```sh
cut -d, -f1 bench/results/outline_merge_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_FLAGS=--no-outline-merge UC80_BENCH_RESULTS=bench/_work/merge_off.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
cut -d, -f1 bench/results/outline_merge_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_RESULTS=bench/_work/merge_on.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
```
