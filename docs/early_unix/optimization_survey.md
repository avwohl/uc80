# Measuring optimization opportunities on the Z80

16 December 2026 · [Survey and priorities](../optimization_survey.md) · [Compiler at 3e5ff47](https://github.com/avwohl/uc80/tree/3e5ff47) · [Evaluation rules](../optimization_policy.md)

**Register allocation is the strongest place to start.** Existing register
locals reduce cycles by 8.031% across the suite. Paying to preserve them
around calls can also make a loop slower. The [assembly experiments](#three-assembly-experiments)
show two ways to save work by changing which values live in registers
and for how long.

The switch comparisons measure the current compiler. Hand edits and
equivalent C examples illustrate possible improvements on specific
inputs. The compiler, runtime, expected outputs and default settings are
unchanged.

## Six compiler controls

[All 1,872 measurements](../../bench/results/optimization_survey.csv.gz)
cover 139 historical inputs, Modbus and four loop extracts in 13
configurations. Each preset has its normal build and five runs disabling
one feature at a time. Loop rotation adds one speed run because size
already leaves it off. The enabled builds match all 288 baseline records
in the [previous study](peer_passes.md).

All configurations reproduced the same known V7 `exp` rounding discrepancy
(2116 instead of 2117). All other outputs matched. The table includes
all 138 correct Unix pairs, including ties, regardless of peer support.
The five supplemental checks do not enter these means. A win means the
**enabled** build used fewer cycles for speed or fewer image bytes for
size. Both savings columns use `1 − geometric mean(enabled / disabled)`.
A negative number means the enabled build cost more. The last column
tests the preset's primary metric against the inclusive general threshold
with exact integer products.

| Control | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `--no-licm` | speed | 138 | 0 | 0 | 0.000% | 0.000% | No |
| `--no-licm` | size | 138 | 0 | 0 | 0.000% | 0.000% | No |
| `--no-licm-load` | speed | 138 | 0 | 0 | 0.000% | 0.000% | No |
| `--no-licm-load` | size | 138 | 0 | 0 | 0.000% | 0.000% | No |
| `--no-register-locals` | speed | 138 | 98 | 4 | 8.031% | 3.788% | Yes |
| `--no-register-locals` | size | 138 | 105 | 3 | 8.632% | 3.699% | Yes |
| `--no-addr-cse` | speed | 138 | 6 | 0 | 0.060% | 0.056% | No |
| `--no-addr-cse` | size | 138 | 4 | 2 | 0.106% | 0.001% | No |
| `--no-narrow-index` | speed | 138 | 0 | 0 | 0.000% | 0.000% | No |
| `--no-narrow-index` | size | 138 | 0 | 0 | 0.000% | 0.000% | No |
| `--no-loop-rotate` | speed | 138 | 53 | 0 | 0.848% | -0.901% | No |

* **Register locals.** The largest speed gains were `strlen` (61.44%),
  `rindex` (51.23%) and `index` (49.04%). The four slowdowns were `cat`
  (15.19%), `atol` (1.38%), `expand` (0.34%) and `split` (0.07%).
  Image size grew in `atof` (0.21%), `i_sign` (0.04%) and `ecvt` (0.02%).
  This switch measures the register-local allocator. Some loop lowerings
  can still use registers independently.
* **Loop-invariant code motion (LICM).** Neither the whole pass nor
  the narrower load-hoisting switch changed a single correct Unix or
  supplemental binary in either preset. The controls overlap. Disabling
  the whole pass also disables its load optimization.
* **Address reuse.** [Address CSE](../addr_cse.md) reuses calculations
  within straight-line code. Its best speed result was 3.88% on `factor`.
  In size mode `factor` grew 0.67% and `cal` grew 0.46%. The gain across
  programs was small. This test says little about carrying an address
  from one loop iteration to the next.
* **Index narrowing.** [Narrowing](../narrow_index.md) computes the
  low 16 bits of certain 32-bit address expressions directly. Turning
  it off changed no correct binary in either preset, including the five
  supplements. The 16-bit stride examples below need a different pass.
* **Loop rotation.** [Moving the repeated test](../loop_rotation.md)
  saved cycles in 53 programs and slowed none. `strlen` saved 16.47%,
  `strpbrk` 12.48% and `strcspn` 10.35%. Images grew in 55 programs,
  by up to 51 bytes in `tr`. The overall 0.848% speed improvement falls
  short of 1%. Six inputs saved at least 5%. A general loop transformation
  cannot switch categories after seeing those wins.

Each switch includes any effects on subsequent passes, register pressure
and library selection. Their gains cannot be added. A row below 1% does
not establish eligibility under the general rule. This is a diagnostic
survey of existing switches. The [policy](../optimization_policy.md)
requires a separate review for individual transformations, including
scope, correctness and independent evidence for any specialized rule.

## Where hoisting makes a difference

The three larger CP/M games below use the same
[terminal support code](../../bench/programs.d/games_curses.toml).
All 18 builds passed their checks. Compare speed cycles in the first
three numeric columns and size image bytes in the last three. “Loads
off” disables only the load part of LICM.

| Game | Cycles | LICM off | Loads off | Cycles saved | Bytes | LICM off | Loads off |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| worm | 374446204 | 523485556 | 374446204 | 28.47% | 6913 | 6912 | 6913 |
| mille | 669962498 | 920451506 | 669962498 | 27.21% | 18461 | 18462 | 18461 |
| canfield | 472424379 | 651850395 | 472424379 | 27.53% | 19420 | 19417 | 19420 |

Disabling only load hoisting left all three games’ cycles and image
sizes unchanged in both presets. In `worm`, `tc_wr` scans 80 columns of
a display row. With the whole pass disabled, the compiler
computes `y * 80` with seven Z80 additions inside the column loop. With
LICM the additions occur before that loop and each column reloads the
row offset. See the [source pattern](../licm.md). One operation can be
important in a hot inner loop even when the whole Unix suite misses it.
The games share this routine, so these runs do **not** demonstrate
three independent uses for the specialized threshold. They are excluded
from the Unix scores.

## Where cycles go

[Profiles for all 138 correct speed builds](../../bench/results/optimization_profile.csv)
come from an instrumented copy of z88dk-ticks. Each run had to reproduce
the original output and cycle total for the same binary. Each share is
computed per program. The last two columns count programs.

| Instruction group | Median share | At least 10% | At least 20% |
| --- | ---: | ---: | ---: |
| indexed | 1.14% | 17 | 3 |
| direct | 13.55% | 92 | 32 |
| stack | 9.02% | 59 | 15 |
| calls | 8.13% | 49 | 6 |
| indexed + direct | 16.47% | 115 | 55 |

The [instruction classifier](../../bench/early_profile.py) groups
IX/IY displacement accesses, direct absolute memory accesses, pushes
and pops, and calls and returns. Calls count the instructions themselves,
including conditional tests. The callee's work is counted where it runs.
The combined row adds two disjoint groups within each program before
taking the median. These are shares of executed cycles. Many accesses
are necessary, and the groups leave out ordinary indirect loads such
as `LD A,(HL)`.

* Indexed accesses alone account for 47.1% of `qsort`, 36.1% of `memchr`
  and 18.6% of `memccpy`. These are useful places to inspect frame use.
* Direct accesses reach 36.0% in `i_indx` and 34.0% in `rdwr`. Improving
  only IX addressing would miss most of the opportunities across programs.
* Pushes and pops take 29.3% in `number`, 26.5% in `strtok` and 18.7% in
  `cat`. Trace the values being saved before deciding which can stay in
  registers.

## Three assembly experiments

I changed local copies of the generated speed assembly, assembled with
`um80` and linked with `ul80` and the same libraries. Reassembling each
unmodified control reproduced the original COM file byte for byte.
All three edits produced the reference output on their existing CP/M
inputs. Image sizes here use the **speed** build throughout.

| Program | Cycles before | Cycles after | Saved | Image bytes before → after | BSS bytes unchanged |
|---|---:|---:|---:|---:|---:|
| `cat` | 129223 | 109014 | 15.64% | 1012 → 1008 | 536 |
| `memchr` | 61249 | 41689 | 31.94% | 379 → 366 | 14 |
| `od` | 654061 | 443624 | 32.17% | 2998 → 2992 | 153 |

1. **Split register lifetimes around a loop.** In `cat` the normal
   code saves and restores BC and DE around both `take` and
   `__putchar_v`, four push/pop pairs per copied byte. Saving both
   once on entry, reading the saved stream with `POP HL` and `PUSH HL`
   and restoring both on exit beat even the 112179 cycles with
   register locals disabled. The fastest [previous peer](current.md)
   was LLVM-Z80 at 111500 cycles. A general implementation needs to check
   all loop entries, exits, uses, clobbers and stack offsets.
2. **Choose registers for the loop.** In `memchr` the count was being
   read from and written to an IX frame every iteration. The edit kept
   the count in BC, the cursor in HL and the search value in DE. It
   saved HL across the signed comparison and advanced the cursor only
   on failure. It preserved the count check before reading memory.
3. **Reuse both outputs of division.** In `od` the formatter divides
   before a recursive call and takes the remainder afterwards. Profiling
   showed 202 calls each to `__sdiv32` and `__smod32`. Only `od` called
   both helpers on these inputs, which limits the case for a pass
   focused solely on this pair. The
   [signed divide](../../src/uc80/lib/rt/rt_sdiv32.mac) already gets a
   magnitude remainder from [the divider](../../src/uc80/lib/rt/rt_div32.mac).
   Saving the low word in the unused slot for the local digit before
   recursion and applying the dividend's sign afterwards avoided a second
   division. The digit is narrowed to an int here. A general transformation
   must retain the required width, respect signedness and save the
   remainder privately for each call. Global scratch space can be clobbered.

These local trials establish that cheaper sequences exist for these
inputs. They do not establish general correctness, expected gains on
other programs or eligibility to enable a compiler transformation.

## Equivalent C loops

The [seven examples](../../bench/loop_examples.py) use the same
96-byte array and read length 32, factor 307 and stride 3 from volatile
globals into unsigned locals. Each version prints all 16 bits of its
result. The harness calculates the expected output independently in
Python and checks both versions in both presets. The totals include
startup and output. Cycles come from the speed preset and image bytes
from the size preset.

| Example | Cycles before | Cycles after | Bytes before | Bytes after |
| --- | ---: | ---: | ---: | ---: |
| triple | 6352 | 4809 | 301 | 294 |
| stride | 14302 | 7010 | 329 | 311 |
| product | 5386 | 5386 | 327 | 327 |
| dependent | 13831 | 5404 | 347 | 330 |
| division | 25333 | 5311 | 445 | 451 |
| unswitch | 5350 | 4947 | 303 | 331 |
| fusion | 9894 | 7561 | 342 | 319 |

* **triple and stride.** Replacing `a[3*i]` or `a[d*i]` with a moving
  pointer saved 24.29% and 50.99% respectively. The final advance here
  lands one past the array. A compiler must check the bounds and
  arithmetic before making this replacement in arbitrary C.
* **product.** For `a[i] ^ (k*d)` the compiler already hoists the
  multiplication. The two versions have identical main code. With
  `--no-licm` the original takes 12205 cycles instead of 5386.
* **dependent.** After `t = k+3` inside the loop, `t*d` is still
  computed each iteration. Precomputing `(k+3)*d` demonstrates why
  invariant detection should follow the definition of `t`.
* **division.** A guard on `n` allows the source to move `k/d` out
  without introducing a division on a zero-trip path. The gain here
  costs six bytes. A conditional use could require another guard.
* **unswitch.** Testing `k & 1` once saved 403 cycles and cost 28
  bytes. The input exercises only the odd path.
* **fusion.** One scan accumulating two sums saved 2333 cycles and
  23 bytes. Both scans only read the shared input. A general pass must
  prove that reordering accesses preserves dependencies.

These examples measure one input each and are excluded from all
retention decisions. In particular, a large percentage on one example
cannot establish how often a pattern occurs in existing code.

## Reproducing the measurements

From the repository root, the first command verifies the archived pairs
and profile counts and prints the two summary tables offline. To rerun
the experiments, follow the [tool and source setup](../early_unix.md)
and use the same compiler revision. Start with `UC80_BENCH_FLAGS` unset.

```sh
python3 bench/optimization_survey.py
python3 bench/early.py --check
python3 bench/optimization_survey.py --measure --profile --source "$Z88DK"
python3 bench/loop_examples.py
UC80_BENCH_FLAGS=--no-licm python3 bench/loop_examples.py
```

Set `Z88DK` to the z88dk source tree used for ticks. A fresh run writes
new survey tables under `bench/_work/early/optimization_survey/`.
`--measure` alone needs no instrumented emulator. `--profile` alone
requires the ordinary `early.py --check` binaries to match the archive.
The hand edits above are separate diagnostic experiments.

To rerun the larger programs with the [game harness](../../bench/run.py),
use separate result files so that ordinary results stay intact.

```sh
mkdir -p bench/_work
for test in on licm licm-load
do
    flag=""
    if [ "$test" != on ]
    then
        flag="--no-$test"
    fi
    UC80_BENCH_RESULTS="$PWD/bench/_work/survey-$test.csv" \
        UC80_BENCH_FLAGS="$flag" python3 bench/run.py -c uc80 worm mille canfield
done
```

## Validation

The [project checks](../../AGENTS.md) ran against the surveyed compiler.

* The full pytest run passed 4,871 tests and skipped two comparisons
  because the input expands `__TIME__`. A separate check built
  `test_preproc.c` with and without debug information in the same
  second. Normalized assembly and COM bytes matched and the debug file
  was present. Pytest reported eight existing host-difference notices
  and a fixture deprecation.
* The standard Unix run passed 276 of 278 executions with only the two
  known `exp` differences. The Modbus check passed both presets. All
  52 loop IR and four compile-time evaluation checks passed. The
  Z80 Bench snapshot passed 17 workloads in both presets and 85
  feature checks.
* A second profiling run reproduced the archived 138 profiles exactly.
  A separate rebuild of `strlen`, `exp`, `cat` and `factor` across all
  13 configurations matched all 52 records, including the known
  mismatch. The [offline test](../../tests/test_retention.py) checks
  the complete archive, common baseline, printed tables and profile
  coverage.
