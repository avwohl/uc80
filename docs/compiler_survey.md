# What Z80 Bench measures and what real programs need

15 December 2026 · [Benchmark results](benchmarks.md) · [CP/M harness](bench_harness.md)

**uc80 0.10.2 won all 17 local speed comparisons against the published
Z80 Bench results.** On 41 separate z88dk programs it beat the fastest
successful z88dk build on all 41. Adding five other configurations
changed the count to 32 wins. The [CP/M report](benchmarks_speed.md#fastest-successful-peer-on-each-program)
lists additional workloads where another compiler was faster.

## Rechecking Z80 Bench

The [compiler list](https://github.com/zlfn/z80-bench/blob/ca6f364/compilers-info.toml)
and [flags](https://github.com/zlfn/z80-bench/blob/ca6f364/compilers.toml) have
12 entries. Ten are distinct Z80 competitors including uc80. One more is a
fixed SDCC 4.6.0 reference, and gb-llvm only targets SM83. Three entries
use z88dk. Treating them as a single compiler hides substantial differences.

The [December 14 run](https://zlfn.github.io/z80-bench/data/runs/2026-12-14.json)
uses empty flags for all four uc80 presets. The comment about a single
optimization level is stale. For a direct comparison, I ran the pinned
[upstream harness](https://github.com/zlfn/z80-bench/blob/ca6f364/bench.py)
locally with `--opt-code-size` and `--opt-code-speed`. Each win below is strictly better
than **every successful non-uc80 Z80 result across all published presets**
for that workload. The size and cycle columns use separate builds.

| uc80 build | Smallest incremental image | Fewest timed T-states |
|---|---:|---:|
| Published 0.9.1 defaults | 6/17 | 6/17 |
| Local 0.10.0 presets | 17/17 | 16/17 |
| Local 0.10.1 presets | 17/17 | 17/17 |
| Local 0.10.2 presets | 17/17 | 17/17 |

The [open preset proposal](https://github.com/zlfn/z80-bench/pull/1) already uses these four flag settings. The [manual-check proposal](https://github.com/zlfn/z80-bench/pull/2) covers uc80 0.9.1.

The [workload results](../bench/results/z80_bench.csv) give the measurements
and one winning peer configuration per metric when multiple presets tie.
All 13 scored programs and four extended programs passed under both local
presets. The default columns are the published results. The preset
columns are the local 0.10.2 measurements. These results use uc_core
0.5.0, upeepz80 0.2.8, um80 0.4.4, harness `ca6f364` and ticks `c16b712`.
The [earlier comparison](benchmarks.md#z80-bench) used December 11 data.

Compared with 0.10.1, 11 workloads ran faster and six tied. All 17 size
builds kept their previous byte counts. The speed builds trade space for
time on some programs.

| Program | 0.10.1 T-states | 0.10.2 T-states | 0.10.1 speed bytes | 0.10.2 speed bytes |
|---|---:|---:|---:|---:|
| `aes256` | 26,129,264 | 25,234,122 | 1,986 | 2,029 |
| `coremark` | 21,071,585 | 20,974,651 | 13,954 | 13,954 |
| `crc16` | 536,879 | 536,879 | 815 | 817 |
| `crc32` | 864,677 | 864,677 | 1,327 | 1,329 |
| `crc8` | 237,891 | 237,891 | 559 | 561 |
| `dhrystone` | 9,310,145 | 9,102,129 | 3,094 | 3,149 |
| `fact64` | 2,806,771 | 2,788,291 | 870 | 884 |
| `linsolve` | 2,027,613 | 2,026,113 | 7,617 | 7,617 |
| `pi32` | 63,179,641 | 62,994,649 | 1,257 | 1,248 |
| `pi64` | 6,386,897 | 6,367,104 | 1,869 | 1,874 |
| `puff` | 11,629,982 | 11,484,171 | 4,430 | 4,408 |
| `sieve` | 1,631,008 | 1,528,587 | 147 | 153 |
| `sieve-bit` | 15,336,767 | 14,536,047 | 230 | 224 |
| `stdcbench` | 42,144,464 | 41,378,936 | 5,380 | 5,301 |

On `pi64`, the published zsdcc aggressive build took 11,262,261 T-states.
In uc80 0.10.0 the multiply helper spent 7,562,256 T-states in 1,550 calls.
Since 0.10.1 the speed runtime uses a full 32-bit product when both inputs fit an
unsigned word. Otherwise it preserves 64-bit arithmetic. The compiler also
[shares a divide](family_l.md#one-divide-for-x--y-and-x--y) when adjacent
assignments need both the quotient and the remainder. The `pi64` size build
still uses 1,142 incremental bytes.

uc80 passed 85/85 automated C probes and the repository's manual check
passed 19/19 features in 41 cases. Another 37 entries in the
[feature inventory](https://github.com/zlfn/z80-bench/blob/ca6f364/cstd/features.toml)
have no test. The score covers a selection of language features. It says
little about library coverage, calling conventions, the linker or hardware.

I found no dispatch by benchmark name or input in the compiler. There is
real specialization. For example, [byte_loops.py](../src/uc80/byte_loops.py)
recognizes a specific eight-round CRC loop with a constant polynomial.
Three of the 13 scored programs are CRCs. The optimization works with other
polynomials and data, as [the tests](../tests/test_byte_loops.py) show.
The concentration still gives that one optimization considerable weight.
A useful check on future claims is to freeze the compiler, flags and test
selection before collecting fresh results, then publish failures too.

## Tests imported

[import_suites.py](../bench/import_suites.py) tracks upstream test trees. The
December comparison also records revisions and SHA-256 digests for replay.
The importer materializes third-party files in the ignored
`bench/_cache` directory, keeping upstream licenses and source headers with
their respective projects. The repository stores the importer, adapters
and [LLVM file manifest](../bench/support/peer/llvm-z80.sha256).
Importing runs no downloaded scripts. Running a suite builds upstream code.

I compared the imported C sources and templates by SHA-256 with tracked
C files and the source pins for our 112 benchmark programs. Seven matched
existing pins exactly. They were five CoreMark implementation files and dcc's
`tpi.c` and `tm.c`. No tracked C file was byte-identical. This comparison
cannot detect equivalent cases embedded in Python tests or edited ports.
Existing programs also exercise Dhrystone, sieve, CRCs, Mandelbrot, pi
and ZX0 with different inputs or harnesses. The import keeps the upstream
workloads, probes and three vendor trees separate from our existing results.

| Source | Imported and exercised |
|---|---|
| [Z80 Bench](https://github.com/zlfn/z80-bench/tree/ca6f364/benchmarks) | All 17 workloads, empty control, harness, C probes, manual inputs, CoreMark, stdcbench and tiny-AES-c |
| [z88dk](https://github.com/z88dk/z88dk/tree/bd477350b4/test) | Test tree. Ran 41 Z80 comparison programs and 71 standalone sccz80 regression programs, then [83 in the follow-up](https://github.com/z88dk/z88dk/tree/0bc82dbed4/test/suites/sccz80). Target peripherals, multi-file libraries and diagnostic fixtures remain separate. |
| [Fuzix Compiler Kit](https://github.com/EtchedPixels/Fuzix-Compiler-Kit/tree/7b2a72e/test) | `tests` and `wtests`. Ran all 35 programs from the Z80 test script. |
| [dcc](https://github.com/davidly/dcc/tree/529ff1f54b/tests) | Test tree with baselines. Ran 34 C89/C99 programs with expected output. Upstream ignores `tc89fltb`. Other programs require further adaptation. |
| [HI-TECH](https://github.com/agn453/HI-TECH-Z80-C/tree/54071b5465/test) | Test and overlay trees. Ran hello and the 19-row math table. Hardware, filesystem and overlay examples require their runtime. |
| [LLVM-Z80](https://github.com/llvm-z80/llvm-z80/tree/b15153a12442/z80-test/e2e/c) | All 78 C sources. Ran 77 with upstream expected results. One explicitly excludes Z80. Cross-compiler ABI tests need a separate driver. |
| [SDCC](https://github.com/llvm-z80/sdcc/tree/97c01b4a8f/support/regression) | Regression tree with 1,698 C files and 139 templates. Ran 12 instances from seven files as a smoke test. The pinned release and patched zsdcc share ancestry, so this is one upstream import. |
| [eZ80 Clang](https://github.com/CE-Programming/llvm-project/tree/ea221f883da3/llvm/test/CodeGen/Z80) and [gb-llvm](https://github.com/DaveDuck321/gb-llvm/tree/5bc8de9127f7/llvm/test/CodeGen/GB) | The backend fixtures inspected use LLVM IR, machine IR or assembly and target-specific output checks. No portable standalone C suite was identified there. |

### Compiler and runtime regressions

These are independent tests of different things. A rejected extension,
a different target model, and a wrong answer to a portable C program
deserve separate investigation. [Per-case results](../bench/results/peer_tests.csv)
keep build failures, output mismatches and size limits visible.

| Source | uc80 size | uc80 speed |
|---|---:|---:|
| z88dk comparison programs | 41/41 | 41/41 |
| z88dk sccz80 compiler regressions | 47/71 | 46/71 |
| Fuzix | 35/35 | 35/35 |
| dcc | 30/34 | 30/34 |
| HI-TECH | 2/2 | 2/2 |
| LLVM-Z80 | 60/77 | 60/77 |
| Total at the original revisions | 215/260 | 214/260 |

The 0.10.2 wheel reproduced the results for both presets at the original
revisions. The first run gave 209 and 208 passes respectively. After the
fixes both modes still have 31 build failures and 14 output mismatches. The speed
build of `bufgrow` is also too large. The
[newer sccz80 run](../bench/results/sccz80_update.csv) uses
`0bc82dbed4`, twelve more tests and a changed `designated` test. It gives
56/83 for size and 55/83 for speed. The other 41 comparison programs
were byte-identical. Substituting the newer sccz80 suite gives **224/272
and 223/272** without counting either revision twice.

* [Initializer regressions](../tests/test_local_designators.py) cover
  nested field and array designators, anonymous members, unions and braced
  scalar expressions. The newer `bracesptr`, `bracescalar` and `ncinit`
  cases exposed lost automatic initializers.
* [Reduced examples](../tests/test_peer_reductions.py) exercise integer-first
  array indexing, loop shadowing, comparison labels, array decay, 64-bit
  arithmetic and C23 bit operations. Both presets pass `array`, `loops`,
  `signcmp`, `nullptr`, `stdbit` and `stdbit_ull`. The bit header supports
  the five standard unsigned types. It has no extended `_BitInt` overloads.
* Two dcc builds use old-style function definitions. Its `tc89c2` now links
  but requires `signal` to report an error for a supported handler.
  `tc89size` assumes different fast integer, maximum integer and wide
  character types. z88dk's new `llimits` also assumes 32-bit `intmax_t`.
  uc80 has 64-bit `intmax_t` and working software signals.
* Other sccz80 mismatches include signed overflow in `mult`, shift counts
  at least as large as the operand in `shiftsat`, and a signed value
  compared with an unsigned hexadecimal literal in `rshift`. Reduced
  unsigned products and shifts by 1 through 63 pass. Other differences
  concern plain bit-field signedness, adjacency of separate objects, the
  sizes of pointers and doubles, single-precision rounding, and enum and
  null-pointer type matching. The new `hexfloat` test compares six bytes
  per double, reading beyond uc80’s four-byte objects.
  Several builds require z88dk-specific calling
  conventions or syntax. A first failing assertion may mask later issues.
* LLVM-Z80 has 14 build failures and three output mismatches. Four tests
  that formerly produced bad output now diagnose unsupported 128-bit
  types at compile time. Others use LLVM builtins, assembly or runtime
  APIs. The mismatches cover Clang emulated TLS, NaN and out-of-range
  float conversions, and gradual underflow. uc80's floating-point runtime
  flushes tiny results to zero. No expected outputs were relaxed.

### Speed and size outside Z80 Bench

I used the [z88dk comparison inventory](https://github.com/z88dk/z88dk/blob/bd477350b4/test/suites/BENCH_MATRIX.txt)
with the same [assertion adapter](../bench/support/peer/test.h) for
every compiler. The RSA Data Security, Inc. MD5 Message-Digest Algorithm
test reads the original fixture from memory in place of file descriptors.
These are local CP/M builds using z88dk 2.4 sccz80 and zsdcc 4.5.0 #15242,
and a v2.5 development build of 80cc. The test sources are newer than
some of those compilers. These measurements use the repository's
[CP/M flags](../bench/compilers.py) and [80cc adapter](../bench/cc_z88dk80cc.py).
They are separate from the site's nightly builds and bare-memory harness.

| Against | Faster uc80 speed build | Smaller uc80 size build, whole image | Smaller after control subtraction |
|---|---:|---:|---:|
| sccz80 | 41/41 | 41/41 | 36/41 |
| 80cc | 41/41 | 41/41 | 33/41 |
| zsdcc | 39/39 | 39/39 | 20/39 |
| Best passing z88dk build per program and metric | 41/41 | 41/41 | 21/41 |

zsdcc failed the checks for `bitfieldbench` and `divbench` in both modes.
Only successful pairs count. Timings include startup, tests, output and
exit. A minimal passing test occupies 160 image bytes with uc80, 5,751
with sccz80, 5,796 with 80cc and 5,728 with zsdcc. Image means code plus
initialized data, excluding BSS and disk padding. Subtracting each
compiler's own control is a sensitivity check. It cannot isolate every
library routine. Against the best passing z88dk build, the geometric mean
of uc80's cycle ratios is 0.728 and its adjusted size ratio is 1.011.
Much of the whole-image advantage on small programs comes from fixed costs.

Against the [0.10.1 measurements](https://github.com/avwohl/uc80/blob/v0.10.1/bench/results/peer_tests.csv),
32 programs ran faster and nine tied. All eight previous z88dk losses
changed to wins. The figures include the test driver.

| Program | uc80 0.10.1 | uc80 0.10.2 | Fastest passing z88dk build |
|---|---:|---:|---|
| `charbench` | 34,122,848 | 22,716,005 | zsdcc, 26,443,135 |
| `intbench` | 40,104,798 | 31,800,562 | 80cc, 33,784,506 |
| `listbench` | 33,282,783 | 32,402,766 | 80cc, 33,254,898 |
| `m4doors` | 795,289 | 712,233 | zsdcc, 730,879 |
| `recordbench` | 5,505,748 | 4,791,748 | 80cc, 4,969,760 |
| `searchbench` | 22,096,065 | 19,458,351 | zsdcc, 20,366,527 |
| `strbench` | 18,774,537 | 14,286,057 | zsdcc, 18,437,229 |
| `structbench` | 3,584,889 | 2,952,889 | 80cc, 3,117,304 |

The compiler can branch on the carry from a shift, keep operands in
registers while evaluating an expression, and keep a pointer in HL
through a loop. The [regression tests](../tests/test_speed_pairs.py)
exercise other data and check that volatile accesses, live registers,
flags and alternate loop entries prevent unsafe rewrites.

In the original `m4vcfe`, unsigned division took 55% of the time.
With the new 16-bit divider alone the first prototype still took
6,982,612 T-states. The larger gain came from simplifying consecutive
updates to an unsigned local when their result follows from the original
value. This can eliminate division entirely. A benchmark that repeats
redundant arithmetic measures how much work a compiler removes.

In `lshiftbench`, 90% of the original runtime was in `crc16_update`.
The [register pass](../src/uc80/loop_regs.py) keeps a 32-bit value in DEHL
through eligible counted loops and accesses its bytes directly. It
excludes volatile variables, unknown memory accesses and extra loop exits.
[Arithmetic tests](../tests/test_speed_arithmetic.py) compare generated
programs with host results. [Guard tests](../tests/test_speed_guards.py)
exercise unsafe loops and unsigned identities independently of these benchmarks.

### Other compilers on the same 41 programs

The [complete results](../bench/results/peer_tests.csv) include unsuccessful
builds. The comparison uses one speed preset per configuration. The additional
toolchains were LLVM-Z80 23.1.3-r1, SDCC 4.6.0 build 16555, SDCC 4.4.0
build 14620, DCC 3.6.0 and HI-TECH C 3.09-21.
The test adapter now declares the `exit` function supplied by the SDCC
CP/M startup. All configurations run the same program and assertions.

| Configuration | Passed | Fastest |
|---|---:|---:|
| uc80 | 41 | 32 |
| LLVM-Z80 | 40 | 7 |
| SDCC | 39 | 1 |
| SDCC 4.4 historical reference | 38 | 1 |
| z88dk 80cc | 41 | 0 |
| z88dk sccz80 | 41 | 0 |
| z88dk zsdcc | 39 | 0 |
| DCC | 39 | 0 |
| HI-TECH | 35 | 0 |

uc80 0.10.1 won 21 of these comparisons. LLVM-Z80 still
leads on `localbench`, `recordbench`, `callbench`, `m4vcfe`, `charbench`,
`m4doors` and `interpbench`. SDCC leads on `m4gcd` and the older SDCC
build leads on `widthbench`. These counts cover the available builds,
including two versions of SDCC. A failed build never counts as a win.

### Timed regions in the wider CP/M suite

The [CP/M harness](bench_harness.md) timed 79 programs and variants,
excluding the empty startup control. With the same correctness checks,
**uc80 went from 56 wins in 0.10.1 to 70 in 0.10.2**. The new speed
build ran faster on 67 and tied on the remaining 12. The geometric
mean of the new cycle counts divided by the old counts was 0.945.

I rebuilt the fastest previously passing competitor on each program
and reproduced its recorded time. For Queens, I then repeated both
presets of every compiler with a stronger check. The
[full table](benchmarks_speed.md#fastest-successful-peer-on-each-program)
compares uc80's speed preset with the quickest verified peer from
either preset, including older measurements where indicated by the
[recorded versions](../bench/results/results.csv). Variants count
separately. This suite includes library performance, such as the cost
of `qsort` and `ldiv`.

The geometric mean of uc80's time divided by the fastest peer's time
was 0.780. Removing the eight library sorting cases left 62 wins in 71
comparisons and a ratio of 0.853. The five wins by 80cc came on matrix
multiplication and both variants of Mandelbrot and spectral norm.
LLVM-Z80 led on three small integer kernels. DCC led on the allocation
and memory check program.

| Program | 0.10.1 T-states | 0.10.2 T-states | Reduction | Fastest passing peer |
|---|---:|---:|---:|---|
| `fannkuch` | 36,549,674 | 22,975,440 | 37.1% | llvm-z80, 23,422,308 |
| `sieve` | 2,988,031 | 2,042,896 | 31.6% | z88dk-80cc, 2,183,791 |
| `pi_ldiv` | 1,808,664,924 | 1,305,485,757 | 27.8% | z88dk-80cc, 1,673,779,684 |
| `binary-trees` | 146,569,620 | 136,363,204 | 7.0% | z88dk-80cc, 137,346,974 |
| `fasta` | 126,735,003 | 118,588,639 | 6.4% | z88dk-80cc, 124,317,385 |
| `micro+copy` | 1,402,839 | 1,233,239 | 12.1% | sdcc-4.4, 1,274,882 |

The [Queens port](../bench/programs.d/published_int.toml) originally checked
a success flag and the sum of pass numbers. A diagnostic build showed
that 80cc could satisfy those checks with the board `2 4 2 4 8 2 4 2`.
The deterministic search should return `1 5 8 6 3 7 2 4`. Both builds
now verify all eight positions for every solve. All nine configurations
ran the strengthened check in both modes. Both 80cc builds failed, so
their former 19,144,126-cycle result is excluded. With the new check,
uc80 0.10.1 took 245,210,972 T-states, 0.10.2 took
245,086,472 and the fastest passing competitor, zsdcc, took 279,255,682.

### Where the remaining time goes

I profiled the linked speed images with [romrun](../bench/romrun).
The profiler reproduced the region totals from z88dk-ticks. In
`davidly-tm`, 2,500 calls to the program's `chkmem` function accounted
for 73,145,000 of 101,258,353 T-states (72.2%). The loop checks a buffer
one byte at a time. Each iteration reloads a 16-bit bound from the
stack and the expected byte from memory. Keeping these values in
registers could help other programs with similar scans.

In `davidly-mm`, the floating-point multiply and add routines used
10,481,728 and 9,201,714 T-states respectively, out of 27,904,136.
Together they account for 70.5% of the matrix benchmark. Both timings
include time spent in routines called by the measured functions.
The same routines used 617,159,253 of 1,255,621,285 T-states (49.2%)
in `mandelbrot`.

In `spectral-norm`, 400,003 floating-point divisions used 2,271,806,876
of 5,260,288,999 T-states (43.2%). Converting integers to floating point
took another 957,822,840 (18.2%). These operations and the byte scan
above are the next places to look for general speed improvements.

To reproduce the memory check profile from the repository root, run

```sh
python3 bench/run.py davidly-tm -c uc80 -m speed
dir=bench/_work/davidly-tm/uc80/speed/time
python3 bench/romrun --cpm "$dir/prog.com" --sym "$dir/prog.sym" \
    --measure TIMER_START:TIMER_STOP --measure _CHKMEM --max-t 120000000
```

### Scripted applications

The 25 scripted CP/M programs include games, a curses demo, chess and
Unix utilities. Each must reproduce both golden transcripts. The 0.10.2
speed build passed 24 and the size build passed all 25. Compared with
0.10.1, the speed builds ran faster on 21 and tied on the other three.
Six speed builds grew and nine shrank. The emulator times include startup and
I/O during a fixed session. Each execution had a 45-second limit.

The [two-backend comparison](../bench/results/peer_tests.csv) has 16
passing sccz80 programs and 14 passing 80cc programs. Across the 18
programs where at least one of these two speed builds passed, uc80 was
faster and had a smaller whole image on all 18.
The [wider table](benchmarks_speed.md#fastest-successful-peer-on-each-program)
includes zsdcc and all other available configurations, with either peer
preset. Of 23 comparable sessions, uc80 was fastest on 22. LLVM-Z80
won `bsd-ppt` with 59,705 T-states to uc80's 86,961. There was no
successful peer time for `bsd-caesar`.

[Empire](bench_games_stdio.md#empire-follow-up) uses a port that sequences
the two random draws in a subtraction and stores game values at single
precision. The size build passed with 37,912 image bytes and 1,259 BSS
bytes. The ordinary speed image occupies 60,871 bytes, beyond the test
machine's 58,112-byte application area. It failed the transcript check.
Adding `--no-inlining` to `--opt-code-speed` produced a 47,303-byte image
that passed in 396,724,163 T-states. The tables retain the failure with
the standard flags. The [overlay examples](images.md#empire) use disk I/O
and are measured separately.

## Gaps by toolchain

This table identifies capabilities worth considering for uc80. A feature
may depend on a particular target, assembler, runtime or calling convention.
The [upstream compiler index](https://github.com/zlfn/z80-bench/blob/ca6f364/compilers-info.toml)
identifies each project.

| Entry | What a user can get there that uc80 lacks or only partly covers |
|---|---|
| SDCC trunk and SDCC 4.6.0 baseline | Z180, Z80N, SM83 and other CPU targets, SDCC calling conventions and banked function calls. The [trunk manual](https://github.com/llvm-z80/sdcc/blob/97c01b4a8f/doc/sdccman.lyx#L53061) describes the trampoline and bank hooks. Details differ by version. |
| [z88dk 80cc](https://github.com/z88dk/z88dk/blob/bd477350b4/src/80cc/ir_lower_call.inc.c#L464) | Target-aware banked calls, far function pointers and z88dk-specific calling conventions. |
| [z88dk sccz80](https://github.com/z88dk/z88dk/blob/bd477350b4/src/sccz80/declparse.c) | Small-C compatibility, far pointers and access to the classic platform libraries and banked memory support. |
| [z88dk zsdcc](https://github.com/z88dk/z88dk/blob/bd477350b4/README.md) | Patched SDCC integrated with zcc, assembly libraries and z88dk calling conventions. The three z88dk compilers share a large ecosystem of machine startups, graphics, sound, math libraries and tape, ROM and disk builders. Check support per target and library. |
| [LLVM-Z80](https://github.com/llvm-z80/llvm-z80/blob/b15153a12442/README.md#features) | Clang diagnostics, LLVM optimization and inspection tools, ELF/LLD, REL conversion, SDCC-compatible calling conventions, half precision and wider integers. |
| [eZ80 Clang](https://github.com/CE-Programming/llvm-project/blob/ea221f883da3/clang/lib/Basic/Targets/Z80.h#L85) | eZ80 ADL and its 24-bit data model. The benchmark runs Z80 mode. ADL would be a separate target. |
| [fcc](https://github.com/EtchedPixels/Fuzix-Compiler-Kit/blob/7b2a72e/README.md) | A native Fuzix toolchain hosted on small machines and ports including 8080 and 8085. |
| [HI-TECH C](https://github.com/agn453/HI-TECH-Z80-C/blob/54071b5465/README.md#release-v309-7) | Native CP/M development, Z280 support and integrated CP/M disk overlays with resident symbol export. |
| [dcc](https://github.com/davidly/dcc/blob/529ff1f54b/stdlib.h) | Convenient BDOS and BIOS register interfaces, [directory traversal](https://github.com/davidly/dcc/blob/529ff1f54b/dirent.h) and program chaining. A chained program replaces the caller. uc80 now has [BDOS wrappers, directory search and CP/M 3 time](cpm_library.md). |
| [gb-llvm](https://github.com/DaveDuck321/gb-llvm/tree/5bc8de9127f7/llvm/test/CodeGen/GB) | SM83 code generation for Game Boy. This entry does not compete in Z80 rankings. |
| uc80 today | Whole-program optimization, CP/M and ROM builds, [interrupts and hardware I/O](rom_hardware.md), and [SDAS interoperability](rom_interop.md). The [SDCC stack interface](rom_interop.md#sdcc-stack-calls) covers word, long and pointer signatures. |

### Three different meanings of overlay

1. **Sharing automatic storage.** uc80 already lets functions with disjoint
   lifetimes reuse bytes in `??AUTO`. This saves RAM for local variables.
   It cannot make program text larger than the address space fit.
2. **Disk overlays.** A resident program loads a requested module into a
   window currently occupied by another module. z88dk's
   [PC-6001mkII interface](https://github.com/z88dk/z88dk/blob/bd477350b4/include/arch/pc6001mk2.h#L4-L22)
   supports up to eight sections at a common address, disk packaging and
   `pc6001mk2_overlay_load(n)`. I did not find an equivalent general loader
   in the [z88dk CP/M configuration](https://github.com/z88dk/z88dk/blob/bd477350b4/lib/config/cpm.cfg).
   HI-TECH's [CP/M example](https://github.com/agn453/HI-TECH-Z80-C/blob/54071b5465/test/TESTOVR.C)
   uses a resident symbol file, separately linked modules and `ovrload`.
3. **Hardware banking.** A trampoline in permanently visible memory saves
   the current bank, maps another, calls into it and restores the old bank.
   z88dk has [working examples](https://github.com/z88dk/z88dk/tree/bd477350b4/examples/banked)
   for MSX, Spectrum, CPC and other systems. uc80 can already select a
   bank by port I/O. Its `__sfr __banked` denotes a 16-bit I/O port.
   The new [Neo Geo image builder](images.md#neo-geo-sound-rom)
   emits named call stubs for one 16 KiB bank window.

## What changed

The new [image builder](images.md) exports resident symbols, links each
module separately and reserves the overlay window below the heap.
[Executable tests](../tests/test_images.py) cover repeated reloads, a
resident callback, corrupted files, recursion, insufficient RAM, nested
banks and 150 interrupt timings. The CP/M and Neo Geo implementations
use different mechanisms. Neither requires a change to the C pointer
model. The [library additions](cpm_library.md) and
[SDCC callback test](../tests/test_sdcc_stack.py) cover other practical
gaps in the original comparison. General far pointers, more CPU backends
and additional platform libraries remain outside this work.

## Reproduce

Run from the repository root with the built libraries and uc80, um80
and ul80 on PATH. Use Python 3.11 or newer in the environment containing
uc80. The default source tracks the latest upstream tests from the default
branch, including changes since the last release. Use `--source release`
to select the latest stable GitHub release where available. Both modes
resolve Git object IDs online. A new release can have fewer tests than
the current development tree. The commands below use `--source snapshot`
for the December comparison, which can also run offline after the first
download. The benchmark harness always uses its own vendor revisions. The Z80 Bench runner uses
the upstream ticks builder, which needs Git, make, a host C compiler,
`sha256sum` and `nproc`. The CP/M tests use the locally installed
[benchmark tools](bench_harness.md). The SDCC runner uses cpmemu.

```sh
python3 bench/check_z80_bench.py --source snapshot -o /tmp/z80-bench.json
python3 bench/z80_bench_manual.py "$(python3 bench/import_suites.py --source snapshot z80-bench)"

# Fetch without building. The runners also import on demand.
python3 bench/import_suites.py --source snapshot z88dk fcc dcc hitech llvm-z80 sdcc
sdcc_tree=$(python3 bench/import_suites.py --source snapshot sdcc)
python3 run_sdcc.py --tests-dir "$sdcc_tree/support/regression/tests" \
    abs addsub bug-4315 bug-4316 bug-4324 bug-4334 bug-4335

for preset in size speed
do
    python3 bench/peer_tests.py sccz80 -m "$preset" -o "/tmp/current-$preset.csv"
    python3 bench/peer_tests.py games -m "$preset" -o "/tmp/games-$preset.csv"
    python3 bench/peer_tests.py --source snapshot sccz80 dcc fcc llvm-z80 z88dk hitech \
        -m "$preset" -o "/tmp/peer-$preset.csv"
    python3 bench/peer_tests.py --source snapshot control z88dk -m "$preset" \
        -c uc80 -c z88dk-sccz80 -c z88dk-80cc -c z88dk-zsdcc \
        -o "/tmp/z88dk-$preset.csv"
done
python3 bench/peer_tests.py --source snapshot control z88dk -m speed \
    -c llvm-z80 -c sdcc -c sdcc-4.4 -c dcc -c hitech -o /tmp/other-speed.csv
python3 bench/run.py --tier 0 --tier 1 --tier 2 -c uc80
python3 bench/report.py
python3 bench/peer_tests.py games -m speed -c uc80 -c z88dk-sccz80 \
    -c z88dk-80cc -o /tmp/games.csv
```

The peer runner writes the CSV before returning a nonzero status for
any failed case. A successful check requires the expected output, including
an explicit completion marker for assertion suites or a printed 16-bit
return value for Fuzix and LLVM. HI-TECH math uses relative tolerance
`1e-5` and absolute tolerance `1e-6`. The ordinary repository tests never
download an external suite.
