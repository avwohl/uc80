# Restored compiler optimizations

21 December 2026 · [Policy](optimization_policy.md) · [Earlier trials](reconsider.md) · [Results by pass](../bench/results/adoption_summary.csv) · [Program measurements](../bench/results/adoption.csv.gz) · [Applications](../bench/results/adoption_apps.csv) · [Z80 Bench](../bench/results/z80_adoption.csv.gz)

The speed preset saved **4.56% of cycles** across 1,000 programs.
The size preset saved **2.22% of linked bytes**. The comparison uses
the compiler at `7e1e021` as the baseline. It already includes the
[byte copy pass](byte_forward.md).

I enabled 18 of the 51 candidates in at least one preset. Four apply
to both presets, for 22 comparisons. I kept the standard wide integer
routines and limited loop expansion in speed mode.

| Preset and programs | Improved | Unchanged | Worse | Cycles saved | Image bytes saved |
|---|---:|---:|---:|---:|---:|
| Speed, all 1,000 | 922 | 63 | 15 | 4.559% | 2.907% |
| Speed, original 500 | 487 | 10 | 3 | 6.510% | 5.803% |
| Speed, added 500 | 435 | 53 | 12 | 2.566% | −0.079% |
| Size, all 1,000 | 882 | 97 | 21 | 1.024% | 2.222% |
| Size, original 500 | 464 | 29 | 7 | 1.068% | 3.194% |
| Size, added 500 | 418 | 68 | 14 | 0.980% | 1.239% |

Each row counts wins and losses on the metric for that preset. A negative
percentage means an increase. The means include all measured pairs.

The median speed gain was 1.81%. Compile-time loop evaluation
accounted for a large gain on the fixed input to `rand`. The other 999
programs saved 4.12% on average. Without the ten largest gains,
the other 990 saved 3.56% of cycles.
The median image reduction was 1.28%.

## Application checks

| Preset and group | Improved | Worse | Cycles saved | Image bytes saved |
|---|---:|---:|---:|---:|
| Speed, 25 scripted | 25 | 0 | 4.182% | −0.164% |
| Speed, 18 console | 15 | 3 | 2.149% | 1.554% |
| Size, 25 scripted | 24 | 1 | 0.728% | 2.115% |
| Size, 18 console | 17 | 1 | 0.879% | 2.195% |

BSD `ppt` fell from 86,716 to 42,314 cycles. BSD `fish` ran
2.48% faster but grew from 4,590 to 5,609 bytes in speed mode.
The slowest change on a single console input was a 1.95% increase
for an invalid address in `inet_addr`. In size mode, `empire-trefonas`
grew by 41 bytes and `jsondump` by nine bytes.

