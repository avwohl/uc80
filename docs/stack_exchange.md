# Replace stack saves with Z80 register exchanges

20 December 2026 · [Policy](optimization_policy.md) · [Inventory](corpus.md) · [Paired builds](../bench/results/stack_exchange.csv.gz)

Keep this published general optimization in both presets. Of 25
scripted applications, **18 ran faster** in speed mode and **18
had smaller images** in size mode. All other applications tied on the
measure for each preset.

Across the 1,000 scored programs, speed mode saved **0.143% in
cycles** and size mode saved **0.098% in bytes**. Neither reached
1%. The policy permits this published method below that threshold.
The separate Z80 Bench suite used **0.988% fewer cycles** over
its 13 scored workloads.

## Results in Unix commands

Two programs from [4.2BSD](../bench/early_unix/commands.py) show
where the time went. In `factor`, three array accesses need both
an index and the address of an array. For example, the test of
`ar.val[ar.hib]` doubled the index in HL and saved it on the stack.
The compiler then loaded the address into HL and recovered the
index in DE. Now it moves the index to DE before the load.

| With `--no-stack-exchange` | With the optimization |
|---|---|
| `add HL,HL` | `add HL,HL` |
| `push HL` | `ex DE,HL` |
| `ld HL,__factor_S0+2` | `ld HL,__factor_S0+2` |
| `pop DE` | |
| `add HL,DE` | `add HL,DE` |

