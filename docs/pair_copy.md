# Use the original Z80 register pair

21 December 2026 · [Policy](optimization_policy.md) · [Inventory](corpus.md) · [Paired builds](../bench/results/pair_copy.csv.gz)

Keep this pass in both presets. In speed mode, **19 of 25
scripted applications** ran faster and none ran slower.
In size mode, **20 images got smaller**. Empire saved 474 bytes.
The size build of BSD Wump grew by five bytes and took 387
more cycles.

Across 1,000 program pairs, the speed preset saved **0.118%
in cycles** and the size preset saved **0.113% in bytes**.
Five images grew in size mode. All
pairs gave the same output with the pass on and off.

## Scripted applications

I ran [25 programs](../bench/results/pair_copy_apps.csv) from the
[tier 3 inventory](compiler_survey.md#scripted-applications).
Each pair used the same sources, script, tools and build path.
Only the switch `--no-pair-copy` changed. All 100 configurations
passed the output checks for the test and timed builds.
Space for uninitialized data (BSS) stayed the same.

| Programs | Count | Speed cycles saved | Speed bytes saved | Size cycles saved | Size bytes saved |
|---|---:|---:|---:|---:|---:|
| All | 25 | 0.092% | 0.084% | 0.108% | 0.123% |
| With tinycurses | 7 | 0.018% | 0.025% | 0.009% | 0.051% |
| Without tinycurses | 18 | 0.121% | 0.107% | 0.146% | 0.151% |

The table gives geometric means for complete runs.
In speed mode, 19 programs ran faster and six tied. Fifteen
images got smaller, nine tied and one grew. In size mode, 20
images got smaller, four tied and one grew. Nineteen programs
ran faster, five tied and one ran slower.

### Which applications saved time in their own code?

I matched the [speed profiles](../bench/results/pair_copy_app_profile.csv)
to assembler listings. The profiler reproduced the output and
cycle count of each timed run. I counted support functions
separately by the prefixes `tc_`, `px_`, `sg_` and `bc_`.
They cover the screen library, output formatter, console input
and BSD support routines.

In **18 applications**, the compiler saved cycles outside these routines.
If I subtract the support code gains and keep all 25 programs
in the average, the speed gain is 0.078%. Only the curses demo
saved time entirely in support code.

For example, Mille saved
243,040 cycles. The screen library accounted for 234,368 of them.
In chess, all 1,024 cycles came from `main`. The search took
the same time.

- [NetBSD bcd](../bench/programs.d/games_stdio.toml#L272) prints
  punch cards for four lines of text. Three locations in
  `printcard` now read directly through BC. Together they
  executed 1,382 times. The program saved 11,056 cycles, or 1.01%.
  In [NetBSD morse](../bench/programs.d/games_stdio.toml#L224),
  `show` saved 816 cycles, or 0.60% of the program total.
- [V7 backgammon](../bench/programs.d/games_stdio.toml#L404) saved
  134,224 cycles over a complete game. In `piececount`, the
  program keeps the sum in DE. It can push DE directly before
  it reads the next board position. This saved eight cycles on
  each of 14,779 executions, or 118,232 cycles.
- [Empire](../bench/programs.d/games_stdio.toml#L320) saved the
  most space. In size mode, the compiler removed two copies
  at 234 pushes and three character reads. The image fell
  from 47,112 to 46,638 bytes. Without Empire the other 24
  programs still saved 0.086% in bytes. In speed mode the code
  shrank by 122 bytes. A table on a 256-byte boundary moved
  back one page, so the image shrank by 256 bytes.

### Two versions of Wump

In [V7 Wump](../bench/programs.d/games_stdio.toml#L77), the speed
image grew by two bytes. Direct uses of register pairs saved
six bytes. The [loop rotation pass](loop_rotation.md) then
copied another loop test at a cost of eight bytes. The result
saved 4,501 cycles.

In [BSD Wump](../bench/programs.d/games_stdio.toml#L97), the size
image grew from 10,784 to 10,789 bytes. The code in `move_to`
saved 396 cycles. The [outliner](outline_merge.md) chose 25
shared sequences instead of 24. Both builds had 105 call sites
for these sequences.

The new build made 40 more calls in `cave_init` and 11 fewer
in `move_to`. The 29 extra calls and returns cost 783 cycles.
This explains the net increase of 387 cycles. In speed mode, the
same program saved five bytes and 396 cycles.

### Five builds without execution tests

I also linked the [demo](../bench/programs.d/games.toml#L41)
and [four larger programs](../bench/programs.d/games_big.toml)
from the previous review in size mode. Four images got smaller
and one tied. The BSS and memory fit stayed the same.

| Program | Bytes off | Bytes on | BSS | Fits with stack |
|---|---:|---:|---:|---|
| `curses-demo-size` | 4,954 | 4,952 | 4,140 | Yes |
| `monop-size` | 33,021 | 32,998 | 1,895 | Yes |
| `trek-size` | 55,933 | 55,756 | 2,691 | No |
| `adventure-size` | 31,816 | 31,786 | 64,098 | No |
| `mojozork-size` | 20,636 | 20,636 | 5,868 | Yes |

Adventure includes the path to `save.c`. This path was one byte
shorter than in the previous review. Both builds here used
the same path.

## Unix tools on original files

I added six programs and 12 inputs to the
[console tests](../bench/check_local_values.py). They use complete
files from the [verified V7 archive](../bench/early_unix/ports.py).
The driver reads each file from the console into memory at runtime.
Each input uses the same command options and executable.
I changed only the input driver for these tests.

- `checkeq -d$` reads `usr/doc/eqn/e0` and then, in a separate
  run, `e0` followed by `e1`. The files describe how to typeset
  equations.
- `expand`, `head`, `sum`, `uniq` and the
  [AWK field routines](../bench/early_unix/commands.py#L215)
  read `usr/src/cmd/awk/makefile` and `usr/man/man1/awk.1`.
  The AWK test uses the original field splitter and number test.
  It does not run a full AWK interpreter.

### What a character read costs

The loop in `checkeq` counts delimiters. It reads each character
through DE and then reads one zero byte at the end of each line.
The first input has 1,397 characters and 55 lines. The second
has 3,058 characters and 121 lines. At eight cycles per read,
the loop saves 11,616 and 25,432 cycles respectively. The
[profiles](../bench/early_profile.py) account for the full gain
in the function `check`.

| Program | Input | Speed cycles off | Speed cycles on | Reduction | Size bytes off | Size bytes on |
|---|---|---:|---:|---:|---:|---:|
| `checkeq` | e0 | 1,290,219 | 1,278,603 | 0.900% | 1,625 | 1,621 |
| `checkeq` | e0 and e1 | 2,659,526 | 2,634,094 | 0.956% | 1,625 | 1,621 |
| `awk-fields` | Makefile | 1,328,214 | 1,318,966 | 0.696% | 5,780 | 5,771 |
| `awk-fields` | Manual | 7,147,436 | 7,092,724 | 0.765% | 5,780 | 5,771 |
| `expand` | Makefile | 876,249 | 876,209 | 0.005% | 1,125 | 1,123 |
| `expand` | Manual | 4,066,760 | 4,066,720 | 0.001% | 1,125 | 1,123 |
| `head` | Makefile | 429,203 | 429,195 | 0.002% | 848 | 846 |
| `head` | Manual | 1,724,006 | 1,723,998 | <0.001% | 848 | 846 |
| `sum` | Makefile | 771,214 | 771,206 | 0.001% | 2,496 | 2,494 |
| `sum` | Manual | 3,708,530 | 3,708,522 | <0.001% | 2,496 | 2,494 |
| `uniq` | Makefile | 1,154,520 | 1,154,520 | 0% | 2,464 | 2,460 |
| `uniq` | Manual | 5,392,274 | 5,392,274 | 0% | 2,464 | 2,460 |

In the speed build of AWK, the field splitter saved 53,736
cycles on the manual page. The number test saved another 976.
Both runs of `uniq` saved four bytes and took the same time.
Some changes affected only setup. The tab options in `expand`
saved 40 cycles on either file.

## Results with console input

The [measurements](../bench/results/pair_copy_inputs.csv) include
all 17 programs in the expanded check. Each preset ran 36 inputs
with the pass on and off. All 144 outputs matched native execution.

In each preset, 19 inputs ran faster and 13 programs got smaller.
No image grew. In speed mode the other 17 inputs tied.
In size mode 16 tied and one ran slower.

In the [Partcl test](../bench/check_local_values.py), the loop
script ran in 10,624,454 cycles, down from 10,677,118. The function
`tcl_next` saved 36,056 cycles. The list and memory routines
saved 16,600. The output function saved eight. The product and
procedure scripts saved 6,512 and 8,080 cycles respectively.
These are three inputs to one interpreter.

On the jsmn manifest, `jsondump` saved 584 cycles.
Of those, 504 came from `dump`, 56 from `realloc_it` and
24 from `main`. The speed image shrank by 24 bytes.

### An address change in tiny-regex-c

In size mode, the image shrank from 6,718 to 6,716 bytes.
The shorter instruction sequence passes an argument to
`fprintf` on an error path. The program never took that path.
The change moved the test data from 140Fh to 140Dh.

On one of 128 increments in `matchplus`, the low byte of
a pointer now wrapped to zero. This saved five cycles on the jump.
The extra increment of the high byte cost 23. The total rose
from 1,308,803 to 1,308,821 cycles.

I added zero to five unused bytes before the data segment in
each version. All 12 runs reproduced the output. At each of
the four common start addresses, 140Fh through 1412h, the two
builds took the same time. The table of results keeps the
original measurements without padding.

### Additional inputs for searches and strings

I repeated the [console trials](branch_folding.md#programs-with-console-input)
for `grep`, `fgrep`, `strspn`, `strcspn` and `colrm`. I also tested `strpbrk`.
All 92 outputs matched native execution. These trials use
separate copies of the drivers. They have no weight in the
1,000 program pairs.

For `strpbrk` I used the same sets and strings as for `strcspn`.
The driver prints the offset of the first match or −1. On the
path `src/code/main.c:98` with the set `/.:`, `strpbrk` returned
three and saved 104 cycles out of 15,754, or 0.66%.

On the input `compiler output` with lowercase letters as the
set, `strspn` saved 944 cycles out of 27,339, or 3.45%.
The processor read a character from the set 118 times through BC.
Each read saved eight cycles. With 240 copies of `a` and
a set of one letter, the routine saved 1,920 cycles.

The `grep` image got eight bytes smaller in both presets.
All four runs took the same time as before. Each run of
`fgrep` saved four cycles. The `colrm` builds did not change.

## How the compiler uses the original pair

I classified this change as a published general method before the
comparison. The [LLVM machine copy propagation pass](https://llvm.org/doxygen/MachineCopyPropagation_8cpp_source.html#l00009)
checks that only one definition reaches the use. The source must
still hold its value, and the instruction must accept that register.

The [uc80 pass](../src/uc80/peep_flow.py) checks each half of a
register pair. For example, a loop that reads text often keeps
a pointer in BC. The processor can read a character directly
through BC.

| Before | After |
|---|---|
| `LD H,B` | |
| `LD L,C` | |
| `LD A,(HL)` | `LD A,(BC)` |

Each copy costs one byte and four cycles. The read takes seven
cycles through either pair. The cost per read drops from
15 cycles to seven. The read still occurs once at the same
address. See the [Z80 instruction times](https://railtron.com/files/spectrum/ZX-Z80.pdf#page=2).

The same rule handles stores of A, pushes, direct word stores
and the second operand of `ADD HL`, `ADC HL` and `SBC HL`.
It keeps the arithmetic result in HL. A
[direct word store](https://railtron.com/files/spectrum/ZX-Z80.pdf#page=3)
has a different cost for HL. For example, a store from BC takes
20 cycles and four bytes. The copies and a store from HL take
24 cycles and five bytes. The compiler can save four cycles and
one byte even in this case.

### When the copies must stay

The two copies can occur in either order. They must come from
the same pair in the correct byte order. The compiler discards
a copy from its records on a write to either byte involved or
on a read of the destination. It stops at a label, a directive
or a change of control flow. It checks both paths of a later
branch for uses of either destination byte. Both bytes must
be dead after the use.

The pass also leaves a push with a comment intact. For example,
the register allocator marks a temporary save with `RL` and a
number. A later step can remove both the push and the pop if
the code between them preserves the register.

The pass runs after the existing byte optimizations and before
constant reuse. It uses the register effects and liveness analysis
in `peep_flow`. The switch `--no-pair-copy` disables only this step.

A volatile access has its own labels. Inline assembly and
`optnone` code remain outside the pass. The pass skips builds with
interrupt handlers, absolute objects, atomic objects or bit-precise
integers. It checks for fixed jump offsets.
No decision depends on a program name or its input.

### Tests of the instructions

The [35 tests](../tests/test_pair_copy.py) include a loop over
characters in both presets. They also check for reversed bytes,
a changed source, a later use on a branch and instructions
that cannot use the source pair.

I also assembled 72 variants in each build. I tried both orders
of the byte copies for each legal combination of source,
destination and operation. I used eight pairs of input words
and all 256 values of the flags register. All **147,456 cases**
per build gave the expected results. The accumulator and flags
matched in every pair.

## The 1,000 program pairs

I built all 139 historical and 862 modern programs with both
presets. I repeated each build with `--no-pair-copy` and kept
all other options and inputs fixed. The disabled builds reproduced all
2,002 binaries from the [previous pass](branch_folding.md).

Of 4,004 runs, 4,000 gave the expected output. As before, the
four V7 `exp` runs gave 2116 instead of 2117. I excluded them
from the scores. Each pair had the same output and BSS.

### Published general method

A win means fewer cycles in speed mode or fewer image bytes in
size mode. Each program has the same weight in the geometric
mean, including ties and losses. Neither preset reached 1%.
The [policy](optimization_policy.md) permits this published
general method below that threshold.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 338 | 662 | 0 | 0.118% | 0.095% | No |
| Combined | size | 1,000 | 355 | 640 | 5 | 0.142% | 0.113% | No |
| Original | speed | 500 | 173 | 327 | 0 | 0.158% | 0.116% | No |
| Original | size | 500 | 185 | 312 | 3 | 0.160% | 0.150% | No |
| Added | speed | 500 | 165 | 335 | 0 | 0.078% | 0.075% | No |
| Added | size | 500 | 170 | 328 | 2 | 0.124% | 0.077% | No |

In speed mode, 217 images got smaller and none grew. In size
mode, 352 programs ran faster, seven tied and one ran slower.
No image shrank by 5%.

Against the [stored peer results](../bench/corpus_peers.py),
uc80 kept 709 speed wins in 831 comparisons. Size wins rose
from 759 to 761 in 830 comparisons. The two gains came from
`ray-Vector3CubicHermite` and `ray-Vector3Unproject`. Peer
comparisons do not decide whether to keep the pass.

### Commands and libraries

| Group | Pairs | Speed wins | Speed losses | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unix commands | 38 | 14 | 0 | 0.051% | 19 | 0 | 0.090% |
| Embedded libraries | 8 | 7 | 0 | 0.137% | 7 | 0 | 0.144% |
| C Algorithms | 13 | 12 | 0 | 0.171% | 12 | 0 | 0.251% |
| All three groups | 59 | 33 | 0 | 0.089% | 38 | 0 | 0.133% |
| Other programs | 941 | 305 | 0 | 0.120% | 317 | 5 | 0.112% |
| Without three families | 719 | 239 | 0 | 0.131% | 254 | 4 | 0.099% |

### Which functions saved cycles?

I [profiled](../bench/early_profile.py) both builds of every
scored program whose binary changed. The [results](../bench/results/pair_copy_profile.csv)
cover 345 pairs in speed mode and 360 in size mode. Each run
reproduced the output and cycle count. The profiles show
changes to time in shared instruction sequences separately.
A function can run faster because some of its work moved into
such a sequence. The total for the program includes both costs.

In speed mode, 276 of the 338 faster programs saved cycles
outside `main`. These included 14 Unix commands, six embedded
library examples and seven C Algorithms programs. In the other
62 programs all the savings came from `main`, which can include
test setup. I kept all of them in the scores.

The final row of the group table omits TheAlgorithms/C, DSP
and raymath. Programs within each family share test code.
I did not use these groups as evidence of independent gains.

### The three BSD string searches

Three [4.3BSD functions](../bench/early_unix/library.py) search
a set of characters. All three programs call the routine on
20 successive suffixes of the same input. The table separates
the savings in the driver from the work in the routine.

| Program | Speed cycles off | Speed cycles on | Saved in routine | Saved in main | Reduction |
|---|---:|---:|---:|---:|---:|
| `strpbrk` | 98,617 | 87,009 | 11,440 | 168 | 11.77% |
| `strspn` | 144,087 | 128,679 | 15,240 | 168 | 10.69% |
| `strcspn` | 118,237 | 106,629 | 11,440 | 168 | 9.82% |

One other program saved at least 5% in speed mode.
The exercise `lc-2370` finds a subsequence. These four examples
do not establish three independent application results.
In the [single calls](#additional-inputs-for-searches-and-strings)
above, the gains depended on the input and the set.

### Larger images and one slower program in size mode

All five programs that got larger also got faster. In
`algo-389`, the compiler rotated another loop. In the other
four, the outliner changed which sequences shared code.

| Program | Bytes off | Bytes on | Cycles saved |
|---|---:|---:|---:|
| `algo-389` | 336 | 347 | 213 |
| `ex-etl` | 4,517 | 4,520 | 140 |
| `ex-variable-length-quantity` | 3,202 | 3,215 | 435 |
| `lc-2370` | 934 | 935 | 5,941 |
| `rc-stable-marriage-problem` | 5,588 | 5,592 | 63,162 |

For `rc-cheryls-birthday`, the image shrank from 1,262 to
1,249 bytes. The program took 338,452 cycles, up from 335,722.
It made 110 more calls to shared sequences. Those calls and
returns cost 2,970 cycles. The original register pairs saved
240 cycles. The net cost was 2,730 cycles.

### Interaction with register saves

An earlier version also changed the push of a register that
the allocator had marked for a temporary save. In
`rc-number-names`, the next pass could no longer remove the
push and pop around `ADD HL,BC`. The two instructions cost
21 cycles each time, compared with eight for two byte copies.
Eleven executions added 143 cycles to `say_number`.

The final version leaves a push with a comment intact.
This restores the original speed binary for `rc-number-names`.
The check has a cost in other programs. On the AWK manual
page, `uniq` originally saved 1,888 cycles. The final version
saves four bytes and takes the same time as the control.

## Z80 Bench

All 17 workloads and 85 feature tests passed on the
[snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2)
with the pass on and off. The disabled builds reproduced the
[previous results](branch_folding.md). Three of the 13 scored
workloads ran faster and got smaller in each preset. The other
ten tied. No workload ran slower or got larger.

| Preset | Cycles saved | Adjusted bytes saved | Image bytes saved |
|---|---:|---:|---:|
| Speed | 0.0067% | 0.0461% | 0.0247% |
| Minimum size | 0.0065% | 0.0495% | 0.0276% |

In each preset, Dhrystone saved 8,000 cycles and two bytes.
The other gains came from `aes256` (2,056 cycles and four bytes)
and `zx0` (four cycles and one byte). Outside the score, the
minimum size build of `linsolve` saved two bytes.

The [runner](https://github.com/zlfn/z80-bench/blob/ca6f364870d1fd48ec6359fc0a760ad41fa114f2/bench.py#L802-L808)
subtracts the empty program and fixed input for the adjusted
size. The [paired data](../bench/results/z80_pair_copy.csv)
give this size in `bytes` and the image size in `total`.

I also ran the [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
with the pass on. All 84 feature tests passed. All 34 combinations
of workload and preset reproduced the snapshot cycle counts and
both sizes. The Z80 Bench tests stay separate from the CP/M scores.

## Other checks

Pytest reported 5,412 passes, two skips and ten warnings.
The debug information and IX range tests each skipped one case
because the program contains the build time. Eight warnings
came from comparisons with the host. Two concerned a pytest
fixture that runs once per class.

The separate early Unix check passed 276 of 278 builds.
Both V7 `exp` results matched the full run. The Modbus, loop IR,
loop evaluation, call evaluation and literal output checks passed.
All 152 builds in the call evaluation check matched native execution.
I verified the saved results for the presets and this pass.

## Reproduce the comparison

Use the [test setup](early_unix.md#test-every-program).
Run the first command to verify the stored results.
Run the other commands to rebuild the corpus, the 17 console
input tests and Z80 Bench.

```sh
python3 bench/corpus.py --saved bench/results/pair_copy.csv.gz --disable pair-copy
python3 bench/corpus.py --check --disable pair-copy
python3 bench/check_local_values.py --disable pair-copy
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable pair-copy
```

Use the same input scripts and working directories for both application builds.

```sh
cut -d, -f1 bench/results/pair_copy_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_FLAGS=--no-pair-copy UC80_BENCH_RESULTS=bench/_work/branches_off.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
cut -d, -f1 bench/results/pair_copy_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_RESULTS=bench/_work/branches_on.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
```
