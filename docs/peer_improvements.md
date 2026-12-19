# Where uc80 caught up with other Z80 compilers

16 December 2026 · [All measurements and remaining gaps](early_unix/peer_improvements.md) · [Retention policy](optimization_policy.md)

The new speed build beat all five peers on **81 of 111** common programs,
up from 76. It overtook the fastest peer on `colcrt`, `memchr`, `memcpy`,
`memset` and `rand`. The size build still won **97 of 111** comparisons.
Many small programs where uc80 already led became considerably smaller.

Across **138 correctly executing Unix programs**, the geometric mean fell
**15.43% for cycles** and **35.56% for image bytes** compared with 0.10.4.
The median reductions were 2.40% and 23.25%. The speed preset improved
82 programs and the size preset improved 78. Each tied on the remainder.
Excluding `rand` leaves a **12.62%** speed gain on 137 programs.

These are complete CP/M drivers. Printing a result can dominate a short
test. For example, `memchr` overtook its fastest peer through cheaper
formatted output. The search itself did not change.

## What the peers exposed

| Speed build | 0.10.4 cycles | New cycles | Best peer | Peer cycles |
|---|---:|---:|---|---:|
| rand | 279,342 | 2,665 | LLVM-Z80 | 46,641 |
| colcrt | 2,120,569 | 511,343 | LLVM-Z80 | 1,175,762 |
| memcpy | 48,038 | 35,190 | SDCC | 43,730 |
| memset | 48,442 | 35,218 | LLVM-Z80 | 37,414 |
| memchr | 64,874 | 61,249 | z88dk-zsdcc | 62,074 |
| s_cat | 100,776 | 90,365 | LLVM-Z80 | 79,538 |
| ffs | 123,076 | 119,478 | SDCC | 82,279 |

| Size build | 0.10.4 bytes | New bytes | Best peer | Peer bytes |
|---|---:|---:|---|---:|
| cat | 2,302 | 989 | LLVM-Z80 | 696 |
| rev | 2,259 | 946 | LLVM-Z80 | 809 |
| look | 2,776 | 1,463 | LLVM-Z80 | 1,490 |

The tables use the [archived five-compiler results](early_unix/programs.md).
I rebuilt LLVM-Z80 and SDCC in both presets on 14 inputs to inspect
their code. All 56 measurements reproduced the archive. I also checked
the best peer in every comparison where 0.10.4 did not lead on the
common set. All **35 speed and 14 size** results reproduced exactly,
including cycles, image size and BSS. These two checks overlap.

The `look` row compares successful builds outside the common set. At least
one peer failed on that input, so the win is excluded from the 111.

## What changed

The controls disable one optimization while leaving the other two in
place. The individual percentages are measured independently.

| Control | Classification | Preset | Programs improved | Geometric mean reduction |
|---|---|---|---:|---:|
| `--no-loop-eval` | General | Speed | 1 | 3.300% |
| `--no-byte-transfer` | Specialized | Speed | 5 | 1.591% |
| `--no-small-printf` | General | Speed | 78 | 11.874% |
| `--no-small-printf` | General | Size | 78 | 35.562% |

### Evaluate a loop when every input is known