The [Z80 instructions](https://railtron.com/files/spectrum/ZX-Z80.pdf#page=4)
take 11 cycles for PUSH, 10 for POP and four for EX.
With 13860 as input, `factor` saved the index 53 times in speed
mode. The 17 cycles saved each time account for all 901 cycles
saved in the program.

The `bcd` command prints a punched card. Its inner loop reads a
word from a table into DE. The program used to exchange DE and HL,
save HL, load the shift count into HL and recover the word in DE.
The new exchange cancels the first one, so the word stays in DE.
Each of 12 rows has 48 columns. At 25 cycles per column, the
program saves 14,400 cycles, or 2.63% of its previous total.

I checked the instruction counts with the [profiler](../bench/early_profile.py).
Its output and total cycles matched the regular emulator.
The scores come from the regular emulator.

## Tests on runtime input

The [application check](../bench/check_local_values.py) now reads
the argument of each command from the console. It keeps the bodies
of the existing Unix ports. Each command processes three inputs,
each in a fresh process.

I ran `bcd` first with `Z80`, then with `Hello, world! 2026`.
For the third input, I repeated `0123456789ABCDEF` three times.
Each run saved 14,400 cycles. For `factor`, the arguments 997,
28800 and 32767 saved 680, 1,139 and 1,190 cycles, respectively.

The check also runs the [complete Partcl interpreter, jsmn, tiny-regex-c
and inih](libc_registers.md#tests-with-complete-programs).
All 68 executions from 36 builds matched the host. The Partcl
loop saved 54,364 cycles in speed mode. The inih examples and
`jsondump` tied. The jsmn tests took 1,520 more cycles in size
mode and saved 27 bytes. None of these extra runs contributes to
the averages for the 1,000 programs.

| Program | Preset | Cycles off | Cycles on | Bytes off | Bytes on |
| --- | --- | ---: | ---: | ---: | ---: |
| jsondump, manifest | speed | 708640 | 708640 | 5692 | 5692 |
| jsondump, nested array | speed | 21433 | 21433 | 5692 | 5692 |
| jsondump, order | speed | 311741 | 311741 | 5692 | 5692 |
| jsondump, manifest | size | 743147 | 743147 | 5407 | 5407 |
| jsondump, nested array | size | 23162 | 23162 | 5407 | 5407 |
| jsondump, order | size | 333882 | 333882 | 5407 | 5407 |
| simple | speed | 153706 | 153706 | 4514 | 4514 |
| simple | size | 167071 | 167071 | 4197 | 4197 |
| jsmn tests | speed | 1805812 | 1803228 | 12051 | 12048 |
| jsmn tests | size | 2026374 | 2027894 | 11592 | 11565 |
| Partcl, product | speed | 1366155 | 1360851 | 9785 | 9770 |
| Partcl, loop | speed | 10738926 | 10684562 | 9785 | 9770 |
| Partcl, procedure | speed | 1672725 | 1665824 | 9785 | 9770 |
| Partcl, product | size | 1465870 | 1460971 | 9429 | 9402 |
| Partcl, loop | size | 11478828 | 11429918 | 9429 | 9402 |
| Partcl, procedure | size | 1805039 | 1798597 | 9429 | 9402 |
| tiny-regex-c | speed | 1243701 | 1242902 | 6922 | 6921 |
| tiny-regex-c | size | 1310454 | 1309655 | 6723 | 6722 |
| inih, test.ini | speed | 581127 | 581127 | 2871 | 2871 |
| inih, test.ini | size | 593493 | 593493 | 2848 | 2848 |
| inih, strings | speed | 339767 | 339767 | 2236 | 2236 |
| inih, strings | size | 345302 | 345302 | 2225 | 2225 |
| bcd, short | speed | 544079 | 529679 | 951 | 948 |
| bcd, mixed | speed | 570355 | 555955 | 951 | 948 |
| bcd, full | speed | 611540 | 597140 | 951 | 948 |
| bcd, short | size | 545159 | 530759 | 945 | 942 |
| bcd, mixed | size | 576700 | 562300 | 945 | 942 |
| bcd, full | size | 628415 | 614015 | 945 | 942 |
| factor, prime | speed | 86709 | 86029 | 1206 | 1203 |
| factor, repeated | speed | 155261 | 154122 | 1206 | 1203 |
| factor, mixed | speed | 174882 | 173692 | 1206 | 1203 |
| factor, prime | size | 86698 | 86018 | 1202 | 1199 |
| factor, repeated | size | 155140 | 154001 | 1202 | 1199 |
| factor, mixed | size | 174849 | 173659 | 1202 | 1199 |

## Scripted applications

I ran [25 applications](../bench/results/stack_exchange_apps.csv)
from the [tier 3 inventory](compiler_survey.md#scripted-applications).
The [runner](../bench/run.py) checks the output from both the test
build and the timed build. Each pair used the same source directory
and input. All 100 configurations passed both checks.

| Group | Preset | Wins | Ties | Losses | Cycles saved | Bytes saved |
|---|---|---:|---:|---:|---:|---:|
| All 25 | speed | 18 | 7 | 0 | 0.096% | 0.076% |
| All 25 | size | 18 | 7 | 0 | 0.032% | 0.334% |
| With tinycurses | speed | 7 | 0 | 0 | 0.248% | 0.223% |
| With tinycurses | size | 7 | 0 | 0 | 0.031% | 1.142% |
| Without tinycurses | speed | 11 | 7 | 0 | 0.037% | 0.019% |
| Without tinycurses | size | 11 | 7 | 0 | 0.033% | 0.017% |

The [chess program](../bench/programs.d/games_stdio.toml#L364)
does not use the shared screen library. Its speed build saved
5,004,749 cycles, or 0.315%. The profiler traced the entire change
to the recursive search in `D`. At two sites, the compiler keeps
one operand in DE while it computes the other in HL. Each exchange
saves 17 cycles. The two sites account for 294,397 exchanges
across the game.

In [NetBSD Robots](https://github.com/NetBSD/src/blob/5b0e0d5997518246c017c6577adcb59be12d0a79/games/robots/move_robs.c#L61-L77),
the game subtracts each robot coordinate from the corresponding
player coordinate. The compiler now leaves the robot coordinate
in DE while it loads the player coordinate into HL. This removes
a save, a restore and an exchange for each subtraction.

The complete game saved 1,705,705 cycles and 188 bytes in the
respective presets. I matched the executed addresses in the speed
builds to the assembler listings. I checked that the profiler
reproduced the output and total cycles. The table counts only the
instructions in each function. A separate function receives credit
for the instructions it executes on behalf of its caller.

| Function | Cycles off | Cycles on | Cycles saved |
|---|---:|---:|---:|
| `move_robots` | 19,334,490 | 18,579,765 | 754,725 |
| `make_level` | 1,431,135 | 1,409,035 | 22,100 |
| `tc_wa` | 14,520,580 | 13,591,700 | 928,880 |

The [screen library](../bench/support/tinycurses.c#L183) implements
`tc_wa`. The library accounts for all the savings in the speed build of
`curses-demo` and 138,985 of the 139,206 cycles saved in `worm`.
The two game functions above saved 776,825 cycles in `robots`
alone. To separate the effect of shared code, I repeated the
profile for all seven applications that use tinycurses.
The other savings include all functions outside the library.

| Program | Cycles saved in tinycurses | Cycles saved elsewhere | Total cycles saved |
|---|---:|---:|---:|
| `canfield` | 193,664 | 500 | 194,164 |
| `curses-demo` | 250,838 | 0 | 250,838 |
| `invaders` | 3,796,695 | 246,430 | 4,043,125 |
| `mille` | 207,332 | 1,434 | 208,766 |
| `robots` | 928,880 | 776,825 | 1,705,705 |
| `snake` | 79,509 | 510,221 | 589,730 |
| `worm` | 138,985 | 221 | 139,206 |

In `invaders`, speed mode saved 0.71% in cycles. The size preset
saved 207 bytes, but the game used 2,245,553 extra cycles.
With the outliner off in both size builds, register exchanges
saved 72 bytes and 4,043,125 cycles. This separate check used
the same input and reproduced the same output.

## Published general method

Chapter 13 of [A Parva Compiler: The Back End](https://www.cs.ru.ac.za/compilerbook/CSharpAndJava/book2005/book2005text/chap13.pdf#page=21)
describes how a Z80 compiler can replace PUSH HL and POP DE with
EX DE,HL. The [peephole optimizer](../src/uc80/peep_flow.py) applies
this rule in either direction. It also checks sequences with work
between the save and the restore.

The exchange moves the saved word into the other register pair.
The instructions between PUSH and POP must leave that pair alone.
They must write each byte of the original pair before they read it.
If the program needs the saved word in the original pair, the compiler
exchanges the registers again. It can use an exchange immediately
before the restore.

The compiler checks which bytes can still affect the program on
each path after the restore. It keeps the stack operations if any
such byte could change. The instructions that replace them preserve
the flags. The compiler makes no assumptions about the data or
the number of loop iterations.

Only generated C functions with known input registers qualify.
Labels, calls, jumps, stack references and other stack operations
end the search. The compiler protects inline assembly, volatile
accesses and functions with `optnone`. It skips code with fixed
jump offsets that it cannot verify.
It also excludes interrupts, atomic types, bit-precise types and
absolute objects. Both presets have the same
[control](optimization_switches.md).

The [tests](../tests/test_stack_exchange.py) check what happens
when only one byte changes.
They cover a byte in use on one branch, the carry flag and barriers.
They also build and run an array lookup with a variable shift.

In a separate emulator check, I varied the source and destination
pairs, adjacent exchanges and the instructions between PUSH and POP.
I also varied which bytes were in use after the restore. The pass changed 1,120
of 2,560 sequences. I ran each changed sequence and its original
with four sets of initial values. All 4,480 comparisons matched
on live bytes, flags, the stack pointer and the test word in memory.

## Full comparison

The [runner](../bench/corpus.py) compiled all 1,001 programs with
both presets. Only `--no-stack-exchange` differed within a pair.
The four V7 `exp` runs had the known difference, 2116 versus 2117.
All 4,000 other outputs matched. The control reproduced the
[previous binaries](libc_registers.md) in both presets.

Savings equal one minus the geometric mean of the ratio of the
enabled result to the disabled result. Each scored program has
equal weight. Wins, losses and the inclusive 1% test use cycles
for speed and linked image bytes for size.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 189 | 810 | 1 | 0.143% | 0.060% | No |
| Combined | size | 1,000 | 201 | 798 | 1 | 0.088% | 0.098% | No |
| Original | speed | 500 | 109 | 390 | 1 | 0.145% | 0.067% | No |
| Original | size | 500 | 114 | 385 | 1 | 0.096% | 0.093% | No |
| Added | speed | 500 | 80 | 420 | 0 | 0.142% | 0.053% | No |
| Added | size | 500 | 87 | 413 | 0 | 0.081% | 0.103% | No |

Against the [archived peers](../bench/corpus_peers.py), the
results did not change. The speed preset won 708 of 831 comparisons.
The size preset won 755 of 830, with one tie. I did not rebuild
the other compilers.

In both presets, 203 binaries changed. Three programs saved at
least 5% in speed mode and one saved at least 5% in size mode.
The largest gain in both measures came from the Rosetta Code
chess puzzle. It saved 11.17% in cycles and 163 bytes. The scripted
tests use a different program, the `umchess` engine.

### Tradeoffs

The only speed loss was 53 cycles in `lib-strchrnul`. The
gain of 4,151 cycles in `lib-strchr` also needs care. In both cases
the compiler removed one byte from the branch for a search for
the null character. Neither program took that branch. The change
moved the start of the buffer by one byte. Both routines test the
address before they search a word at a time.

I added one unused byte after the final return in a separate copy
of each build. This restored the previous address in the enabled
builds. It reproduced the original cycle counts in both presets for
both programs. The table above includes all the measured effects
of alignment.

In size mode, one program grew. The compiler chose a shorter
common sequence for `dsp-mat_cmplx_mult`. Five call sites now need
their own exchange. The image grew by four bytes.

In the size preset, 19 programs used more cycles. The table
includes the larger matrix program too. Each column shows the
change when the compiler can use register exchanges. A positive
number means an increase. The last column gives the results of
the separate check below.

| Program | Bytes | Cycles | Cycles without shared blocks |
|---|---:|---:|---:|
| `alg-shell_sort2` | -9 | +75 | -1,275 |
| `algo-75` | -21 | +42 | -525 |
| `calg-bloom-filter` | -4 | +144 | -612 |
| `calg-hash-table` | -8 | +24 | -408 |
| `calg-set` | -13 | +44 | -442 |
| `dsp-mat_cmplx_mult` | +4 | -100 | -100 |
| `dsp-var` | -10 | +2 | -25 |
| `lc-84` | -32 | +50 | -625 |
| `lib-strchr` | -1 | +4,312 | +4,151 |
| `lib-strspn` | -5 | +10 | -17 |
| `rc-averages-median` | -9 | +40 | -68 |
| `rc-cheryls-birthday` | -50 | +290 | -3,625 |
| `rc-huffman-coding` | -22 | +7,099 | -16,715 |
| `rc-set-of-real-numbers` | -52 | +76 | -950 |
| `rc-sorting-algorithms-permutation-sort` | -7 | +1,510 | -2,567 |
| `tulip-cci` | -9 | +275 | -535 |
| `tulip-mfi` | -45 | +230 | -526 |
| `tulip-stoch` | -9 | +250 | -560 |
| `tulip-stochrsi` | -23 | +85 | -212 |
| `tulip-ultosc` | -9 | +230 | -526 |

The [outliner](../src/uc80/outline.py) replaces repeated code with
calls to a shared routine. In a private copy of the compiler, I
disabled this pass on both sides. The matrix program then saved
three bytes.

Of the 19 slower size builds, 18 ran faster with register exchanges
in this check. Only `lib-strchr` remained slower. The separate jsmn tests then
saved 2,584 cycles and three bytes. The scored results keep the
ordinary size preset.

### Programs with different drivers

The first three groups formed the initial trial. The table reports
the final compiler on those groups. The last row excludes 136
TheAlgorithms/C programs, 82 DSP programs and 63 raymath programs.
The programs in each family share test code. The groups overlap.

| Group | Pairs | Speed wins | Speed losses | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unix commands | 38 | 8 | 0 | 0.105% | 13 | 0 | 0.073% |
| Embedded libraries | 8 | 5 | 0 | 0.207% | 6 | 0 | 0.189% |
| C Algorithms | 13 | 9 | 0 | 0.411% | 10 | 0 | 0.291% |
| All three groups | 59 | 22 | 0 | 0.186% | 29 | 0 | 0.137% |
| Other programs | 941 | 167 | 1 | 0.140% | 172 | 1 | 0.096% |
| Without three families | 719 | 112 | 1 | 0.138% | 125 | 0 | 0.083% |

## Z80 Bench

The [34 paired measurements](../bench/results/z80_stack_exchange.csv)
cover the 17 workloads in the [project snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2).
Seven ran faster in speed mode and seven shrank in size mode.
The other ten tied in both measures. All 85 C feature checks passed
with the switch on and off. The [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
reproduced all 34 enabled measurements and passed its 84 feature checks.

| Comparison over 13 scored workloads | Speed cycles saved | Speed bytes saved | Size cycles saved | Size bytes saved |
|---|---:|---:|---:|---:|
| Only register exchanges | 0.988% | 0.091% | 0.280% | 0.298% |
| Since [uc80 0.14.0](https://github.com/avwohl/uc80/tree/2642addb67b0fc6432bad3b0c10eb2e425f358ed) | 8.652% | 0.308% | 0.570% | 0.441% |

In `crc16`, one exchange replaces a save and restore for every
input byte. The 4,096 bytes account for 69,632 cycles in each
preset. The speed build used 762,073 cycles, down from 831,705.
The compiler still reads the input and updates the CRC.

CoreMark saved 362,712 cycles in speed mode and 82 bytes in size
mode. Two smaller images ran slower. In size mode, `puff` used
7,311 extra cycles and `stdcbench` used 208 extra cycles.

## Other checks

The test suite passed 5,317 tests. Two tests skipped comparisons
of programs that contain the build time. Eight warnings reported
known differences from the host. One warning concerned a pytest
fixture.

The separate early Unix run matched 276 of 278 outputs. Only the
two V7 `exp` results differed. All 278 results matched the enabled
builds in the full comparison. The Modbus, loop IR, loop evaluation,
call evaluation and literal output checks passed. The expanded tests
of complete applications also passed with `--no-libc-regs` and
`--no-local-values`. The check of the stored preset results passed.

## Reproduce the checks

Use the [test setup](early_unix.md#test-every-program).
Run the first command to verify the stored pairs. The other
commands rebuild the programs.

```sh
python3 bench/corpus.py --saved bench/results/stack_exchange.csv.gz --disable stack-exchange
python3 bench/corpus.py --check --disable stack-exchange
python3 bench/check_local_values.py --disable stack-exchange
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable stack-exchange
```

Use identical input scripts for both runs of the applications.
Keep the new results in the work directory.

```sh
cut -d, -f1 bench/results/stack_exchange_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_FLAGS=--no-stack-exchange UC80_BENCH_RESULTS=bench/_work/exchange_off.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
cut -d, -f1 bench/results/stack_exchange_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_RESULTS=bench/_work/exchange_on.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
```
