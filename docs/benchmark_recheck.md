# Should we ask Z80 Bench to lift the warning on uc80 0.10.6?

18 December 2026 · [Report under review](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7793198589) · [Compiler](https://github.com/avwohl/uc80/tree/4f16ec706fd0bc927b2649899af88d0441bdcf4b) · [Retention policy](optimization_policy.md)

> This report covers the published compiler. See the [subsequent preset
> cleanup](preset_retention.md) for the changes and new measurements.

**I would hold off.** The three [previously flagged rules](benchmark_behavior.md)
for CRC streams, AES and stores are off in both published presets. Most
of the reported gaps have narrowed. Two other equivalent rewrites still
cost **3.93× on CRC8** and **1.30× on ZX0**. The copy optimization also
helps real code, but the evidence falls short of our specialized rule.
Our [1% calculation](retention_0106.md) is correct, but we have kept
several rules that miss it on the expanded suite.

I found no dispatch on Z80 Bench names, source files, timing labels, test
inputs or expected answers in the decisions reviewed. The concern that
remains is how much performance depends on a particular spelling. Beating
other compilers on whole programs cannot settle that question.

## Which code ran?

The [comment](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7793198589)
names [9e35148](https://github.com/avwohl/uc80/tree/9e35148785f475d0189ff65d0c76cf8fbaab0361).
Its compiler tree matches v0.10.5 exactly. The release at the time of
the comment was 0.10.4. The [December 18 leaderboard data](https://github.com/zlfn/z80-bench/blob/624abda2fd180a299ab8acda8d55fc4d92aeaa5c/runs/2026-12-18.json)
already use **0.10.6**. The [warning](https://github.com/zlfn/z80-bench/blob/3307ac3f684cab16cdff97120696186a9b5926d9/compilers-info.toml#L122-L133)
is a setting that starts at 0.9.0. A successful run does not clear it.

The [side-by-side replay](../bench/results/z80_replay.csv) uses the [same upstream harness](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
and presets with the reported source and the published 0.10.6 wheel.
Both used uc_core 0.5.0, upeepz80 0.2.8, um80 0.4.4, the same libraries
and ticks `c16b712`. I checked the loaded paths because local installation
metadata still said 0.9.1. All top-level compiler Python files in the
wheel matched the 0.10.6 checkout. The runtime library tree did not
change between these source revisions. The local uc_core loop analysis
is identical to the wheel's fallback module. The only Python differences
in upeepz80 were two docstrings.

* All 34 workload rows from `9e35148` matched the [December 17 run](https://github.com/zlfn/z80-bench/blob/624abda2fd180a299ab8acda8d55fc4d92aeaa5c/runs/2026-12-17.json)
  of 0.10.4. All 84 automated C probes passed, with 11 differences in probe measurements.
* All 118 rows from 0.10.6 matched December 18 exactly. The separate
  repository snapshot still has 85 probes.
* For the 13 core speed workloads, the geometric mean of uc80 cycles
  divided by the published SDCC 4.6.0 cycles rose from **0.329 to 0.428**.
  The SDCC counts were identical on the two days. Setting aside the
  three CRCs, AES and both sieves gives **0.433 on both days** for the
  remaining seven. This is a sensitivity check. All 13 belong in the score.
  The comment reports 0.327 on its own setup. Its exact AES split, full
  rewrite set, 22 additional programs and 800 random inputs were not
  attached, so those experiments could not be replicated exactly.

## Changes to equivalent source

The [201 executions](../bench/results/z80_defaults.csv) use the upstream
timing markers. Every case matched its native result and the original
result. Renaming alone preserved all tested binaries. Each ratio divides
the rewritten cycle count by the original on **the same compiler**.
The size runs in the CSV record total image bytes before harness subtraction.

| Speed workload and edit | 9e35148 original → edit | Ratio | 0.10.6 original → edit | Ratio |
|---|---:|---:|---:|---:|
| CRC8, unsigned `len-- > 0` | 237,863 → 794,858 | 3.342× | 770,276 → 794,858 | 1.032× |
| CRC8, invert test and exchange branches | 237,863 → 770,276 | 3.238× | 770,276 → 770,276 | 1.000× |
| CRC8, count down from eight | 237,863 → 757,988 | 3.187× | 770,276 → 757,988 | 0.984× |
| CRC8, save high bit before shifting | 237,863 → 3,026,384 | 12.723× | 770,276 → 3,026,384 | 3.929× |
| CRC16, exchange branches | 536,867 → 1,155,313 | 2.152× | 1,155,313 → 1,155,313 | 1.000× |
| CRC32, exchange branches | 864,677 → 2,171,239 | 2.511× | 2,171,239 → 2,171,239 | 1.000× |
| AES-256, split `xtime` into two byte temporaries | 24,385,474 → 34,875,118 | 1.430× | 33,224,430 → 34,875,118 | 1.050× |
| Sieve, store through a pointer | 1,528,587 → 1,913,590 | 1.252× | 1,969,861 → 1,969,861 | 1.000× |
| Sieve, stop at `i != size` | 1,528,587 → 1,991,417 | 1.303× | 1,969,861 → 2,047,688 | 1.040× |
| ZX0, unsigned `length-- > 0` in the back-reference copy | 1,643,830 → 2,144,206 | 1.304× | 1,643,830 → 2,144,206 | 1.304× |
| ZX0, separate the pointer increments | 1,643,830 → 2,144,206 | 1.304× | 1,643,830 → 2,144,206 | 1.304× |

Most gaps shrank because the original slowed down. The [driver](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/main.py#L1433-L1440)
makes the outer CRC stream, conditional byte XOR and indexed stores
opt-in. [All three switches](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/main.py#L2158-L2160)
default to false. The dispatch checks matter here.

* The [outer CRC matcher](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/byte_loops.py#L156-L205) expects
  a post-decrement, an XOR from an advancing byte pointer and an
  eight-step inner loop. A comparison at the root of the condition
  fails the first test. [The caller](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L11607-L11614)
  checks the stream flag before trying it.
* [Byte reduction](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L20981-L21017) accepts either
  operand order and any byte multiplier. It still wants two shifts
  of the same unsigned identifier and an explicit low-bit mask inside
  one expression. The [call site](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L21069-L21078)
  now checks the XOR flag.
* The [store rule](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/byte_loops.py#L344-L376) requires a
  less-than test and a constant store to a subscript of a global byte
  array. That excludes the pointer form and the inequality test. The
  [caller](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L11704-L11721) checks the stores flag.

The contents of `byte_loops.py` are identical in 0.10.4, 0.10.5 and
0.10.6. The [earlier variant tool](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/bench/check_z80_variants.py#L100)
explicitly enables all three options. That measures the experimental code.
Of the [four original concerns](early_unix/review.md#separate-z80-bench-diagnostic),
stream CRC and indexed stores are now off. Both ZX0 copy paths remain
active. The AES decision was a separate concern.

### CRC8 still depends on the temporary

The speed preset uses [integer loop analysis](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/ir_loops.py#L269-L297)
before an older [counted fallback](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/byte_loops.py#L830-L855).
The analysis [proves the bit recurrence](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/_loop_ir.py#L53-L129).
It also helped independent Sensirion, Betaflight and Teensy extracts
by 45.7%, 46.5% and 94.3% in fresh runs. The STM32 example repeats
the Betaflight recurrence and earns no extra vote.

The following equivalent body preserves the outgoing bit and truncates
the shifted value to a byte before applying the feedback.

```c
uint8_t high = crc & 0x80;
crc <<= 1;
if (high) crc ^= 0x1D;
```

The [temporary restriction](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/ir_loops.py#L170-L180) admits a
mask of 1. The mask here is 128. This form lost the table lookup and
the speed image shrank from 770 to 291 bytes. It also failed to
match the one-statement fallback. Turning off just the loop analysis
left the original at 770,276 cycles because the fallback covered it.
The swapped form then took 2,633,902 cycles. Turning off the counted
or unrolled fallback separately changed none of the 17 CRC speed
binaries. These controls distinguish overlapping implementations.
Only the loop analysis has the three independent examples above.

### What the two ZX0 rules recognize

[Forward copy](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/byte_loops.py#L650-L712) takes a single
assignment between post-incremented byte pointers under a bare unsigned
post-decrement. It emits a guarded Z80 `LDIR`, which preserves forward
overlap. Size mode also requires an immediate return of the advanced
destination. The [second rule](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/byte_loops.py#L715-L759)
expects the source to be a byte-returning call without arguments.

Bypassing only the first rule gave exactly the same binary as adding
`> 0` to the unsigned countdown, in both presets. The speed cost was
500,376 cycles. The size image grew from 2,119 to 2,135 bytes. Disabling
only the reader rule cost just 373 speed cycles and saved one byte in
the speed build. The [separate transfer pass](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/byte_transfer.py)
handles other counting forms. Its independent evidence cannot qualify
either ZX0 rule.

I tested [five external copy implementations and two rewrites](../bench/results/copy_inputs.csv)
to check whether the first rule helps ordinary code. Each build used
four runtime lengths, including zero. All 112 runs returned the expected
destination and matched all 512 output bytes against native execution.
At 511 bytes the speed results were as follows.

| Source | Cycles off → on | Speed image bytes off → on |
|---|---:|---:|
| [Linux generic memcpy](https://github.com/torvalds/linux/blob/93204efc930bd7e1d6c4ac323e77b7d1bd856023/lib/string.c#L603-L611) | 1,046,160 → 556,344 | 308 → 325 |
| [newlib small memcpy](https://github.com/mirror/newlib-cygwin/blob/1b7c72fdcc4bde7520407d2d3364146f04fb8312/newlib/libc/string/memcpy.c) | 1,046,328 → 556,728 | 310 → 334 |
| [musl portable fallback](https://github.com/ifduyue/musl/blob/7813e9119eb5fe681b6750b8a033a0490bca0941/src/string/memcpy.c) | 1,004,920 → 1,004,920 | 318 → 318 |
| [FreeBSD MEMCOPY path](https://github.com/freebsd/freebsd-src/blob/a0acda9d27e231f7951a685ade8229f55ae58166/lib/libc/string/bcopy.c) | 965,904 → 965,904 | 808 → 808 |
| [glibc generic byte macro](https://github.com/bminor/glibc/blob/04e750e75b73957cf1c791535a3f4319534a52fc/sysdeps/generic/memcopy.h#L75-L87) | 1,492,576 → 1,492,576 | 390 → 390 |

The two wins share the same basic loop. Each saved about 13% at 73 bytes,
35% at 292 and 47% at 511. At zero the extra checks cost less than 0.1%.
Changing only the Linux countdown to `count-- > 0` lost the whole gain.
Separate increments took 1,111,568 cycles with either build. Neither
rewrite earns another vote. No size image changed when toggling the
rule. This is a useful operation with narrow coverage. These tests
cannot supply three independent qualifying programs.

### A second sensitivity in the bit reader

The [guard layout pass](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L8359-L8393) moves an
initial early return behind the main path. In a special case immediately
before the final return it assumes that `if (!x)` is cold. It duplicates
the return so that the common path can fall straight through. This
assumption fits [ZX0's bit reader](https://github.com/zlfn/z80-bench/blob/3307ac3f684cab16cdff97120696186a9b5926d9/benchmarks/zx0/main.c#L19-L33).
It also makes `!mask` and `mask == 0` generate different machine code.

I ran [63 speed checks](../bench/results/z80_branches.csv). Disabling
the entire pass cost 50,915 cycles on ZX0. Disabling just the return
duplication cost 28,365 cycles and saved nine bytes. With the shipping
wheel, either `mask == 0` or `0 == mask` produced the very same binary
as disabling just the duplication on the original. Changing `if (reuse)`
to `if (reuse != 0)` had no effect. Neither control changed any of the
other 16 Z80 workload binaries. The two controls overlap, so their
costs cannot be added.

### Two more narrow return expressions

I ran [14 further speed checks](../bench/results/z80_returns.csv).
Each matched the original native answer. Neither control below changed
any of the 500 scored binaries.

* The [sprite getter](https://github.com/zlfn/z80-bench/blob/3307ac3f684cab16cdff97120696186a9b5926d9/vendor/stdcbench/c90base-isort.c#L23-L28)
  in StdCBench subtracts 256 above a cutoff and otherwise returns the
  unsigned byte. [The rule](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L8308-L8357) accepts
  different thresholds and variables. It requires the byte on the left
  and a conditional return before the ordinary return. Rewriting
  `sprite->y > 255 - 32` as `sprite->y >= 224` preserved the binary.
  Reversing the operands to `255 - 32 < sprite->y` changed the timing
  from 40,444,958 to 41,415,568 cycles (+2.40%) and produced exactly
  the rule-off binary. Exchanging the return paths with a `<=` test
  took 41,160,403 cycles on either build.
* The [mask return](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L11567-L11586) uses the
  zero flag after a byte AND. It expects a comparison with zero and
  two nonconstant operands. In ZX0, `0 != (bits & mask)` preserved the
  original binary, while `!!(bits & mask)` took 1,754,550 cycles
  (+6.74%). Bypassing the rule cost only 36,842 of the 110,720 extra
  cycles on the original. The double negation took the same time
  with and without the rule. This edit also changes other generated
  code.

### What else affected Z80 Bench?

I checked [all 33 listed specialized controls](../bench/results/z80_specialized.csv.gz)
across the 17 workloads using their listed presets, including
`scan-loops` and two no-op checks for disabled rules. There were
34 enabled baselines and 629 controlled builds. Each row names the
one disabled control. This search is limited to the decisions in
[the inventory](../bench/retention.py) plus the search pass. It does
not test every compiler path or combinations of controls.

All 663 builds produced the expected result. Ten of the 33 controls
changed at least one executable, for 20 changed binaries in total.
I checked each of those ten separately across the 500 programs. None
of these Z80 measurements enters a retention score.

Besides the four source-level copy and return decisions above,
[byte-width bitwise operations](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L13232-L13268)
helped CoreMark, puff and ZX0 in both presets. The largest speed gain
was 10.18% on ZX0. A zero-extended byte lets the compiler compute the
low byte of an OR or XOR while leaving the other operand's high byte
alone. [Comparison with a float constant](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L14222)
saved 0.85% on linsolve and 2.17% on Mandelbrot.

Three substantial arithmetic gains merit separate treatment. These
controls select operations on values or types. I found no dependency
on the identity or fixed data of these programs.

* [Widening multiplication](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L13499-L13537)
  selects a 16-by-16 product for a 32-bit result when the operands
  have compatible widths and signedness. CoreMark used 9.15% fewer
  cycles. This works on either signed or unsigned pairs.
* [Floating-point square](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L14141-L14148) calls
  a specialized routine when both operands are the same nonvolatile
  identifier. Mandelbrot used 17.20% fewer cycles and 256 more bytes.
* [Paired division](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/divmod_pair.py#L435-L475) shares a
  quotient and remainder in adjacent assignments when both have the
  same safe operands. On pi64 it saved 19.62%. Bypassing only
  `_wide_pairs` produced the same pi64 binary as the broader
  `wide-divmod` control. The broader switch also affects narrow
  arithmetic, so I gave it no separate vote.

The other copy change was [unrolling constant-size block transfers](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/peep_flow.py#L1909-L1934).
It works on a constant BC load and a Z80 `LDIR`, regardless of the
C source shape. It affected AES, Dhrystone, fact64 and pi64. Its
largest cycle benefit here was 1.62% on Dhrystone. It is distinct
from the source-level ZX0 loop recognizers.

## What the fixed inputs demonstrate

The [direct-call interpreter](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/call_eval.py#L161-L245)
evaluates calls using literal arguments, fully known initial locals and
read-only array contents. It checks the function body, conversions and
parameter types with a bounded evaluation budget. It declines unknown
reads, volatile inputs and recursive calls. It uses identifiers to
resolve definitions and shadowing. I found no lookup by fixture or
answer. Z80 Bench [supplies a custom startup](https://github.com/zlfn/z80-bench/blob/3307ac3f684cab16cdff97120696186a9b5926d9/bench.py#L396-L419),
which excludes both evaluators in these runs.

All 20 affected programs in both presets are [TheAlgorithms/C
drivers](../bench/modern/algo.py) with fixed inputs. That concentration
is real. The geometric mean fell by 4.350% for speed and 2.122%
for size across all 500 pairs. Replacing the two largest gains with ties still yields
**3.434% fewer speed cycles and 1.680% fewer size bytes**.
Removing the benefit on that entire family would leave zero savings.

I changed the constants on all 20, required different native answers,
then used `getchar()` to select the old and new inputs in one binary.
All [240 runs](../bench/results/call_inputs_0106.csv) matched native
output. With changed constants all 20 benefited again (65.58% speed
and 41.53% size savings within that group). With runtime selection
all 40 on/off pairs were byte-identical. The [independent extracts](../bench/check_call_eval.py)
also showed the distinction. For example, fixed FFmpeg `av_clip_c`
went from 509 to 435 cycles, while volatile input took 595 on both
builds. Compile-time evaluation is useful for constants. Its score
gives no estimate of throughput on unknown data.

Shared output code matters too. All 275 [byte extraction](byte_extract.md)
changes are in programs using a common formatter. The 310 programs
changed by [literal output](address_optimization.md) share a line
ending. The latter still met the rule at 1.141% in speed and 5.547%
in size. These results characterize the supplied drivers.
A whole-program peer win rate includes that code and the linked
libraries. It cannot discriminate between a faster kernel and cheaper
printing. I would publish results with runtime inputs and timings
around the kernel alongside the full-program results.

As a separate check, I matched source hashes against the [archived
five peers](corpus_peers.md), using the best correct competitor per
program. The cited 80.9% was 395/488 on the earlier revision. On
0.10.6 the speed counts were 398/488 with call evaluation and
391/488 without it. Dropping the 20 fixed-input cases leaves **378/468
(80.8%)** either way. Size wins went from 431 to 418 of 488 with
one tie in each case. Excluding the 20 leaves 411/468 with one tie.
The peers were not rebuilt. The 12 programs without a correct peer
still entered the 500-program retention calculation.

## Before asking for removal

The maintainer [asked for both transfer to other programs and robustness
to similar code](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7721094722).
Our internal thresholds address only part of that standard. The
[updated retention review](retention_0106.md) found both a control
that disables two decisions and multiple enabled rules below their
own thresholds. A numerical pass does not excuse a benchmark shortcut.
A shortfall alone does not prove one either.

1. Keep the three opt-ins out of the published presets. Disable the
   two unsupported copy rules or justify each independently. A useful
   general copy analysis would reason about counter width, exit state,
   byte order, overlap, aliases and volatile accesses. Test alternative
   forms as well as cases where the loop must remain intact.
2. Preserve the CRC proof and check the actual range of a saved
   temporary. The low-bit restriction has a safety rationale. A
   replacement should establish exactly which bits survive promotion
   and assignment. Test different widths, directions and polynomials
   on sources withheld from development.
3. Separate the evaluator switches, enforce a per-decision verdict on
   the current suite, and disable or requalify existing misses. Recheck
   after changing defaults because the fallback paths interact.
4. Give the maintainer the release, flags, raw results and remaining
   exceptions. Invite a blind rerun on the unpublished rewrites and
   independent inputs before seeking removal. The [maintainer makes
   the decision](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7777225835).

## Reproducing the benchmark experiments

* For the release comparison, use Z80 Bench `3307ac3` and ticks
  `c16b712`. Run [the harness](../bench/check_z80_bench.py) with
  `--source latest` if it still resolves to that tree. To replay the
  old source, export `git archive 9e35148 src/uc80` to a temporary
  directory and use its `src` as `PYTHONPATH`. Keep `UC80_LIB_DIR`
  fixed to the installed 0.10.6 library and verify `uc80.__file__`.
  For the 0.10.6 wheel remove the source override. The wheel's
  metadata reports its installed version in either case.
* For the variants use [the spelling generator](../bench/check_z80_variants.py)
  and the upstream host and Z80 runners. Pass just `--opt-code-speed`
  or `--opt-code-size` to the compiler. Omit the generator's experimental
  `ENABLE` list. The 50 corresponding runs at `9e35148` matched the
  earlier [0.10.5 enabled records](../bench/results/z80_variants.csv)
  including binary hashes. Add the CRC8 body above and a countdown
  from eight to zero. For ZX0, rename the copy function, reader, length
  and pointers together. Then edit each [copy loop](https://github.com/zlfn/z80-bench/blob/3307ac3f684cab16cdff97120696186a9b5926d9/benchmarks/zx0/main.c#L46-L67)
  separately, first comparing the old count with zero, then moving
  increments after the store. In the CSV a compiler value other than
  a revision names the one disabled [control](../bench/retention.py)
  on 0.10.6.
* For the copy checks the library entry point was renamed `copy_bytes`.
  Use the portable bodies linked above with standard type headers and
  without target-specific declarations. Select newlib's
  `PREFER_SIZE_OVER_SPEED`, musl's non-GNU branch and FreeBSD's
  `MEMCOPY`. The glibc case exercises only `BYTE_COPY_FWD` using
  unsigned long addresses. The caller reads one character, subtracts
  'A' and multiplies by 73. It fills 512 input bytes with repeated A–Z,
  copies the selected length eight times with initial byte 'a' through
  'h', checks the return pointer each time, then prints the destination
  with dots for untouched bytes and a final newline. A, B, E and H
  select lengths 0, 73, 292 and 511.
* For the return duplication control replace only
  `and self._op_of(refill.condition) == "!"` with `and False` in the
  private `codegen.py`. Run the speed harness on all workloads and
  the three condition edits above plus `if (mask) {} else` in place of
  `if (!mask)`. For the wider diagnostic use the same harness on all
  unmodified workloads, with one specialized control disabled at a
  time in its listed presets. For `scan-loops` use `--no-scan-loops`.
* For the call input diagnostic run `python3 bench/check_call_inputs.py`.
  Use both original and changed inputs with the same runtime binary.
  These trials and all external copy cases are separate from the 500.

See the [paired measurements and project checks](retention_0106.md) for
the 500-program comparison, compiler controls and offline verification.
