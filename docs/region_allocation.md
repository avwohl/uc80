# Register allocation before loop instruction selection

17 December 2026 · [Paired results](region_results.md) · [Build records](../bench/results/region_ir.csv.gz) · [Optimization policy](optimization_policy.md)

The [follow-up trial](partial_allocation.md) lets a single value stay in a register over part of a function, including branches and loops with calls.

**Leave this trial out of both presets.** Across 500 correct pairs the speed builds used 0.033% more cycles and the size builds occupied 0.051% more bytes. Even substantial improvements within the selected functions would affect too little of the suite. The installed compiler remains unchanged.

| Preset and metric | Better | Same | Worse | Change to the other metric |
|---|---:|---:|---:|---|
| Speed, cycles | 5 | 492 | 3 | 0.060% more bytes |
| Size, image bytes | 0 | 490 | 10 | 0.299% fewer cycles |

All 1,002 disabled builds reproduced the [previous measurements](../bench/results/address_trials.csv.gz), including binary hashes. Of the 2,004 builds, 2,000 gave the expected output. Only the known V7 `exp` mismatch occurred in both modes on both sides. The twelve correct programs without a passing peer still count toward retention.

Against the [five archived peers](corpus_peers.md), only `s_copy` changed winner. The speed build beat SDCC's 83,347 cycles, raising uc80's wins from 395 to 396. The size build grew from 341 to 352 bytes, losing to SDCC's 347 bytes and taking size wins from 422 to 421. Choosing the faster build after seeing each result would save just 0.019% across the full suite.

## Question and control

How much does it help to assign registers while the compiler can still choose the instructions for a loop? The [ordinary allocator](register_locals.md) starts with instructions that already use register pairs for scratch space. The earlier [free-register experiment](optimization_followup.md) found little room for improvement at that stage.

I classified the new allocator as one **general optimization** before measuring it. Both sides use the same private copy of uc80 0.10.5 at `1ae1ec0`. The control adds only `--no-region-ir`. The speed metric is total CP/M cycles. The size metric is linked bytes excluding BSS. The threshold is a 1% reduction in the geometric mean of each metric separately over the full [inventory](corpus.md), with no correctness regressions. Peer scores play no role in this decision.

## What the prototype does

The [trial](../bench/experiments/region_ir.py) translates an innermost loop to typed operations on virtual registers before emitting Z80 instructions. It covers byte and word locals, byte pointers, indexed reads and writes, increments, selected arithmetic, comparisons, short-circuit tests, branches, `break` and `continue`. It considers assignments to HL, DE and BC, leaving A for arithmetic. An indexed access needs HL. A word addition favors HL because the Z80 can add another pair directly. Byte locals use the remaining register halves.

A value has the same home on both sides of each branch and around the back edge. Every written local is stored at the common exit. The front end rejects unsupported operations, exposed or volatile locals, calls, nested control it cannot represent and assignments exceeding six register bytes. It finishes validation before writing any assembly. Ordinary lowering handles every rejection. Existing specialized loop paths still get the first opportunity. The [installer](../bench/region_trial.py) only operates on a disposable compiler copy.

This tests one conservative design. It requires all loop values to fit simultaneously and avoids spills. It also uses the existing guard against later whole-function slot promotion when a loop carries live state in registers. Both choices limit the result.

## Why so few programs changed

In a separate diagnostic I counted the first failed condition each time the speed backend tried the new path. The 500 correct programs produced 1,844 attempts in 391 programs. These are compiler decisions, not dynamic executions. Existing special paths can consume loops before the trial sees them. The diagnostic assembly matched the measured builds after accounting for the order of two symbols in a `PUBLIC` declaration.

Only **14 attempts reached physical register assignment**. Ten succeeded across eight programs. Four needed more than the available register bytes. Adding spill code at that point could reach at most four more attempts in this run. Most rejections happened while representing expressions, types or control flow.

| First outcome | Attempts | Distinct programs |
|---|---:|---:|
| Call in an expression or statement | 996 | 181 |
| Unsupported or incompatible types | 299 | 192 |
| Expression where a simple local was required | 278 | 148 |
| Unsupported body statement | 97 | 65 |
| Local storage or exposure restriction | 77 | 46 |
| Other operand or operation restrictions | 73 | 53 |
| Too few values or no modified local | 10 | 9 |
| Insufficient register space | 4 | 4 |
| Accepted | 10 | 8 |

A program can appear in several rows. First failures depend on traversal order. Removing a restriction can simply expose another. In particular, 829 call-statement rejections match the counts of `RUN_TEST` expansions in 51 Exercism programs. The macro wraps calls in a single-pass `do ... while (0)`. Their frequency is a poor guide to the cost of real loops.

