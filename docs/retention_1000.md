# uc80 0.11.0 preset review on 1,000 CP/M programs

18 December 2026 · [Retention policy](optimization_policy.md) · [Program inventory and selection record](corpus.md) · [First cleanup](preset_retention.md) · [Z80 Bench versions](benchmark_recheck.md)

**Three defaults failed the expanded test.** We removed literal output
replacement from speed mode and byte extraction from both presets. With
those changes, all 12 remaining general comparisons meet 1%. The three
specialized decisions meet the [separate rule](#three-specialized-decisions).
The [sensitivity checks](#how-much-do-shared-callers-matter) show where
shared callers account for much of the result. The
[Z80 Bench replay](#checks-for-dependence-on-a-particular-input-or-spelling)
still shows a large CRC8 timing difference.

## Decisions changed by the second group

We froze 500 additional programs and their outputs before measuring
the effect of disabling optimizations. No program was replaced after we
saw the results. The [initial comparisons](../bench/results/expansion_trials.csv.gz)
use the defaults from the first cleanup with one correction for
block-local static initializers. All 1,002 original enabled records
matched the [first cleanup](../bench/results/preset_retention.csv.gz)
in every field. The new baseline therefore reproduces that study on
the original inputs before applying the cuts. Only the pooled result
decides retention. A speed decision uses cycles and a size decision uses linked image bytes.

| Group | Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | ≥1% |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Combined | literal-output | speed | 1000 | 315 | 0 | 0.569% | 2.512% | No |
| Original | literal-output | speed | 500 | 310 | 0 | 1.127% | 4.945% | Yes |
| Added | literal-output | speed | 500 | 5 | 0 | 0.008% | 0.016% | No |
| Combined | byte-extract | speed | 1000 | 275 | 0 | 0.965% | 0.663% | No |
| Original | byte-extract | speed | 500 | 275 | 0 | 1.921% | 1.321% | Yes |
| Added | byte-extract | speed | 500 | 0 | 0 | 0.000% | 0.00017% | No |
| Combined | byte-extract | size | 1000 | 276 | 0 | 0.316% | 0.873% | No |
| Original | byte-extract | size | 500 | 275 | 0 | 0.631% | 1.739% | Yes |
| Added | byte-extract | size | 500 | 1 | 0 | 0.000% | 0.00013% | No |

The speed preset now leaves short string calls in place. Byte extraction
is off in both presets. Use `--byte-extract` to experiment with it. These
are general optimizations. We kept that classification even though both
optimizations benefit strongly from common output code in the original
collection. A byte extraction improved 275 programs using one shared
helper. The only changed new input was nanoprintf. It saved four bytes
in speed mode and three in size mode with no cycle change. Replacing
literal string calls improved 310 original drivers across TheAlgorithms,
CMSIS-DSP, raymath and Embedded Artistry. Among the additions, it helped
only Rosetta's iterators and four URI programs.

## Remaining defaults

Each row disables one decision in a private copy of the revised compiler.
The [raw comparisons](../bench/results/preset_1000.csv.gz) include
all 1,001 inputs and five supplemental applications per build.
The [enabled rows](../bench/results/full_corpus.csv.gz) come from
`python3 bench/corpus.py --check`. V7 `exp` must reproduce the known
2116 instead of 2117 in both arms. Its timing is excluded. No other
failure is eligible for exclusion. Each correct program has equal
weight, including ties and losses. The symbols in the last two
columns distinguish reviewed specializations from general decisions.

The [checker](../bench/check_presets.py) tests the exact product of
integer ratios against 0.99 raised to the power of 1,000 for each
general decision. The displayed percentages are rounded. For the three
specializations the checker requires 5% savings on each of at least
three reviewed independent examples. Supplemental applications count
only for those reviews. They do not enter any geometric mean.

Run `python3 bench/check_presets.py --saved` for the tables or
`python3 bench/check_presets.py --check` for fresh comparisons.
The latter uses separate tool invocations. To speed up this study
we ran the same entry points in worker processes dedicated to one
control at a time. We reused a same-program relocatable object when
the assembly was identical byte for byte. Every case was compiled,
linked and executed. We checked each isolated compiler module against
the source tree with only the [one declared edit](../bench/retention.py).

### Combined programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved | Reviewed ≥5% | Decision |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| outline-blocks | size | 1000 | 769 | 5 | -3.168% | 2.678% | — | Meets |
| compact-fmul | size | 1000 | 229 | 0 | -9.469% | 1.123% | — | Meets |
| fast-fadd | speed | 1000 | 253 | 0 | 4.932% | -1.504% | — | Meets |
| fast-fdiv | speed | 1000 | 165 | 0 | 1.277% | -0.009% | — | Meets |
| int-to-float | speed | 1000 | 153 | 20 | 2.422% | 0.355% | — | Meets |
| fast-fmul | speed | 1000 | 228 | 0 | 6.307% | -11.496% | — | Meets |
| native-math | speed | 1000 | 49 | 0 | 2.018% | -0.855% | — | Meets |
| small-printf | speed | 1000 | 372 | 0 | 9.344% | 27.416% | — | Meets |
| small-printf | size | 1000 | 372 | 0 | 8.843% | 28.114% | — | Meets |
| call-eval | speed | 1000 | 38 | 0 | 3.999% | 1.974% | — | Meets |
| call-eval | size | 1000 | 38 | 0 | 4.223% | 2.176% | — | Meets |
| literal-output | size | 1000 | 314 | 0 | 0.479% | 2.673% | — | Meets |
| byte-transfer | speed | 1000 | 6 | 0 | 0.250% | -0.016% | 3 | Meets |
| scan-loops | speed | 1000 | 4 | 0 | 0.165% | -0.027% | 3 | Meets |
| loop-ir | speed | 1000 | 0 | 0 | 0.000% | 0.000% | 3 | Meets |

### Original programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| outline-blocks | size | 500 | 412 | 2 | -3.363% | 3.326% |
| compact-fmul | size | 500 | 136 | 0 | -15.222% | 1.794% |
| fast-fadd | speed | 500 | 140 | 0 | 7.401% | -1.997% |
| fast-fdiv | speed | 500 | 68 | 0 | 1.244% | -0.010% |
| int-to-float | speed | 500 | 64 | 2 | 2.921% | 0.254% |
| fast-fmul | speed | 500 | 136 | 0 | 10.619% | -16.989% |
| native-math | speed | 500 | 39 | 0 | 3.197% | -1.300% |
| small-printf | speed | 500 | 124 | 0 | 3.885% | 14.782% |
| small-printf | size | 500 | 124 | 0 | 3.140% | 16.041% |
| call-eval | speed | 500 | 20 | 0 | 4.018% | 1.739% |
| call-eval | size | 500 | 20 | 0 | 4.287% | 2.177% |
| literal-output | size | 500 | 309 | 0 | 0.948% | 5.259% |
| byte-transfer | speed | 500 | 6 | 0 | 0.500% | -0.031% |
| scan-loops | speed | 500 | 4 | 0 | 0.330% | -0.055% |
| loop-ir | speed | 500 | 0 | 0 | 0.000% | 0.000% |

### Added programs

| Off control | Mode | Pairs | Wins | Losses | Cycles saved | Bytes saved |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| outline-blocks | size | 500 | 357 | 3 | -2.973% | 2.025% |
| compact-fmul | size | 500 | 93 | 0 | -4.003% | 0.447% |
| fast-fadd | speed | 500 | 113 | 0 | 2.397% | -1.013% |
| fast-fdiv | speed | 500 | 97 | 0 | 1.310% | -0.007% |
| int-to-float | speed | 500 | 89 | 18 | 1.919% | 0.455% |
| fast-fmul | speed | 500 | 92 | 0 | 1.786% | -6.260% |
| native-math | speed | 500 | 10 | 0 | 0.825% | -0.412% |
| small-printf | speed | 500 | 248 | 0 | 14.494% | 38.178% |
| small-printf | size | 500 | 248 | 0 | 14.210% | 38.450% |
| call-eval | speed | 500 | 18 | 0 | 3.979% | 2.209% |
| call-eval | size | 500 | 18 | 0 | 4.159% | 2.175% |
| literal-output | size | 500 | 5 | 0 | 0.008% | 0.017% |
| byte-transfer | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| scan-loops | speed | 500 | 0 | 0 | 0.000% | 0.000% |
| loop-ir | speed | 500 | 0 | 0 | 0.000% | 0.000% |

## Cost of removing the three defaults

These figures compare the final enabled build with the first enabled
build on the same inputs. Positive numbers mean increases. The
individual eligibility decisions above use separate comparisons.

| Programs | Preset | Cycles | Image bytes | Primary wins / ties / losses |
|---|---|---:|---:|---:|
| All 1,000 | Speed | +1.520% | +3.167% | 0 / 685 / 315 |
| All 1,000 | Size | +0.317% | +0.881% | 0 / 724 / 276 |
| Original 500 | Speed | +3.056% | +6.416% | 0 / 190 / 310 |
| Original 500 | Size | +0.635% | +1.770% | 0 / 225 / 275 |
| Added 500 | Speed | +0.008% | +0.017% | 0 / 495 / 5 |
| Added 500 | Size | 0% | +0.00013% | 0 / 499 / 1 |

Several short drivers, including `algo-7`, took 1,978 cycles instead
of 1,584. The largest proportional size loss was `dsp-copy`, from
411 to 463 bytes. The size binaries exactly match the initial
byte-extraction-disabled builds. The two speed controls also give
a check on their interaction. Compared with the final speed build,
restoring only byte extraction would save 0.934% in cycles. Restoring
only literal output would save 0.538%. Neither meets 1% on its own.

## How much do shared callers matter?

I recalculated each general decision after removing one input family at
a time, using the `kind` column of the [raw results](../bench/results/preset_1000.csv.gz).
These are sensitivity checks. The official test still includes every
correct program.

* **Literal output in size mode** is particularly dependent on common
  output code. Removing just the original 136 TheAlgorithms callers
  reduces the byte saving from 2.673% to 0.842%. Removing those callers
  plus the DSP, raymath and Embedded Artistry groups leaves 690 programs,
  five wins and 0.012% saved. The rule still qualifies on the stated
  policy. It has little evidence of a large benefit beyond those drivers.
* **Compact binary32 multiplication** drops from 1.123% to 0.816% saved
  without the DSP group. Its gains depend on how often a collection uses
  floating-point arithmetic.
* The other ten general comparisons still clear 1% after omitting any
  one group. For example, 134 of 372 small-formatter wins are kenjin
  callers with a similar output format. Without that family the small
  formatter still saves 6.649% in speed cycles and 18.558% in size bytes.
  Direct call evaluation helps only the two groups with simple integer
  problem drivers. Neither set alone accounts for its whole gain.

These measurements show how the mix of programs affects the result.
They cannot establish how a particular application will perform.

## Three specialized decisions

All three qualify on the separate 5% rule. None reaches 1% on the
scored suite. None helped a program in the added group.

| Control | Example | Cycles on / off | Bytes on / off |
| --- | --- | ---: | ---: |
| byte-transfer | colcrt | 737,751 / 3,044,445 | 1,601 / 1,587 |
| byte-transfer | memcpy | 35,190 / 53,722 | 314 / 306 |
| byte-transfer | s_cat | 91,106 / 106,591 | 578 / 586 |
| scan-loops | index | 19,587 / 25,867 | 349 / 340 |
| scan-loops | lib-memrchr | 7,830 / 9,609 | 352 / 320 |
| scan-loops | memchr | 20,457 / 63,157 | 409 / 384 |
| loop-ir | ir-flight | 159,637 / 298,389 | 2,114 / 1,582 |
| loop-ir | ir-report | 143,132 / 2,507,588 | 3,651 / 2,593 |
| loop-ir | ir-sensor | 191,562 / 352,758 | 2,114 / 1,597 |

The [block transfer](peer_improvements.md) counts the screen filter,
the string concatenation routine and only one of the related BSD libc
implementations. The [search](corpus_trials.md) counts V7 terminator
search, BSD bounded forward search and musl reverse search. The
[CRC analysis](loop_ir.md) counts Betaflight, Teensy and Sensirion.
The related STM32 driver has no additional vote. This last decision
depends entirely on the supplemental applications. It changed no
binary in the 1,000 scored pairs.

## Runtime costs and individual losses

The table uses the disabled link maps to count users of each routine.
It includes users that link the ordinary library even if the optimization
cannot change their binaries. Both means in this table cover only that
row's users. Negative savings indicate an increase. The full 1,000 pairs
remain the basis for decisions.

| Runtime choice | Preset | Linked | Changed | Cycles saved | Bytes saved |
|---|---|---:|---:|---:|---:|
| Compact multiply | Size | 239 | 229 | −46.014% | 4.614% |
| Fast multiply | Speed | 239 | 229 | 23.858% | −57.663% |
| Fast addition | Speed | 266 | 254 | 17.316% | −5.772% |
| Fast division | Speed | 179 | 168 | 6.926% | −0.048% |
| Integer conversion | Speed | 193 | 175 | 11.929% | 1.823% |
| Native math | Speed | 50 | 49 | 33.487% | −18.565% |
| Small formatter | Speed | 621 | 372 | 14.613% | 40.309% |
| Small formatter | Size | 621 | 372 | 13.851% | 41.230% |
| Literal output | Size | 387 | 315 | 1.233% | 6.762% |

* The [compact product](early_unix/multiply.md) reduces the code span
  starting at `__FMUL` in `sin` from 398 to 350 bytes. Both product
  variants drop `__MUL16_32` (49 bytes) in 215 images and `__MUL8X16`
  (78 bytes) in 195. Compact multiplication saves 175 bytes in 195
  images, 97 in 20 and 48 in 14. The speed variant grows from 465 to
  1,093 code bytes in `sin`. Including its 2,048 bytes of tables,
  alignment and helper changes, it adds 2,517 to 2,908 bytes per
  changed image. This is the largest runtime cost of the speed preset.
* Addition grows from 528 to 878 bytes in `atof`. It adds the 16-byte
  `__NEG32` in 91 images and drops the 33-byte `__FPACK` in 79. Division
  grows from 466 to 469 bytes without changing helper selection.
  Alignment absorbs the difference in 137 images. Two grow by 256 bytes.
* Conversion counts the union of `__ITOF`, `__UITOF` and `__LTOF` users.
  In `atof` the signed entry shrinks from 141 to 14 bytes. The 79-byte
  `__PACK_UINT` appears in 175 images, 149 drop the 96-byte `__FNORM`
  and 30 drop `__FPACK`. Twenty programs run slower. The largest
  proportional loss was `ray-FloatEquals` at 9,315 versus 9,288 cycles.
* [Native math](peer_passes.md#native-math) displaces the shared
  756-byte interpreter in 49 programs. In `asin`, 1,050 bytes replace
  180 plus 756. The 114-byte increase is the smallest. The largest
  is 5,804 bytes in `ex-say`.
* The [small formatter](peer_improvements.md#select-the-formatter-at-compile-time)
  replaces the dispatch table and helpers. In size mode the gain ranges
  from 1,223 to 1,330 bytes. The 1,383-byte simple formatter and helper
  cost in the earlier study gives a reference point. Different formats
  require different handlers. Both versions use console output.
* The [literal output rule](address_optimization.md) prices the 28-byte
  short puts helper and 30-byte cputs helper once each. The linked
  group includes either helper. The short puts symbol disappears in
  292 images and the 47-byte console routine in 275. In `lib-strtok`
  the binary changes but the byte count ties.
* Sharing repeated instruction blocks costs cycles. It grows five
  programs, with the largest proportional size loss in `alg-cycle_sort`
  at 671 versus 662 bytes. All losses remain in the totals.

## Checks for dependence on a particular input or spelling

The 38 cases helped by call evaluation were 20 original TheAlgorithms
callers and 18 additions from kenjin. For each we changed one fixed
input, then ran two different inputs through a single runtime binary.
The [456 executions](../bench/results/call_inputs_1000.csv) all agreed
with the host. All 38 still improved the primary metric on the second
fixed example in both presets. The two runtime answers differed as
expected. Disabling the evaluator left every runtime binary identical.
The [driver](../bench/check_call_inputs.py) changes the caller and leaves
the implementation intact. The results support evaluation of known
inputs and give no evidence for an improvement with unknown inputs.

The Z80 Bench tests carry no weight in the retention score. The required
snapshot passed 34 workload builds and 85 C probes. We separately
[replayed the benchmark](../bench/results/z80_1000_replay.csv) with
the same [harness revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
and ticks `c16b712` used in the [first cleanup](preset_retention.md).
All 34 workload builds and all 84 C probes passed. Against the first
cleanup, CoreMark gained two bytes of space and used 1,464 extra cycles
in both presets. The speed images of AES256, puff and ZX0 each grew by
eight bytes. No other workload measurement changed.

All [86 spelling checks](../bench/results/z80_1000_spellings.csv) agreed
with their original host answers, and their cycle counts reproduced
the first cleanup. ZX0 took 2,646,746 speed cycles in both the original
and the positive copy-count spelling. CRC8 remains sensitive. Storing
the high bit before shifting raises the time from 770,276 to 3,063,253
cycles, a factor of 3.98. The [seven speed controls](../bench/results/z80_preset_crc8_off.csv)
with `--no-loop-ir` reproduced the earlier CSV byte for byte. Without
this pass the original takes 2,076,692 cycles while saving the high
bit still takes 3,063,253. Three independent applications justify
the specialized analysis under the policy. That evidence does not
explain away the missed equivalent spelling.

The [version review](benchmark_recheck.md) distinguishes the cited
compiler from the leaderboard release. The results here apply to uc80
0.11.0. Earlier releases keep their original measurements.
The [switch inventory](optimization_switches.md) also shows the limits
of this review. We audited selected defaults. Other compiler decisions
still need their own measurements.

## Final verification

The saved study has 17,102 records across two enabled builds and 15
individual comparisons per input. After the measurements we moved
the internal test switches out of normal help. The option names,
argument types and defaults were unchanged. All 2,002 records from
the ordinary corpus command reproduced byte for byte, including the
two known V7 differences. A further run using the worker processes
also matched. The enabled builds produced 1,000 distinct correct
executables per preset.

The final project run passed 5,158 tests. Two debug checks skipped
`examples/test_preproc.c` because it expands `__TIME__`. Compiling
the original example with and without debug information in the same
second gave identical COM files and matching assembly after filtering
debug markers and range labels. Eight gen3 programs differed from the
host while agreeing across all tested compiler settings. Pytest also
reported a fixture deprecation warning.

Both early Unix presets, the full inventory, Modbus, loop analysis,
loop and call evaluation, external literal output and the Z80 Bench
snapshot completed with no unexpected failures. The 152 external
call-evaluation builds and 36 byte-extraction runs matched native
execution. The latter used explicit opt-in for the enabled arm.
