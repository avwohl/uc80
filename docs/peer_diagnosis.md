# How the winning Z80 binaries saved work

17 December 2026 · uc80 0.10.5 at `1ae1ec0` · [All 158 comparisons](../bench/results/peer_diagnosis.csv) · [Diagnostic runs](../bench/results/peer_probes.csv) · [Isolated allocation trial](../bench/results/peer_calloc.csv.gz)

**Start with loop state and repeated work.** Two small register schedules beat SDCC in the original programs. Saving string lengths helped even in code where uc80 already won. Row address reuse more than halved knapsack time. The compiler needs to recognize when those choices are legal and profitable. These are diagnostic results. No compiler defaults, runtime files, reference results or scores changed.

The [five archived peers](corpus_peers.md) won 93 of 488 speed comparisons and 65 of 488 size comparisons. Across all 1,811 valid head-to-head pairs per metric, they won 126 and 73. The higher rate picks the best passing peer separately for each metric and program. LLVM-Z80 supplies 66 of the 93 fastest winners and 61 of the 65 smallest. SDCC supplies 21 and four, sccz80 four speed wins and 80cc two. FCC is outside this matrix. These CP/M measurements include startup, the driver, libraries and output. The separate Z80 Bench snapshot has different measurement boundaries.

I verified and replayed both sides of all 158 losses, covering 122 programs. The linked bytes and executed cycles reconcile for every case. **50 comparisons have a paired intervention**, including a few that disproved the initial explanation. Another 22 have a specific observed difference in helper use, instructions or calls. The remaining 86 identify where the cost accumulated. Pinpointing expensive instructions does not establish which compiler change will remove them.

## Why the largest losses can be misleading

If uc80 tied every loss and all other results stayed fixed, the 500-program geometric means would fall **8.073% for cycles and 1.863% for bytes**. Five speed results account for 32.6% of the sum of log ratios behind that cycle difference. All five reverse under small changes to the input boundary or source semantics.

| Program | Original uc80 / LLVM cycles | Diagnostic uc80 / LLVM cycles | What changed |
|---|---:|---:|---|
| `algo-367` | 183,182 / 1,532 | 215,502 / 266,922 | Read the number at runtime. The original peer passes a known result to output while uc80 executes 226 signed 32-bit multiplies. |
| `algo-2256` | 54,223 / 1,470 | 54,243 / 70,067 | Use 2,147,483,647 as the minimum search's initial upper bound. The original 64-bit maximum is outside this target's 32-bit long range. |
| `ray-Vector3Length` | 19,090 / 1,494 | 21,451 / 130,194 | Runtime vector component. The original peer caller outputs constants. |
| `ex-space-age` | 79,723 / 17,197 | 81,994 / 134,856 | Add a runtime offset to the eight valid planet inputs. The original peer increments the test count by nine, then prints it. |
| `ray-Vector2CrossProduct` | 5,003 / 1,428 | 7,364 / 19,789 | Runtime vector component. The original peer caller outputs constants. |

The diagnostic column uses the first input, reproducing the original output. A second runtime input confirmed each of the four runtime reversals. The two raymath sources declare volatile aggregates. Check the legality of the missing loads separately. The `algo-2256` peer function consists of `ld de,#0` and `ret`. Its size result goes from 868 / 152 bytes to 850 / 929 with the representable bound. This changes the source contract, so it cannot be credited as a compiler improvement. Using the original scores and leaving the five speed cases alone reduces the potential from tying the other losses to 5.514%.

## What survived direct tests

The follow-up [loop allocation experiment](loop_state.md) measures the compiler's own schedules and compares register use across the 158 losses. The [alternate bank study](bank_saves.md) isolates local saves and two CP/M console changes, with a separate test of the BDOS assumption.

### Keep the state of a scan in registers

The SDCC `memchr` loop keeps the address in HL, the remaining count in BC and the target in E. The uc80 loop loads the count through IX, widens each character to a word, compares with `sbc hl,de`, then updates the count in memory. The following is the core of a diagnostic schedule using the uc80 calling convention. It loads BC once from the incoming stack arguments and returns the matching pointer in HL or zero.

```asm
again:
    ld a,b
    or c
    jr z,empty
    ld a,(hl)
    cp e
    jr z,found
    inc hl
    dec bc
    jr again
```

In `strcmp`, uc80 saves the second pointer in an absolute slot, increments and stores it before a comparison, then backs up to reload the old character. SDCC reads directly through HL and BC. A replacement schedule keeps the two incoming pointers in HL and DE, compares with `ld a,(de)` and `cp (hl)`, advances on equal nonzero bytes and sign-extends each byte only on the mismatch path.

