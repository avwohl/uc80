# Reuse constants already in Z80 registers

21 December 2026 · [Policy](optimization_policy.md) · [Inventory](corpus.md) · [Paired builds](../bench/results/constant_reuse.csv.gz)

Keep the pass in both presets. In **21 of 25 scripted applications**,
the new code ran faster. In size mode, **23 images got smaller**.
The chess search saved the most cycles. Empire saved the most
space.

Across the full 1,000 pairs, the geometric mean fell by **0.108%
in cycles** for speed and **0.472% in bytes** for size. No
program slowed down in speed mode. In size
mode, 14 grew and five others ran slower. The checks found no
new output or memory failures.

## Scripted applications

I ran [25 programs](../bench/results/constant_reuse_apps.csv)
from the [tier 3 inventory](compiler_survey.md#scripted-applications).
All 100 configurations passed the output checks for the test
build and the timed build. Each pair used the same directory
and input script. I changed only the switch
`--no-constant-reuse`. The figures cover the whole program.

Wins count faster programs in speed mode and smaller images
in size mode. The table separates the seven programs that
share the tinycurses screen library.

| Group | Preset | Wins | Ties | Losses | Cycles saved | Bytes saved |
|---|---|---:|---:|---:|---:|---:|
| All 25 | speed | 21 | 4 | 0 | 0.021% | 0.245% |
| All 25 | size | 23 | 1 | 1 | 0.020% | 0.165% |
| With tinycurses | speed | 7 | 0 | 0 | 0.003% | 0.668% |
| With tinycurses | size | 7 | 0 | 0 | 0.004% | 0.311% |
| Without tinycurses | speed | 14 | 4 | 0 | 0.029% | 0.080% |
| Without tinycurses | size | 16 | 1 | 1 | 0.027% | 0.108% |

In each preset, 21 programs ran faster. None ran slower.
In speed mode, 20 images got smaller and five stayed the same.
Space for uninitialized data stayed the same in all builds.

### Chess, Empire and Robots

I matched execution counts from the
[profiler](../bench/early_profile.py) to the assembler listings
for the faster speed builds. The output and cycle totals matched
the normal emulator.

In [the chess program](../bench/programs.d/games_stdio.toml#L364),
the speed build took 1,579,602,316 cycles, down from 1,585,834,924.
The recursive search in `D` saved 6,232,506 cycles.
The other 102 came from `main`.

For example, at the start of
each search the program decrements a 32-bit value. The compiler
adds −1. After `LD HL,65535`, H already holds 255. Two copies
from H into D and E save two cycles on each entry.

The chess image stayed at 9,351 bytes in speed mode.
In size mode it fell from 5,594 to 5,577 bytes.
Both presets saved the same number of cycles.

[Empire](../bench/programs.d/games_stdio.toml#L320) saved the most
space in size mode. Its image fell from 47,360 to 47,146 bytes.
In speed mode, 27,566 of the 37,657 cycles saved came from
two random number routines. Combat saved another 7,602.

In [Robots](../bench/programs.d/games_curses.toml#L34), the speed build
saved 14,357 cycles. The output formatter accounted for 9,984
and the screen library for 50. `move_robots` saved 3,654 cycles.
The rest came from player moves, setup and `main`.

### One larger image

The size build of [V7 Wumpus](../bench/programs.d/games_stdio.toml#L77)
grew from 9,369 to 9,374 bytes. It made 60 fewer calls to
shared code in `main` and saved 2,265 cycles. With the search
for shared blocks off, the image fell from 9,526 to 9,523 bytes.
That build saved 540 cycles.

The 60 calls and returns account for 1,620 of the 1,725
additional cycles saved with the search on. The
[loop optimizer](../src/uc80/looprot.py) changed the jump back
to the loop from JR C to JP C. The profiler recorded 60 jumps
in each build. Their cost fell from 705 to 600 cycles.
That accounts for the other 105 cycles.

### Five builds without execution tests

I also built the [demo](../bench/programs.d/games.toml#L41)
and [four larger programs](../bench/programs.d/games_big.toml)
from the previous review. I used the size preset. Each image
got smaller. Space for data without initial values (BSS)
stayed the same. Trek and Adventure still exceed the memory limit.

| Program | Bytes off | Bytes on | BSS | Fits with stack |
|---|---:|---:|---:|---|
| `curses-demo-size` | 5,009 | 4,984 | 4,140 | Yes |
| `monop-size` | 33,098 | 33,067 | 1,895 | Yes |
| `trek-size` | 56,115 | 56,073 | 2,691 | No |
| `adventure-size` | 32,279 | 31,970 | 64,098 | No |
| `mojozork-size` | 20,694 | 20,674 | 5,868 | Yes |

## Programs with different inputs

I ran [11 programs with 24 test cases](../bench/results/constant_reuse_inputs.csv)
in both presets with the pass on and off. All 96 outputs matched
the host. Each program got smaller in both presets. Every input
ran faster. In some cases, the gain was only two cycles. These runs
stay separate from the 1,000 scored pairs.

I repeated the check with `stack-exchange`, `outline-merge`,
`local-values` and `libc-regs` disabled one at a time.
All four checks passed. Their default builds reproduced the same
cycles and bytes for every input.

The [runtime check](../bench/check_local_values.py) now gives
two more Unix programs their input through the console. I kept
the [V7 tsort port](../bench/early_unix/commands.py) and the
[4.2BSD inet_addr function](../bench/early_unix/library.py).
Each input starts a new process with the same binary. The small
test programs that supply the input and print the result are
separate from the original corpus.

### Topological sort

The `tsort` command orders a set of nodes according to the
dependencies in its input. Each node has a 16-bit status field
at offset six. To mark the node as dead, the program sets this
field to zero. In the code below, HL initially holds the address
of the node.

| Without the pass | With the pass |
|---|---|
| `LD BC,6` | `LD BC,6` |
| `ADD HL,BC` | `ADD HL,BC` |
| `LD (HL),0` | `LD (HL),B` |
| `INC HL` | `INC HL` |
| `LD (HL),0` | `LD (HL),B` |

B holds the high byte of six, which is zero. The cost of each
store fell from ten cycles to seven. With two stores per node,
this loop saves six cycles per node. Code that adds each node
to the index saves another 14 cycles.

I checked the executed addresses against the assembler listings.
The [profiler](../bench/early_profile.py) reproduced the output
and total cycle count of the normal emulator. The table gives
the results for the speed preset.

| Input | Distinct nodes | Cycles saved in the index | Cycles saved in the main loop | Total cycles saved |
|---|---:|---:|---:|---:|
| Two dependencies | 3 | 42 | 18 | 60 |
| Shared dependencies with a repeated edge | 5 | 70 | 30 | 100 |
| Chain of 24 dependencies | 25 | 350 | 150 | 500 |

### Address parser

For each part of an address, `inet_addr` sets a 32-bit value
to zero and selects a base. After `LD HL,0`, the code copies H
to D and E to clear the upper word. It then sets L to ten
to select decimal. The high byte stays zero.

In speed mode, `192.0.2.37` saved 50 cycles. The same address
in mixed notation, `0xc0.0.02.0x25`, saved 63. The short form
`127.1` saved 16. The invalid input `1.2.bad` saved 17.
All the savings were inside the parser.

### Interpreter

The Partcl interpreter read three scripts from the console.
In speed mode, a multiplication saved 849 cycles, a loop saved
6,924 and a procedure call saved 1,036. In the loop test,
`tcl_next` saved 2,848 cycles, `tcl_eval` saved 1,899 and
`tcl_list_at` saved 1,305. The input and output code in `main`
accounted for 282 cycles. Other interpreter functions accounted
for the remaining 590.

### Compression

I used the [heatshrink encoder](../bench/expansion/embedded.py)
with four console inputs. In a private copy of the driver,
I replaced the fixed message with a 128-byte input buffer.
I passed the number of bytes read to `heatshrink_encoder_sink`
and increased the output buffer to 160 bytes. The encoder code
stayed the same. Each build read all four inputs in separate runs.
All 16 compressed outputs matched the host.

| Input | Input bytes | Compressed bytes | Speed cycles off | Speed cycles on | Size cycles off | Size cycles on |
|---|---:|---:|---:|---:|---:|---:|
| `open file` and a newline | 10 | 12 | 287,650 | 286,793 | 301,135 | 300,276 |
| `ab` repeated 48 times | 96 | 12 | 372,722 | 371,853 | 390,290 | 389,419 |
| `The quick brown fox jumps over the lazy dog.` and a newline | 45 | 49 | 730,131 | 726,528 | 755,268 | 751,663 |
| ASCII codes 32 through 126 in order | 95 | 107 | 1,363,362 | 1,355,495 | 1,403,760 | 1,395,891 |

The speed image fell from 3,741 to 3,729 bytes. The size image
fell from 3,618 to 3,605 bytes. All speed savings were in the
encoder. For the last input, `push_bits` saved 6,136 cycles,
the search saved 1,728 and the reset saved three.

In `push_bits`, D already holds zero. The first load of zero
into HL became two register moves. The next load only needs
to copy D to L. Together these changes save eight cycles each
time through this code.

## Why a register can replace a number

I classified this as a published general method for both presets
before the trials. [GCC’s postreload pass](https://codebrowser.dev/gcc/gcc/postreload.cc.html#458)
looks for registers that hold the value of an operand. It compares
the cost of the possible instructions. The [uc80 pass](../src/uc80/peep_flow.py)
applies this method to integer constants after register allocation.

For example, `LD HL,1234h` puts 12h in the high byte and 34h in
the low byte. To load 1235h, only the low byte must change.
The compiler can use `LD L,35h`. If a register already holds 35h,
the compiler can copy it to L.

| Operation | Original bytes | New bytes | Original cycles | New cycles |
|---|---:|---:|---:|---:|
| Load a word, change one byte with an immediate value | 3 | 2 | 10 | 7 |
| Load a word, copy one byte from a register | 3 | 1 | 10 | 4 |
| Load a word, copy both bytes from registers | 3 | 2 | 10 | 8 |
| Load or compare a byte, use a register | 2 | 1 | 7 | 4 |
| Store a byte through HL, use a register | 2 | 1 | 10 | 7 |
| Store a byte through IX or IY, use a register | 4 | 3 | 19 | 19 |

The [Z80 instruction table](https://railtron.com/files/spectrum/ZX-Z80.pdf#page=2)
gives the sizes and cycle counts. The compiler keeps the word
load if two byte instructions would need an immediate value.
That combination would take at least 11 cycles. It also keeps
the word load if the first move would destroy the source of the
second move and there is no other copy.

The compiler tracks values in seven registers. It follows
copies and the exchange of DE and HL. It recognizes instructions
that set A to zero.
Writes invalidate the affected bytes. Calls, labels and data
directives clear the facts.

The compiler keeps each memory access and uses the same
arithmetic operation with the same value.
It leaves symbolic operands alone. No rule uses program names,
expected output, timing markers or test inputs.

The switch `--no-constant-reuse` disables only the final search.
The original pass can still remove a load if the destination
already holds the value. The new search runs only in generated
C functions. It skips regions with fixed offsets that the
compiler cannot safely change. The same guards for atomic objects,
bit-precise integers, interrupts and absolute addresses apply as
in the [register exchange pass](stack_exchange.md).

### Why the pass runs late

In the first trial, the new search ran before the compiler combined
address calculations. In `rc-day-of-the-week`, it changed `LD DE,12`
to `LD E,12`. The compiler then missed a chance to use 10 and
remove two decrements. In `fix-lerp`, the compiler lost track of
zero across `EX DE,HL`. The final search lets the compiler finish
the address calculation first and follows the exchange.

I added [tests](../tests/test_constant_reuse.py) for both cases,
byte order, register writes, branches, calls and volatile accesses.
I also checked 104,976 combinations of register state
and target values. For each byte, I tried zero, one and an unknown value.
For each of the three register pairs I tried all 16 combinations
of 0, 1, 2 and 255 in the target bytes.

In 38,916 cases the pass proposed a shorter sequence. I simulated
the moves in order. All produced the required word and preserved
the other registers.

## The 1,000 program pairs

I built all 139 Unix inputs and 862 modern inputs in both
presets with and without `--no-constant-reuse`. I kept the sources,
input, libraries, tools and other switches fixed. The disabled
compiler reproduced all 2,002 binaries from the
[previous pass](outline_merge.md).

Of 4,004 runs, 4,000 gave the expected output. The four V7
`exp` runs gave 2116 instead of 2117, as before. I excluded
them from the scores. Output and BSS matched within every pair.

### Published general method

Each pair has equal weight in the geometric mean, including
ties and losses. A win means fewer cycles in speed mode or fewer
image bytes in size mode. Neither preset reached 1% across all
1,000 pairs. The [policy](optimization_policy.md) allows this
published general method below that threshold.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 674 | 326 | 0 | 0.108% | 0.437% | No |
| Combined | size | 1,000 | 669 | 317 | 14 | 0.111% | 0.472% | No |
| Original | speed | 500 | 323 | 177 | 0 | 0.134% | 0.542% | No |
| Original | size | 500 | 323 | 170 | 7 | 0.137% | 0.601% | No |
| Added | speed | 500 | 351 | 149 | 0 | 0.081% | 0.331% | No |
| Added | size | 500 | 346 | 147 | 7 | 0.084% | 0.343% | No |

In speed mode, 502 images got smaller. None grew. In size mode,
673 programs ran faster, 322 tied and five ran slower.
Ten images shrank by at least 5%. Seven came from TheAlgorithms/C
and three from Exercism. These exercises do not establish an
independent application result.

Against the [stored peer results](../bench/corpus_peers.py),
uc80 kept 708 speed wins in 831 comparisons. In size mode, wins
rose from 756 to 758 in 830 comparisons. The compiler gained wins
in `algo-700` and `algo-965`. Peer results do not decide whether to
keep the change.

### Commands and libraries

| Group | Pairs | Speed wins | Speed losses | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unix commands | 38 | 20 | 0 | 0.009% | 21 | 0 | 0.080% |
| Embedded libraries | 8 | 7 | 0 | 0.080% | 8 | 0 | 0.154% |
| C Algorithms | 13 | 13 | 0 | 0.067% | 13 | 0 | 0.663% |
| All three groups | 59 | 40 | 0 | 0.032% | 42 | 0 | 0.219% |
| Other programs | 941 | 634 | 0 | 0.112% | 627 | 14 | 0.488% |
| Without three families | 719 | 462 | 0 | 0.081% | 458 | 12 | 0.349% |

The 59 programs in the first three groups include small drivers
and share some code. They do not represent 59 independent applications.
The last row omits TheAlgorithms/C, DSP and raymath because
programs in each family share test code.

### Savings inside the programs

I profiled all 686 speed builds with different binaries.
For each pair, the profiler reproduced the outputs and cycle
totals. I assigned each instruction to a function by its address
in the assembler listing. The [profile](../bench/results/constant_reuse_profile.csv)
lists the functions whose cycle counts changed.

Of the 674 faster programs, 278 saved cycles only outside `main`.
Another 132 saved cycles both inside and outside `main`.
In the remaining 264, all savings came from `main`.
For example, in 42 of the 60 Tulip tests, `main` saved only
two cycles. In the coin change example `alg-demonetization`,
all 12 cycles came from setup. The recursive calculation took
the same time.

If I remove every gain in `main` and keep all 1,000 programs
in the average, the speed gain falls to 0.031%. This estimate
also removes useful work in `main`, including functions that
the compiler put inline. Other functions can still contain
test code. For this reason I also checked the source of the
individual cases below.

All 20 faster Unix commands saved cycles in the ported code.
For example, `fgrep` saved 11 cycles in `execute`, and `tsort`
saved 140 in its index and main loop. In the 13 C Algorithms
programs, eight saved cycles only in `main`.

Six of the eight embedded examples saved cycles in library
code. The heatshrink encoder saved 2,117 cycles, including
1,664 in `push_bits`. The hash table saved 1,089 cycles in
`hash_key`. Partcl saved 1,175 cycles in six interpreter functions.
In the vector example, all three cycles came from the driver.
The JSON example tied.

### Where the size preset lost ground

In size mode, 14 programs grew by one to eight bytes. All 14
ran faster. Five other programs ran slower and got smaller.

I checked [all 19 cases](../bench/results/constant_reuse_interaction.csv)
with both settings of the new pass. I repeated the comparison
in a private compiler with the
[`outline-blocks` control](../bench/retention.py).
This disables the search for repeated instruction sequences.
All 19 programs then got smaller and faster.

The [outliner](../src/uc80/outline.py) shares instructions when
the operands match. Different registers can prevent a match.

For example, in `dsp-mat_mult`, one site could use `LD E,4`.
It no longer matched a sequence that began with `LD DE,4`.
The compiler put the rest of the sequence back at that site.
The image grew by two bytes. The program saved 70 cycles,
54 of them from two calls that it could skip.

A new match can also put a call inside a loop. I counted calls
to shared blocks in both builds with the profiler. Each extra
call takes 17 cycles and its return takes ten. The counts
account for the entire difference in cycles between the two
comparisons for all 19 programs.

| Slower program | Bytes saved | Cycles saved without block sharing | Extra calls at runtime | Net cycles added |
|---|---:|---:|---:|---:|
| `calg-queue` | 7 | 23 | 4 | 85 |
| `gsl-ran3` | 11 | 679 | 55 | 806 |
| `gsl-ranlux` | 10 | 17 | 16 | 415 |
| `lib-strtoul` | 6 | 6 | 1 | 21 |
| `ray-QuaternionFromEuler` | 2 | 5 | 1 | 22 |

The largest relative slowdown was 0.416% in the queue test.
Its image fell from 866 to 859 bytes. The speed preset
skips the outliner. The same queue test saved 23 cycles there.

## Z80 Bench

I used the [snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2)
for the [paired comparison](../bench/results/z80_constant_reuse.csv).
All 17 workloads passed in both presets with both settings.
All 85 C feature checks passed in each run. The disabled build
gave the same results as the previous compiler.

Of the 13 scored workloads, eight ran faster and five tied
in each preset. None of the 17 took longer or grew in either
preset. The table gives the geometric means for the 13.

| Preset | Cycles saved | Image bytes saved | Adjusted bytes saved | Smaller images | Better size scores | Worse size scores |
|---|---:|---:|---:|---:|---:|---:|
| Speed | 0.116% | 0.205% | 0.070% | 8 | 7 | 5 |
| Minimum size | 0.111% | 0.217% | −0.023% | 10 | 7 | 3 |

The [runner](https://github.com/zlfn/z80-bench/blob/ca6f364870d1fd48ec6359fc0a760ad41fa114f2/bench.py#L802-L808)
subtracts the empty program and the fixed input from each image.
For example, in size mode the sieve stayed at 229 bytes.
The empty program fell from 83 to 82 bytes. It loads zero
into HL and copies H to D and E. The score therefore rose
from 146 to 147 bytes.

The same one-byte penalty affected the bit sieve and CRC16.
In speed mode it also affected CRC8
and CRC32.

I rebuilt all four versions of the empty program. Each lost one
byte in size mode. In speed mode, the versions that link the
hash function lost two bytes. The other two lost one.
These sizes reproduce all 68 adjusted results. In the CSV,
`total` gives the image size and `bytes` gives the adjusted size.

I also ran the [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
with the pass on. All 84 C feature checks passed. Cycles,
image sizes and adjusted sizes matched the snapshot for all
34 workload and preset combinations.

## Other checks

The full test suite passed 5,351 tests. Pytest skipped two
tests. Both programs include the build time. Eight
warnings reported known differences from the host. One warning
concerned a pytest fixture.

The separate early Unix run reproduced the 278 results with
the pass on, including the two known V7 `exp` differences.
The Modbus, loop IR, loop evaluation, call evaluation, literal
output and stored preset checks passed.

## Reproduce the comparison

Use the [test setup](early_unix.md#test-every-program).
Run the first command to verify the stored results.
Run the other commands to rebuild the programs.

```sh
python3 bench/corpus.py --saved bench/results/constant_reuse.csv.gz --disable constant-reuse
python3 bench/corpus.py --check --disable constant-reuse
python3 bench/check_local_values.py --disable constant-reuse
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable constant-reuse
```

Use the same input scripts and working directories for both application builds.

```sh
cut -d, -f1 bench/results/constant_reuse_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_FLAGS=--no-constant-reuse UC80_BENCH_RESULTS=bench/_work/constants_off.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
cut -d, -f1 bench/results/constant_reuse_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_RESULTS=bench/_work/constants_on.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
```
