# Saving Z80 registers with the alternate bank

17 December 2026 · [Optimization policy](optimization_policy.md) · [Interrupt handling](rom_hardware.md#alternate-registers)

**Only the CP/M console library cleared the speed threshold.** Under the assumption that BDOS preserves the alternate registers, the library cut cycles by 1.565% across 500 programs. Call-site changes alone saved 0.602% and local saves alone saved 0.153%. None cleared the size threshold. The [separate library build](#reproduction) leaves the default installation unchanged.

## Decision specified before measurement

Treat replacing a balanced register save with two exchanges as **one general allocation decision** in both CP/M presets. Require a 1% geometric mean saving in cycles for speed or image bytes for size, with zero new incorrect outputs. Run both arms of the same isolated compiler on every input with only `--no-bank-saves` different. Measure both metrics. Do not combine the result with the [loop trial](loop_state.md) or count repeated uses of a runtime, driver or idiom as independent applications.

Test the contract that the interrupted environment leaves the alternate registers available as scratch. Stay within a straight-line region of generated C code. Reject calls, user assembly, interrupt builds, bank users, unknown control flow and unsafe stack references. Require that the code between exchanges can start with arbitrary values in the exchanged bank and that restoring the original bank loses no live result. Account for the effect on SP when removing saves. Keep the production compiler and its target conventions unchanged.

## Separate CP/M trials under the BDOS assumption

For these two trials assume that CP/M BDOS preserves both alternate banks, including through the BIOS and interrupts. The foreground can use alternate registers as scratch. Keep all existing main-register clobber rules. This assumption does not cover arbitrary C callees, user assembly or ROM interrupt handlers.

Before measuring, classify each as a separate **general** change to console output, subject to the same 1% rule. In the library trial substitute exchanges for saves in `__conout`. In the caller trial use the unmodified library and substitute exchanges around `__putchar_v` where its one argument can be delivered in E. Use unchanged compiler output as the input to each final assembly or link experiment. Rebuild every image and check the disabled binary against the original. Neither variant includes the other or either of the compiler experiments.

## The change worth keeping for a CP/M speed library

**Use two exchanges in `__conout` when the system preserves the alternate bank.** The effect is 51 T-states per call, independent of the character. A faster console helper changes the cost of output. It cannot accelerate a computation that never prints. The experiment provides a separately linkable archive and leaves the installed libraries, targets and calling conventions alone.

| Isolated decision | Preset | Fewer / more in scored metric | Cycles saved | Image saved | Meets rule |
|---|---|---:|---:|---:|---|
| [Library saves](bdos-library_results.md) | Speed | 205 / 1 | 1.56511% | 0.14214% | Yes |
| Library saves | Size | 216 / 0 | 1.35320% | 0.15915% | No |
| [Caller saves](bdos-caller_results.md) | Speed | 288 / 0 | 0.60188% | 0.00085% | No |
| Caller saves | Size | 2 / 0 | 0.01575% | 0.00088% | No |

The [existing library](../src/uc80/lib/lc/lc_conout.mac) receives a byte in E and promises to return BC, DE and HL unchanged. AF is scratch. The main path of the proposed implementation is below. The line ending logic is unchanged.

```asm
__conout:
    ld a,e
    exx
    ld e,a
    cp 0ah
    jr z,__conout_lf
    ld (__conout_last),a
__conout_put:
    ld c,CONOUT
    call BDOS
    exx
    ret
```

The original routine already copied E into A. A stays visible when BC, DE and HL switch banks. The additional copy puts the character back in E for BDOS. Three pushes and three pops cost 63 T-states. The exchanges and additional copy cost 12. The routine drops from 47 to 44 bytes, needs six fewer stack bytes and pulls in no extra helpers. The bank stays reserved through both BDOS calls when inserting a carriage return. The [Z80 instruction tables](https://ftpmirror.your.org/pub/misc/bitsavers/pdf/zilog/_dataBooks/1983_84_Components_Data_Book.pdf#page=119) give the individual costs. The emulator also verified the 51-cycle difference with a stub that destroys AF, BC, DE and HL on each return. The test exercises ordinary characters, LF, CR LF and disabled translation, and checks all six preserved bytes.

**What changed in the 500 pairs.** In each preset 216 images link this routine and each shrank three bytes. Among those images, cycles fell by 3.586% for speed and 3.105% for size. Ten programs linked it without a cycle change. The speed result turned eight of 93 losses against the archived fastest peers into wins. The affected programs were `algo-709`, `b_char`, `grep`, `lib-memmem`, `make-suffix`, `memccpy`, `s_copy` and `strncat`. The number of size losses stayed at 65. All program objects stayed identical throughout the library comparison.

**Check for dependence on the workload.** Neutralizing the two largest gains still gives 1.46713%. Excluding historical Unix leaves 0.74018% over 362 programs. Excluding the 29 library examples instead leaves 1.25395%. The 333 programs from raymath, DSP, Exercism and TheAlgorithms together save 0.22360%. In [twelve separate application drivers](../bench/results/register_inputs.csv) the speed reduction was 0.25831%, with three programs benefiting. The per-call saving is reproducible, while the overall percentage depends on the amount and type of output in the workload. This is a reason to report console and computation costs separately.

**One real speed regression.** Of 216 linked speed images, 213 matched the exact saving predicted from the original call count. The three exceptions use address-dependent memory paths. I relinked them with zero through three unreachable bytes after the new routine. No padding enters the results.

| Speed cycles | Original | New | +1 byte | +2 bytes | +3 bytes |
|---|---:|---:|---:|---:|---:|
| `lib-strchr` | 50,821 | 53,589 | 49,444 | 53,589 | 49,444 |
| `lib-strchrnul` | 71,074 | 70,103 | 70,156 | 70,103 | 70,156 |
| `lib-memset` | 14,634 | 12,627 | 12,627 | 12,339 | 12,339 |

In `lib-strchr`, the address of the uninitialized data area moves from 04F3h to 04F0h. The code checks pointer alignment, then scans words two bytes at a time. Changing parity adds 4,145 cycles elsewhere in the program. With the original layout, 27 calls save 1,377 cycles. The official result includes the full 2,768-cycle penalty. A size change of three bytes can affect a much hotter loop than the one being edited.

### The caller has a different contract

[`__putchar_v`](../src/uc80/lib/lc/lc_putchar_v.mac) takes its argument in E and returns nothing. It may destroy every ordinary pair. The caller trial surrounds this particular call with exchanges if the matching stack saves can be removed and the argument can still be supplied. It moves a load of E from A or an immediate inside the exchanges. A byte from a hidden register must travel through A. It rejects unbalanced saves, changes to the saved E value and code growth. It requires fewer bytes for the size preset. A call through the unmodified helper may tail-jump to BDOS. Control still returns to the exchange in the caller.

The speed trial changed 289 binaries. The same `show_word` driver accounted for 275 of them. Excluding all programs with that routine leaves 0.0842% across 225 pairs. Eleven of the twelve extra applications improved, averaging 0.65509% over all twelve. One additional archived peer loss became a win. These results do not qualify this rule. Adding its gains to those of another decision would violate the individual test.

## Ownership and interrupt rules

- `EXX` exchanges BC, DE and HL together. `EX AF,AF'` exchanges A and the flags independently. IX, IY and SP stay visible. Two exchanges cost 8 T-states and two bytes. A push and pop of one ordinary pair cost 21 T-states and two bytes. The savings on one, two or three pairs are 13, 34 or 55 T-states before any argument copies. A word sent across the bank boundary with a push, exchange and pop costs 25 T-states.
- The foreground must be free to overwrite the alternate bank. The surrounding system must preserve it while it holds live values. An unknown callee, indirect call, recursive save using the same bank, hand-written code or interrupt can break this contract. A second swap cannot repair a destroyed saved value. Neither changing the primary register ABI nor disabling interrupts is required for the CP/M trials.
- Existing code already uses the bank. [Word field updates](https://github.com/avwohl/uc80/blob/4f16ec706fd0bc927b2649899af88d0441bdcf4b/src/uc80/word_updates.py) use alternate BC for a count and alternate HL for a sum. [Float division](../src/uc80/lib/rt/rt_fdiv.mac) uses it for arithmetic. Neither establishes a general callee-save guarantee. The ordinary [register allocator](../src/uc80/reglocals.py) bails out on `EXX`. If two transformations are ever used together, each must know which bank the other owns.
- [Interrupt analysis](../src/uc80/isr_check.py) checks reachable code and inserts saves when an interrupt handler uses the alternate registers. [Nullsound](rom_interop.md#alternate-registers-next-to-nullsound) may already own the alternate bank from an NMI. Leave it alone there. A late pass added after interrupt analysis cannot rely on that analysis seeing the new exchanges.
- With a dedicated interrupt bank, exchanging all four pairs at entry and exit costs 16 instead of 84 T-states. This calculated saving of 68 requires exclusive ownership, no interrupt nesting or conflicting NMI, and a handler and callees that never swap back while the foreground state is hidden. IX and IY still need separate handling. This is an untested target convention, outside the CP/M measurements.

## How much of the stack traffic is even eligible?

The [screen of the original binaries](../bench/results/bank_opportunities.csv.gz) uses the 500 correct inputs per preset. For each generated function through its return label, use instruction boundaries from assembly maps checked against the original objects. Charge the traced cycles in speed mode and instruction widths in size mode. Count BC, DE, HL and AF pushes and pops. Match a pop to the innermost push of the same pair, discarding the match stack at control transfers, labels or IX/IY stack operations. Retain a call marker inside a candidate. This is a screen. A matched pair can also be a stack argument, the wrong bank for a live result, or a save that cannot be removed.

| Hypothetically remove all the listed instructions for free | Speed reduction | Size reduction |
|---|---:|---:|
| All pushes and pops of these four pairs | 4.48654% | 2.96177% |
| Matched saves in the screen | 2.60811% | 1.40277% |
| Matched, no intervening call | 0.78925% | 0.23529% |
| Matched, with calls | 1.81680% | 1.16725% |
| Calls passing the initial internal call graph screen | 0.34029% | 0.31671% |
| Matched AF only, with or without calls | 0.12633% | 0.06575% |

Each row independently subtracts the indicated cost from the original total before taking the geometric mean. Rows overlap. These figures bound the cost in the identified sites only. They do not predict what an allocator that changes code earlier can achieve. The screen excludes the linked library code, so the console routine's own saves are separate.

For the call screen, follow named control transfers in the emitted unit with the existing interrupt graph. Classify unresolved symbols as external, then indirect calls and reachable bank users separately. The remaining candidates still need a proof for register inputs, outputs, stack arguments and recursion. Named output helpers alone account for 1.25716% of the speed opportunity in this screen. For example, a call to `_take` in `cat` needs HL on both sides and saves BC and DE. Moving DE to HL costs 8 and the two saves cost 42. Using `push de / exx / pop hl` to pass the input and `push hl / exx / pop hl` to recover the result also costs 50. Recursive Fibonacci would overwrite a parent's saved bank.

## Reproduction

Use the [project environment](early_unix.md) and a matching build of the compiler libraries. The final-stage adapter checks the regenerated sources and verifies the linked disabled image against the original before scoring. The control archive made from the existing objects must match the installed library byte for byte. The compiler and libraries under `src` are untouched.

```sh
python3 bench/corpus.py --check
python3 bench/bdos_trial.py -j 3
python3 bench/bdos_trial.py --saved
python3 bench/bank_saves_trial.py -j 6
python3 bench/bank_saves_trial.py --saved
```

The measurements here used the frozen `PROGRAM/PRESET` inputs of the [peer review](peer_diagnosis.md) with `--base`. Without that option the adapter uses the previous `corpus-on` build directories. The driver runs `corpus.py --check --disable` separately with `bdos-library` and `bdos-caller`. Each comparison relinks and executes 2,004 images. All 1,002 control records in each comparison reproduced the source, executable and output hashes, status, image size, BSS and recorded cycles. V7 `exp` retains its two known output differences per arm without a score. All remaining results matched the original references.

To try only the speed library on a compatible CP/M system, run the first command below and use its printed archive in place of `libc.lib` at link time. The second command shows a whole-program example. The archive is experimental. The normal installation stays intact.

```sh
python3 bench/bdos_trial.py --build-library
ul80 prog.rel bench/_work/early/bdos-trial/exchange.lib src/uc80/lib/runtime.lib -o prog.com
```

## What call-free exchange can save

**Reject for both presets.** [Full measurements](bank_saves_results.md) cover all 501 programs, with 500 scored pairs per preset. All 1,002 control records matched the original. The V7 `exp` images changed in both presets but reproduced the same known incorrect output with no timing credit. Every other output matched.

| Preset | Wins | Losses | Cycles saved | Image saved |
|---|---:|---:|---:|---:|
| Speed | 120 | 0 | 0.15264% | 0.04137% |
| Size | 14 | 0 | 0.00241% | 0.00235% |

Six speed images shrank by 256 bytes each. In these programs a floating-point multiplication table must start on a 256-byte boundary. Shortening code before the table brought it back one page. The result illustrates why the decision uses actual linked images and keeps the presets separate.

The [isolated compiler](../bench/bank_saves_trial.py) tries this decision after other optimizers have finished. It rejects entire functions with existing alternate register instructions and excludes interrupt-sensitive targets. The [local rule](../bench/experiments/bank_saves.py) matches one or more contiguous pushes of distinct pairs, a straight-line body and corresponding pops in reverse order. A byte in the exchanged bank must be written before its first use. Writes to unsaved registers cannot supply a live value after the pops. For AF the test includes each flag. An explicit addition of SP to a known displacement can be adjusted by the number of bytes no longer pushed when the address is beyond the removed slots and no affected flag is needed. Other SP references are rejected. Size mode requires a strict byte saving.

For example, while an arithmetic result is saved in DE and HL, code can read four bytes from an older stack slot. Two pushes, `ld hl,4 / add hl,sp` and two pops become an exchange, `ld hl,0 / add hl,sp` and a closing exchange. This keeps the address unchanged and saves 34 T-states and two bytes. The [machine tests](../tests/test_bank_saves_trial.py) seed the banks with different values, check the restored result and carry and confirm the timing against a stack version.

[Traces of the changed, scored speed images](../bench/results/register_traces.csv) agree with the cycle deltas in all 121 cases. Ninety exercised only new EXX pairs, 28 only AF exchanges, two both and one neither. Across those executions the trial used 1,640 pairs of EXX and 3,925 pairs of AF exchanges. The raw cycle reductions from those groups were 43,160 and 51,025. These totals describe the mechanism. The policy gives each program one vote. The best individual reduction was 3.786% for `refer-shell`. No speed loss against the peers turned into a win.

The trace file counts T-states at instruction addresses in the entire executable. BC/DE columns cover indirect accumulator accesses. IX columns cover all DD-prefixed instructions. The last three columns are the increases for EXX and EX AF,AF' and the reduction for ordinary PUSH and POP. On the local bank trial subtracting both exchange costs from the removed stack cost gives the exact speed improvement.

## Other runtime inputs

The [extra inputs](../bench/results/register_inputs.csv) use the twelve [application drivers](cumulative.md#do-the-gains-travel) with three inputs each, three expression and numeral [extracts](peer_diagnosis.md) with four inputs each, and 37 runtime cases for the [two scans](loop_state.md). They are separate from the scored programs and were available to previous studies. For each change, both presets, both arms and all 85 inputs matched native output, for 340 executions per comparison. Each arm of the application comparison has the same path for the source whose assertion strings contain the absolute name of `ini.c`. Rebuilding there removed a spurious image difference. The drivers retain the earlier function form of `isspace` for inih and the explicit size casts for map. Neither existing compiler issue is addressed here.

| Speed trial | Twelve applications, three inputs each | Applications improved | Three extra extracts, four inputs each |
|---|---:|---:|---:|
| Call-free bank saves | 0.49265% | 9 | 0.83072% |
| Console library | 0.25831% | 3 | 0.79414% |
| Console callers | 0.65509% | 11 | 0% |
| Loop allocation | 0.27266% | 1 | 0% |

The table uses the geometric mean of the input ratios per application, then the geometric mean over applications. No independent examples are credited to a general change.

### A fresh check without generated output drivers

The [interactive check](../bench/check_bdos.py) uses the project's verified [TheAlgorithms/C archive](../bench/modern/__init__.py). It selects every file under `conversions/` with one scanf call reading a decimal int and adds the recursive Tower of Hanoi program. The seven complete sources retain their own input, arithmetic, control flow and printing. None is in the 500 pairs. The common source family and emphasis on console I/O limit what these cases can tell us about other workloads.

All [42 pairs](../bench/results/bdos_programs.csv) across three inputs per file and two presets matched native output. Cycles fell in every pair. Speed mode averaged 8.79753% fewer cycles, ranging from 0.39% to 17.60%. Six disks in Tower of Hanoi took 479,996 cycles originally and 395,540 with the new library. The 84,456-cycle difference is exactly 1,656 console calls at 51 cycles each. Every image shrank three bytes.

One initial diagnostic used octal 101 in `octal_to_binary`. The native program printed 1000001. Both CP/M speed binaries printed 16961. The source stores the decimal place multiplier in a signed int and multiplies it by ten after each bit. On this 16-bit target even four bits take that last multiplication out of range. The scored check of this program uses 1, 2 and 7. The other converters use 1, 10 and 101, while Hanoi uses 1, 3 and 6. The out-of-range result remains a separate observation. No reference in the project suite changed.

Run `python3 bench/check_bdos.py` to repeat this check. Its CSV and all generated files stay in the ignored work directory.

## Verification

The four comparisons, including the [loop experiment](loop_state.md), ran 8,016 images. Each compared 500 correct pairs per preset, plus the unchanged V7 `exp` output mismatch. The separate early Unix check passed 276 of 278 runs with those two known differences. Modbus, loop IR, loop evaluation, call evaluation, literal output and the Z80 Bench snapshot matched the previous project run. The full pytest run passed 5,063 tests, with two build-time-sensitive cases skipped and nine warnings. All 53 tests added here passed separately, including the archive and counter checks. No scored reference was updated.
