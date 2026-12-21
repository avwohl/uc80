# Partial register allocation across branches and calls

17 December 2026 · [Per-program results](partial_results.md) · [Build records](../bench/results/partial_ir.csv.gz) · [Optimization policy](optimization_policy.md)

> This trial used the earlier rule. The [1,000-program review](adoption.md)
> explains why both presets now enable this pass.

The [follow-up experiment](joint_selection.md) chooses instruction forms and register assignments together after loop rotation and instruction sharing.

**Keep the prototype out of both presets.** It saved 0.382% in cycles and 0.493% in linked image bytes across 500 correct pairs per preset. Both fall short of the 1% rule. Even choosing the better of the two binaries separately for every program after measuring them would save only 0.436% and 0.506%, respectively. Improving the selection rule alone cannot get this set of alternatives over the threshold.

| Preset and metric | Better | Same | Worse | Other metric |
|---|---:|---:|---:|---|
| Speed, cycles | 159 | 313 | 28 | 0.559% fewer bytes |
| Size, bytes | 222 | 268 | 10 | 0.647% fewer cycles |

Of the 2,004 builds, 2,000 produced expected output. The four V7 `exp` results reproduced the known mismatch. All 1,002 controls matched the [previous measurements](../bench/results/address_trials.csv.gz), including executable hashes.

Replacing the two largest improvements with ties still saves 0.332% of cycles and 0.455% of bytes. The savings remained positive and below 1% when I left out each of the six source families in turn.

## Why so few peer wins changed

Among 488 programs with a [passing peer](corpus_peers.md), speed wins rose from 395 to 398 and size wins rose from 422 to 425, with one size tie. The peer measurements are archived. Only uc80 was rebuilt.

- **Speed.** Of 93 previous losses, 41 improved, six slowed down and 46 had the same cycle count. Only 15 started within 5% of a tie, measured as a fraction of uc80's cycles. Only `algo-242`, `s_copy` and `strcmp` overtook the fastest peer.
- **Size.** Of 65 previous losses, 35 shrank, five grew and 25 had the same byte count. Only `ray-Vector3Max`, `ray-Vector3Min` and `sort-lines` beat the smallest peer. The two vector functions are closely related.

Among executables that changed, median improvements were 0.31% for speed and 0.69% for size. Among the original speed losses, 31 needed a cut of more than 25% just to tie. A small improvement to many programs can leave most rankings unchanged.

## What the trial measures

The [whole-loop attempt](region_allocation.md) could only handle an entire loop or leave it alone. This [prototype](../src/uc80/partial_ir.py) can keep a single value in a register over part of a function. It starts with the machine operations left by the existing local allocator. Ordinary code generation still chooses instructions and emits loop labels. The peephole optimizer and loop rotation still run afterwards.

I classified this as one **general optimization** before scoring. The [installer](../bench/partial_trial.py) makes a private compiler copy from uc80 0.10.5 at `1ae1ec0`. Both builds use that copy and the same libraries. The control adds just `--no-partial-ir`. No input, profile, test name or peer result influences allocation. The [policy](optimization_policy.md) requires a 1% geometric mean saving in speed cycles or size image bytes for the corresponding preset, with no correctness regressions. The comparisons include the twelve programs without a passing peer.

### Keeping part of a live range in a register

The intermediate representation attaches a virtual operand to direct reads and writes of eligible locals and stack arguments. Indexed frame accesses use bytes. Shared storage uses bytes or words, with separate words for wide integers. An address escape disqualifies the entire object. The trial skips volatile and already allocated locals. It leaves unsupported functions unchanged, including ones with inline assembly, indirect jumps or unrecognized address expressions.

Each instruction has control successors, register reads and writes, and flag effects. Each live virtual operand can be in memory, in a register with a valid memory copy, or in a register with a stale memory copy. For each candidate register the compiler solves a minimum cut on this graph. Keeping a value in a register avoids memory instructions. Copies, entry loads, reloads and spills have costs. A write can leave memory stale only until a path needs the memory copy again. A dead value needs no store.

The allocator checks scratch-register liveness at byte granularity. Two paths can share an existing register value at a join only with proof on every incoming path. Partial accesses require current memory. Calls force a memory boundary for live values. The code before and after a call can use different registers. The trial inserts transfers only where it can execute them on the right edge and preserve live flags. It leaves relative jumps over fixed byte spans intact.

