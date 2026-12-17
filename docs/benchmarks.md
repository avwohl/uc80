# Benchmarks and Test Results

For the current speed and size results, use the [501-program comparison](corpus_peers.md).
The [inventory](corpus.md) and [required checks](../AGENTS.md) explain
which programs run for every change.

This page records earlier Z80 Bench runs, feature checks and separate
CP/M measurements. See the [generated tables](benchmarks_speed.md),
[benchmark harness](bench_harness.md) and [original proposal](benchmark_proposal.md).
The timed regions in those tables measure a different part of execution
from the complete CP/M runs.

## Z80 Bench

The [uc80 0.10.3 compiler survey](compiler_survey.md) compares local builds
with the December 15 run, independent compiler tests and scripted CP/M
applications. It also covers disk overlays and banked calls.

### December 11 comparison with uc80 0.9.0

These measurements use uc80 0.9.0 and um80 0.4.4 from PyPI with the same
workload sources, emulator revision, and size accounting as the
December 11, 2026 run. uc80 passed all 17 Z80 workloads with the default
settings and with either preset. The default and speed runs each passed
all 85 automated C probes. [Z80 Bench](https://zlfn.github.io/z80-bench/) ·
[Published measurements](https://zlfn.github.io/z80-bench/data/runs/2026-12-11.json)

| Local configuration | Smallest binary | Fastest runtime |
|---|---:|---:|
| uc80 default | 6 of 17 | 7 of 17 |
| Size and speed presets | 17 of 17 | 17 of 17 |

The counts compare against the best successful result from any other
compiler or preset in the published run. The per-workload tables also
include the published uc80 results.

| Workload | uc80 size preset, bytes | Smallest published, bytes | Published compiler and preset |
|---|---:|---:|---|
| aes256 | 1,388 | 2,218 | uc80 minsize |
| coremark | 11,295 | 11,341 | LLVM-Z80 minsize |
| crc16 | 60 | 69 | LLVM-Z80 size |
| crc32 | 124 | 130 | LLVM-Z80 size |
| crc8 | 45 | 49 | SDCC minsize |
| dhrystone | 2,058 | 2,083 | SDCC minsize |
| fact32 | 188 | 211 | HI-TECH C minsize |
| fact64 | 560 | 608 | SDCC minsize |
| linsolve | 3,214 | 3,510 | sccz80 size |
| mandel | 1,553 | 1,635 | z88dk 80cc minsize |
| pi32 | 607 | 608 | HI-TECH C minsize |
| pi64 | 1,142 | 1,454 | uc80 minsize |
| puff | 3,635 | 4,124 | LLVM-Z80 minsize |
| sieve | 129 | 130 | LLVM-Z80 minsize |
| sieve-bit | 199 | 203 | SDCC minsize |
| stdcbench | 4,189 | 4,666 | LLVM-Z80 size |
| zx0 | 340 | 341 | LLVM-Z80 size |

The speed preset beats the fastest published result on all 17 workloads,
including the 13 scored core workloads. The tightest lead is linear solve,
where the build finishes 1,689 cycles ahead of zsdcc.

| Workload | uc80 speed preset, cycles | Fastest published, cycles | Published compiler and preset |
|---|---:|---:|---|
| aes256 | 26,129,264 | 26,326,871 | LLVM-Z80 size |
| coremark | 21,071,585 | 22,928,457 | LLVM-Z80 speed |
| crc16 | 536,879 | 1,802,349 | eZ80 clang speed |
| crc32 | 864,677 | 5,398,681 | LLVM-Z80 speed |
| crc8 | 237,891 | 602,215 | eZ80 clang speed |
| dhrystone | 9,767,145 | 9,916,442 | LLVM-Z80 aggressive |
| fact32 | 692,483 | 734,467 | uc80 minsize |
| fact64 | 4,911,067 | 9,649,213 | sccz80 speed |
| linsolve | 2,027,613 | 2,029,302 | zsdcc aggressive |
| mandel | 73,128,416 | 73,883,057 | sccz80 speed |
| pi32 | 63,179,641 | 63,196,632 | uc80 minsize |
| pi64 | 14,105,917 | 19,151,484 | zsdcc aggressive |
| puff | 11,629,982 | 14,143,169 | uc80 minsize |
| sieve | 1,631,008 | 1,853,292 | LLVM-Z80 aggressive |
| sieve-bit | 15,336,767 | 15,420,134 | LLVM-Z80 aggressive |
| stdcbench | 42,144,464 | 42,979,379 | LLVM-Z80 aggressive |
| zx0 | 1,643,830 | 1,660,073 | LLVM-Z80 aggressive |

Across the 13 scored core workloads, the size preset uses 19.3% fewer
bytes and the speed preset uses 40.0% fewer cycles than uc80 0.9.0 with its
default settings, by geometric mean. The speed preset leads every
published competitor on `sieve-bit`, where uc80's default is about 3%
faster still.

### Reproduce the measurements

Z80 Bench's daily workflow installs the latest uc80 from PyPI. The
December 11 configuration used empty flag lists for all four levels.
Use the following entries in the `[uc80]` section of `compilers.toml`.
[Upstream configuration PR](https://github.com/zlfn/z80-bench/pull/1)

```toml
z80.minsize = ["--opt-code-size"]
z80.size = ["--opt-code-size"]
z80.speed = ["--opt-code-speed"]
z80.aggressive = ["--opt-code-speed"]
```

Use Z80 Bench revision `ca6f364` with its submodules initialized. After
setting the flags, run the following commands in the checkout.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install "uc80==0.9.0" "um80==0.4.4" \
    "uc_core==0.5.0" "upeepz80==0.2.8"
.venv/bin/python bench.py --bin "uc80=$PWD/.venv/bin" -c uc80 -t z80 \
    -p minsize -p speed -o uc80-results.json
```

The harness uses the `speed` flags for the C probes. To check the probes
with the size preset, set `z80.speed = ["--opt-code-size"]` and run with
`-p speed -b cstd`.

### C support checks

The [December 14 run](https://zlfn.github.io/z80-bench/data/runs/2026-12-14.json)
records **85/85** automated probes for uc80 0.9.1. The site also shows
19 features marked with an asterisk. Those results come from
[`cstd/manual.toml`](https://github.com/zlfn/z80-bench/blob/ca6f364/cstd/manual.toml)
and carry their own compiler version and date. At revision `ca6f364`
they still described uc80 0.7.0 from October.

Rechecking the same 19 features with uc80 0.9.1 from PyPI gave **19/19**.
All 16 valid inputs compiled cleanly and all 25 invalid inputs produced
the expected diagnostics. For the hosted C99 check, `main` calls `value`
and then loads zero into HL before returning. The combined **104/104**
covers the features Z80 Bench checks. It excludes the 37 entries marked
as unchecked.

To repeat both sets of checks, run these commands from the uc80 checkout
with Python 3.11 or later. Use an unmodified Z80 Bench checkout at
`ca6f364` to reproduce the published compiler flags.

```bash
bench=/path/to/z80-bench
python3 -m venv .venv
.venv/bin/python -m pip install uc80==0.9.1 uc_core==0.5.0 um80==0.4.4 upeepz80==0.2.8
.venv/bin/python "$bench/bench.py" --bin "uc80=$PWD/.venv/bin" -c uc80 -t z80 -p speed -b cstd
.venv/bin/python bench/z80_bench_manual.py "$bench"
```

The last command compiles each manual source and its `-DCASE=n`
variants, checks the diagnostics, and inspects the assembly for `main`.
It reads the benchmark's speed flags and leaves the published marks alone.

## Speed and Size Summary

The [archived tables](benchmarks_speed.md#fastest-successful-peer-on-each-program)
use separate size and speed builds for uc80 0.10.3. The speed comparison
selects the fastest passing peer preset for each program and keeps timed
regions separate from whole-program runs. See the
[compiler survey](compiler_survey.md#timed-regions-in-the-wider-cpm-suite)
for the changes since 0.10.2 and the corrected Queens check.

### Historical measurements with the default preset

The following historical comparisons used the
[older results file](https://github.com/avwohl/uc80/blob/v0.10.1/bench/results/results.csv).
The harness builds 112 programs with nine compiler configurations and
runs 105 under `z88dk-ticks`. The other seven are large games whose
linked images are checked against the 64 KB address space.

How the means work: a ratio is uc80 divided by the other compiler. A ratio below 1.00 means that uc80 is smaller or faster. The mean is the geometric mean over the programs that are OK on both compilers. These runs used uc80's default optimization mode.

The size ratio compares with the size mode of the other compiler. The T-state ratio compares with the speed mode.

| Other compiler | Programs (size) | Size ratio | Programs (T-states) | T-state ratio | T-state ratio without sort-* |
|---|---|---|---|---|---|
| sdcc 4.6.0 | 96 | 0.92 | 78 | 0.55 | 0.66 |
| sdcc 4.4.0 | 92 | 0.89 | 75 | 0.53 | 0.66 |
| z88dk zsdcc | 91 | 0.93 | 74 | 0.67 | 0.79 |
| z88dk sccz80 | 83 | 0.88 | 57 | 0.47 | 0.55 |
| hitech 3.09 | 69 | 0.45 | 58 | 0.42 | 0.55 |
| dcc 3.6.0 | 55 | 0.77 | 43 | 0.43 | 0.52 |
| llvm-z80 | 98 | 0.90 | 79 | 0.67 | 0.83 |
| z88dk 80cc (nightly) | 65 | 0.83 | 51 | 0.73 | 1.03 |

The T-state ratio uses only programs where both counts are TIMER-region counts. The games have no TIMER labels, so the games are in the size ratio but not in the T-state ratio. The games have their own numbers below.

What the data supports:

- **Size.** On the mean, uc80 makes programs that are about as big as those of SDCC, zsdcc, sccz80 and llvm-z80 (ratios 0.89 to 0.95). The programs of uc80 are smaller than those of dcc (0.79), z88dk 80cc (0.84) and HI-TECH C (0.46). Against SDCC 4.6.0, uc80 is smaller on 66 of 96 programs and bigger on 30. The mean size ratio against SDCC 4.6.0 was 1.53 before the library work. Three changes made the ratio 0.99 (measured again on the tree before the register calling convention: 0.987): the `printf` to `puts` rewrite, the split of the float printer and the split of libc into one module for each public function. The register calling convention (family F, steps 1 and 2) and the integration with the C library rewrite made the ratio 0.96. Register locals (family G: two locals in BC and DE, one pointer in IY) made the ratio 0.93. See the [release history](../CHANGELOG.md) and [codegen_gap.md](codegen_gap.md). The claim "smallest known binaries for Z80/CP/M" is not true and this page does not make the claim.
- **Speed.** uc80 is faster than SDCC 4.6.0 (speed mode) on 63 of 78 programs. The mean ratio is 0.55. Much of the gain comes from the library: `qsort()` of SDCC is up to 5000 times slower than the one of uc80 on sorted input. The 32-bit programs `pi`, `pi_ldiv` and `davidly-tpi` are also 4 to 5 times faster on uc80 than on SDCC. Without the eight `sort-*` programs the mean ratio is 0.66. The speed families D and E of [codegen_gap.md](codegen_gap.md) made the `snd-*` kernels and `davidly-ttt` faster, and they moved the mean from 0.629 to 0.623. The register calling convention (family F, steps 1 and 2: parameters in registers, byte results in A, tail calls, push and pop for parameters across a call) moved the mean to 0.585 on the tree that has the library work (0.606 on the same tree without the register calling convention). Register locals (family G, steps 1 and 2) moved the mean to 0.563: step 1 gave 0.565 and the pointer in IY gave the rest (see [register_locals.md](register_locals.md)). uc80 is slower than SDCC on small integer loops and on code with many small functions (for example `sieve`, `queens`, `tak`, `stanford-perm`, `stanford-towers`, `davidly-ttt`).
- **llvm-z80 and z88dk 80cc are the closest rivals on speed.** Without the `sort-*` programs the mean ratio against llvm-z80 is 0.86 (uc80 wins on 45 programs and loses on 26). z88dk 80cc is the only compiler that is faster than uc80 on the mean without `sort-*`: the ratio is 1.06 (uc80 wins on 23 of 43 programs). With the `sort-*` programs the ratio is 0.75.
- **Games (tier 3).** 25 game programs run with scripted input. uc80 runs 24 of them, sdcc 18, sdcc-4.4 17, zsdcc 17, sccz80 16, llvm-z80 19, 80cc 14, dcc 12 and HI-TECH C 11. The numbers below are the geometric mean of uc80 divided by the other compiler over the games that run on both. The T-state counts are whole-run counts (the games have no TIMER labels), compared with the speed mode of the other compiler. The table is from before the register calling convention (steps 1 and 2) and before the library rewrite in C. It is not recomputed: the games method is not in the repository. The register calling convention made uc80 programs a little smaller and faster, so the ratios are a little too high.

| Other compiler | Games on both | Size ratio | T-state ratio |
|---|---|---|---|
| sdcc 4.6.0 | 18 | 0.79 | 1.00 |
| sdcc 4.4.0 | 17 | 0.78 | 0.75 |
| z88dk zsdcc | 17 | 0.81 | 0.68 |
| z88dk sccz80 | 16 | 0.84 | 0.43 |
| hitech 3.09 | 11 | 0.50 | 0.20 |
| dcc 3.6.0 | 12 | 0.80 | 0.70 |
| llvm-z80 | 19 | 0.74 | 1.06 |
| z88dk 80cc (nightly) | 14 | 0.81 | 0.62 |

  On the games the uc80 programs are 21 percent smaller than SDCC 4.6.0 and 26 percent smaller than llvm-z80. The mean T-state ratio of 1.00 hides two groups. Most stdio games that use `printf` and `scanf` are faster on uc80 (for example `fuzix-startrek` 40 M against 68 M T-states), because the library is faster. The curses games are 30 to 48 percent slower on uc80 than on SDCC 4.6.0 (`robots`, `worm`, `canfield`, `invaders` and `mille`). `snake` is 9 percent slower. [bench_games_stdio.md](bench_games_stdio.md) and [bench_games_curses.md](bench_games_curses.md) describe these games.
- **Big games (size only).** `monop` and `mojozork` fit in 64 KB with every compiler that links them (uc80: 41,371 and 39,772 bytes, SDCC 4.6.0: 42,636 and 34,063). `trek` and `adventure` do not fit with any compiler. `battlestar` (120 KB of room data) does not fit with any compiler that links it. Rogue 3.6 builds its objects only with uc80 and llvm-z80. For `battlestar` and Rogue 3.6 the whole-program uc80 link stops at the time limit (BUILD-TIMEOUT). [bench_big_games.md](bench_big_games.md) has the details. The register-convention tree is not smaller on every game: `mojozork` grows from 38,447 to 39,772 bytes (image plus BSS, +1,325) against `c2fcd87` run again with the same harness, and the `monop` image grows by 325 bytes while its BSS falls by 535 (41,581 to 41,371 in all). The cause is the call graph fix: a function that a call through a pointer can reach now keeps its locals on the stack and not in the shared `??AUTO` area, and these two games call through tables of function pointers. The fix is a correctness fix (see CHANGELOG).
- **Historical failure in this run** (1 of 105 that run). `empire-trefonas` produced wrong output with a 63,360-byte image. The [updated port](bench_games_stdio.md#empire-follow-up) passed with both presets in 0.10.3 and with [disk overlays](images.md#empire). Earlier versions of this page named four more failures (`embench-tarfind`, `whetstone`, `whetstone+static` and `coremark-unofficial`). The [release history](../CHANGELOG.md) records the fixes for these four programs.
- All numbers are for one version of each compiler on one machine. They are T-states of the Z80 program, not host time, so they do not change from run to run.

The original comparison used commit `24fdef8` and a later integrated
build. It covered 61 programs that ran on uc80 and SDCC 4.6.0 in
both runs. Image bytes exclude the empty program. T-states cover timed
regions. The reference compiler used size mode.

| Measure | First run | Integrated build |
|---|---|---|
| Size ratio against SDCC 4.6.0 (size mode) | 2.01 | 1.03 |
| T-state ratio against SDCC 4.6.0 (size mode) | 0.87 | 0.54 |
| Size ratio without `sort-*` (53 programs) | 1.96 | 0.95 |
| T-state ratio without `sort-*` (53 programs) | 1.20 | 0.69 |
| Programs that are OK on uc80 | 61 | 104 |

An earlier note gave "1.93 times bigger and 2.47 times slower than SDCC" for 53 programs. The data of the first run gives 1.96 for the size ratio, which is close. The same data gives 1.20, not 2.47, for the time ratio. The old time figure is not reproduced and is not used.

[size_analysis_0053_0456.md](size_analysis_0053_0456.md) analyzes the worst-case size comparison against z88dk. We removed the size table that earlier versions of this page showed (uc80 against z88dk on the Fujitsu tests, with a "46%" ratio). The script that made the table is not in the repository. Most of the "46%" came from the 4.5 KB of start-up code and library that z88dk always links (see the `empty` row of [benchmarks_speed.md](benchmarks_speed.md)), not from code generation.

## Test Results

These counts preserve the older external suite runs. For later checks
and their exact program sets, see the [0.10.3 compiler survey](compiler_survey.md#tests-imported)
and [0.10.4 release validation](early_unix/validation.md).

| Suite | Pass Rate | Notes |
|-------|-----------|-------|
| [c-testsuite](https://github.com/c-testsuite/c-testsuite) | 220/220 | |
| c-testsuite `--int=32` | 220/220 | |
| c-testsuite `--int=32 --long=64` | 219/220 | 00200 (long-long shift overflows the 64K TPA) |
| [Fujitsu compiler-test-suite](https://github.com/fujitsu/compiler-test-suite) 0003 | 371/374 | |
| Fujitsu 0010 | 58/75 | 9 int16, 1 float, 2 timeout |
| Fujitsu 0011 | 287/335 | 14 int16, 5 large struct |
| Fujitsu 0012 | 4/9 | 4 int16/long long, 1 static DCE |
| [SDCC regression tests](https://sourceforge.net/projects/sdcc/) | 514/523 | 3 fail, 4 sdcc ext, 2 multi-file link |

The original run recorded the following failure categories. SDCC syntax
support has since expanded, including [inline assembly blocks](rom_interop.md).

- **sdcc ext**: SDCC-specific extensions (`__asm`, `#pragma save/restore`)
- **multi-file**: tests that require separate compilation units
- **float precision**: ACOSF/TANF near asymptotes (single-precision IEEE 754 limit)
- **malloc OOM**: SDCC test asserts `malloc(2000) == NULL`; we have plenty of TPA
- **00200**: 67KB binary exceeds 64KB CP/M TPA
