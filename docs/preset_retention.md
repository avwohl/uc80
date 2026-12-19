# Preset cleanup after 0.10.6

**Update for the expanded suite.** The [1,000-program review](retention_1000.md)
makes byte extraction opt-in and keeps short literal output replacement
in size mode only. The results below describe the earlier 500-program study.

18 December 2026 · [Policy](optimization_policy.md) · [Published compiler audit](retention_0106.md) · [Z80 Bench review](benchmark_recheck.md)

The [0.10.6 review](retention_0106.md) found five general optimizations
below the 1% cutoff. Both presets now leave all five out. Standalone
loop evaluation, whole-loop register allocation and common argument
substitution remain available for experiments. Early-return rearrangement
and the register-pair rewrites have been removed.

This review covers the controls in the [historical audit](early_unix/retention.md),
its [first](early_unix/peer_improvements.md) and [second](early_unix/peer_passes.md)
follow-ups and the newer preset decisions in the [control list](../bench/retention.py).
It does not certify every transformation in uc80, the shared front end,
the assembler or the external peephole optimizer. A performance measurement
cannot rule out a benchmark-specific shortcut.

**All 15 general comparisons cleared 1% on the relevant metric.** Three
specialized passes cleared 5% on each of three reviewed independent
programs. Retaining those specialized passes uses the separate rule in
[AGENTS.md](../AGENTS.md). Their full-corpus speed savings are all
under 1%. The [Z80 Bench diagnostics](#what-changed-on-z80-bench) still
show a 3.98-fold CRC8 sensitivity. Both presets cost more on their
primary metric than the release.

## What left the presets

| Scope | Controls | Decision and evidence |
|---|---|---|
| General | `loop-eval`, `known-args`, `resident-loops` | [Below 1% on 500](retention_0106.md). Require an explicit [experimental option](optimization_switches.md#opt-in-experiments). |
| General | `early-return`, `fast-pairs` | [Below 1% on 500](retention_0106.md). Remove the refill exception with the return pass. Keep the retired register code under bench for liveness tests. |
| Specialized | `byte-copy`, `reader-copy`, `crc-counted`, `crc-unrolled`, `adjusted-return`, `mask-return` | [No scored binary changed](retention_0106.md). Delete the source recognizers and check equivalent spellings on the new defaults. |
| Specialized | `wide-divmod`, `widen-word`, `float-square`, `float-compare` | Retire the wider pairing path, including the separately measured 64-bit rule. The other rules each had at most one qualifying case. |
| Specialized | `unroll-copy`, `narrow-bitwise` | Retire even where the count reached three. The [audit](retention_0106.md) did not establish independence. |
| Specialized | `crc-stream`, `byte-stores`, `byte-shift-xor` | Already [opt-in](benchmark_behavior.md) in 0.10.6. Leave all three off. |
| General | `speed-unroll`, `loop-parameters`, `tail-calls`, `rotate-speed`, `stack-copies`, `literal-division` | Retire speed-specific expansions and the floating literal fold. The ordinary loop unroller and loop rotation remain. |
| General | `outline-tails`, `avoid-inline`, `avoid-rotation`, `size-helpers` | Remove tail sharing and automatic restrictions on inlining and rotation. Require an explicit `--size-helpers` for the shared helpers. |
| General | `fast-startup`, `small-startup` | Use one small embedded startup for all presets. The large push fill requires `--fast-bss-clear`. Separate links keep their startup object. |
| General | `fast-div16`, `fast-mul64`, `fast-fsub`, `fast-unpack`, `compact-mul32`, `compact-mul64`, `compact-div32`, `compact-sdivmod32`, `compact-div64`, `compact-fcmp` | Retire the alternate runtime selections. Also drop the small-multiplier and unsigned-byte conversion shortcuts, which lacked individual qualifying evidence. |
| Specialized | `byte-range`, `stride`, `indexed-move`, `difference`, `equal-prefix`, `word-fields`, `unsigned-updates`, `loop-registers`, `leaf`, `count`, `reuse-address`, `word-mutators`, `carry-pointer`, `float-unit`, `mul-pages`, `bit-field` | Remove the preset paths. Some stand-alone analyses live under [experiments](../bench/experiments/) for their original tests. |

For older entries without a 500-pair result, the [original per-rule
measurements](early_unix/retention.md) missed the cutoff or lacked reviewed
independent examples. Disabling those choices is conservative. It does
not establish how each would perform on the larger collection. We did
retest compact floating-point multiplication because the original result
was close and the expanded collection has many more floating-point users.

## What the first cleanup measured

`python3 bench/check_presets.py --check` rebuilds a common enabled baseline
and one disabled version per applicable control. The [runner](../bench/check_presets.py)
uses private copies of the compiler with the same library tree. It rejects
missing or duplicate rows, changed source or output hashes, unexpected
failures and any rule without the required evidence. The [offline tests](../tests/test_expansion.py) validate these
[recorded rows](../bench/results/preset_retention.csv.gz) separately from the current suite. The old `retention.py` study covers only the historical inputs.

For each preset, the [501 inputs and exclusions](corpus.md)
leave 500 correct pairs. V7 `exp` prints 2116 where the reference has
2117. Both arms must match the known output exactly to exclude it.
The five supplemental applications run in every applicable arm but
stay outside the geometric means. Wins and losses use cycles for speed
and image bytes for size. The exact product test includes all ties and
losses. Positive percentages are savings. The final column before the
decision counts reviewed independent programs for specialized rules.

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | Reviewed ≥5% | Decision |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| outline-blocks | size | 500 | 428 | 1 | -4.319% | 3.441% | — | Meets |
| compact-fmul | size | 500 | 136 | 0 | -15.202% | 1.823% | — | Meets |
| fast-fadd | speed | 500 | 140 | 0 | 7.552% | -2.132% | — | Meets |
| fast-fdiv | speed | 500 | 68 | 0 | 1.265% | -0.019% | — | Meets |
| int-to-float | speed | 500 | 64 | 2 | 2.941% | 0.294% | — | Meets |
| fast-fmul | speed | 500 | 136 | 0 | 10.807% | -17.481% | — | Meets |
| native-math | speed | 500 | 39 | 0 | 3.211% | -1.315% | — | Meets |
| small-printf | speed | 500 | 124 | 0 | 3.889% | 14.829% | — | Meets |
| small-printf | size | 500 | 124 | 0 | 3.140% | 16.041% | — | Meets |
| call-eval | speed | 500 | 20 | 0 | 4.477% | 2.246% | — | Meets |
| call-eval | size | 500 | 20 | 0 | 4.369% | 2.291% | — | Meets |
| literal-output | speed | 500 | 310 | 0 | 1.127% | 4.945% | — | Meets |
| literal-output | size | 500 | 309 | 0 | 0.970% | 5.465% | — | Meets |
| byte-extract | speed | 500 | 275 | 0 | 1.921% | 1.321% | — | Meets |
| byte-extract | size | 500 | 275 | 0 | 0.631% | 1.739% | — | Meets |
| byte-transfer | speed | 500 | 6 | 0 | 0.500% | -0.031% | 3 | Meets |
| scan-loops | speed | 500 | 4 | 0 | 0.331% | -0.055% | 3 | Meets |
| loop-ir | speed | 500 | 0 | 0 | 0.000% | 0.000% | 3 | Meets |

### Verification details

The archive uses the enabled results from the ordinary
`python3 bench/corpus.py --check` run. All 1,002 records matched the
separate enabled builds in every field. To accelerate the disabled
builds I ran the compiler, assembler and linker entry points in worker
processes dedicated to each control. Each input was compiled, linked and
executed. When the assembly was byte-identical to an already assembled
version of the same input I reused its relocatable object. The public
runner can reproduce the comparison using separate command invocations
without this cache. I compared each private Python module against the
final source plus just the declared edit.

Every [changed-input check](../bench/results/preset_call_inputs.csv)
matched native execution. The 20 changed programs for direct call
evaluation were the same in both presets. A second fixed input gave
a different correct result and still saved cycles in all 20. For runtime
inputs A and B the same binary produced different correct answers.
Disabling direct call evaluation made no change to these runtime binaries.
The [240 runs](../bench/check_call_inputs.py) test whether the optimization
depends on the original input data. They are outside the score.
The [external call checks](../bench/check_call_eval.py) added 152 CP/M
builds. The [byte extraction check](../bench/check_byte_extract.py) added
36 runs. The [literal output check](../bench/check_literal_output.py)
used four unedited programs. The byte extraction result still benefits
from a common output helper across 275 programs, an important limit on
how broadly to interpret the measured gain.

The smallest passing general result is 1.127% in speed mode for literal
output. In size mode the same optimization saves 5.465% in bytes. Its
0.970% cycle saving has no vote there. Sharing repeated blocks saves
3.441% in image bytes but costs 4.319% in cycles on average. It adds
three bytes to `b_char` (268 to 271). That loss is included.

## Cost relative to the release

These are *combined* changes from the [0.10.6 enabled rows](../bench/results/byte_extract.csv.gz)
to the new defaults on the same 500 correct pairs. No eligibility
decision uses this comparison. Each change is a geometric mean of
new divided by old, minus one. Negative values mean less time or space.

| Preset | Cycles | Image bytes | Changed binaries | Primary wins / ties / losses |
|---|---:|---:|---:|---:|
| Speed | +4.153% | −0.758% | 423 | 34 / 88 / 378 |
| Size | −3.079% | +2.400% | 324 | 25 / 178 / 297 |

The largest speed regressions were `rand` (2,665 to 274,381 cycles),
`bcmp` (37,562 to 98,090) and `memcmp` (42,082 to 104,030).
The [standalone loop check](../bench/check_loop_eval.py) reproduces
the `rand` gain only with the fixed seed and `--loop-eval`. The volatile
seed takes 274,387 cycles in both builds. The separate direct call
evaluator remains enabled with `--no-loop-eval`. The largest proportional
size regressions were `algo-367` (347 to 600 bytes), `qsort` (844 to
1,331) and `icvt` (631 to 954).

## Independent examples

| Control | Program | Cycles on / off | Image bytes on / off |
|---|---|---:|---:|
| Byte transfer | BSD `memcpy` | 35,190 / 53,722 | 314 / 306 |
| Byte transfer | `s_cat` | 91,106 / 106,591 | 578 / 586 |
| Byte transfer | `colcrt` | 737,751 / 3,044,445 | 1,601 / 1,587 |
| Byte search | V7 `index` | 19,587 / 25,867 | 349 / 340 |
| Byte search | BSD `memchr` | 20,457 / 63,157 | 409 / 384 |
| Byte search | musl `memrchr` | 7,694 / 9,473 | 348 / 316 |
| CRC analysis | Sensirion | 191,562 / 352,758 | 2,114 / 1,597 |
| CRC analysis | Betaflight | 159,637 / 298,389 | 2,114 / 1,582 |
| CRC analysis | Teensy | 143,132 / 2,507,588 | 3,651 / 2,593 |

The [transfer](peer_improvements.md), [search](corpus_trials.md)
and [CRC](loop_ir.md) reviews document the source and independence
of these programs. The transfer uses a pre-decrement count and preserves
the end state. It does not implement the removed post-decrement ZX0
recognizers. We counted only one related BSD copy, one implementation of
the reverse search and one of the two implementations sharing the
Betaflight recurrence. The [reviewed list](../bench/retention_report.py)
is fixed independently of the measured percentage. The CRC examples are
supplemental. They add no weight to the general-purpose means.

## Runtime tradeoffs

The [old size study](early_unix/multiply.md) found a 0.942% saving on
138 programs. On the expanded collection **compact multiplication
qualifies at 1.823%**. Both product choices affect 136 correct programs
with `__fmul`. Among those 136, compact multiplication saves 6.54% in
image bytes and costs 68.25% in cycles. The routine saves 48 bytes.
Omitting `__mul16_32` saves another 49 and omitting `__mul8x16` saves
78 more when no other code needs them. A total of 133 images saved 175
bytes, one saved 97 and two saved 48.

The speed product, including its unpacking and rounding code, saves
34.33% in cycles among those 136 programs. Its image cost is 80.81%
in that group. The 2,048 bytes of quarter-square tables, their
alignment and the code change add 2,522 to 2,804 bytes per affected
image after helper removal. For example, in `sin` the code span from
`__fmul` to the next public routine grows from 465 to 1,093 bytes.
This is why the speed and size presets have separate controls.

For the remaining binary32 routines I checked link maps, including users
of the ordinary library whose binaries did not change. The means below
are for the linked group only. The final column measures to the next
public symbol in `atof`.

| Runtime operation | Linked | Changed | Cycles saved | Image saved | Routine bytes off → on |
|---|---:|---:|---:|---:|---:|
| Addition | 148 | 140 | 23.30% | −7.39% | 528 → 878 |
| Division | 81 | 71 | 7.56% | −0.12% | 466 → 469 |
| Integer conversion | 83 | 67 | 16.46% | 1.76% | 141 → 14 for the signed entry |

Addition brought in `__NEG32` (16 bytes) in 78 images and dropped
`__FPACK` (33 bytes) from 57. Division changed no helper selections.
60 of its 71 affected images stayed the same size. Integer conversion
counts the union of `__ITOF`, `__UITOF` and `__LTOF`. The 79-byte
`__PACK_UINT` appeared in 67 images, 48 dropped the 96-byte `__FNORM`
and 12 dropped `__FPACK`. The two speed losses were 27 cycles in
`ray-FloatEquals` and 54 in `ray-Vector3MoveTowards`.

The [native math routines](peer_passes.md#native-math) displaced
`__VM_RUN` in 39 of 40 users. Those 39 programs saved 34.19% of cycles
and grew by 18.24% in bytes. The smallest increase was 114 bytes in
`asin`, where 1,050 bytes replaced 180 bytes and the shared 756-byte
interpreter. The largest was 5,804 bytes in `ex-say`.

The [small formatter](peer_improvements.md#select-the-formatter-at-compile-time)
replaced `printf` in 124 of 164 users in each preset. Among those 124
programs it saved 14.78% of speed cycles and 50.59% of size bytes.
Each size image saved 1,223 to 1,313 bytes, consistent with a formatter
of 70 to 160 bytes replacing 1,383 bytes including the dispatch table
and helpers. The console output routine is shared.

## What changed on Z80 Bench

The published [overfitting warning](https://github.com/zlfn/z80-bench/blob/3307ac3f684cab16cdff97120696186a9b5926d9/compilers-info.toml#L122-L133)
applies to 0.10.6. These results describe the first changes after 0.10.6.
See the [final review](retention_1000.md) for 0.11.0.
The [earlier replay](benchmark_recheck.md) explains which versions the
maintainer and leaderboard used.

A [fresh replay](../bench/results/z80_preset_replay.csv) on the same
revision of the harness and ticks `c16b712` passed all 34 workload builds
and all 84 C probes. Against the published wheel on those 17 workloads,
the speed preset used **20.63% more cycles** and the size preset used
**14.71% more image bytes** by geometric mean. Thirteen programs got
slower and sixteen got larger. The largest speed cost was `pi64` at
2.21 times the cycles. The largest size cost was `pi32` at 73.33% more
bytes. On the 13 core workloads, the corresponding increases were 12.62%
and 11.72%. The core cycle ratio to the same SDCC 4.6.0 measurements
rose from 0.428 to 0.482. These comparisons use the time between
upstream markers. The CP/M measurements include startup and I/O.

The [default spelling probes](../bench/results/z80_preset_spellings.csv)
use the [same upstream harness](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9).
All 86 results agreed with the unmodified host program. Each row in
the table gives the fastest and slowest speed build among the original
and its equivalent spellings, in cycles. These diagnostics carry no
weight in the retention score.

| Workload | Original | Minimum | Maximum |
|---|---:|---:|---:|
| ZX0 | 2,646,746 | 2,451,481 | 2,720,624 |
| CRC8 | 770,276 | 757,988 | 3,063,253 |
| CRC16 | 1,261,814 | 1,261,814 | 1,286,396 |
| CRC32 | 2,208,108 | 2,208,108 | 2,232,690 |
| AES256 | 52,844,067 | 52,471,331 | 53,975,587 |
| Sieve | 2,006,730 | 2,006,730 | 2,088,650 |
| stdcbench | 53,152,104 | 52,896,939 | 53,152,104 |

**ZX0.** The original speed build used to take 1,643,830 cycles.
Removing the shortcuts made that case slower. The copy loop now
takes exactly the same time with `while (length--)` and
`while (length-- > 0)`. Separating the increments from the assignment
is 7.38% faster than the original. Changing the reader loop's count
test saves 334 cycles. Both `mask == 0` and `0 == mask` give the same
cycle count as `!mask`. Double negation in the return expression still
costs 2.79%.

**CRC8.** Saving the high bit to a byte before shifting is still
3.98 times as expensive as the original. With
[`--no-loop-ir`](../bench/results/z80_preset_crc8_off.csv) the original
takes 2,076,692 cycles and 277 bytes instead of 770,276 and 770.
The saved-high form is byte-for-byte unchanged at 3,063,253 cycles and
283 bytes. Even without the table there is a 47.51% gap. The
[loop translator](../src/uc80/ir_loops.py) only admits a local temporary
initialized by masking with 1, so the value survives conversion to its
declared type. The `0x80` version falls outside that restriction before
the [recurrence proof](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_ir.py) runs. A future change
would need to model the conversion and subsequent use of the value,
including negative cases. No fixture or extra spelling exception was
added.

To repeat the spelling checks use
`python3 bench/check_z80_variants.py --defaults --source latest`.
The CSV records the harness revision. The ordinary variant study
enables experimental rules explicitly. For the separate CRC8 control
use the same seven speed builds, adding only `--no-loop-ir`.

## Verification

The archive contains 10,120 builds, including the five supplemental
programs for each of 20 configurations. The [full checks](../AGENTS.md)
reported 276/278 correct Unix builds and 1,000/1,002 correct expanded
builds. Only the two known `exp` differences remained in each run.
The repository snapshot passed 34 workload builds and 85 probes.
Modbus, loop analysis, standalone evaluation, direct call evaluation
and literal output checks passed. No expected outputs were changed.

The full pytest run passed 5,137 tests. Two tests skip programs that
embed the build time. The nine warnings were eight informational
host differences and one pytest fixture deprecation. Four new offline
audit tests added while the suite was running also passed in the
focused run of 58 tests.