The compiler compares the complete rewritten instruction stream with its previous choice. Speed uses estimated cycles and static loop weights. Size uses instruction bytes. It accepts strict local improvements, recomputes liveness and considers the next operand. The cut is optimal only for that operand and register under those assumptions. The order is greedy. Later layout changes, library inclusion, peepholes and actual branch frequencies can reverse a decision.

## Where the gains came from

The unit of allocation matters. The [earlier trial](region_allocation.md) changed eight speed executables and ten size executables. The new trial changed **207** and **234**, respectively. Most programs still kept the same measured score.

| Reach in the disabled binaries | Speed | Size |
|---|---:|---:|
| Programs with a candidate | 347 | 362 |
| Functions with a candidate | 726 | 753 |
| Mean share of cycles or image bytes in those functions | 23.08% | 18.65% |
| Mean share in matching local transfers | 5.86% | 3.78% |
| Same transfers outside main and common output routines | 5.04% | 3.47% |
| Mean transfer share in programs that lost to peers | 8.97% | 5.74% |

I used a read-only diagnostic in the temporary compiler to record candidate addresses by function before allocating and matched them against direct `ld` instructions in the original assembly maps. The speed weights come from executed instruction cycles. The size weights come from instruction lengths. Reassembling with map information reproduced the original objects. Each percentage is an arithmetic mean of program fractions, including zeros. A matching address is a proxy for opportunity. Final code may use a slot differently, and even a redundant load can require a register copy.

In a preliminary inventory limited to the regular allocator's remaining candidates, direct transfers averaged 3.82% of cycles and 2.95% of bytes. Adding stack arguments and wider integer slots raised coverage to the values above. This is a change in estimated reach. Only the complete allocator was scored.

If everything else stayed fixed, cutting those matching transfers uniformly by **16.9%** for speed or **26.2%** for size would bring the corresponding geometric mean down by 1%. Those are hypothetical savings. They ignore the cost of using the registers.

### What actually changed

For each changed speed binary I checked that the [profiling emulator](../bench/early_profile.py) reproduced the output and cycle total. For each changed size binary I mapped the assembled instructions in the linked image. The figures below are percentage points of the original program cost, averaged over all 500 programs. Positive contributions are savings. Their sums use arithmetic means and can differ slightly from the policy figures.

| Instruction group | Speed cycles | Size bytes |
|---|---:|---:|
| Direct memory | +0.272 | +0.474 |
| Indexed memory | +0.191 | +0.041 |
| Register copies | −0.073 | −0.097 |
| Calls and returns | −0.005 | +0.109 |
| Jumps | −0.013 | +0.024 |
| Stack and remaining instructions | −0.001 | −0.063 |

- In `qsort`, the compiler reused the two bytes of a local across a comparison and branch. The speed build saved 17,328 cycles in indexed accesses and spent 1,912 more on register moves and 438 more on jumps. It fell from 119,642 to 104,664 cycles. The size build fell from 844 to 784 bytes.
- In `lib-strcmp`, a reload formerly on the exit path moved into a repeated comparison. Direct transfers cost 416 extra cycles. Total cycles rose from 6,576 to 6,986, the largest relative slowdown. The distinct Unix `strcmp` improved.
- In `strcspn` and `strspn`, moving a store across a loop label made the later rotation pass skip the outer loop. Each spent 2,430 extra cycles on jumps. Disabling rotation on both sides tied each pair at 135,679 and 168,679 cycles, respectively. Across the 20 programs where the number of rotated loops changed, 16 had fewer and four had more. All 40 diagnostic executions matched expected output. The normal results include these interactions.
- **All ten size regressions reversed when I disabled outlining on both sides.** This pass replaces repeated instruction sequences with shared subroutines. In `algo-807`, the change saved eight bytes before outlining, from 1,111 to 1,103. Outlining saved 54 bytes in the control and 29 in the trial. The final image grew from 1,057 to 1,074 bytes. I also checked the two largest relative size gains with outlining disabled. Both remained gains. All 24 diagnostic runs matched the expected output.

## Independent application checks

I froze the compiler before running these three additional projects. Each driver reads three inputs at runtime. Savings use the geometric mean of the three speed ratios and a single linked image comparison for size. The program includes the driver. These checks do not enter the 500 pairs or change the policy decision. They are now development cases.