I also mapped the affected functions back to the original instruction profiles. As a deliberately optimistic calculation, subtract **all** cycles spent at instructions in those functions, holding everything else fixed. The geometric mean falls only **0.873%**. The corresponding calculation for the size preset, removing every mapped instruction byte from the affected functions, gives **0.641%**. This model keeps callees, shared sequences, data and the rest of the image fixed. It measures the limited reach of this particular selection rule. A different allocator could affect much more code.

## What happened inside the speed builds

- In `s_copy` the original copy loop repeatedly saves and reloads a source pointer. The trial keeps the two pointers and end address in three register pairs. Total cycles fall from 86,314 to 82,154, a 4.82% saving.
- In `strlen` the original loop already holds its pointer and count in registers. The trial adds entry and exit transfers. Its labels also bypass [loop rotation](../src/uc80/looprot.py), leaving a conditional and an unconditional jump in each iteration. Total cycles rise from 25,616 to 32,166, a 25.57% slowdown.
- With `--no-loop-rotate` applied to both sides in a separate diagnostic, the same `strlen` comparison is 30,666 versus 32,166 cycles. The difference drops from 6,550 to 1,500 cycles. This explains an interaction between passes. Neither diagnostic value replaces the normal score.

## Independent checks

I chose three projects outside the CP/M corpus and Z80 Bench and froze the allocator before examining their results. I excluded tiny-AES-c because Z80 Bench already uses it. Each additional driver consumes three different runtime inputs and prints the complete result or individual validity checks. Both presets and both settings produced 36 host-matching executions. Within each preset every pair was byte-identical. None of these application paths used the new allocator.

| Independently sourced code | Driver | Speed cycles, three inputs | Size bytes |
|---|---|---|---:|
| [libb64](https://github.com/libb64/libb64/tree/d86057c7382913ffc4ce82a9e71cec639267d130) | Encode prose, repeated text and punctuation | 71,870 / 65,025 / 30,750 | 1,264 |
| [minmea](https://github.com/kosma/minmea/tree/c43c9e7c5ed788122a9d8a5445679e1594f8a030) | Compute checksum and check valid, invalid and absent checksums | 53,129 / 38,589 / 36,585 | 516 |
| [heatshrink](https://github.com/atomicobject/heatshrink/tree/7d419e1fa4830d0b919b9b6a91fe2fb786cf3280) | Compress the same three texts as libb64 with static allocation | 485,041 / 244,365 / 239,917 | 2,240 |

The links identify the measured revisions for reproducibility. The minmea driver declares `timegm` for an unused upstream time conversion function. No time conversion was called or linked. The library sources were unchanged. These examples are now development data and are outside the retention score.

The [focused tests](../tests/test_region_trial.py) compare both builds with native C under shared and stack storage. They cover zero iterations, early exits, all six comparisons at signed boundaries, carry between bytes, pointer increments, indexing and rejections. A rejected program must also produce identical binaries. These tests exercise the implementation and provide no evidence of general performance.

The original suite had 4,994 passes, two skips for programs embedding build time and nine host comparison warnings. All ten new trial tests passed separately. The trial passed 276 of 278 early Unix runs with only the two known V7 differences. The Modbus, loop IR, loop evaluation, call evaluation and literal output checks passed. All 119 Z80 Bench snapshot checks passed with unchanged workload measurements.

## What to try next

I would change the unit of allocation. Let a short sequence of operations keep selected values in registers while the ordinary backend handles other instructions in the same loop. Represent reads, writes, flags and call clobbers explicitly at each boundary. Give the existing backend the same opportunity to rotate loops and allocate the surrounding function. Compare both schedules including the moves, spills and live exit stores each requires.

First collect the fraction of application cycles and bytes such regions can cover. Then measure allocation alone under the [same policy](optimization_policy.md) before adding further transformations. Avoid special cases for any of the functions above. Keep the inspected applications in the development set and reserve fresh projects for validation.

## Reproduction

The trial uses the existing compiler and libraries in a temporary package and calls the [corpus runner](../bench/corpus.py) for both settings. No trial option is added to the installed compiler. With the [usual tool and source setup](early_unix.md), run the focused tests and the paired experiment from the repository root.

```sh
python3 -m pytest tests/test_region_trial.py
python3 bench/region_trial.py --check -o bench/_work/early/expanded/region_ir.csv.gz
```

To review the saved measurements without rebuilding, use either of the following commands.

```sh
python3 bench/region_trial.py --saved
python3 bench/corpus.py --saved bench/results/region_ir.csv.gz --disable region-ir
```
