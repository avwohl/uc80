# Do the rejected optimizations add up?

21 December 2026 · [Individual results](../bench/results/reconsider_summary.csv) · [Program measurements](../bench/results/reconsider.csv.gz) · [Application measurements](../bench/results/reconsider_apps.csv) · [Current policy](optimization_policy.md)

**Yes.** I applied the 1% mean test only to passes with a large
advantage on Z80 Bench. The other passes could stay below 1%.
Together the restored passes saved **3.96% of cycles** in speed mode
and **2.18% of linked bytes** in size mode on 1,000 programs.

The reach test counts how many programs improve. It admitted six
more speed passes and three more size passes. The resulting builds
saved **5.21% of cycles** and **3.27% of linked bytes**.

For the next compiler review, start with the 33-pass speed build
and the 14-pass size build with standard integer routines.
They saved **5.51% of cycles** and **2.37% of image bytes**.
Across 25 scripted applications, the respective gains were
**4.78%** and **2.32%**. Each application ran faster in speed mode and had a
smaller image in size mode.

**I recommend the reach test for a large benchmark advantage.**
Check that at least 10 of 1,000 programs improve. Also require a
positive mean across the whole suite and review the worst losses.
Use the mean to measure the value of a pass and to compare combinations.
A hard 1% cutoff on the mean would discard changes that help
hundreds of programs. A win count alone can hide a large loss.

Keep the exemption for verified published methods. Always reject
incorrect code and rules that recognize a benchmark. Allow documented
evidence from independent applications when the suite misses a use
case. Check the source of the wins. Ten programs that share one
driver can all benefit from the same change.

This study kept the compiler defaults and the original policy unchanged.
The [follow-up review](adoption.md) records the new defaults and
the results under the [revised policy](optimization_policy.md).

## Combined builds on 1,000 paired programs

Each row is a fresh build of the whole combination. The percentages
include ties and losses. Each preset uses its own set of passes.
The [trial definitions](../bench/reconsider_trials.py) give the exact order.
The row names in the data are `small`, `mean`, `reach`, `trim`,
`trim-reach` and `standard`, in table order.

| Combination | Speed passes | Cycles saved | Faster / slower | Size passes | Bytes saved | Smaller / larger |
|---|---:|---:|---:|---:|---:|---:|
| Small group | 4 | 2.186% | 320 / 1 | 2 | 1.139% | 340 / 1 |
| 1% mean rule | 29 | 3.964% | 712 / 97 | 17 | 2.176% | 829 / 26 |
| 1% reach rule | 35 | 5.209% | 881 / 69 | 20 | 3.272% | 897 / 22 |
| Mean rule after review | 27 | 4.310% | 732 / 15 | 16 | 2.044% | 856 / 4 |
| Reach rule after review | 33 | 5.512% | 924 / 17 | 19 | 3.142% | 911 / 8 |
| Reach after review, standard integer routines |  |  |  | 14 | 2.366% | 909 / 8 |

For speed, the small group enables byte extraction, literal output,
loop evaluation and resident loops. The small size group enables byte
extraction and shared helpers. The mean and reach rows include
all the restored trials that passed the proposed screen, even if a
trial lost ground on the current compiler. A pass with no large
benchmark advantage did not need 10 wins or a 1% mean reduction.

### What the worst cases showed

The first mean build took 226% more cycles on the law of cosines
program. The old address increment pass alone caused that loss.
It also slowed `lc-2370` by 29% and the Dinesman puzzle by 20%.
Across the suite it sped up 44 programs and slowed 137.
The unsigned-byte conversion to float slowed `ray-MatrixRotateZYX`
by 22%. It also increased the four images that grew most in the
first size build.

I removed these two changes from both speed combinations and the
conversion from both size combinations. These are follow-up tests
on the same inputs. In the reviewed mean build, no speed loss
exceeded 0.81%. In the reviewed reach build, two losses exceeded
5%. The worst was 12.92% on the no-connection puzzle. Across all 1,000
programs the reviewed reach build saved 2.78% of image bytes in
speed mode.