LLVM-Z80's assembly for the V7 random-number driver contains the final
generator state and the integer to print. The driver supplies a fixed
seed, so the work can be done at compile time. I followed the principle
in [uplm80's typed constant arithmetic](https://github.com/avwohl/uplm80/blob/61fd958128bc6abbe652b6e4ad74bc4ede2ae917/uplm80/plm_types.py)
of preserving target widths and conversions.

The [uc80 evaluator](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_eval.py) uses the compiler's C
integer arithmetic. It follows a straight-line prefix of a function,
including simple direct calls, to establish known values. Even a file
static starts unknown until the evaluator sees an assignment. It
interprets the first eligible `for` or `while` and writes back changed
variables, including a live counter and any changed file statics. If a
step fails, the original loop stays intact.

The evaluator accepts plain 16-bit integers and shorts, longs and their
unsigned counterparts in whole-program speed builds. It declines unknown
reads, volatile data, pointers, indirect calls, recursion and unsupported
control flow. A translation unit gets at most 16,384 expression evaluations
with at most eight active functions. The compiler has no checks for a
particular generator, seed, constant, loop length or answer.

**Only the original `rand` program benefited from this pass in the Unix
suite.** That single reduction clears the 1% geometric mean rule for a
general optimization. It gives no estimate of the speed of a runtime
multiply. To separate those effects, the [seed check](../bench/check_loop_eval.py)
also supplies the same value through a volatile object.

| Input | uc80 enabled | uc80 disabled | LLVM-Z80 | SDCC |
|---|---:|---:|---:|---:|
| Constant seed | 2,665 | 273,581 | 46,641 | 493,489 |
| Volatile seed | 273,587 | 273,587 | 535,231 | 493,587 |

All eight builds printed the host result. The two volatile uc80 binaries
were byte-identical. The [recorded hashes](../bench/results/loop_eval.csv)
and tests with different keyboard inputs check that changing the input
changes the computation as expected. The volatile version contributes
no extra vote to the suite.

### Keep byte transfers in registers

The old code for `colcrt` read a two-byte count from its stack frame,
decremented it and wrote it back on every byte. The
[block-transfer pass](../src/uc80/byte_transfer.py) keeps the count in
BC and uses HL and DE as advancing pointers. A forward copy uses `LDIR`
and preserves the behavior of overlapping source and destination ranges.
A fill writes a seed byte and propagates it, skipping the block operation
for a one-byte fill. On exit the pointers and count have their C values.
A signed pre-test that fails still decrements the counter once.

| Program | Cycles off | Cycles on | Fewer cycles | Speed image change |
|---|---:|---:|---:|---:|
| BSD colcrt | 2,104,313 | 511,343 | 75.70% | +23 bytes |
| V7 Fortran string concatenation, s_cat | 100,776 | 90,365 | 10.33% | 0 bytes |
| BSD memcpy | 48,038 | 35,190 | 26.75% | +16 bytes |
| BSD memset | 48,442 | 35,218 | 27.30% | +18 bytes |
| BSD bzero | 20,792 | 19,600 | 5.73% | +18 bytes |

The first three count toward the 5% rule. Their original sources implement
terminal page scrolling, string concatenation and memory copying. They
come from separate source files and have independent drivers. Only one
of the three related BSD libc tests counts. See their [source paths and
builds](early_unix/builds.md). The speed preset trades up to 23 extra
bytes for fewer cycles. Size builds keep the original code.

### Select the formatter at compile time

LLVM-Z80 eliminated unreachable error messages in the `cat` and `rev`
ports. uc80 retained those paths and pulled the full formatter into
the executable. A program that only printed a single simple string
could pay for every integer conversion.

The [compact formatter](../src/uc80/small_printf.py) is available to
both presets when all remaining printf-family uses are direct console
calls with literal formats using only `%s`, `%c`, `%d`, `%i`, `%u` and
`%%`. The compiler emits only the required paths. It preserves argument
evaluation, the returned character count and CP/M newline translation
through the existing `__conout` routine. An escaped address, an unknown
format, a width or precision, an explicit format option or a call such
as `sprintf` keeps the general engine.

Of 138 correct programs per preset, 78 used the compact formatter, 20
kept the general dispatch table and 40 needed neither. Among the 78,
the geometric mean reductions were 20.04% in speed cycles and 54.05% in
size bytes. The previous integer formatter linked 814 bytes of core
code, 60 bytes of data, 478 bytes of handlers and helpers, and a 31-byte
dispatch table. That totals **1,383 bytes**. The compact routine used
**70 to 160 bytes**, with no new writable data. Both versions share the
47-byte console routine and its two bytes of data.

| Compact routine | Programs per preset | Routine bytes |
|---|---:|---:|
| String | 11 | 70 |
| String and percent | 1 | 74 |
| String and character | 2 | 77 |
| Unsigned decimal | 6 | 117 |
| Signed decimal | 56 | 134 |
| String and signed decimal | 1 | 153 |
| String, character and signed decimal | 1 | 160 |

These are assembled bytes. For example, the signed formatter in the
`abs` size listing spans offsets `0066` through `00eb`, saving 1,249
bytes. The speed preset can have different padding before aligned tables.
The complete per-program changes appear in the [paired results](early_unix/peer_improvements.md#changed-executables).

## Verification and limits

The [original 139 inputs](early_unix.md) ran in both presets, including
those where a peer failed. The V7 `exp` driver repeated the known 2116
versus 2117 mismatch and received no timing. The 138 successful pairs
include all ties. All 119 Z80 Bench results matched the previous build,
including the 85 feature checks. Benchmark scores play no part in the
retention decision.

I also installed a wheel built from these sources under Python 3.12.16
with the published uc_core 0.5.0. It reproduced all 278 Unix binaries
byte for byte and matched the development checkout on ModbusMaster,
the 52 loop checks, both seed tests and all 119 Z80 Bench results.

The [emulator tests](../tests/test_peer_optimizations.py) cover live
stores, overlapping ranges, negative and zero counts, signed and unsigned
wrap, effects that must remain at runtime and formatter fallbacks.
Additional checks compared both presets against every 16-bit signed and
unsigned decimal value and compared 50 generated integer loops both
ways against an independent calculation.

The largest remaining speed gap on the common set is `c_exp` at about
twice the z88dk-sccz80 time. In `ffs`, SDCC keeps a 32-bit shift operand
and a counter in registers. uc80 still reloads the value through IX.
These are candidates for separate measurements.

## Reproduction

Use the [test environment](early_unix.md#test-every-program). The
comparison uses Python 3.15.3, um80 0.4.4, upeepz80 0.2.8, uplox 3.3.2
and z88dk-ticks 2.5. The starting compiler was uc80 `5a0f76c`, which
gave the same 278 Unix binaries as 0.10.4. The archived peer revisions
keep that comparison reproducible.

```sh
python3 bench/retention_report.py --saved --check loop-eval byte-transfer small-printf
python3 bench/retention.py on loop-eval byte-transfer small-printf
python3 bench/retention_report.py --check loop-eval byte-transfer small-printf
python3 bench/check_loop_eval.py
```

The first command checks the [864 saved builds](../bench/results/peer_improvements.csv.gz)
offline. The next two repeat the paired measurements. The fourth checks
both seed sources. With the [peer toolchains](early_unix.md) available,
add `--peers` to the fourth command and run the following to repeat the
assembly spot checks.

```sh
python3 bench/early.py -c llvm-z80 -c sdcc -o bench/_work/early/peer-check.csv \
  rand cat rev look colcrt ffs bcmp memcmp bcd memcpy qsort memset what ls-mode
```

To recheck the best peer for each gap in 0.10.4, compare the following
CSVs with the matching compiler, mode and program in
[`early_unix.csv`](../bench/results/early_unix.csv).

```sh
out=bench/_work/early
python3 bench/early.py -m speed -c llvm-z80 -o "$out/peer-llvm-speed.csv" \
  bcd cat colcrt getenv gets icvt make-suffix memset mktemp number rand refer-shell s_cat strtok tr what
python3 bench/early.py -m speed -c sdcc -o "$out/peer-sdcc-speed.csv" \
  b_char basename bcmp ffs fputs ls-mode memccpy memcpy qsort s_copy soelim swab
python3 bench/early.py -m speed -c z88dk-80cc -o "$out/peer-80cc.csv" asin pow sinh tanh
python3 bench/early.py -m speed -c z88dk-sccz80 -o "$out/peer-sccz80.csv" c_exp d_lg10
python3 bench/early.py -m speed -c z88dk-zsdcc -o "$out/peer-zsdcc.csv" memchr
python3 bench/early.py -m size -c llvm-z80 -o "$out/peer-llvm-size.csv" \
  bcd cat fold getenv printenv puts qsort rev split strtok what
python3 bench/early.py -m size -c sdcc -o "$out/peer-sdcc-size.csv" basename ls-mode number
```