| Library and measured revision | Cycles off → on for each input | Speed saving | Bytes off → on | Size saving |
|---|---|---:|---:|---:|
| [inih](https://github.com/benhoyt/inih/tree/523093ea012a3591550a676f9d811557a1243ee0) with function `isspace` | 118209 → 116714, 95802 → 94535, 82634 → 81610 | 1.275% | 1980 → 1958 | 1.111% |
| [utf8.h](https://github.com/sheredom/utf8.h/tree/470c80dabf32bbb92ec98aa8efe423f72c2d877e) | 33702 → 33556, 42016 → 41815, 42707 → 42550 | 0.426% | 5521 → 5488 | 0.598% |
| [nanoprintf](https://github.com/charlesnicholson/nanoprintf/tree/9ce81d0ecd72e17ba2a4b8ab0110ccaad7aa6346) | 80560 → 79600, 88088 → 86772, 80753 → 79489 | 1.417% | 2868 → 2770 | 3.417% |

The drivers checked INI sections, values and errors, UTF-8 length, validity and uppercasing, and integer and string formatting with width and precision. The UTF-8 header needs a supported compiler macro. Its driver selected the IAR compatibility declarations for uc80. The formatting driver disabled floating point. All 36 executions in the table matched native output with both presets and both allocator settings.

**Separate existing correctness issue.** All twelve original `inih` runs produced extra line breaks on both sides. The library passes `(unsigned char)(*--end)` to [`isspace`](../src/uc80/lib/include/ctype.h), whose macro can evaluate the argument six times. A small reproduction in the installed compiler with the pointer initially just past the newline in `"ABCDEFG\n"` returned false and left it at offset 2. The host returned true at offset 7. Using `#include <ctype.h>` followed by `#undef isspace` before including `ini.c` selects the existing library function. That fixed both the reproduction and the twelve parser comparisons without changing the upstream source, expected output or compiler. The table uses only that separately identified configuration.

As a rough compile-time check I timed just the compiler on each library and preset twice in each setting, alternating the order. The geometric mean of the six CPU time ratios rose by 2.6%. Individual changes ranged from −4% to +6%. The machine was busy with other tests. This small sample is insufficient for a precise compile-time estimate.

## Correctness checks

The full existing test run passed 5,004 tests. Two tests skipped programs that embed the build time. There were nine informational host comparison warnings. All 19 new trial tests passed separately. The enabled compiler passed 276 of 278 early Unix executions, with the known V7 `exp` differences in the two presets. Modbus, loop IR, loop evaluation, all 152 call-evaluation builds and the four literal output programs passed.

A separate stress test generated 10,000 small control-flow graphs with conditionals, different live register bytes, calls and mixed byte and word accesses. For each changed schedule I checked six initial states in a small instruction interpreter. All 114,288 comparisons agreed on final registers, zero flag and call arguments. That interpreter covers a subset of Z80 operations. The compiled runtime tests use the actual emulator.

All **119 Z80 Bench snapshot checks** passed. Relative to the stored 0.10.5 run on the same snapshot, six of 17 workloads ran faster in speed mode and ten were smaller in size mode. The others tied on the corresponding metric. The geometric mean changes were 0.231% fewer cycles and 0.830% fewer bytes over the empty program. The size build of `aes256` took 35,824 more cycles while shrinking by seven bytes. These are separate comparisons using the benchmark's measurement boundaries.

## What to try next

The most promising next experiment is to let **instruction selection and register allocation choose together**. The current trial can move a value into an unused register. It cannot change which temporary the original instruction sequence needs. For example, a byte loaded through a pointer might be consumed directly from `(HL)`, or a word comparison might use the existing high and low bytes instead of materializing a pair. Give each operation a small set of legal forms with their input, output, flag and clobber requirements. Carry several choices through a basic block so an early use of HL can be weighed against the next pointer access. Charge for live values at block boundaries.

First measure how often those choices remove actual loads, copies or spills. Compare the complete candidates after rotation and instruction sharing. Leave the normal backend available for unsupported operations. This experiment would need its own paired run, independent applications with new inputs, and the same 1% rule. The transfer counts above motivate the experiment without establishing that it will pass.

## Reproduction

With the [usual toolchain and source setup](early_unix.md), the first two commands check the stored results. The last command repeats the full paired run in a temporary compiler package. The installed compiler has no trial switch.

```sh
python3 bench/partial_trial.py --saved
python3 bench/corpus.py --saved bench/results/partial_ir.csv.gz --disable partial-ir
python3 bench/partial_trial.py --check -o bench/_work/early/expanded/partial_ir.csv.gz
```

The [tests](../tests/test_partial_trial.py) compare the graph solver with exhaustive enumeration, exercise transfers around branches and calls, check address escapes and relative jumps, and compare generated code with native execution on six runtime inputs with shared and stack storage. The offline test checks the controls and regenerates the [result tables](partial_results.md).
