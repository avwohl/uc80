# Do small, rejected optimizations add up?

17 December 2026 · [Per-program results](cumulative_results.md) · [Build records](../bench/results/cumulative.csv.gz) · [Policy](optimization_policy.md)

**Keep the individual thresholds.** Together, the general optimizations with no recorded cycle or image regressions in the earlier trials saved **0.978% of cycles** in speed mode and **0.208% of image bytes** in size mode. Two of the size passes generated wrong code on new examples. Removing both left **0.017%** in size savings.

The clearest speed benefit is for programs that search strings or repeatedly compute row addresses. For the general group the median gain was zero in both presets. Adding the specialized passes crosses 1% on this suite, but the two programs responsible for that last step are still insufficient evidence to retain those passes. Compiler defaults are unchanged.

| Changes included | Speed cycles saved | Faster / slower | Size bytes saved | Smaller / larger |
|---|---:|---:|---:|---:|
| General, no prior losses on either metric | 0.978% | 11 / 0 | 0.208% | 28 / 0 |
| Also include specialized trials below 1% | 1.108% | 13 / 0 | 0.251% | 43 / 0 |
| Also allow tradeoffs on the other metric | 1.157% | 17 / 0 | 0.822% | 406 / 0 |

Each cell compares a new combination with unchanged uc80 0.10.5 at `1ae1ec0` over 500 correct pairs, including ties. The columns describe separate compiler presets. All three size rows include the faulty path analyses. With both removed, the remaining general index change shrank five programs. Including the specialized tested-byte optimization as well saved 0.059% across 500 programs. Forty images shrank, and no cycles or image bytes increased. Thirty-five of those programs use the same [in-memory input helper](../bench/early_unix/streams.py). These are measurements of the combinations. A pass still needs its own control, correctness evidence and applicable threshold.

## Why the answer is smaller than it looks

- **The speed gains are concentrated.** Two string searches share one implementation. The other three biggest gains are two related grid algorithms and knapsack. These five programs account for 93.4% of the general speed saving on the log scale used by the geometric mean. Omitting the string pair leaves 0.413% over 498 programs. Omitting all five leaves 0.065% over 495. Both are sensitivity checks. The main result includes every correct pair.
- **Some transformations compete for exactly the same work.** In the 500-pair studies induction improved the same three programs as row hoisting and the same fourth program as stride reduction. Multiplying the five historical speed ratios for typed arithmetic, rows, induction, stride and register reuse predicts 1.298% under an independence assumption. Their actual combined saving was 0.962%. Adding induction, stride and register reuse to typed folding and row hoisting bought only 0.048 percentage points. In knapsack, maintaining a changing offset cost 16,386,383 cycles versus 15,803,518 with row hoisting.
- **The specialized increment came from two inputs.** Compared with the general group, adding specialized speed passes changed only `od` and `bcd`. Reusing a remainder saved 189,557 cycles in `od`. Moving a mask and combining range checks together saved 147,437 cycles in `bcd` and cost two bytes of uninitialized storage. Omitting just the shared string pair takes the combined speed result down to 0.544%.
- **Competitor gaps were usually larger.** Of the 93 previous speed losses, nine improved under the general group. All nine remained losses. For example, knapsack fell from 33,613,508 cycles to 15,803,518, while the fastest passing competitor needed 10,424,496. Speed wins against the [five archived compilers](corpus_peers.md) stayed at 395 of 488 with or without the specialized changes. Size wins went from 422 to 425 with the faulty passes included. Folding constant indices alone took the count to 423 by winning `ls-mode`. Adding tested-byte reuse also won `sort-lines` for 424. Twelve correct programs with no passing peer still count in the geometric means.

## What the wider combinations cost

Allowing increases in the other metric added just 0.048 percentage points of speed saving over the group that includes specialized passes. Four images grew, by 2 bytes in `algo-119`, 3 in `lib-strtol`, 30 in `algo-63` and 45 in `algo-62`. Uninitialized storage increased by 4 bytes in `algo-63` and 2 each in `ex-diamond` and `bcd`. The extra speed win against a peer was `algo-63`, from 14,955 cycles to 13,911 against 14,372 for the fastest peer.