| Whole program | uc80 | SDCC | uc80 with replacement loop | Speed image | Other inputs faster |
|---|---:|---:|---:|---:|---:|
| `strcmp` | 50,672 | 50,210 | 30,482 | 416 → 377 bytes | 17/17 |
| `lib-memchr` | 11,098 | 9,202 | 7,426 | 421 → 382 bytes | 20/20 |

I replaced only the function body in a copy of each generated listing, then reassembled and relinked. The originals reproduced the archived binary hashes. I also checked both schedules against native C with 17 starting offsets and four search characters at five lengths, including zero and misses. These schedules change control flow, operand width and register assignments together. They demonstrate feasible code for two loops. A general selector should retain the old pointer through its last use, consider a narrow comparison when the high bytes are provably equal, charge for live registers on each exit and preserve volatile reads. Avoid recognizing a named function or a source pattern.

A useful negative control is `ex-zebra-puzzle`. Both executables enter `next_permutation` 147,120 times. LLVM inlines the swap. uc80 calls it 223,132 times and spends 39,048,100 cycles in the body. Expanding those two sites in C increases uc80 time from 365,152,725 to 366,958,623 cycles. LLVM stays at 307,410,068. Counting eliminated calls greatly overstates what straightforward inlining buys.

### Prove when memory stays unchanged

| Speed case | Direct strlen calls, uc80 / LLVM | Original uc80 cycles | uc80 with lengths saved | LLVM with lengths saved |
|---|---:|---:|---:|---:|
| `algo-13` | 12 / 1 | 8,887 | 4,983 | 5,221 |
| `algo-387` | 19 / 1 | 40,402 | 33,277 | 20,491 |
| `algo-389` | 17 / 2 | 9,686 | 5,123 | 4,572 |
| `ex-atbash-cipher` | 313 / 50 | 641,386 | 440,910 | 510,172 |
| `ex-phone-number` | 249 / 18 | 292,538 | 193,431 | 259,384 |

Saving just the lengths reverses three of the five original speed comparisons. In `algo-389` the peer also accumulates each sum modulo 256 in a byte register and decrements a count while advancing a pointer. With both strings read at runtime, uc80 went from winning one of five pairs to winning all five after the edit. On the longest pair, 25 and 26 characters, uc80 went from 54,794 to 19,955 cycles. LLVM went from 20,317 to 22,494. Those runs include input handling.

