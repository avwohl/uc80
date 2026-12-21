# Reuse bytes that a Z80 register still holds

21 December 2026 · [Policy](optimization_policy.md) · [Inventory](corpus.md) · [Paired builds](../bench/results/byte_forward.csv.gz)

Keep this pass in both presets. In the chess search, six changes
saved **38.4 million cycles**, or **2.44%** of the scripted run.
Four other openings saved 2.32% to 2.39%. Of 25 scripted
applications, 15 ran faster and 19 got smaller in size mode.
None ran slower or grew.

The effect across 1,000 pairs was smaller. The speed preset
saved **0.046% in cycles**. The size preset saved **0.035%
in bytes**. Three size builds grew and one ran slower.
No new output mismatch occurred. Scored Z80 Bench cycles tied.

## Scripted applications

I built [25 applications](../bench/results/byte_forward_apps.csv)
from [tier 3](compiler_survey.md#scripted-applications) with
the pass on and off in each preset. All 100 configurations
passed the output checks. Both the check and timed builds gave
the same output in each pair. Uninitialized storage (BSS) stayed
the same. The compiler, libraries, build paths and input scripts
were the same. The control added only `--no-byte-forward`.

| Group | Programs | Speed cycles saved | Speed bytes saved | Size cycles saved | Size bytes saved |
|---|---:|---:|---:|---:|---:|
| All | 25 | 0.138% | 0.113% | 0.145% | 0.070% |
| Without chess | 24 | 0.042% | 0.118% | 0.038% | 0.062% |
| With tinycurses | 7 | 0.050% | 0.254% | 0.042% | 0.075% |
| Without tinycurses | 18 | 0.173% | 0.058% | 0.185% | 0.068% |

These are geometric means for complete runs. In each preset
15 programs ran faster and ten tied. The speed preset made 15
images smaller. The size preset made 19 smaller. The other
images stayed the same size.

### Chess search

The [micro-Max port](../bench/programs.d/games_stdio.toml#L364)
limits the search to 200 nodes per move. On the usual `e2e4`
script, the speed build went from **1,577,075,231 to 1,538,635,574
cycles**. The image stayed at 9,351 bytes. The size build saved
51,235,173 cycles and 15 bytes.

I matched the execution counts to the assembler listings. Six
changes in the search function `D` account for all 38,439,657
cycles saved in speed mode.

| Stack offsets from IX | Effect | Cycles saved |
|---|---|---:|
| −43 | Copy A into L and keep A | 8,685,945 |
| −42 | L still holds the byte | 1,378,450 |
| −45 | L still holds the byte after a store to another slot | 7,254,941 |
| −41 | Copy A into L and keep A | 5,592,536 |
| −25 | Copy A into D | 2,559,525 |
| −12 through −9 | Keep L, H, E and D after four stores | 12,968,260 |

One loop accessed slot −43 on 457,155 iterations. Each time,
the program stored A and read the same byte into L.
It then copied the byte back to A.

The new code stores A and copies it to L for a gain of 19 cycles.
The four stores in the last row ran 170,635 times.
Each group avoided four reads at 19 cycles each.

I used the same executables for four more openings. Each input
gave the first move, eight line feeds and the CP/M end marker
(1Ah). All nine boards in each run matched the host.
These runs check one program with different inputs. They do
not add four programs to the averages.

| First move | Speed cycles saved | Size cycles saved |
|---|---:|---:|
| d2d4 | 2.390% | 2.600% |
| b1c3 | 2.319% | 2.557% |
| c2c4 | 2.385% | 2.596% |
| g1f3 | 2.372% | 2.594% |

### Application code and shared libraries

The [speed profiles](../bench/results/byte_forward_app_profile.csv)
separate four groups of support routines by their prefixes.
I counted screen output (`tc_`), the output formatter (`px_`),
console input (`sg_`) and BSD support (`bc_`). In 13 applications the
program saved time outside these routines. All gains in Worm
and `game-guess` came from support code. Without the
support gains, the speed reduction across all 25 was 0.126%.

In BSD bcd, `printcard` saved 3,888 cycles, or 0.36% of the run.
In V7 Fish, `myguess` saved 2,574 cycles. In Mille, the program
saved 111,024 cycles in its own code and 346,068 in support code.

In Snake, `chase` saved 132,480 cycles. The screen routine
`tc_wr` saved another 155,736. In the speed build, 16 bytes
of shorter code saved **256 image bytes**. The last instruction
before an aligned table ended at offset 3606h in the control
and 35F6h with the pass on. The assembler could start the table
at 3600h instead of 3700h. This gain depends on the layout.

### Five additional builds

I linked these programs in size mode. I did not run them.
The three that fit before still fit. Trek and Adventure still
exceed the memory limit. BSS stayed the same in each pair.

| Program | Image bytes off | Image bytes on | BSS bytes | Fits |
|---|---:|---:|---:|---|
| Curses demo | 4,952 | 4,946 | 4,140 | Yes |
| Monop | 32,998 | 32,961 | 1,895 | Yes |
| Trek | 55,756 | 55,664 | 2,691 | No |
| Adventure | 31,785 | 31,775 | 64,098 | No |
| MojoZork | 20,636 | 20,636 | 5,868 | Yes |

## Programs with runtime input

The [console check](../bench/check_local_values.py) now runs
18 programs on 39 inputs per preset. Each executable takes all
its inputs at runtime. I checked each result against a native build.
The [input data table](../bench/results/byte_forward_inputs.csv)
also includes the extra string searches and chess openings.

### Count the words in two Unix files

I added the [word counter from benhoyt/ht](https://github.com/benhoyt/ht/blob/2d9180983a363308a618468d587b7522a505e260/samples/demo.c).
The host uses the original source. On CP/M a null byte marks
the end of console input. I replaced `scanf("%100s", word)` with
a reader that accepts this marker. The two hash constants use
`ULL` as in the [corpus port](../bench/expansion/embedded.py).
I checked the host counts against a separate count of all the words.

| Input | Words | Distinct | Speed cycles off | Speed cycles on | Cycles saved |
|---|---:|---:|---:|---:|---:|
| Upstream example | 7 | 3 | 505,750 | 505,660 | 90 |
| V7 awk makefile | 142 | 85 | 30,190,572 | 30,188,022 | 2,550 |
| V7 awk manual | 990 | 412 | 148,905,005 | 148,892,645 | 12,360 |

The gain was small on both files, about **0.008%**. Each new
word saved 30 cycles in `ht_set_entry`. Both presets saved four
bytes and the same number of cycles. The program checks the
result of a key copy. The pointer is still in HL after the store.

| Control | With byte reuse |
|---|---|
| `ld (IX+4),L` | `ld (IX+4),L` |
| `ld (IX+5),H` | `ld (IX+5),H` |
| `ld A,(IX+4)` | `ld A,L` |
| `or (IX+5)` | `or H` |

The library accounted for the entire gain. The input reader took
the same time. The scored `ht-demo` and this program use the
same library. They give evidence for one implementation.

### Other inputs

Partcl saved 38 cycles in `tcl_user_proc` on the procedure test.
Its product and loop scripts tied. Both presets saved six bytes
in Partcl and two in tiny-regex-c. The other 33 inputs tied on
time, including all 12 runs of Unix commands on complete V7 files.
No console program grew or slowed down.

I repeated the [search and string tests](pair_copy.md#additional-inputs-for-searches-and-strings)
with 23 inputs to six programs per preset. Only `grep` changed.
Its `advance` routine saved 152 cycles on the character class test.
Three other inputs tied. It saved five bytes in speed mode and one
in size mode. These trials have no weight in the corpus result.

## How the compiler can avoid a byte read

I classified the change as an established, published general method
before the comparison. [LLVM GVN](https://llvm.org/docs/doxygen/GVN_8cpp_source.html#l01685)
can replace a load with the value of an earlier store or load.
It can extract the part of a wider value that the load needs.

[uc80](../src/uc80/peep_flow.py) applies this test inside one
basic block of a C function. For each address, it records which
registers contain the byte at that address. A register copy can
give the same byte a second location. For a word in HL, L holds
the byte at the lower address and H holds the next one.

For example, this function updates a total and returns its low byte.

```c
unsigned total;
unsigned char low(unsigned v) {
    total = v + 3;
    return (unsigned char)total;
}
```

Both presets keep the store to `(_total)`. The following load into
A can use L. The existing copy and dead code passes then remove both
moves. The [test](../tests/test_byte_forward.py) checks the returned
byte and the full total on each side of a carry.

| Before | After byte reuse | Final code |
|---|---|---|
| `ld (_total),HL` | `ld (_total),HL` | `ld (_total),HL` |
| `ld A,(_total)` | `ld A,L` | |
| `ld L,A` | `ld L,A` | |
| `ret` | `ret` | `ret` |

The pass can also replace a memory operand of an arithmetic
instruction. It leaves the operation and its flag effects intact.
No decision depends on the source program, its input or the result.

### When the compiler must read memory

- A register write replaces the old value in that register. A change to
  a pointer also cancels addresses that depend on it.
- Different base addresses can refer to the same storage. After a
  store the compiler keeps old values only at other offsets from
  the same base. It checks overlap one byte at a time, including
  wraparound at the end of the 16-bit address space.
- Labels, calls, branches, stack operations and unrecognized
  instructions end the search. The labels around each volatile
  access prevent reuse across that access.
- The pass skips code with fixed jump distances. The
  [driver](../src/uc80/main.py) excludes interrupt code, absolute
  objects, atomic operations and `_BitInt` from this optimization.
  The existing barriers protect inline assembly and `optnone`.

### Instruction tests

I ran 43 tests of the pass. They cover both bytes of a word,
address changes, overlap, volatile accesses and two C builds per preset.

I also generated 5,760 instruction blocks with a fixed random seed.
The pass changed 5,758 blocks. I assembled and linked both versions
and ran them with `z88dk-ticks`. The blocks used register pairs,
indexed bytes and indirect addresses that could share storage.

I saved AF, BC, DE and HL after each block. The register snapshots
and the data area at the end of each batch of 240 blocks matched.
These tests have no weight in the scores.

## The 1,000 program pairs

I added only `--no-byte-forward` to each preset for the control.
All other options, sources, inputs, libraries and tools stayed
the same. The control reproduced all 2,002 binaries from the
[previous pass](pair_copy.md). Each pair had the same output
and BSS. I kept the 25 scripted applications and all additional
inputs out of this comparison.

Of 4,004 runs, 4,000 gave the expected result. All four V7
`exp` runs gave 2116 instead of 2117, as before. I excluded
them from the scores. Of the 138 correct Unix pairs per preset,
26 ran faster for speed and 26 got smaller for size.

### Published general method

A win means fewer cycles in speed mode or fewer bytes in size
mode. The geometric mean gives each program the same weight.
It includes ties and losses. Neither preset met the 1% threshold.
The [policy](optimization_policy.md) permits this published
general method below 1%.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 186 | 814 | 0 | 0.046% | 0.043% | No |
| Combined | size | 1,000 | 186 | 811 | 3 | 0.041% | 0.035% | No |
| Original | speed | 500 | 44 | 456 | 0 | 0.032% | 0.036% | No |
| Original | size | 500 | 43 | 456 | 1 | 0.022% | 0.018% | No |
| Added | speed | 500 | 142 | 358 | 0 | 0.060% | 0.049% | No |
| Added | size | 500 | 143 | 355 | 2 | 0.060% | 0.051% | No |

The speed preset made 124 images smaller. None grew. The size
preset made 183 programs faster. One ran slower. No program
reached 5% on its preset metric.

Against the [stored peer results](../bench/corpus_peers.py),
speed wins rose from 709 to 710 in 831 comparisons. The change
came from the Rosetta Code ISIN validator. Its `check_isin`
routine saved 657 cycles and `main` saved 63. Size wins stayed
at 761 in 830 comparisons.

### Commands and libraries

The first three rows cover 59 programs. The last row excludes
the `algo`, `dsp` and `ray` families from the full inventory.

| Group | Pairs | Speed wins | Speed losses | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unix commands | 38 | 4 | 0 | 0.004% | 5 | 0 | 0.015% |
| Embedded libraries | 8 | 2 | 0 | 0.030% | 3 | 0 | 0.054% |
| C Algorithms | 13 | 5 | 0 | 0.056% | 4 | 1 | 0.083% |
| All three groups | 59 | 11 | 0 | 0.019% | 12 | 1 | 0.036% |
| Other programs | 941 | 175 | 0 | 0.048% | 174 | 2 | 0.035% |
| Without three families | 719 | 174 | 0 | 0.053% | 173 | 3 | 0.042% |

### Where the cycles went

I [profiled](../bench/results/byte_forward_profile.csv) all
191 speed binaries and 189 size binaries that changed. For
each pair I checked the output and the total cycles again.
The profiles group shared sequences separately.

Of the 186 speed wins, **116 saved time outside `main`**.
The other 70 saved cycles only in `main`. This includes 37
Tulip programs that saved a total of 378 cycles. In `tulip-ema`,
for example, the output loop saved nine cycles on its index
test. The indicator calculation took the same time.
In V7 `sin`, the driver saved 135 cycles over 15 iterations.

Some programs do real work in `main`. As a separate check,
I added back the change in `main` for each pair and kept all
1,000 pairs. The speed preset still saved 0.044% in cycles.

### Cost of shared instructions

Three size builds grew. In each pair I replaced calls to shared
sequences with their instructions. With all copies in place,
each program used fewer bytes. The size pass then found less
code it could share.

| Program | Bytes saved before sharing | Bytes saved by sharing off → on | Image off → on | Cycles saved |
|---|---:|---:|---:|---:|
| calg-arraylist | 4 | 17 → 12 | 1,285 → 1,286 | 285 |
| ex-say | 20 | 399 → 357 | 12,759 → 12,781 | 1,848 |
| rc-zeckendorf-number-representation | 12 | 112 → 87 | 3,208 → 3,221 | −1,345 |

For each [shared sequence](outline_merge.md), I counted the
copies it replaced and subtracted the body, one return and
all calls. The number of jumps that needed a longer instruction
stayed the same in each pair.

In the last program, `bprint` made 210 more calls to shared
sequences. Each call and return took 27 cycles. The 5,670
extra cycles cost more than the 4,325 cycles saved elsewhere.

## Z80 Bench

The [paired results](../bench/results/z80_byte_forward.csv) cover
17 workloads per preset. Both settings passed the
[snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2)
and its 85 C feature tests. The control reproduced the previous
results. I also ran the [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
with the pass on. Its 84 feature tests passed. The cycles and
both sizes matched the snapshot on all 34 builds.

Across the 13 scored programs, **cycles stayed the same**.
The speed preset saved 0.012% in image bytes. Its adjusted size
rose 0.087%. All measurements tied in the minimum size preset.

The [harness](https://github.com/zlfn/z80-bench/blob/ca6f364870d1fd48ec6359fc0a760ad41fa114f2/bench.py#L802-L808)
subtracts the empty program and fixed data from each image.
I built those empty programs separately. The input routine
`bench_fill` lost a three-byte load. This happens before timing.

| Speed build | Empty program off → on | Image off → on | Adjusted off → on |
|---|---:|---:|---:|
| crc8 | 210 → 207 | 770 → 770 | 560 → 563 |
| crc16 | 210 → 207 | 1,026 → 1,026 | 816 → 819 |
| crc32 | 210 → 207 | 1,538 → 1,538 | 1,328 → 1,331 |
| aes256 | 360 → 357 | 1,886 → 1,883 | 1,526 → 1,526 |

Each CRC build aligns its data to 256 bytes. Three more bytes
of padding kept the data at the same address. The empty program
shrank, so each adjusted size rose by three bytes.

Outside the score, `linsolve` saved 130 cycles per preset.
In minimum size mode the image also lost three bytes. These results
are separate from the 1,000 CP/M pairs.

## Other checks

Pytest reported 5,455 passes, two skips and nine warnings.
The debug information and IX range tests each skipped one case
that includes the build time. Eight warnings concerned comparisons
with the host. One concerned a deprecated pytest fixture.

The separate Unix check passed 276 of 278 builds. Both V7 `exp`
results matched the corpus check. Modbus, loop IR, loop evaluation,
call evaluation and literal output passed. For call evaluation,
all 152 builds gave the same output as the host. I verified
the saved preset results and the paired results for this pass.

## Reproduce the comparison

Use the [test setup](early_unix.md#test-every-program).
Run the first command to verify the stored results.
Run the other commands to rebuild the corpus, the 18 console
input tests and Z80 Bench.

```sh
python3 bench/corpus.py --saved bench/results/byte_forward.csv.gz --disable byte-forward
python3 bench/corpus.py --check --disable byte-forward
python3 bench/check_local_values.py --disable byte-forward
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable byte-forward
```

Use the same input scripts and working directories for both application builds.

```sh
cut -d, -f1 bench/results/byte_forward_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_FLAGS=--no-byte-forward UC80_BENCH_RESULTS=bench/_work/forward_off.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
cut -d, -f1 bench/results/byte_forward_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_RESULTS=bench/_work/forward_on.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
```
