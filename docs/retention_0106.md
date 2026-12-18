# Do the 0.10.6 defaults meet the retention policy?

18 December 2026 · [Z80 Bench review](benchmark_recheck.md) · [Policy](optimization_policy.md) · [Compiler source](https://github.com/avwohl/uc80/tree/4f16ec706fd0bc927b2649899af88d0441bdcf4b)

> This report covers the published compiler. See the [subsequent preset
> cleanup](preset_retention.md) for the changes and new measurements.

**No.** Five general passes missed the cutoff in at least one preset.
They are loop evaluation, early-return layout, loop register allocation,
known argument substitution and register-pair simplification. Neither
of the two ZX0 copy rules has enough independent evidence.

| Selected control and preset combinations | Meets | Below | Needs independence review |
|---|---:|---:|---:|
| General | 13 | 7 | 0 |
| Specialized | 3 | 12 | 2 |

The counts include one test of the full early-return pass and another
of its return duplication step. They exclude two combined controls
and an inactive size configuration. This is a targeted audit and
changes no compiler settings or reference outputs.

[Loop evaluation](#why-the-denominator-and-controls-matter) is an
especially clear example. Its original comparison used 138 correct
pairs. The switch now disables two decisions and reports a 5.232%
gain. Disabling just loop evaluation gives **0.922%** over the 500.
The specialized CRC analysis clears its separate 5% standard on three
independent application extracts.

## Checking the calculation and its use

**The calculation is right. Enforcement is incomplete.** I independently
recomputed the old and current geometric means using 50-digit decimal
logarithms. The decisions agreed with the [exact integer test](../bench/retention_report.py#L128-L132).
For `n` correct pairs it accepts a general optimization when
`100ⁿ × product(on) ≤ 99ⁿ × product(off)`. A tie contributes a ratio of
one. Slowdowns remain in the product. Use speed cycles or size image
bytes, separately, with no rounding before the decision.

For a specialized rule each candidate must satisfy `100 × on ≤ 95 × off`
in that preset. Verify the independence of at least three non-benchmark
implementations. A benchmark shortcut or new wrong answer fails either
category regardless of the numbers.

* The cited [0.10.4 audit](early_unix/retention.md) really did have
  58 below (25 general and 33 specialized), five passes and one
  independence question. These were 64 combinations of 59 decisions
  and presets. It used **138** scored pairs and a separate Modbus check.
  I rechecked the archived calculations for those 64 and nine subsequent
  comparisons with the same denominator. They describe their original
  revisions. They cannot certify a rule on 500 programs today.
* [The expanded runner](../bench/corpus.py#L128-L198) checks the
  inventory, results and binary consistency. The threshold columns are
  informational. Replaying the full forward-copy comparison printed
  `No` twice and zero 5% cases, then exited **0**. A successful invocation
  of `--check --disable NAME` alone is insufficient evidence.
* [CI](../.github/workflows/pytest.yml) runs the default corpus and
  regression tests. It does not enforce a vote for each enabled rule.
  The separate historical `retention_report.py --saved --check` and
  `check_z80_variants.py --saved bench/results/z80_controls.csv.gz --check`
  both exited 1 on the documented shortfalls. Applying the historical
  check alone would also leave the current denominator and new passes
  unchecked.
* [The driver](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/main.py#L2037-L2053) now puts both loop and
  call evaluation under `--no-loop-eval`. In size mode it never calls
  the ordinary loop evaluator at all. I isolated the speed loop decision
  by bypassing just its call. I measured the old switch separately to
  show how it could give the wrong answer.

### Paired measurements on 0.10.6

This is a targeted check of current defaults. It includes the previously
successful general controls, recent passes, CRC and copy rules and the
two overlapping guard controls. It covers every specialized control
that changed a Z80 workload in the separate screen. I retained the
existing classifications for these follow-up checks. This study does not rerun every failing historical
control against the expanded suite.

Each row has **500 correct pairs**. Changed counts distinct programs
with a changed executable hash. Wins and losses use only the primary
metric. Positive percentages mean savings, negative ones mean growth.
The rows with numbers in the 5% column are specialized. The counts
give qualifying scored cases plus qualifying [extra applications](../bench/results/retention_0106_extra.csv.gz)
followed by the number in the [reviewed list](../bench/retention_report.py#L37-L47)
that still qualify. The separate copy experiments stay outside these
counts. A dash denotes a general change. The two combined controls
have no vote. The two guard rows test the whole pass and one of its
parts separately.

[Full paired data](../bench/results/retention_0106.csv.gz) · [Byte extraction data](../bench/results/byte_extract.csv.gz)

| Control off | Preset | Changed | Wins / losses | Cycles saved | Image saved | ≥5% + extra / listed | Result |
|---|---|---:|---:|---:|---:|---:|---|
| `loop-only` | speed | 1 | 1 / 0 | 0.92200% | 0.16160% | — | Below |
| `early-return` | speed | 52 | 12 / 38 | -0.10798% | -0.02283% | — | Below |
| `refill-only` | speed | 1 | 1 / 0 | 0.00005% | 0% | — | Below |
| `resident-loops` | speed | 5 | 5 / 0 | 0.61146% | -0.00920% | — | Below |
| `known-args` | speed | 68 | 66 / 0 | 0.85459% | 0.65654% | — | Below |
| `known-args` | size | 70 | 68 / 0 | 0.83886% | 0.67099% | — | Below |
| `native-math` | speed | 39 | 39 / 0 | 3.17351% | -1.30132% | — | Meets |
| `small-printf` | speed | 124 | 124 / 0 | 4.27831% | 14.68348% | — | Meets |
| `small-printf` | size | 124 | 124 / 0 | 3.04863% | 16.29780% | — | Meets |
| `call-eval` | speed | 20 | 20 / 0 | 4.34963% | 2.24664% | — | Meets |
| `call-eval` | size | 20 | 20 / 0 | 4.34628% | 2.12212% | — | Meets |
| `literal-output` | speed | 310 | 310 / 0 | 1.14097% | 4.92943% | — | Meets |
| `literal-output` | size | 310 | 309 / 0 | 0.96862% | 5.54667% | — | Meets |
| `byte-extract` | speed | 275 | 275 / 0 | 1.93501% | 1.33954% | — | Meets |
| `byte-extract` | size | 275 | 275 / 0 | 0.62603% | 1.76884% | — | Meets |
| `fast-pairs` | speed | 261 | 256 / 1 | 0.67150% | 0.23993% | — | Below |
| `outline-blocks` | size | 426 | 426 / 0 | -4.14415% | 3.30602% | — | Meets |
| `fast-fadd` | speed | 140 | 140 / 0 | 7.00066% | -2.15654% | — | Meets |
| `fast-fdiv` | speed | 71 | 68 / 0 | 1.28154% | -0.00204% | — | Meets |
| `int-to-float` | speed | 47 | 46 / 1 | 1.63228% | 0.18770% | — | Meets |
| `byte-copy` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `byte-copy` | size | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `reader-copy` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `crc-counted` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `crc-unrolled` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `loop-ir` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 4 / 3 | Meets |
| `byte-transfer` | speed | 6 | 6 / 0 | 0.44456% | -0.04660% | 5 + 0 / 3 | Meets |
| `scan-loops` | speed | 4 | 4 / 0 | 0.29933% | -0.04965% | 3 + 0 / 3 | Meets |
| `unroll-copy` | speed | 97 | 94 / 0 | 0.31727% | -1.18499% | 10 + 0 / 0 | Review |
| `wide-divmod` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Combined |
| `widen-word` | speed | 4 | 4 / 0 | 0.03605% | 0.03799% | 1 + 0 / 0 | Below |
| `float-square` | speed | 34 | 9 / 25 | -0.31789% | 0.02865% | 1 + 0 / 0 | Below |
| `div64-pair` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `adjusted-return` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `mask-return` | speed | 0 | 0 / 0 | 0% | 0% | 0 + 0 / 0 | Below |
| `narrow-bitwise` | speed | 2 | 2 / 0 | 0.02630% | 0.01617% | 2 + 1 / 0 | Review |
| `narrow-bitwise` | size | 2 | 2 / 0 | 0.02962% | 0.01500% | 1 + 0 / 0 | Below |
| `float-compare` | speed | 38 | 38 / 0 | 0.08021% | 0.08670% | 0 + 0 / 0 | Below |
| `loop-eval` | speed | 21 | 21 / 0 | 5.23153% | 2.40461% | — | Combined |

### Why the denominator and controls matter

* Ordinary loop evaluation still helps only `rand`, from 273,581 to
  2,665 cycles. That one change gave [3.300% on 138](peer_improvements.md)
  and **0.922% on 500**. With a volatile seed, both versions took
  273,587 cycles. The combined off switch gives **5.232%** because
  it also removes the separate call evaluator. The speed binaries in
  that control matched `loop-only` on `rand` and `call-eval` elsewhere.
* [Register pairs](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/peep_flow.py#L1651) helped programs in
  every source group. The only slowdown was 53 cycles on `lib-strchrnul`.
  Even with 256 speed wins, **0.672%** misses the cutoff. The [older
  2.389%](early_unix/review.md) used a different release and set.
  In the other direction, [sharing straight-line blocks](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/outline.py)
  still qualifies for size, at the cost of 4.144% more cycles on average.
* [Known argument substitution](peer_passes.md#known-arguments)
  removes a parameter shared by every caller. It is independent of
  evaluating the entire call. It sped up 66 programs and shrank 68
  size builds, yet missed both general thresholds. It cannot switch
  categories just because more than three cases improved by 5%.
* [Keeping loop values in registers](peer_passes.md#loop-registers)
  helped five programs at a suite-wide 0.611%. Four cases above 5%
  cannot qualify a decision classified as general.
* Moving guard returns cost cycles overall. The largest increase was
  `algo-10`, from 5,120 to 6,676. The duplication alone saved 25 cycles
  on `ex-binary-search-tree` (104,307 to 104,282) and left the other
  499 binaries untouched.
* [Reviewed transfers](peer_improvements.md#keep-byte-transfers-in-registers)
  count `colcrt` (75.73%), `s_cat` (10.33%) and BSD `memcpy` (26.75%). The
  [search rule](corpus_trials.md) counts `index` (11.57%), `memchr`
  (66.87%) and `lib-memrchr` (20.03%). Its size setting is inactive and all 500 size
  binaries matched. The CRC proof counts only three independent
  implementations among the four improvements in the extra set.
  Disabling either legacy CRC fallback left all five extra applications
  unchanged with the proof enabled.
* The [narrow bitwise control](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/codegen.py#L13232-L13268)
  still has the same [independence issue](early_unix/review.md#are-three-measured-wins-independent).
  The speed winners above 5% are `uuencode` and `uudecode`, plus
  ModbusMaster outside the 500. Counting the two companion tools for
  one format together gives only two independent uses. The other
  362 scored programs supplied no additional candidate.
* For [unrolling short copies](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/peep_flow.py#L1909-L1934),
  eight of the ten cases above 5% saved exactly 590 cycles apiece
  in the same [libc driver](../bench/modern/lib.py). They copied
  44, 19, 39 and 56 bytes in `main`. The two other wins were the
  original `memset` calls in `algo-3` and `algo-771`. A repeated
  fixture cannot supply an independent third application. I left
  this under review with no new entries in the reviewed list.

### Runtime costs

I counted link-map symbols in all 500 correct speed builds and checked
which implementations were embedded. The image change includes shared
helpers and alignment padding. The means here cover all users of the
named operations, including ones still using the ordinary library.

| Operation | Linked | Changed | Cycles saved among users | Image saved among users | Routine bytes in `atof` off → on |
|---|---:|---:|---:|---:|---:|
| Float addition | 148 | 140 | 21.745% | −7.474% | 528 → 878 |
| Float division | 81 | 71 | 7.653% | −0.013% | 466 → 469 |
| Integer to float | 75 | 47 | 10.391% | 1.245% | 141 → 14 for the signed entry |

* [Addition](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/lib/rt_alt/rt_fadd_registers.mac) newly linked
  `__NEG32` (16 bytes) in 85 programs and dropped `__FPACK` (33 bytes)
  in 57. [Division](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/lib/rt_alt/rt_fdiv_digits.mac) added no
  helpers and 62 of its 71 changed binaries retained the same image size.
* [Integer conversion](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/lib/rt_alt/rt_int_to_float.mac)
  counts the union of `__ITOF`, `__UITOF` and `__LTOF`. The new
  `__PACK_UINT` helper cost 79 bytes in 47 images. 37 dropped `__FNORM`
  (96 bytes) and 10 dropped `__FPACK`. The only slowdown was
  `ray-FloatEquals` from 8,769 to 8,796 cycles.
* In `atof` measure to the next symbol in the map. The boundaries for
  addition, division and signed conversion are `__FDIV`, `__FTOI`
  and `__MUL16`. The next symbols for negation, packing and normalization
  are `__PACK_UINT`, `__FUNPACK` and `__FPACK`. The integer packer ends
  at `__U8TOF`.
* [Compact printf](peer_improvements.md#select-the-formatter-at-compile-time)
  replaced the general formatter in 124 of 164 users in each preset.
  It saved 16.16% of speed cycles and 51.20% of size bytes among
  the 124. In size mode the routines needed 70–160 bytes in place
  of 1,383 including the dispatch table, data and helpers. Both
  still use the same console output routine.
* [Native math](peer_passes.md#native-math) removed the interpreter
  (`__VM_RUN`) in 39 of its 40 users, saving 33.86% of cycles and
  adding 18.03% to the images among the 39. The increase ranged
  from 114 bytes (`asin`) to 5,804 (`ex-say`). For example, in
  `asin` the native code was 1,050 bytes in place of 180 module
  bytes and the shared 756-byte interpreter. In `c_cos` the
  corresponding sizes were 5,209 versus 873 plus 756. Both image
  changes match the earlier linked-module analysis exactly.
* Squaring changed 34 speed images. Among those programs it increased
  cycles by 4.78% and reduced bytes by 0.42%. In `atof` the entire
  multiply block up to `__FPACK` grew from 1,093 to 1,411 bytes.
  The square entry shares code with multiplication. No new external
  helper appeared in these 34 maps. Nine maps dropped `__FMUL`.
  Only `pow_di` saved 5% or more, from 379,079 to 359,053 cycles.
  The largest slowdown was `dsp-power`, from 37,355 to 47,334.
* Widening multiplication changed four programs. Only `algo-1838`
  cleared 5%, from 70,262 to 62,826 cycles. Its signed multiply
  block before `_FREE` fell from 117 to 40 bytes, keeping the 49-byte
  `__MUL16_32` helper. Across 28 images linking that helper, cycles
  fell 0.642% and bytes fell 0.676%.

## Checks completed

* `python3 -m pytest tests/` with five workers passed 5,136 tests. The
  two build-time skips were [debug info](../tests/test_debug_info_g.py#L270)
  and [IX range](../tests/test_ix_range.py#L249). Eight [generated
  conversion cases](../tests/test_gen3_family.py) warned about differences
  from the host compiler. All eight uc80 option sets agreed for each.
  One pytest fixture deprecation accounts for the ninth warning.
* `bench/early.py --check` gave 276/278 correct and
  `bench/corpus.py --check` gave 1,000/1,002. The same V7 `exp` case
  printed 2116 instead of 2117 in each preset. Every measured control
  reproduced its exact known output. There were no new failures.
* `check_modbus.py`, `check_loop_ir.py`, `check_loop_eval.py`,
  `check_call_eval.py` (152 builds), `check_literal_output.py` and
  `check_z80_bench.py --source snapshot` all passed. The snapshot
  covered 17 workloads in two presets and 85/85 feature checks.
  `check_byte_extract.py` also passed 36 runs. The newer upstream
  replay and additional input and spelling checks are in the [benchmark review](benchmark_recheck.md).

## Reproduction and limits

The [501 inputs](corpus.md) are the full inventory. Each comparison
used the same compiler revision, source hashes, relative source name,
libraries, target, toolchain, emulator and input data. Every measured
pair had a correct output. We checked the exact recorded V7 `exp`
mismatch separately and assigned it no cycles. The additional application
and spelling checks never enter a general average.

* Use [the CP/M runner](../bench/corpus.py) with `--check --disable NAME`
  for individual switches. For controls without switches use
  `retention.isolated(retention.CONTROLS[name])` to apply the single
  source edit in a private package, and measure the unmodified preset.
  For `loop-only` replace only `loop_eval.run(merged_ast, ast_opt, skip)`
  with `pass` in that private copy. The other evaluator stays enabled.
  The measurements used worker processes that kept the Python tools
  loaded. Some controls reused the assembler object on an exact byte
  match of the entire assembly file. Each image was linked and run.
  The 1,002 enabled records matched both the normal CLI rerun and the
  [release archive](../bench/results/byte_extract.csv.gz) in every field.
* The historical `wide-divmod` control also affects the eligibility of
  [character expressions and signed 16-bit operations](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/divmod_pair.py#L226-L315).
  For `div64-pair` replace only the invocation of
  `_wide_pairs(items, fx, pairs, depth)` at
  [line 489](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/divmod_pair.py#L489) with `pass`.
* For the five supplemental applications, take the inputs from
  `retention.programs()` named in `retention_report.SUPPLEMENTS`.
  Apply the same isolated edits to the CRC, copy and narrow bitwise rules.
  For the general byte-extraction control I checked the existing
  release pairs and matched their enabled records against the fresh
  run. This is the one scored control taken from the release archive.
* The two guard controls are described in the [bit reader experiment](benchmark_recheck.md#a-second-sensitivity-in-the-bit-reader).

To validate the scored inventory, recompute both metrics and count the
reviewed supplemental cases from the archives, run this from the root
of the reviewed checkout. Each line gives the name, preset, pair count,
wins, losses, both savings, general numeric test, 5% candidates and
reviewed count in the scored set. The last field includes additional
reviewed implementations. Apply only the test for the stated category.

```sh
PYTHONPATH=bench python3 - <<'PY'
import csv, gzip
import corpus as c, retention as t, retention_report as r

def modes(names):
    return {k: t.MODES if k == "scan-loops" else
            t.CONTROLS[k].modes if k in t.CONTROLS else
            ("speed",) if k in ("loop-only", "refill-only", "div64-pair") else t.MODES
            for k in names.split()}

controls = modes("""
on loop-only early-return refill-only resident-loops known-args native-math
small-printf call-eval literal-output fast-pairs outline-blocks fast-fadd
fast-fdiv int-to-float byte-copy reader-copy crc-counted crc-unrolled
loop-ir byte-transfer scan-loops unroll-copy loop-eval
wide-divmod widen-word float-square div64-pair adjusted-return mask-return narrow-bitwise float-compare
""")
extra = modes("on byte-copy reader-copy crc-counted crc-unrolled loop-ir narrow-bitwise")
rows = c.load(c.SAVED.with_name("retention_0106.csv.gz"), controls)
with gzip.open(c.SAVED.with_name("retention_0106_extra.csv.gz"), "rt") as f:
    more = r.read_rows(csv.DictReader(f), extra, supplements=True,
                       inventory={"modbus": r.references()["modbus"]})
assert all(row["status"] == "PASS" for row in more.values())
field = c.load(c.SAVED.with_name("byte_extract.csv.gz"), modes("on byte-extract"))
assert all(rows[k] == v for k, v in field.items() if k[0] == "on")
rows.update(field)
controls.update(modes("byte-extract"))
for name in controls:
    if name == "on":
        continue
    for mode in controls[name]:
        line = c.compare(rows, name, mode)
        assert line[2] == 500
        reviewed = r.evaluate(rows, name, mode).independent
        if name in extra:
            reviewed |= r.evaluate(more, name, mode).independent
        print(*line, len(reviewed))
PY
```