I also extracted three functions from [TheAlgorithms/C](https://github.com/TheAlgorithms/C/tree/e5dad3fa8def3726ec850ca66a7f51521f8ad393), outside the scored set. Each used four runtime strings and a native oracle. Saving the bound reduced uc80's geometric mean cycles by **23.3%** in infix conversion, **31.6%** in postfix evaluation and **29.1%** in Roman numeral conversion. LLVM saved 26.3%, 31.7% and zero respectively. The first two share a stack design and the third resembles a scored algorithm. These are selected checks of transfer, with no claim of three independent qualifying examples.

The compiler would need a proof that no potentially aliasing store or call changes the terminating byte or prefix, and that moving the read onto an earlier path is safe. A const-qualified pointer alone is insufficient. Both binaries call strlen 20 times in `algo-709`, which writes through the traversed pointer. For the five scored examples alone the source edits would reduce the overall cycle mean by 0.439% with everything else unchanged. Three of the five size images grew.

### Reuse row addresses, shifts and quotients

- **Knapsack.** uc80 issues 45,743 multiply calls from C, against 14. The multiply helpers account for 9,995,680 versus 7,314 cycles. The `maximum_value` bodies cost another 23,044,628 versus 9,840,907. Giving both C versions explicit pointers to the current and next row changes 33,613,508 / 10,424,496 cycles to 15,803,518 / 10,180,312. More work remains in the inner loop even after reducing address calculation.
- **Grid.** In `algo-62` uc80 computes three products per interior cell. The peer advances a pointer by two, carries the previous value and counts down. There are 142 versus nine multiply calls. Explicit row pointers help uc80 on seven of nine runtime dimensions, tie once and hurt on 9 by 1, where no interior cells execute. The peer still wins all nine. Include setup, zero trips and narrow dimensions in any cost model. The [combined trial](cumulative.md) also found that extra induction state can slow knapsack down.
- **Bit iteration.** In `algo-461` LLVM shifts the XOR result down with `srl b` and `rr c` in an unrolled sequence, while uc80 constructs a fresh mask with 16 calls to `__shl32`. A rolling unsigned bit loop at runtime cuts 10,536 to 4,229 cycles on the first input. LLVM takes 3,231 originally and 3,167 after the edit. The order holds on three other inputs.
- **Division.** In `algo-9` the peer makes three combined quotient/remainder calls and two single calls, versus four signed quotient and four signed remainder calls. Verify sign and overflow conditions before sharing results. In `lib-strchr` and `lib-strchrnul` the operation is actually constant. On this target `(size_t)-1 / UCHAR_MAX` is 257. Supplying the constant removes 37 and 57 divisions and cuts 50,821 to 14,074 and 71,074 to 14,788 cycles. Each size image shrinks by 186 bytes. The two searches share a scan, so this is one mechanism.
- **Overlapping copy.** The peer recognizes the descending element shift in `algo-189` and calls a memmove implementation using LDDR. An explicit memmove in C takes uc80 from 23,988 to 17,023 cycles and LLVM from 22,355 to 22,301. The uc80 speed image grows by 23 bytes.

## Which library differences are worth pursuing?

### One general allocation trial, rejected

I tested one general runtime change against the [1% rule](optimization_policy.md). The existing [calloc zero loop](../src/uc80/lib/lc/lc_calloc.mac) repeats at 49 cycles per byte. SDCC seeds a zero and propagates it with LDIR at 21 cycles per repeated byte. I copied the library into the ignored work directory, rebuilt the archive with its original objects and checked that it matched the installed library. I changed only the code between `_calloc_zero` and `_calloc_zero_done` in the copy. HL starts at the destination, BC is the length and the return pointer is already saved.

```asm
    ld a,b
    or c
    jr z,_calloc_zero_done
    ld (hl),0
    dec bc
    ld a,b
    or c
    jr z,_calloc_zero_done
    ld d,h
    ld e,l
    inc de
    ldir
```

Both links reused exactly the same compiler object for each program and preset. I linked and ran 2,004 executables. Every control matched its recorded binary. Both arms produced identical output in all 1,002 pairs, including the existing V7 `exp` differences. An extra driver exercised allocation after a dirty free, reversed factors, zero, one, sizes through 33 and a product exceeding 65,535. All 56 runs passed.

| Preset | Speed reduction, 500 pairs | Image increase, 500 pairs | Changed / unchanged |
|---|---:|---:|---:|
| speed | 0.4072% | 0.0231% | 25 / 475 |
| size | 0.3944% | 0.0237% | 25 / 475 |

All 25 changed programs ran faster and grew by six bytes per image. The speed result reverses three losses. `algo-1695` falls from 992,855 to 432,813 cycles against SDCC's 438,434. `algo-1147` goes from 27,969 to 26,191 against 27,125, and `ex-sieve` from 1,311,465 to 1,282,709 against 1,296,913. Seven programs saved at least 5%. The improvement applies to a general library entry and falls short of its threshold. Keep the existing default. The [earlier model](optimization_plan.md#5-defer-a-stand-alone-change-to-calloc) was close.

A separate source experiment with known allocation sizes used malloc followed by a guarded memset. In `algo-1695` the compiler already emits eight LDI instructions with a parity-controlled back edge, taking 357,320 cycles. This case suggests exposing safe constant lengths to the existing block routines. A general transformation must preserve overflow checks, zero sizes and allocation failure behavior.

### Sorting and floating point

In `algo-1207` the SDCC insertion sorter makes 2,064 comparisons on a sparse table versus 22,647 for uc80. The sorter, comparator and dispatch total 1,442,420 versus 8,045,763 cycles. In a separate 256-word sort, SDCC won on sparse values, 460,150 versus 981,352. The same binaries ran a permutation in 19,842,502 versus 1,207,534 cycles. Switching algorithms globally would be a poor trade. For size, the general uc80 sorter uses 855 bytes versus 249 for SDCC. In `algo-274` the larger uc80 image actually runs faster. A bounded nearly-sorted check or a smaller size-mode sorter needs its own evaluation.

In `ex-all-your-base` both sides call pow 26 times. The winning sccz80 math32 library takes small integer-exponent paths and never enters its log or exp routines. The uc80 [power implementation](../src/uc80/lib/vmsrc/lc_pow.vc) maintains extra precision. The embedded floating add and multiply regions alone cost 1,902,832 cycles. Any faster path needs numeric edge tests independent of base conversion. Agreement on a few integer outputs cannot establish matching rounding behavior.

## Size results are particularly sensitive to the driver

- Fifteen string drivers declare an unused 96-byte automatic character array. Removing only that declaration saved exactly **1,695 cycles and 60 bytes** in every uc80 case. LLVM was unchanged in all 15 size comparisons and 14 speed comparisons. SDCC was the remaining speed peer and benefited more in that case. The group's nine speed losses fell to six and six size losses to two. The [dead-local pass](../src/uc80/deadstore.py) currently excludes arrays. Preserve side effects, volatile accesses, escaping storage and variable-length bounds in any extension.
- Nineteen tree drivers initialize the same seven nodes. LLVM copies a 42-byte template with LDIR. uc80 emits immediate field stores. Expressing initialization as an explicit copy from a static template saved **52 bytes** in every uc80 size image but cost **276 cycles** in every speed run. Six of the nine original size losses clear the original peer with that saving alone. Rebuilding both sides leaves one loss because the changed LLVM images grow by 38 to 46 bytes. Counting eight as compiler wins would overstate the effect.
- In `number` the variable format `printf(s)` pulls in floating, long and other conversion handlers. Spelling the operation as `printf("%s",s)` shrinks uc80 from 5,636 to 1,737 bytes. The peer goes from 4,495 to 4,503. This requires proof that the possible strings contain no active format directives. A general compiler cannot simply substitute the second expression.
- Out-of-line output routines can move into the caller or shared code on the peer. In a separate-translation-unit check on 275 matched programs, both compilers produced correct output, and **no** prior loss to LLVM changed into a win. Moving that boundary affected calling conventions and optimization visibility. Subtracting named output routines would not give a reliable algorithm score.

## Which results transfer outside the 500 programs?

I rebuilt the [additional application drivers](cumulative.md) with unmodified uc80 and LLVM-Z80. These programs have been used for earlier diagnostics. They are outside the score and are not a blind sample. Each takes three runtime inputs and checks output against the native reference. The ratio is the geometric mean of uc80 cycles divided by LLVM cycles within that library. A value below one favors uc80.

| Library | Speed ratio | Size bytes, uc80 / LLVM |
|---|---:|---:|
| FastLZ | 1.104 | 1,804 / 4,467 |
| COBS | 0.920 | 1,027 / 1,221 |
| heatshrink | 0.992 | 2,240 / 2,547 |
| jsmn | 1.017 | 1,897 / 2,203 |
| libb64 | 0.994 | 1,264 / 1,486 |
| map | 0.839 | 1,954 / 3,437 |
| nanoprintf | 0.905 | 2,868 / 3,268 |
| picohttpparser | 0.987 | 3,093 / 7,910 |
| smaz | 0.505 | 4,561 / 5,273 |
| utf8.h | 0.492 | 5,521 / 18,128 |

uc80 won 22 of 30 speed comparisons and all ten size comparisons. LLVM could not compile the two remaining drivers in this CP/M setup. inih needed file I/O declarations. minmea needed NAN and time declarations. Both ran correctly under uc80. I left those two out of the comparison.

I replayed and profiled the 60 comparable speed runs. In FastLZ's first case uc80 loses by 7,552 cycles, yet the main, input and dump routines together cost 51,973 versus 36,927. That 15,046-cycle difference includes hexadecimal decoding and output. The separately labelled level-one decompressor costs 3,462 versus 3,714. Support routines and inlining further complicate that comparison. In jsmn the same two binaries change winners with input. Whole runs, library-only costs and caller costs answer different questions.

## Ranking the next work

The table assigns each loss one investigation topic. The percentage is the improvement over **all 500** if just that row's losses became ties. These are measures of the existing deficit, not forecasts for a pass. Closing a single gap can require multiple changes. An optimization can also help current winners. Percentages compound.

| Topic | Speed cases | Cycle potential | Size cases | Byte potential |
|---|---:|---:|---:|---:|
| Fixed inputs and semantics | 5 | 2.708% | 1 | 0.348% |
| Traversal and loop state | 27 | 0.900% | 4 | 0.062% |
| Floating-point code | 6 | 0.819% | 8 | 0.051% |
| Division and constant masks | 4 | 0.755% | 6 | 0.382% |
| Shifts and bit operations | 5 | 0.714% | 3 | 0.070% |
| Row addressing | 4 | 0.527% | 2 | 0.092% |
| Sort and comparison | 3 | 0.374% | 5 | 0.177% |
| Repeated string lengths | 4 | 0.354% | 2 | 0.045% |
| Allocation and clearing | 4 | 0.307% | 0 | — |
| Calls, frames and recursion | 9 | 0.284% | 0 | — |
| Stream I/O and wrappers | 8 | 0.212% | 9 | 0.223% |
| Unused driver storage | 4 | 0.192% | 4 | 0.057% |
| Caller and result formatting | 7 | 0.157% | 10 | 0.215% |
| Tree driver initialization | 2 | 0.047% | 9 | 0.138% |
| Block movement | 1 | 0.014% | 0 | — |
| Multiply helpers | 0 | — | 2 | 0.018% |
| **Total** | **93** | **8.073%** | **65** | **1.863%** |

1. **Speed first.** Compare alternative register assignments for complete loop back edges, including pointer updates, narrow comparisons, live exits and zero-trip guards. Omitting the largest traversal loss still leaves 0.815% of potential. Earlier [whole-loop](region_allocation.md) and [partial allocation](partial_allocation.md) trials show how entry and exit transfers can erase savings.
2. **Prove reuse.** Track the memory a call reads and the stores that can invalidate it. Evaluate reusing its result and carrying a row address separately. Vary string lengths, aliasing, zero-trip paths and sizes where setup dominates. The allocator and memory analysis need separate controls.
3. **Size first.** Price instruction alternatives with linked helper costs, including the last use of a routine. Test constant arithmetic, immediate field stores versus a constant template, and dead local aggregates independently. Hold out complete driver families. The [joint selector](joint_selection.md) affected hundreds of images. That breadth makes it a better starting point than one specific sorter or output routine.

Sensitivity matters. The two related word scans alone account for 0.680% of cycle potential. Without the largest sorting loss, the other two together account for only 0.039%. Even the five source-level strlen edits and the two hand schedules cannot establish a general pass result. The [policy](optimization_policy.md) requires a full enabled/disabled comparison for each proposed compiler change and independent correctness cases.

## How to audit the numbers

The [case table](../bench/results/peer_diagnosis.csv) has one row per losing program and preset, including source and executable hashes, the five largest symbols or objects per side and nine signed deltas. Positive values cost uc80 more. All nine add to the measured gap.

- **Function, main, outline and output** partition the generated C unit. Output covers the named show_word, show_int, emit and show_float routines. Shared code goes under outline. Inlined work stays with its caller.
- **Runtime and library** distinguish embedded helpers from separately linked objects, including peer console support. A library object can have several public or internal entries. **Startup, other and data** cover initialization, unassigned ranges or execution outside the loaded image, and stored constants or initializers. Size excludes BSS and CP/M padding. Speed includes dispatch outside the file.
- The [profiling emulator](../bench/early_profile.py) was checked against recorded output and cycle counts for all 316 images. The uc80 debug objects and the 127 reassembled LLVM objects matched the originals. SDCC supplied listings for its 25 cases. The six z88dk speed winners use nearest map symbols for approximate boundaries. Their executed addresses and total costs are measured. Regions can shift with inlining and layout.
- Combining function, main and outline gives the largest positive difference in 56 speed and 27 size cases. Combining runtime and library gives 27 and 22. Separate named output accounts for nine and 16. Startup plus other leads in one speed case. This is a location breakdown separate from the investigation topics.
- The [probe table](../bench/results/peer_probes.csv) records input IDs, presets, image sizes and cycles. Compare `input` with `cacheinput`, `grid` with `rowgrid`, `shift` with `bitloop`, `compiled` with `scheduled`, and `extract-normal` with `extract-cached` on like IDs. Grid digits give the two dimensions. Search keys give the target character. Other fixed-source edits use `original` as control. `earlier-runtime` and `separate-output` reuse earlier diagnostics. The full allocation control and treatment are in [their own table](../bench/results/peer_calloc.csv.gz).
- I selected the best passing competitor from the [archived matrix](../bench/results/corpus_peers.csv.gz) against the freshly reproduced [control](../bench/results/cumulative.csv.gz). The loss count uses 488 comparable programs. The geometric mean includes all 500 correct pairs, giving the twelve without peers a ratio of one in the catch-up calculation. For a set of cases use `100 × (1 − exp(sum(log(peer / uc80)) / 500))`. V7 `exp` remains excluded in both presets.

The local review directory `bench/_work/early/winner-review/all/` contains the standalone viewer `index.html`, address traces, copied binaries, source variants, assembly probes and analysis scripts. All generated programs and libraries remain in the ignored work area.

## Verification

All required checks completed. Pytest passed 5,063 tests and skipped two binary comparisons that contain the build time. Eight informational host differences and one pytest fixture deprecation produced nine warnings. Early Unix passed 276 of 278 and the full corpus passed 1,000 of 1,002. The only mismatches were the existing V7 `exp` outputs for the two presets. All 1,002 current records, including hashes, matched the archived control. Modbus, loop IR, loop evaluation, 152 call evaluations, literal output and the Z80 Bench snapshot matched the release check logs. No new failures or production regressions were observed.
