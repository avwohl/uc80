# Keeping a value in a register across a loop

17 December 2026 · [Peer diagnosis](peer_diagnosis.md) · [Policy](optimization_policy.md)

**Reject for both presets.** The compiler beat the peer on both original scan examples, but two gains accounted for most of the speed reduction. Replacing the two biggest improvements with ties left 0.07885% across the suite. The [complete results](loop_state_results.md) include every changed program and source family.

| Preset | Pairs | Wins | Losses | Cycles saved | Image saved |
|---|---:|---:|---:|---:|---:|
| Speed | 500 | 20 | 2 | 0.23790% | 0.00999% |
| Size | 500 | 9 | 0 | 0.16503% | 0.01080% |

All 1,002 controls matched the original source and binary hashes, output, status, BSS, image size and cycles. Both arms reproduced the two known V7 `exp` differences. No other outputs differed. The speed loss count against archived peers fell from 93 to 89 and the size loss count remained 65.

## Scope fixed before measuring

This is a **general** register allocation experiment for the CP/M speed and size presets. Starting from the final loop, choose a home for a private scalar at control-flow boundaries. Inside a block the register can also serve as a temporary if the required values are available again on every outgoing edge. Count the cost of entering and leaving the loop. Reject unmodelled effects, volatile or escaping storage, and conflicting assignments. Do not consult inputs, profiles, benchmark names or expected answers.

Use the same disposable compiler and libraries for both arms, adding only `--no-loop-state` to the control. Run all programs on each side. Score cycles for speed and loaded bytes for size. Report both metrics, including regressions, and compare against the 1% geometric mean rule for each preset. Check runtime inputs and unrelated application drivers separately. No change qualifies with a correctness regression.

## What each Z80 register can do

The [production allocator](register_locals.md) can assign locals to BC and DE or to B, C, D and E individually. IY can hold a hot pointer. IX usually addresses a frame and an unused frame can disappear. A is the accumulator. The new trial prices A as a temporary and adds HL, H and L as possible homes across branches. It leaves the previous IY decisions intact. The [bank experiment](bank_saves.md) measures alternate register saves independently.

I checked the archived [158 losses](peer_diagnosis.md) using the original binaries. Each entry below counts programs with at least one occurrence in generated functions, main or shared code. I excluded separate output functions, startup and library routines. Speed counts executed instructions. Size counts instructions present in the linked image, including paths that did not run.

| Instruction group | uc80, 93 speed losses | Winner | uc80, 65 size losses | Winner |
|---|---:|---:|---:|---:|
| Load or store A via BC or DE | 15 | 43 | 6 | 25 |
| Any IX instruction | 59 | 67 | 50 | 52 |
| Memory access through IX | 58 | 67 | 50 | 52 |
| Any IY instruction | 14 | 15 | 13 | 2 |
| Memory access through IY | 12 | 5 | 13 | 2 |
| IXH, IXL, IYH or IYL as a byte register | 0 | 0 | 0 | 0 |
| EXX | 0 | 1 | 0 | 0 |
| EX AF,AF' | 0 | 0 | 0 | 0 |

[Per-case measurements](../bench/results/peer_registers.csv) use the case numbers and hashes from the peer review. The figures are sums of T-states in speed mode and encoded bytes in size mode. BC/DE covers opcodes 02h, 0Ah, 12h and 1Ah. DDh and FDh identify IX and IY. The memory subset includes indexed CB operations and displacement loads, stores, updates and arithmetic. The step subset counts increments and decrements of the pair. EX denotes the DE/HL exchange, AF the AF exchange. The last two columns count executed cycles for the entire image in both presets. The six z88dk speed results use the same approximate map boundaries as the original review.

Only the sccz80 build of `ex-all-your-base` executed EXX in the winning application code, for 168 T-states. Including runtime and libraries, six winning speed images and eight uc80 speed images used either exchange. Bank switching is a genuine option even though it explains few peer wins. The 28 speed winners with BC/DE addressing absent from the corresponding uc80 application are a stronger lead. Opcode counts alone cannot establish a cause.

## How the loop trial works

