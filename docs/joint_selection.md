# Joint instruction selection and register allocation

17 December 2026 · [Detailed results](joint_results.md) · [Build records](../bench/results/joint_ir.csv.gz) · [Policy](optimization_policy.md)

> This trial used the earlier rule. The [1,000-program review](adoption.md)
> explains why both presets now enable this pass.

The [combined trial](cumulative.md) measures this size optimization alongside the other rejected changes.

**Leave this prototype disabled.** More than three quarters of the programs improved under each preset. The savings were generally small, with a geometric mean reduction of **0.402% in cycles** and **0.573% in image bytes**. The general optimization threshold is 1% on the corresponding metric.

| Preset and metric | Better | Same | Worse | Other metric |
|---|---:|---:|---:|---|
| Speed, cycles | 392 | 107 | 1 | 0.599% fewer bytes |
| Size, linked bytes | 400 | 100 | 0 | 0.296% fewer cycles |

All 1,002 disabled builds reproduced the [archived baseline](../bench/results/address_trials.csv.gz), including the executable hashes. In the full run 2,000 of 2,004 executions produced expected output. The known V7 `exp` mismatch occurred in both settings and both modes. Each score includes 500 correct pairs, including twelve programs without a passing peer.

Replacing the two largest gains with ties leaves 0.352% fewer cycles and 0.555% fewer bytes. Removing the three related string routines with the largest cycle savings leaves 0.332% fewer cycles across 497 pairs. Gains remain positive and below 1% when omitting any one source family.

Even a perfect per-program choice among the baseline, this trial and the [previous partial allocator](partial_allocation.md) would save only 0.751% in cycles and 0.881% in bytes. That is a ceiling on choosing among those existing binaries. It does not measure running the two transformations together.

## Why the peer ranking barely moved

I compared each new build with the fastest or smallest passing result among the [five archived peers](corpus_peers.md). Only uc80 was rebuilt. Among the 488 programs with a passing peer, speed wins went from **395 to 397**. Size wins went from **422 to 427**, including one former tie.

- Speed improved in 75 of the 93 previous losses. Only `ex-sieve` and `swab` overtook the fastest peer.
- Size improved in 52 of the 65 previous losses. `algo-230`, `algo-700`, `ls-mode` and `sort-lines` overtook the smallest peer. The prior tie on `algo-10` also became a win.

The median speed loss needed a 15.90% cut to tie. The median saving among those losses was 0.075%. For size, the corresponding figures were 8.64% and 0.554%. Small improvements were common. Most gaps were much larger.

## What the trial changes

I classified this as **one general optimization**. The [trial driver](../bench/joint_trial.py) installs the [selector](../src/uc80/joint_ir.py) only in a disposable copy of uc80 0.10.5 at `1ae1ec0`. Both sides run that compiler with identical libraries. The control adds only `--no-joint-ir`. The previous [partial allocator](partial_allocation.md) stays off on both sides. Neither profiles nor program names enter the selector.

The existing backend generates code as usual, including loop rotation for speed and sharing repeated instruction sequences for size. The selector then reconsiders complete straight-line regions of the generated functions. This allows it to compare the final instructions without changing which loops get rotated or which sequences are shared. It cannot reverse decisions already made about the expressions to compute, which locals live in memory or where to branch.

1. **Recover values.** Represent each register byte by a value number. A pair holds two numbers. Track constants, byte and word loads, stores, stack operations, register exchanges and arithmetic. A write invalidates earlier memory facts. Preserve the order and values of stores, pushes, pops and flag-producing operations.
2. **Choose instructions and destinations together.** Consider alternative register pairs for a pointer, instructions with a memory operand, immediate bytes of word constants and direct uses of existing register values. Merge identical register layouts. Keep up to eight layouts after each operation, with a preference for low cost and few outstanding moves. The search is bounded and can discard a profitable choice.
3. **Pay for exits.** Use control-flow liveness to restore the required register bytes. Count the copies and decline layouts requiring extra spill or swap code. The original region remains available as a fallback. Require a strict reduction in estimated cycles for speed or instruction bytes for size. Neither setting may lengthen a region, which protects the reach of relative branches.
4. **Check the replacement.** Interpret the emitted instructions again. Require the same live register values and ordered effects, including the inputs to flag producers. Leave unsupported operations to the original backend. Calls, branches, fixed relative-jump spans and labels divide the code into separate regions. Exclude functions marked for volatile accesses, assembly barriers or disabled optimization. The symbolic check and candidate generator share a model, so execution on the emulator is an important independent check.

For example, the following two lines copy a pointer so a third line can load a byte. When H and L are dead afterwards, `ld A,(BC)` alone does the job.

```asm
ld H,B
ld L,C
ld A,(HL)
```

For a 16-bit comparison, the selector can fold two loads into the subtraction. The high-byte operation still consumes the carry from the low-byte operation.

| Original | Candidate |
|---|---|
| `ld D,(IX+1)` | |
| `ld E,(IX+0)` | |
| `ld A,L` | `ld A,L` |
| `sub E` | `sub (IX+0)` |
| `ld A,H` | `ld A,H` |
| `sbc A,D` | `sbc A,(IX+1)` |