In size mode the wider combination shrank 406 images and raised the peer win count to 428, including one former tie. It still includes both incorrect passes. The one slowdown was `lib-memset`, whose image shrank from 625 to 615 bytes while its execution rose from 15,395 to 15,644 cycles. The [earlier alignment check](joint_selection.md) showed why moving the buffer can reverse a cycle gain. The joint selector alone already saved 0.573% of image bytes and shrank 400 programs, making it the strongest candidate for further general size work.

I would pursue broader reuse of addresses in the loop optimizer and better instruction selection for size. A useful next test is whether they can improve unrelated applications with runtime inputs. The current evidence gives little reason to maintain all these passes or relax the individual thresholds.

## What went into the builds

I screened the [five initial trials](corpus_trials.md), [general](optimization_followup.md), [runtime](optimization_next.md) and [address](address_optimization.md) studies and the [whole-loop](region_allocation.md), [partial](partial_allocation.md) and [joint](joint_selection.md) allocators. I also recovered the [earlier Unix prototypes](peer_passes.md#experiments-left-out) from local experiment files. The original reports use different compiler revisions. The Unix results had only 138 scored pairs. I used the old measurements to decide which experiments to include and rebuilt the combinations on the same current compiler.

The strict screen requires a positive saving below 1% in the intended metric and **no individual increases in either cycles or image bytes** in that preset's original trial. It says nothing about build cost, stack usage or correctness outside those inputs. The wider screen permits losses on the other metric. General and specialized changes remain distinct under the [retention policy](optimization_policy.md). Specialized trials missed their independent-example requirement. Their small suite averages were incidental.

| Group added | Speed preset | Size preset |
|---|---|---|
| General, 500-pair trials | Fold typed arithmetic and type sizes, hoist row addresses | Propagate branch and pointer facts |
| General, older trials | Fold constant scaled indices, hold an automatic variable in BC across selected calls | Fold constant scaled indices, propagate non-null addresses and field values |
| Specialized, 500-pair trials | Reuse the remainder of a 32-bit division | None |
| Specialized, older trials | Hoist a bit mask, combine signed range checks | Reuse a tested byte before advancing its pointer |
| Trades on the other metric | Reduce repeated index products, maintain induction offsets, reuse registers locally | Joint instruction selection and register allocation |

The broad speed combination runs induction first, then hoists remaining invariant rows. The stride pass can then see any remaining products during ordinary loop-invariant code motion. This is a fixed order for every program. The newer path pass precedes the older field pass, and the joint selector runs after instruction sharing. The compiler receives no program names, measurements, profiles or expected answers to make these decisions.

| Result label | Included changes |
|---|---|
| `strict` | General changes from the 500-pair studies |
| `strict-div` | Same, plus the specialized division change in speed |
| `target` | `strict` plus changes with tradeoffs on the other metric |
| `target-div` | `target` plus the division change in speed |
| `full` | `strict` plus older general changes |
| `full-plus` | `full` plus specialized changes meeting the same screen |
| `full-target` | `full-plus` plus changes with tradeoffs on the other metric |
| `index` | Remaining general size change after excluding both incorrect path analyses |
| `index-plus` | `index` plus specialized reuse of a tested byte in size mode |

I excluded trials already in production, trials with zero gains and trials with a regression in the target metric, including the joint selector in speed mode. Its [one alignment-related slowdown](joint_selection.md) still counts. The older tested-byte change saved **1.745%** in speed and so lies outside the sub-1% question for that preset. Many of its wins came from a single shared input routine. The original 0.10.4 audit measured existing production code, so those passes would not be additions.

## Correctness checks outside the scoring set

Three small C cases demonstrate why seeing no downside in a score table is insufficient. Each program prints `B` followed by a newline on the host and on unmodified uc80. I ran the two size prototypes separately. The [regression cases](../tests/test_cumulative_trial.py) preserve the expected behavior for the compiler and both combinations without the path passes.

| C operation | Newer path pass alone | Older field pass alone | Cause |
|---|---|---|---|
| `int x = 1;` followed by `if ((x = 0) || x)` | Wrong | Correct | The assignment completes before the second operand reads x. The analysis reused the earlier value of one. |
| Assign two different structs, then copy one over the other and test a field | Correct | Wrong | Copying the entire struct invalidates the prior field value. |
| Store `257u` into an eight-bit unsigned field and compare it with one | Correct | Wrong | The stored value is one after conversion. The analysis kept the original constant. |

These errors invalidate the affected size configurations even when every scored output is correct. They are confined to the experimental packages. A future implementation needs to respect sequencing, invalidate dependent facts on aggregate writes and apply the destination type's conversions before reasoning about stored values.

## Do the gains travel?

I repeated twelve application drivers outside the 500 scored pairs, using three runtime inputs per library. These are additional examples from earlier compiler studies. They have been seen before and cannot serve as a blind validation set. I compared unchanged uc80, `strict`, `full`, `full-plus` and `full-target` in both presets. For each setting I compiled the driver once per preset and compared all three emulator outputs with native C.

**Every experimental speed image matched the control byte for byte.** The first three size combinations also matched their controls. The broadest combination saved 0.365% in image bytes across the twelve libraries, with one vote per library. No input took more cycles in that size comparison. This evidence is consistent with the wider reach of the joint selector, which only enters the last of these four experimental configurations.

| Library | Control bytes | Broadest size combination |
|---|---:|---:|
| FastLZ | 1,804 | 1,795 |
| cobs-c | 1,027 | 1,025 |
| heatshrink | 2,240 | 2,232 |
| inih, function form of isspace | 1,980 | 1,960 |
| jsmn | 1,897 | 1,894 |
| libb64 | 1,264 | 1,264 |
| rxi/map, explicit size_t casts | 1,954 | 1,949 |
| minmea | 516 | 513 |
| nanoprintf | 2,868 | 2,858 |
| picohttpparser | 3,093 | 3,073 |
| smaz | 4,561 | 4,553 |
| utf8.h | 5,521 | 5,513 |

All 360 executions in the listed configurations matched native output. Thirty additional runs with the original inih macro produced extra line breaks, including all six control runs. The [existing isspace problem](partial_allocation.md) reproduces when its argument decrements a pointer. Invoking the library function instead gave the expected output on every build. I used the [explicit size_t casts for map](joint_selection.md#existing-wrong-code-in-the-map-test) from that earlier study because the unmodified expression already miscompiled. Other drivers include [the checksum and encoding cases](region_allocation.md), JSON tokenization, packet framing and compression. These runs contribute no points to the full-suite results.

## Verification and reproduction

The [driver](../bench/cumulative_trial.py) applies the original installers and the [recovered trials](../bench/experiments/peer_prototypes.py) to disposable copies of the same source tree. Both sides use the same libraries, compiler options, filenames, emulator and [reference outputs](corpus.md). A fresh unmodified control reproduced all 1,002 disabled builds from the [joint study](joint_selection.md), including binary hashes. The archive includes 16 configurations counting presets separately. Of 8,016 executions, 8,000 matched their expected output. V7 `exp` reproduced the known difference 16 times and was never scored. Only uc80 was rebuilt for the comparisons with peers.

The original test suite passed 5,050 tests with two skips for embedded build times and nine warnings, eight host comparisons and one pytest deprecation. All 13 new tests passed separately. The widest combination passed the early Unix check with 276 matches and the two known `exp` differences, Modbus, both loop checks, all 152 call-evaluation builds, the literal-output checks and all 119 Z80 Bench snapshot checks.

Compared with the archived 0.10.5 snapshot, the widest combination improved two of 17 speed workloads and ten of 17 size workloads. The rest tied on the intended metric. The geometric means fell by 0.004% in cycles and 0.578% in bytes over the empty program. The speed image for `pi32` grew from 1,248 to 1,259 bytes. The benchmark has its own measurement boundaries and contributes no points toward retention.

With the [standard setup](early_unix.md), validate the archive or repeat all combinations with the following commands. The fresh run writes to the ignored work directory by default.

```sh
python3 -m pytest tests/test_cumulative_trial.py
python3 bench/cumulative_trial.py --saved
python3 bench/cumulative_trial.py --check -j 6
```