The [private compiler](../bench/loop_state_trial.py) collects eligible local slots before the original allocator runs. [Loop allocation](../bench/experiments/loop_state.py) works on the late assembly after earlier passes have chosen the instructions and loop shape. The chosen value has one home at each block boundary, including the back edge. The selector may reuse that register between boundaries. It tracks value numbers and byte lanes, models exchanges, and tries different source operands and delayed pair increments. It replays a candidate against the required register values, memory effects and flag-producing operations. A stack word accessed only in pieces also permits a single byte to compete for a register.

A proven zero high byte on each side permits a low-byte equality test when only Z matters and the discarded registers are dead. A carry or borrow into the adjacent byte can become a word increment or decrement when neither the accumulator nor flags escape and no other edge enters the join. Both are ways to select instructions for the promoted value. The trial does not measure them as independent optimizations.

The pass requires a single fallthrough entry, no calls in the loop and one common continuation apart from direct returns. It loads the chosen value on entry, keeps back edges inside the new loop and routes continuing exits through any necessary writeback. Outside jumps to the old continuation bypass that writeback. It rejects code growth. The speed estimate charges setup and exit once and the body four times. The size estimate requires a shorter sequence. A loop with no legal proposal keeps its original text.

### What the compiler generated

In one byte search the original code tested the remaining count through IX, loaded the character into L and used a word subtraction for equality. With the count promoted to HL and the address in BC, the repeated path became

```asm
again:
    ld a,(bc)
    cp e
    jr z,save
    inc bc
    dec hl
    ld a,l
    or h
    jp nz,again
```

The initial zero check is still outside the loop. In a two-pointer comparison the selected instructions are `ld a,(bc)`, `cp (hl)` and `inc hl` before the branch. The increment preserves comparison flags and replaces a store and reload of the pointer.

[Machine tests](../tests/test_loop_state_trial.py) check both BC and DE addressing, ascending and descending counts, zero trips and carry or borrow across byte boundaries. They compare the pointer and both bytes of the remaining count to independently calculated values. Each direction uses eight lengths through 65,535 and seven hit positions. The 65,535 case always takes an early exit inside the test buffer. The other cases also include complete misses.

## What transferred

The speed trial changed 26 executables. Twenty ran faster, four tied and two slowed down. The changes turned four previous speed losses into wins. The compiler applies one rule to every source, with no hand-written assembly in the measured builds.

| Speed cycles | Control | Trial | Fastest archived peer |
|---|---:|---:|---:|
| `strcmp` | 50,672 | 34,932 | 50,210 |
| `lib-memchr` | 11,098 | 7,259 | 9,202 |
| `make-suffix` | 16,014 | 14,642 | 15,262 |
| `algo-242` | 18,893 | 18,413 | 18,734 |

The [whole-image traces](../bench/results/register_traces.csv) show 2,794 IX cycles falling to 210 in the byte search, with 252 new cycles for accumulator transfers through BC or DE. Among the original 93 speed losses only `lib-memchr` and `ecvt` started executing BC/DE addressing where the entire original binary had none. The two-pointer comparison already used BC. It gained by keeping the second pointer in HL.

Of the 28 cases where only the winning application used BC/DE addressing, the trial changed three images. They were `algo-242`, `bcd` and `mktemp`. None gained a BC/DE memory access. The win in `algo-242` shows why matching a competitor's register choices instruction for instruction is an unreliable goal.

**Two slowdowns.** `atoi` went from 7,269 to 7,397 cycles and `atol` from 43,810 to 43,938. Inspection shows why the body estimate overstates the savings. The sign update can run once on the path that leaves the whitespace loop. Hoisting its value makes even a path that sees no minus sign pay for an extra load and store. A better profitability check would first require that the expensive use can reach the back edge. Entry costs still matter for paths that can repeat but terminate early.

**Additional inputs.** All 17 runtime offsets in the string comparison ran faster, by 11.13% to 30.98%. The byte search used four different target bytes and lengths 0, 1, 6, 20 and 43. Twelve speed cases improved, four tied and four slowed by up to 1.13%. Size mode saved ten bytes on that driver, with twelve faster and eight slower inputs. Among the [twelve separate applications](bank_saves.md#other-runtime-inputs) only the inih function variant improved. The three extra algorithm extracts did not change. They use the same compiler controls as the full study and contribute no points to its score.

To rerun use `python3 bench/loop_state_trial.py -j 7`. The driver builds a temporary compiler and invokes `corpus.py --check --disable loop-state`. Use `python3 bench/loop_state_trial.py --saved` to regenerate the tables.