The [scripted programs](compiler_survey.md#scripted-applications)
use their project checks. The [console tests](../bench/check_local_values.py)
compare 39 input runs against native execution. Each console program
has one vote. Its cycle ratio is the geometric mean over its inputs.
Its image counts once.

These additional runs have no weight in the 1,000 pairs.
Some of the console tests use code from the main suite.

### Loop unrolling

I first measured 17 changes together. That build saved 4.382% of
cycles and 3.452% of image bytes in speed mode. The 25 scripted
programs saved 1.215% of cycles. The earlier trial allowed
1,300 units of growth per loop. That limit helped several applications
but slowed the no-connection puzzle by 21%.

For the next step, I limited the growth per loop to 256 estimated
bytes. The speed preset permits up to 16 iterations.
The shared optimizer must prove the trip count, track the counter
and preserve side effects. Large programs keep the original limits. The compiler
uses the same [cost estimate](../src/uc80/ast_opt.py) on all sources.

The inner test of the puzzle would grow by 1,222 units. It stays in a
loop. The smaller limit saved 835 cycles over the first build
on this program. The loop in BSD `ppt` needs 239 units and can
expand. The paper tape conversion took 86,372 cycles before this
step and 42,314 after it.

The change helped 60 programs. Only `grep` took longer, by one cycle
in 682,282. Images grew by 0.565% on average. The largest relative
increase was 121 bytes in `make-suffix`, from 407 to 528 bytes.
The 13 scored Z80 workloads used the same cycles and bytes
with both limits.

The first version also expanded six loops in the
[CRC tests](../tests/test_byte_loops.py). The compiler then lost the opportunity
to replace each loop with a table lookup. The tests took 3.52% to
6.65% more cycles.

The speed preset now checks conditional assignments.
It keeps the loop if the test reads the previous value and does
not use the counter. The loop optimizer can then check
the recurrence. A [separate test](../tests/test_restored_defaults.py)
checks that the compiler can still simplify a test of the counter.

The [ModbusMaster check](../bench/check_loop_ir.py) also uses a
conditional expression in one variant. The correction reduced the
cycle count from 592,120 to 207,929. That saved 64.88%.
The speed image grew from 1,686 to 2,114 bytes. The original
ModbusMaster code still took 207,929 cycles. These variants count
as one application and are separate from the 1,000 programs.

The [data](../bench/results/adoption_summary.csv) use `before` for
the original compiler, `on` for the first build and `limited` for
the final speed preset. The comparison of loop limits holds the
first 17 changes fixed. The individual comparisons for those 17 changes
keep the original limits. The size preset is the same in
both builds.

## One pass disabled at a time

Each row compares the new preset with the same preset and one
`--no-NAME` option. A positive value means the pass helped.
Keep the combined comparison separate. A later pass can remove
instructions left by an earlier pass. The sum of the percentages can count
the same gain twice.

| Pass | Preset | Wins | Losses | Cycles saved | Bytes saved | Mean ≥1% | Wins ≥1% | Z80 saved | Large advantage |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| `byte-extract` | speed | 275 | 0 | 1.01797% | 0.70673% | Yes | Yes | 0.00071% | No |
| `fast-div16` | speed | 98 | 0 | 0.58424% | -0.00371% | No | Yes | 0.37823% | No |
| `fast-fsub` | speed | 171 | 0 | 0.08445% | 0.01933% | No | Yes | 0.00000% | No |
| `fast-pairs` | speed | 246 | 2 | 0.35788% | 0.11825% | No | Yes | 0.77109% | Yes |
| `fast-unpack` | speed | 206 | 0 | 0.09693% | 0.06623% | No | Yes | 0.00000% | No |
| `float-compare` | speed | 77 | 0 | 0.08144% | 0.09957% | No | Yes | 0.00000% | No |
| `index` | speed | 9 | 0 | 0.15986% | 0.03871% | No | No | 0.00000% | No |
| `joint-ir` | speed | 680 | 1 | 0.21121% | 0.28186% | No | Yes | 1.96495% | Yes |
| `literal-output` | speed | 313 | 2 | 0.41578% | 2.55873% | No | Yes | 0.00000% | No |
| `loop-eval` | speed | 1 | 0 | 0.46192% | 0.08065% | No | No | 0.00000% | No |
| `partial-ir` | speed | 435 | 65 | 0.35301% | 0.52926% | No | Yes | 1.59608% | Yes |
| `resident-loops` | speed | 5 | 0 | 0.26351% | -0.01137% | No | No | 0.00000% | No |
| `rotate-speed` | speed | 97 | 0 | 0.06538% | -0.11358% | No | Yes | 0.17320% | No |
| `speed-unroll` | speed | 60 | 1 | 0.18504% | -0.56498% | No | Yes | 0.00000% | No |
| `unroll-copy` | speed | 143 | 0 | 0.24660% | -0.73385% | No | Yes | 0.12639% | No |
| `avoid-rotation` | size | 177 | 0 | -0.20091% | 0.20643% | No | Yes | 0.83971% | Yes |
| `byte-extract` | size | 275 | 1 | 0.32395% | 0.89893% | No | Yes | -0.00340% | No |
| `compact-fcmp` | size | 124 | 0 | -0.08229% | 0.21119% | No | Yes | 0.00000% | No |
| `index` | size | 9 | 0 | 0.15318% | 0.03652% | No | No | 0.00000% | No |
| `joint-ir` | size | 623 | 60 | 0.33040% | 0.21828% | No | Yes | 0.52555% | No |
| `partial-ir` | size | 520 | 25 | 0.58747% | 0.44844% | No | Yes | 1.32085% | Yes |
| `size-helpers` | size | 68 | 1 | -0.10339% | 0.24609% | No | Yes | 0.14452% | No |

Only byte extraction in speed mode met the 1% mean test.
Eighteen of the 22 comparisons met the 1% win count. All 22 had
a positive mean on the full suite.

Five comparisons had a large benchmark advantage. All five improved
at least 177 programs. For example, partial allocation saved 14.93%
of cycles on `sieve` and 0.35% across the full suite. It helped 435
programs. The mean test alone would have rejected all five.

### Z80 Bench

The Z80 column uses the same metric as each preset. It gives each
of the 13 scored workloads one vote. The last column also checks the
largest individual gain. The [results by pass](../bench/results/adoption_summary.csv)
give the workload and the gain.

Together the speed changes saved 4.99% of cycles on Z80 Bench.
The size changes saved 2.65% of linked bytes. The Z80 Bench size
score excludes the empty program and input data. On that score,
the size changes saved 5.38%. Both presets improved
12 workloads and tied on one. The four extended workloads and 85 C
probes check correctness only.

### What the code changes

These general methods use the measured rule. None needs the publication exemption.

* **Byte extraction** reads the required byte for constant shifts
  and masks. The [tests](../tests/test_byte_extract.py) vary the
  value and compare the result with integer arithmetic.
* **Index calculations** can fold the quotient or remainder of two
  constant sizes. Both sizes must fit in 16 bits. The divisor must be
  positive. Functions with variable-length arrays keep the old path.
* **Partial allocation** moves private locals into registers for part
  of their lifetime. A minimum cut chooses where to load and store them.
  The [allocator](../src/uc80/partial_ir.py) checks register and flag
  liveness. It recomputes the graph after each accepted assignment.
* **Joint selection** searches for cheaper operands and register
  assignments in straight-line code. It compares the resulting live
  registers, flag operations and ordered memory effects with the
  original. It runs before the compiler removes register saves.
  The [machine tests](../tests/test_joint_trial.py) include pointers,
  carry chains and volatile accesses.
* **Resident loops** keep loop state in registers across the body
  and restore values at exits. **Loop evaluation** computes bounded
  loops with known inputs. The volatile seed check verifies that
  runtime data still controls the result.
* **Rotation** permits more loops to move the condition to the bottom
  for speed. The size preset skips rotation to avoid a second copy of the test.
* **Fast pairs** replace register copies and stack operations when
  the discarded registers are dead. This version omits the old rule
  that reused a load across stack writes.
* **Literal output** can replace short calls by character writes in
  both presets. The old size preset already did this. Shared output
  code accounts for many wins. The [independent tests](../bench/check_literal_output.py)
  check unedited programs and their own expected output.
* **Size helpers** allow smaller routines for multiplication and
  division in more places. The compiler still uses the standard
  routines for wide integers. See the runtime costs below.

Two specialized operations use the same measured rule.

* **Copy expansion** changes a constant-count LDIR into a sequence
  of LDIs. For larger copies it uses eight transfers per iteration
  and handles the remainder first. The [tests](../tests/test_speed_pairs.py)
  cover the count, destination bounds and a count greater than 255.
* **Floating-point comparison** uses separate calls for zero and
  positive powers of two. The routines preserve unordered comparisons
  for NaNs. The [tests](../tests/test_float_nan_compare.py) check all
  six relations with NaNs in both operand positions.

### Runtime cost

The counts below come from the linker symbol files for the first
build. Each row compares the programs that linked the routine with
the same programs in the disabled build. Some programs link more
than one of these routines.

| Control | Linked programs | Cycles saved | Image bytes saved |
|---|---:|---:|---:|
| `fast-div16` | 100 | 5.691% | −0.037% |
| `fast-fsub` | 175 | 0.482% | 0.110% |
| `fast-unpack` | 287 | 0.337% | 0.231% |
| `float-compare` | 78 | 1.039% | 1.269% |
| `compact-fcmp` | 160 | −0.515% | 1.313% |
| `size-helpers` | 108 | −0.962% | 2.256% |

I assembled the routines separately with `um80` to measure code
bytes. I used `CSEG` in place of `.CSEG` on temporary copies where
needed. The embedded runtime reader handles the section directive.
The linker can share helpers and the compiler can remove unused code.
The program measurements include these effects.

* The speed divider uses 156 bytes and needs no division helper.
  One alternative uses 87 bytes plus the 47-byte `__dv8n`.
  The other uses 66 bytes plus `__dv8n` and the 63-byte `__dv8w`. All three
  use two bytes to store the remainder.
* Subtraction uses 11 bytes in place of 20. It changes the sign
  of the temporary operand in place. The compiler uses this version
  only where the temporary is dead after the call. Both versions
  use the same addition routine. The float unpack routine uses 15 bytes
  in place of 25 and adds no helper.
* Comparison with zero uses 18 bytes. Comparison with a positive
  power of two uses 23. Both use a shared 16-byte NaN check.
  Of 78 programs that linked the check, 73 compared with zero
  and 18 compared with a positive power of two.
  The general comparison routine can still be necessary. It uses
  170 bytes, or 104 bytes in size mode. The compact routine needs
  no additional helper.
* The size helpers change 69 binaries. Of the 108 programs that use
  these routines, 10 link `__mul16c`. In the same group, 32 link the shared
  signed division code and 100 link `__div16`.
  The small multiplier uses 23 bytes. The other uses 38 plus
  helpers of 10, 17 and 78 bytes. Signed quotient and remainder
  use 45 bytes together or 35 bytes each. Both call `__div16`.

### Losses

The final speed preset lost more than 5% on two programs.
Partial allocation accounts for both losses. Compared with the
original compiler, `lc-657` needed 5.70% more cycles and
`ex-luhn` needed 5.07% more.
In `ex-luhn`, the loop reloaded the index and recomputed the address
of the current character. With this pass off, the count fell from
109,399 to 101,812 cycles.

In `lc-657`, the test and the switch
loaded the same character separately. Without partial allocation, the
count fell from 3,320 to 2,936. Without speed rotation alone, the
count rose to 3,397. The static cost estimate misses reuse that
later passes would otherwise find.

Two other programs lost more than 5% when I enabled partial
allocation alone. Both still beat the original compiler.
In `lib-strcmp`, the code reloaded the result in each loop test.
That cost 410 cycles (6.44%). In `algo-1752`, two stores moved
inside the loop and the compiler could no longer rotate it.
That cost 240 cycles (5.94%) but saved 20 bytes.

The largest size increase was 2.01% on the Dinesman puzzle. Partial
allocation added 16 bytes there and reduced cycles from 330,670 to
293,854. In `jsmn-demo` it added 19 bytes. Joint selection also
increased the final image by nine bytes, even though the pass limits
the size of each region. Later passes see different instructions.

Four comparisons had fewer than ten wins. None had a large Z80 advantage.
The index change helped nine programs in each preset. Examples
include the Unix mode formatter, the bloom filter, the Roman numeral
converter and the birthday puzzle. That last program saved 74.97%
of cycles with this pass.

The resident loop wins came from `ffs`,
`ls-mode`, `bcmp`, `memcmp` and `strncmp`. Three compare strings
or memory. They do not demonstrate three independent algorithms.

Loop evaluation saved cycles on one fixed input. With the pass
disabled, `rand` took 273,181 cycles. With it enabled, the count
was 2,665. The volatile seed gave the same binary and 273,587 cycles
on both sides. This compile-time gain does not predict the cost of
a generator with a runtime seed.

## Decisions on the other trials

The [original measurements](../bench/results/reconsider_summary.csv)
cover each of the 51 candidates. The [earlier review](reconsider.md#cases-outside-the-combinations)
also covers older cases that did not enter those trials. The following
decisions apply to this build.

| Passes left off | Reason |
|---|---|
| `crc-stream`, `byte-stores`, `byte-shift-xor`, `loop-parameters`, `carry-pointer` | No gain in their target metric. |
| `widen-word`, `narrow-bitwise` | Each speed trial had a large Z80 advantage and only four wins. The narrow size case also needs a separate check of integer promotions. |
| `cursor`, `rows`, `u8tof` | The speed means got worse. The conversion also enlarged 79 images. |
| Old `speed-unroll` budget, `countdown` | The higher unrolling limits cost 21% on the no-connection puzzle. Countdown slowed 24 programs and helped six. |
| `compact-mul32`, `compact-div32`, `compact-mul64`, `compact-div64`, `compact-sdivmod32` | Keep the standard wide routines. The [application runs](reconsider.md#checks-with-complete-programs) showed high cycle costs for smaller images. |
| `bank-saves`, `fast-startup`, `stack-copies` | The use of alternate registers or the stack needs checks of interrupt safety and stack aliases. |
| `tested`, `typed` | Check volatile aggregate and pointer accesses. The type prototype reads specifiers without checking the declarator of a type name. A pointer and its base can have different sizes. |
| `reload`, `regions`, `split`, `loop-state` | These passes share slots with partial allocation. Check escapes, overlapping slots and transfers at joins before combining the allocators. |
| `induction`, `stride` | Check the final pointer value on early exits and integer wraparound. |
| `divpair`, `fast-mul64` | Check signed remainder capture and carries across all four words respectively. |
| `mask`, `range` | Each changed one program. Check the types of the operands, including unsigned constants, before changing comparisons. |
| `outline-tails`, `upper` | Check tail calls with a live stack frame. The upper-byte trial grew 40 images for a mean saving of 0.00162%. |

The prototypes need further checks. A positive mean cannot establish
correctness.

## Verification

* Pytest reported 5,483 passes. It skipped two tests because the programs
  include the build time. Eight warnings reported
  differences from the host in programs with implementation-defined
  conversions. The uc80 option sets agreed. One warning concerns a
  pytest fixture that uses a deprecated form.
* Each build ran all 1,001 programs. The early Unix check passed
  276 of 278 runs. The full program check passed 2,000 of 2,002.
  The two known V7 `exp` results matched the recorded mismatch.
  They have no timing or weight in the results.
* Both Modbus builds passed. All 52 loop checks passed. The fixed
  and volatile seed checks passed. All 152 call evaluation builds
  matched native execution. All four external output tests passed
  with the optimization on and off in both presets.
* Both presets passed all 17 Z80 Bench workloads. The speed preset
  also passed all 85 C probes.

The baseline and all disabled builds use the same program sources,
runtime libraries, assembler, linker and emulator. The isolated runs
use worker processes that load the tools once. They reuse an object
only if the generated assembly matches byte for byte. The ordinary
corpus and snapshot runs check the enabled results separately.

The final run matched all 2,002 program records, including the binary
hashes. I also repeated the Z80 size comparison with partial allocation
off. All 17 workloads matched.

The [saved report](../bench/adoption.py) verifies the measurements,
both 1% tests, the Z80 comparison and the policy decision.


## Repeat the checks

Run `python3 bench/adoption.py` to regenerate the summary from the
saved program and Z80 measurements. Run `python3 bench/adoption.py --apps`
for the separate application results.

For a new comparison, run `python3 bench/corpus.py --check --disable NAME`.
Use the [control names](optimization_switches.md) without the
`--no-` prefix. This tests the current defaults. For the first 17
passes, use `--no-speed-unroll` on both sides. For example,
run this script from the repository root.

```sh
PYTHONPATH=bench python3 - <<'PY'
import subprocess
import sys
import retention

with retention.isolated(retention.LIVE_SPECS["speed-unroll"]):
    subprocess.run([sys.executable, "bench/corpus.py", "--check",
                    "--disable", "joint-ir"], check=True)
PY
```

Use `python3 bench/check_presets.py --check` for the current program
and Z80 audit. See the [policy](optimization_policy.md) for details.
The patch scripts for the [earlier trials](reconsider.md) use
`git archive` to read the compiler modules at `7e1e021`. Keep that
commit in the local history to repeat those trials.