## Where the savings came from

I replayed the selector on each changed function and checked that the reconstructed assembly matched the trial, allowing for symbol declaration order. I then used source maps and instruction profiles to locate the corresponding instructions in the control binaries. For each changed speed binary the [profiling emulator](../bench/early_profile.py) reproduced the original emulator's output and cycle count. For each changed size binary reassembly with debug mapping reproduced the original object file.

| Coverage | Speed | Size |
|---|---:|---:|
| Changed executables | 397 | 400 |
| Changed functions | 973 | 871 |
| Rewritten regions | 1,684 | 1,449 |
| Instructions in those regions before → after | 22,774 → 20,616 | 15,566 → 13,697 |
| Median original instructions per region | 8 | 8 |
| Mean share of original cycles or image bytes in those regions | 4.94% | 5.66% |

A region can change in many programs and still account for little of the total cost. Of the 1,684 rewritten speed regions, 134 never ran on the measured inputs. Cutting the original cost of every affected region uniformly by 20%, with everything else fixed, would save 1.001% of cycles and 1.145% of bytes.

**Most gains came from using registers differently.** The selector often avoided exchanging DE and HL, loading constants or copying individual bytes between registers. It sometimes added a register copy to use a cheaper operand elsewhere. In speed mode 79 programs executed fewer explicit memory loads. Counting arithmetic instructions with memory inputs as reads too, 53 programs executed fewer of those combined operations. Folding a load into an addition can save a temporary while still reading the same byte.

| Instruction count | Speed programs with fewer / more executions | Size programs with fewer / more instructions |
|---|---:|---:|
| Register-to-register byte loads | 148 / 76 | 159 / 105 |
| DE and HL exchanges | 228 / 1 | 209 / 0 |
| Immediate loads | 224 / 0 | 259 / 0 |
| Explicit memory loads | 79 / 1 | 52 / 0 |
| Loads plus arithmetic memory operands | 53 / 1 | 33 / 0 |
| Pushes and pops | 0 / 1 | 0 / 0 |

The categories can overlap. Counts cover the linked programs. The combined row includes byte ALU instructions with memory operands. The selector preserves the number and order of pushes and pops in a region. The one dynamic increase came from an extra loop iteration.

### Check for dependence on test drivers

I apportioned the cost of each rewrite using the original execution counts for speed and instruction lengths for size. Crediting only changes outside `main`, `show_word`, `show_int`, `emit` and `show_float` gives an estimated **0.350% fewer cycles and 0.358% fewer bytes** across all 500 programs. This deliberately excludes some application code and can include other driver functions. It holds execution counts fixed. The contributions across all functions explain the measured deltas except for the alignment effect below.

The largest size gain was in `algo-485`, where `main` initializes a sequence of zeros and ones. Keeping zero in DE and one in HL saved 18 bytes of immediate loads at the cost of five extra bytes for stores. The image shrank from 253 to 240 bytes. This illustrates why a total size win can overstate the gain to the algorithm.

### The speed regression

The three largest cycle reductions came from related string routines. In `strpbrk`, using the pointer already in BC avoided 13,760 cycles of copies and cost 1,160 extra cycles in loads. The result fell from 98,449 to 85,849 cycles. In `strspn` and `strcspn`, keeping the existing loop rotation while choosing new operands saved 10.82% and 10.36%. The previous partial allocator had slowed both down.

In `lib-memset`, shortening the program by ten bytes moved a buffer from address 990 to 980. A 17-byte fill advances to a four-byte boundary before its word loop. The new alignment caused one extra iteration. Execution rose from 14,634 to 14,874 cycles, **1.64% slower**. To test the explanation I added zero through three unreachable padding bytes to each assembly in separate diagnostic builds.

| Address modulo four | Control cycles | Trial cycles |
|---|---:|---:|
| 0 | 14,922 | 14,874 |
| 1 | 14,634 | 14,586 |
| 2 | 14,634 | 14,586 |
| 3 | 14,922 | 14,874 |

Each matched alignment saved 48 cycles. The changed iteration count cost 288. All eight diagnostic executions produced the expected output. The score retains the unpadded 240-cycle regression.

The size build of the same program shrank from 625 to 615 bytes but rose from 15,395 to 15,644 cycles. The same four-alignment check on both size builds reproduced the outputs and showed a 48-cycle saving at each matched alignment. No other program had a cycle regression in either preset. Neither preset had an image size regression.

## Independent programs

I froze the selector before testing three additional libraries. The table reports separate speed and size runs with the pass enabled and disabled. Each driver uses three runtime inputs. All 36 executions matched native output in the configurations below. They are separate from the 500 pairs. The links identify the source revisions measured in this run. Future validation should use fresh projects.

