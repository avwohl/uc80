# What Z80 Bench measures and what real programs need

15 December 2026 · [Benchmark results](benchmarks.md) · [CP/M harness](bench_harness.md)

**uc80 now runs all 25 scripted CP/M applications with the size preset.**
The December results support a strong claim about uc80 on the tested workloads.
They leave room for z88dk to win particular kernels and to be a better fit
for a machine with a banked cartridge, a particular library or a disk format.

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

The [open preset proposal](https://github.com/zlfn/z80-bench/pull/1) already uses these four flag settings. The [manual-check proposal](https://github.com/zlfn/z80-bench/pull/2) covers uc80 0.9.1.

The [workload results](../bench/results/z80_bench.csv) give the measurements
and one winning peer configuration per metric when multiple presets tie.
All 13 scored programs and four extended programs passed under both local
presets. The default columns are the published results. The preset
columns are the local 0.10.1 measurements. These results use uc_core
0.5.0, upeepz80 0.2.8, um80 0.4.4, harness `ca6f364` and ticks `c16b712`.
The [earlier comparison](benchmarks.md#z80-bench) used December 11 data.

Three speed builds changed from 0.10.0. All size builds were unchanged.

| Program | Previous T-states | New T-states | Previous speed bytes | New speed bytes |
|---|---:|---:|---:|---:|
| `pi64` | 14,105,917 | 6,386,897 | 1,677 | 1,869 |
| `fact64` | 4,911,067 | 2,806,771 | 679 | 870 |
| `dhrystone` | 9,767,145 | 9,310,145 | 3,114 | 3,094 |

On `pi64`, the published zsdcc aggressive build took 11,262,261 T-states.
In uc80 0.10.0 the multiply helper spent 7,562,256 T-states in 1,550 calls.
The new speed runtime uses a full 32-bit product when both inputs fit an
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

The first run gave 209 and 208 passes respectively. After the fixes both
modes still have 31 build failures and 14 output mismatches. The speed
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
| 80cc | 36/41 | 41/41 | 33/41 |
| zsdcc | 34/39 | 39/39 | 20/39 |
| Best passing z88dk build per program and metric | 33/41 | 41/41 | 21/41 |

zsdcc failed the checks for `bitfieldbench` and `divbench` in both modes.
Only successful pairs count. Timings include startup, tests, output and
exit. A minimal passing test occupies 160 image bytes with uc80, 5,751
with sccz80, 5,796 with 80cc and 5,728 with zsdcc. Image means code plus
initialized data, excluding BSS and disk padding. Subtracting each
compiler's own control is a sensitivity check. It cannot isolate every
library routine. Against the best passing z88dk build, the geometric mean
of uc80's cycle ratios is 0.783 and its adjusted size ratio is 1.011.
Much of the whole-image advantage on small programs comes from fixed costs.

Two former losses now run faster with 0.10.1. The figures include the
test driver. Each comparison uses the same z88dk sources and settings
as before.

| Program | uc80 0.10.0 | uc80 0.10.1 | Fastest passing z88dk build |
|---|---:|---:|---|
| `m4vcfe` | 13,483,998 | 2,190,685 | 80cc, 2,433,633 |
| `lshiftbench` | 17,426,847 | 9,207,533 | zsdcc, 10,477,293 |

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

A z88dk build still wins on `charbench`, `intbench`, `listbench`, `m4doors`,
`recordbench`, `searchbench`, `strbench` and `structbench`. The
[per-program results](../bench/results/peer_tests.csv) include failures.

### Scripted applications

The existing 25 runnable tier-3 programs include games, a curses demo,
chess and Unix utilities. Each build must reproduce both golden transcripts.
With speed settings, uc80 0.10.1 passed 24, sccz80 16 and 80cc 14.
Compared with the [previous uc80 results](https://github.com/avwohl/uc80/blob/v0.10.0/bench/results/peer_tests.csv),
18 of the 24 passing applications ran faster and six had identical cycle
counts. Twelve speed builds grew in size. For example, Robots went from
461,367,481 to 452,204,456 T-states and grew by 256 bytes.

**18** had a passing uc80 build and at least one passing z88dk build.
uc80 took fewer T-states and had a smaller image on all 18. For example,
Fuzix Star Trek took 34,858,269 T-states with uc80 and 65,688,239 with
80cc. These are scripted sessions in an emulator with a 45-second limit
per execution. They do not cover every path or predict native disk I/O.
The complete comparison here covers two z88dk backends. I stopped the
much longer zsdcc run after four completed comparisons and excluded it.

The **size preset passed 25/25** after the [Empire port fix](bench_games_stdio.md#empire-follow-up).
C leaves operand evaluation order unspecified. The same two random draws
entered a subtraction in opposite orders on the host and Z80. The shared
port now sequences the calls and stores game values at single precision.
Regenerating the host transcript changed a single price by one cent.
The size build used 37,959 image bytes and 1,259 BSS bytes. The speed
preset with `--no-inlining` also passed (47,350 image bytes). With ordinary
speed settings the 60,918-byte image exceeds the test CP/M application
area of 58,112 bytes. The transcript still fails in that configuration,
which remains in the speed results. Both [overlay builds](images.md#empire)
passed on cpmemu. Their file I/O times are outside this comparison.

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
python3 bench/peer_tests.py games -m speed -c uc80 -c z88dk-sccz80 \
    -c z88dk-80cc -o /tmp/games.csv
```

The peer runner writes the CSV before returning a nonzero status for
any failed case. A successful check requires the expected output, including
an explicit completion marker for assertion suites or a printed 16-bit
return value for Fuzix and LLVM. HI-TECH math uses relative tolerance
`1e-5` and absolute tolerance `1e-6`. The ordinary repository tests never
download an external suite.