Loop evaluation alone sped up only `rand`. That one result saved
0.462% across the suite. The main table retains every pair.

In the reviewed reach build, the median cycle reduction was 2.44%.
Without `rand`, the mean reduction was 5.08% across 999 programs.
Without the ten largest gains, the other 990 still saved 4.25%.
The same check on the reviewed size build gave 2.83%.

## Checks with complete programs

I also ran 25 [scripted applications](compiler_survey.md#scripted-applications)
and 39 inputs to [18 console programs](../bench/check_local_values.py).
The scripted runs use the project checks. The console runs compare
output with native execution.

Each console program gets one vote.
I first took the geometric mean of its cycle ratios and counted
its image once. Some console programs exercise code that is also in
the main suite. The results stay separate.

| Speed build | Scripted cycles saved | Faster / slower | Console cycles saved | Faster / slower | Scored Z80 cycles saved |
|---|---:|---:|---:|---:|---:|
| Small | 0.00012% | 2 / 0 | 0% | 0 / 0 | 0.0005% |
| Mean | 0.84% | 20 / 3 | 6.61% | 18 / 0 | 1.42% |
| Reach | 4.48% | 24 / 1 | 8.47% | 16 / 2 | 12.10% |
| Reviewed mean | 1.24% | 22 / 1 | 6.61% | 18 / 0 | 1.44% |
| Reviewed reach | 4.78% | 25 / 0 | 8.46% | 16 / 2 | 12.09% |

**The reviewed reach build is the best candidate for speed work.**
It improved all 25 scripted applications. The median gain was 1.62%.

The largest gain came from BSD `ppt`. The higher unroll limits alone
cut this program from 86,716 to 42,322 cycles. The full combination
took 42,314 cycles. The other 24 applications saved 2.09% on average.
BSD `wump` saved 5.76% and `robots` saved 4.96%.

The same build improved 36 of 39 console inputs. The largest slowdown
was 1.11% on invalid input to `inet_addr`. Scripted images in speed
mode grew 1.34% on average. The [extra speed checks](../bench/results/reconsider_scripted.csv)
isolate the six additional passes on three applications.

| Size build | Scripted bytes saved | Scripted cycle cost | Console bytes saved | Console cycle cost | Scored Z80 bytes saved |
|---|---:|---:|---:|---:|---:|
| Small | 0.21% | 0.08% | 0.57% | 0.05% | 0.14% |
| Mean | 1.32% | 0.09% | 1.76% | 1.24% | 1.81% |
| Reach | 3.96% | 6.77% | 3.59% | 5.30% | 11.68% |
| Reviewed mean | 1.35% | 0.11% | 1.76% | 1.24% | 1.81% |
| Reviewed reach | 3.99% | 6.79% | 3.59% | 5.30% | 11.68% |
| Standard integer routines | 2.32% | −0.37% | 2.53% | −1.70% | 2.98% |

The reviewed reach build shrank all 43 application images. It also
used 3.62% more cycles across the main suite. The [individual size
checks](../bench/results/reconsider_console.csv) show why some
applications slowed down.

* On a short `inet_addr` input, the compact 32-bit multiply cut the
  image from 1,274 to 1,085 bytes. It increased the cycle count
  from 10,875 to 28,655.
* On a makefile input, the compact 64-bit multiply cut `ht-wordcount`
  from 4,601 to 4,486 bytes. Cycles rose from 30,634,332 to 47,921,244.

**For size, I recommend the 14 passes in the last row.**
I kept the standard routines for 32-bit and 64-bit integer
multiplication and division, including signed division and remainder.
All 43 application images still shrank. The 1,000 images shrank
by 2.37% on average. The cycle count fell by 1.11% on average,
although 344 programs took more cycles.

The short address input took 10,780 cycles in a 1,200-byte image.
The makefile input took 30,652,486 cycles in a 4,586-byte image. Negative cycle costs in
the table indicate faster execution.

The reach test alone misses a risk. The compact 32-bit multiply
shrank 45 images, but it increased cycles by 1.91% across all
1,000 programs. Check both metrics even when the preset has
one primary goal. Each prototype still needs a correctness review
and tests of its limits before it can become a default.

The reviewed speed builds still include row hoisting. Alone it slowed
three programs and saved time in three. Its mean cycle cost was
0.0066%. Test its interaction with induction before a release.

## Which individual decisions change?

Both tests use the same CP/M rows. The [complete table](../bench/results/reconsider_summary.csv)
gives wins, losses, both metrics, each 1% test, the Z80 mean and
the largest scored gain. The flag marks a large Z80 advantage.
It does not override the checks for published methods or correctness.

I rebuilt 51 retired or experimental changes in 63 individual
comparisons. **None reached a 1% mean reduction. Of the 63,
36 improved at least ten programs.** The reach test passed
21 of 41 speed comparisons and 15 of 22 size comparisons.

The screen flagged 12 speed comparisons and five size comparisons.
Nine of these 17 passed the reach test. Both rules admitted the
other 46 comparisons without a threshold test. The presets can
give different answers for the same pass.

| Individual control | Preset | Wins / losses | CP/M reduction | Z80 reduction | Largest scored reduction | Passes reach |
|---|---|---:|---:|---:|---|---|
| `byte-shift-xor` | Speed | 0 / 0 | 0.000% | 1.45% | `aes256` 17.27% | No |
| `byte-stores` | Speed | 0 / 0 | 0.000% | 1.95% | `sieve` 21.99% | No |
| `crc-stream` | Speed | 0 / 0 | 0.000% | 13.36% | `crc32` 57.19% | No |
| `fast-pairs` | Speed | 263 / 1 | 0.397% | 0.78% | `zx0` 7.55% | Yes |
| `joint-ir` | Speed | 700 / 0 | 0.225% | 1.90% | `crc16` 8.60% | Yes |
| `loop-parameters` | Speed | 0 / 0 | 0.000% | 1.45% | `stdcbench` 17.33% | No |
| `loop-state` | Speed | 28 / 2 | 0.107% | 3.64% | `crc16` 30.09% | Yes |
| `narrow-bitwise` | Speed | 4 / 0 | 0.016% | 0.71% | `zx0` 7.12% | No |
| `partial-ir` | Speed | 409 / 55 | 0.410% | 1.69% | `sieve` 16.29% | Yes |
| `reload` | Speed | 263 / 6 | 0.128% | 0.61% | `sieve` 5.92% | Yes |
| `speed-unroll` | Speed | 64 / 1 | 0.170% | 2.69% | `aes256` 29.24% | Yes |
| `widen-word` | Speed | 4 / 0 | 0.017% | 0.75% | `coremark` 9.35% | No |
| `byte-stores` | Size | 0 / 0 | 0.000% | 0.85% | `sieve` 5.68% | No |
| `compact-div32` | Size | 19 / 0 | 0.213% | 2.85% | `pi32` 24.66% | Yes |
| `compact-mul32` | Size | 45 / 0 | 0.445% | 5.43% | `fact32` 41.36% | Yes |
| `crc-stream` | Size | 0 / 0 | 0.000% | 2.60% | `crc32` 12.50% | No |
| `partial-ir` | Size | 519 / 29 | 0.443% | 1.18% | `crc32` 4.43% | Yes |

The speed unroller saved 29.24% on AES. It also sped up 64 ordinary
programs and helped BSD `ppt`. That is a reason to review its cost
model. The loop-parameter change saved 17.33% on
`stdcbench` and changed no binary among the 1,001 inputs.

The cutoff matters. A screen that used only the Z80 mean would
miss five of these 17 flags. In particular, the size version of
`byte-stores` shrank the sieve by 5.68% and saved nothing on the
1,000 programs. With the same screen on adjusted benchmark bytes,
`avoid-rotation` and `joint-ir` would also get flags for size.
Both improve more than ten program images. The reported combinations
use linked bytes throughout.

### Current defaults

I also checked the 30 controls in the [current audit](../bench/retention.py).
Five comparisons met the large-advantage screen.

| Active control | Preset | Wins / losses | CP/M reduction | Z80 reduction | Decision |
|---|---|---:|---:|---:|---|
| Outline blocks | Size | 769 / 3 | 2.658% | 5.634% | Passes both |
| Stack exchange | Speed | 189 / 1 | 0.143% | 0.989% | [Published method](stack_exchange.md) |
| Merge outlines | Size | 268 / 1 | 0.088% | 0.743% | [Published method](outline_merge.md) |
| Loop IR | Speed | 0 / 0 | 0% | 28.266% | Fails both |
| Loop IR registers | Speed | 0 / 0 | 0% | 7.569% | Fails both |

Neither 1% test captures the [independent CRC implementations](loop_ir.md#independent-measurements).
The [register control](slot_optimization.md) alone saved 13.67%
for Sensirion, 16.04% for Betaflight and 37.15% for ModbusMaster.
I would keep the existing exception for three independent applications
with at least 5% each. Do not add those examples to the 1,000
after the fact. The broader loop switch also disables its register
choice. The two Z80 gains overlap.

## How I compared the rules

I used two tests for each preset.

* **Mean.** Save at least 1% in the geometric mean. Include ties and losses.
  Use cycles for speed and linked image bytes for size.
* **Reach.** Improve at least 10 of the 1,000 programs in that metric.
  A one-cycle win counts. A tie does not. Losses do not cancel wins in this test.

Each pair compares one change with the same compiler without that change.
The [calculator](../bench/reconsider.py) uses the [exact 1% test](../bench/retention_report.py).
It evaluates the threshold before it rounds the display.
A positive percentage shows a reduction. A negative one shows a cost.

I treated a Z80 Bench gain as large if it reached 1% across the 13
scored workloads or 5% on one of them. I also required that gain to
exceed the mean reduction on the 1,000 programs. These are study choices.
The single-program test catches large changes that the mean hides.

The [Z80 Bench data](../bench/results/z80_reconsider.csv.gz) include
all 17 workloads. The four extended workloads do not affect the decision.
The size comparison uses the entire linked image on both suites. The
archive also gives Z80 Bench's adjusted bytes after it subtracts the
empty harness and fixed inputs.

A flag calls for a check. It does not establish that the compiler
recognizes a benchmark. Under each proposal I applied its 1% test
only when the flag was set. I kept the existing exceptions for
published methods with a source and an implementation review.

For example, the compiler already unrolls loops. The old speed option
changes which loops it will expand and how much growth it will allow.
I tested the higher limits as a separate decision.

## What the review covers

I used the current working tree at `28763c6` with the [byte forwarding
change](byte_forward.md). The fresh baseline matched that study on
all 2,002 builds, including binary and output hashes. Each restored
trial ran in a private copy of this compiler with the same library.
I used the existing installers and recovered retired code from
[the revision before the preset cleanup](https://github.com/avwohl/uc80/tree/4f16ec706fd0bc927b2649899af88d0441bdcf4b).
That fixed revision identifies the historical experiment. It does
not restrict normal compiler updates.

Each run included [139 historical and 862 modern inputs](corpus.md).
The V7 `exp` result differs from the reference in both presets. The
check verifies the known output and excludes only that case from
the 1,000 pairs. No Z80 Bench program or supplementary application
counts toward either 1% test.

For current defaults I used each [preset study](speed_review.md) or
later individual control with its own baseline. I reran Z80 Bench
with each switch disabled on the current compiler. This part of the
review spans revisions. It can identify a decision to revisit. The
restored comparisons and combinations use one revision throughout.

### Cases outside the combinations

I reviewed the [first audit](early_unix/retention.md), the
[500-pair audit](retention_0106.md), the [preset cleanup](preset_retention.md),
the [peer trials](peer_passes.md), the [previous combinations](cumulative.md)
and the [later preset checks](retention_1000.md). I treated the following cases separately.

* The [startup label test and terminal CRC rule](early_unix/review.md)
  stay out. A rule that depends on a benchmark name, label or expected
  answer fails the source review regardless of the score.
* The [two path analyses](cumulative.md) generated wrong code.
  The old BC experiment assumes a register survives a console call.
  The [two BDOS variants](bank_saves.md) require a different guarantee
  about the alternate registers. I kept the normal calling convention.
* In the latest individual tests available for them, the [whole-loop
  allocator](region_allocation.md), early return and floating-point squares
  lost ground on average. So did the option to limit inlining. The refill
  exception was part of early return. The old console experiment
  helped `fputs` and hurt `puts`. I left these out.
* The following retired controls had no win in their intended metric
  on the earlier 138 or 500 pairs. I screened these on the archived
  evidence. I did not assume they would still tie on 1,000.
  The [control names](early_unix/retention.md) below identify the cases.
  The old `stride` recognizer differs from the later experiment on
  repeated index products. The earlier constant-index, mask and
  tested-byte trials appear as `index`, `mask` and `tested`.
* The [invariant](corpus_trials.md) and [bounds](optimization_next.md)
  experiments on 500 programs had no win.
* The small startup is already in use. The current compiler includes
  [known arguments and invariant loads](speed_review.md). The old
  evaluation control also disabled the current call evaluator.
  I used the loop-only change for the new trial. I did not add earlier
  bundles, peer comparisons, individual assembly edits or alternate
  test inputs as if they were additional compiler passes.

| Archived group with no wins in the intended metric | Controls |
|---|---|
| Returns, transfers and checksums | `adjusted-return`, `mask-return`, `byte-copy`, `reader-copy`, `crc-counted`, `crc-unrolled` |
| Registers, loops and addresses | `byte-range`, `stride`, `indexed-move`, `difference`, `equal-prefix`, `word-fields`, `unsigned-updates`, `loop-registers`, `leaf`, `count`, `reuse-address`, `word-mutators`, `tail-calls` |
| Arithmetic | `float-unit`, `mul-pages`, `bit-field`, `literal-division`, `wide-divmod`, `div64-pair` |

## Verification

The archive contains 76,076 CP/M builds. It includes the two
baselines, 63 individual comparisons and 11 combined builds.
All 76,000 scored outputs matched. The other 76 outputs matched
the known V7 `exp` difference. All 2,006 Z80 workload runs passed.

The project suite reported 5,462 passes and two skips. Two tests
skipped programs that contain the time of the build.
Eight warnings reported differences from the host compiler. One
warning concerned a pytest fixture. The early Unix and full corpus
checks reported only the known V7 `exp` differences.

The Modbus, loop IR, loop evaluation, call evaluation and literal
output checks passed. The standard Z80 Bench check passed all
17 workloads in both presets and 85 C probes. The experimental
comparisons ran the 17 workloads in each selected preset.
The 85 probes apply to the baseline. No reference output changed.

## Reproduction

Use the [project setup](early_unix.md). Run the following commands to
check the paired archives and print the individual results.

```sh
python3 bench/reconsider.py --saved
python3 bench/reconsider_apps.py --saved
```

For a fresh comparison, select a trial and preset from the
[trial list](../bench/reconsider_trials.py). For example, these
commands create a private speed build for the mean rule.

```sh
study=$(mktemp -d)
python3 bench/reconsider_trials.py mean speed "$study"
PYTHONPATH="$study" python3 bench/corpus.py --check -o "$study/programs.csv.gz"
PYTHONPATH="$study" python3 bench/check_z80_bench.py --source snapshot -o "$study/z80.json"
PYTHONPATH="$study" python3 bench/reconsider_apps.py speed > "$study/apps.csv"
```

Compare the selected preset with the same commands on the unmodified
compiler. The corpus and Z80 checks run both presets. Use only the selected
preset from a private build.

The workers kept the compiler, assembler and linker modules in memory.
They reused an object only for identical assembly from the same program and preset.
The Z80 Bench trials used the build, output and cycle checks in the snapshot.
Both control presets matched the standard harness.