| Application | Cycles off → on, three inputs | Speed saving | Image bytes off → on | Size saving |
|---|---|---:|---|---:|
| [picohttpparser](https://github.com/h2o/picohttpparser/tree/dd573d8fa9264c646a400e96ce9f07dea6f156e4) | 62067 → 61559, 57258 → 56918, 42810 → 42514 | 0.701% | 3093 → 3073 | 0.647% |
| [FastLZ](https://github.com/ariya/FastLZ/tree/b1342dabcf5257ab303743c9332fe75e9147a011) | 82438 → 81563, 82602 → 81957, 55687 → 55116 | 0.956% | 1804 → 1795 | 0.499% |
| [rxi/map](https://github.com/rxi/map/tree/d6c355fcfb35e5bf71905c0c28ccee34694b4a95) with explicit casts | 86360 → 86140, 70521 → 70286, 223620 → 223035 | 0.283% | 1954 → 1949 | 0.256% |

The HTTP driver checked two complete requests and a partial request. A small compatibility header supplied `ssize_t` as `ptrdiff_t` in `sys/types.h`. The FastLZ driver decoded blocks generated by the native compressor and checked the complete decompressed strings. The hash map driver inserted and updated words, looked them up, removed a key and checked every value again. The speed column uses the geometric mean over the three inputs. All measurements include the driver.

### Existing wrong code in the map test

The original map program returned incorrect values on two of three inputs with **both settings and both presets**. These eight failing runs are excluded from the table. The problem also reproduces in the installed compiler. With two-byte pointers, uc80 uses signed remainder in this expression from the map's node allocation.

```c
int offset = k + ((sizeof(void *) - k) % sizeof(void *));
```

For a five-byte key including the terminator, the offset must round up to six. The original expression evaluated to four, which lets the value overwrite the end of the key. Explicitly casting both `sizeof` results to `size_t` produced six, as did using `2u` on this target. I applied the casts only in a separate copy of the map source for the table. The expected outputs and production compiler are unchanged. This is a separate correctness issue.

## Validation and reproduction

The [focused tests](../tests/test_joint_trial.py) cover register choices, carry propagation, aliasing, volatile reads, calls, branches, fixed relative jumps, live exits and rejection of a deliberately wrong instruction. Four C configurations compare both settings with native results on six runtime inputs. The randomized tests assemble the original and replacement instructions into separate CP/M images. The emulator reports the live registers, flags and eight memory bytes after each block.

A larger run of the same generator used 16 batches of 256 blocks, seeds 312 through 327, with both presets. Of 8,192 candidate cases, 3,268 speed and 3,197 size cases changed. **All 6,465 changed cases matched** on the emulator. The generator exercises a subset of Z80 instructions and does not prove correctness for all possible programs.

The full existing test run passed 5,023 tests, with 2 skips for programs embedding the build time and nine warnings (eight host comparisons and one pytest fixture deprecation). All 27 new tests passed separately. The trial compiler passed 276 of 278 early Unix executions, with only the two known V7 `exp` differences. Modbus, both loop checks, all 152 call-evaluation builds and the literal-output check passed.

All 119 Z80 Bench snapshot checks passed. Compared with the archived uc80 0.10.5 snapshot run, 11 of 17 speed workloads used fewer cycles and ten size workloads used fewer bytes over the empty program. The others tied. The geometric mean savings were **0.881% in speed cycles** and **0.578% in size bytes**. These figures use the benchmark's own measurement boundaries and do not determine retention.

With the [standard tools and sources](early_unix.md), check the stored comparisons or reproduce the full run. The driver creates a temporary compiler package. The installed compiler has no trial switch.

```sh
python3 -m pytest tests/test_joint_trial.py
python3 bench/joint_trial.py --saved
python3 bench/corpus.py --saved bench/results/joint_ir.csv.gz --disable joint-ir
python3 bench/joint_trial.py --check -o bench/_work/early/expanded/joint_ir.csv.gz
```

## What remains worth trying

The selector has little room to improve by removing stack traffic confined to these regions. I counted balanced pushes and pops of register pairs within uninterrupted sequences supported by the selector in the control builds. There were 1,041 such pairs in the speed builds and 841 in the size builds. Even giving those instructions zero cost would save just **0.856% in cycles and 0.282% in bytes** at fixed execution counts and layout. This calculation says nothing about saves across calls or branches.

An exploratory analysis of compiled functions found that direct loads from shared storage and IX slots accounted for an average 7.78% of speed cycles and 4.50% of image bytes. The shares among prior peer losses were 10.43% and 6.21%. I tracked whether the same slot and width had already been read or written on every incoming path, discarding facts at calls, unrecognized writes and other possible aliasing operations. Repeated loads within a single supported sequence were just 0.23% of cycles and 0.15% of bytes. Repeated loads spanning at least one boundary accounted for 1.18% and 0.47%. These are opportunities to investigate. A prior access does not guarantee the value is still in a register.

I would next test **eliminating repeated computations before lowering**, beginning with pure typed expressions in loops. Preserve the first evaluation on its original path, prove the inputs unchanged, and charge for longer live ranges and any spills. Measure call reuse separately because it also needs proof about memory and side effects. Keep this selector disabled for those comparisons. Use the same full controls and new applications with runtime inputs.
