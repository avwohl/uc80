# What the comparison with five Z80 compilers changed

16 December 2026 · [Results by pass and program](early_unix/peer_passes.md) · [Original study](peer_gaps.md) · [Retention rules](optimization_policy.md)

**Three changes qualified.** On 138 correct Unix programs the speed
preset used **6.547% fewer cycles** and the size preset produced
**1.218% smaller images** by geometric mean. The changes improved 56
speed builds and 40 size builds. No program got worse on its preset's
target metric. As a tradeoff, speed images grew by 0.170% overall.
Fourteen grew individually, including eleven that use native math.
The other three were `memcmp` and `strncmp` at 14 extra bytes each
and `ffs` at four. Size builds also used 1.992% fewer cycles overall.

| Programs compared with the original peer executables | Programs | Speed wins before | Speed wins after | Size wins before | Size wins after |
|---|---:|---:|---:|---:|---:|
| Passed every build | 112 | 81 | 92 | 98 | 99 |
| Passed uc80 and at least one peer | 138 | 98 | 112 | 123 | 124 |

The baseline is uc80 d385b78 from the [six-compiler run](early_unix/current.md).
The same five peers and their original failures stay fixed. Wins require
beating the best successful peer on that input. On the common set,
uc80 now takes 63.0% of the best peer's cycles and 44.5% of the best
peer's image bytes, using the corresponding presets. The releases and
earlier studies retain their original results.

We ran all 139 inputs, including those other compilers could not build.
V7 `exp` still prints 2116 where the host reference expects 2117 after
scaling and truncation. This is the [previous precision difference](peer_gaps.md).
We verified the exact output on both sides of every comparison, left the
reference intact and gave the mismatch no score.

## What qualified

Each row in the [paired measurements](early_unix/peer_passes.md)
disables one optimization while the others stay enabled. Each of the
three is general and must save at least 1% across all correct Unix
pairs, including ties and losses. The four loop extracts and Modbus
driver are additional checks. They do not affect the means. The
[archive](../bench/results/peer_passes.csv.gz) includes 864 builds with
source, binary and output hashes. No compiler decision uses a program
name, input, expected result or timing marker.

### Loop registers

The [allocator](../src/uc80/resident.py) plans a whole loop before emitting
instructions. BC can hold a count while HL and DE walk two byte streams.
For a 32-bit value the same four registers hold the value through shifts
and bit tests. The allocator preserves the order of short-circuit tests,
increments and reads. It writes modified locals back on normal exit,
`break` and early return. It declines loops with unknown operations,
calls, possible aliases of the locals, volatile accesses or incompatible
types. The existing allocator handles ordinary pairs of 16-bit locals.

| Speed build | Cycles without loop registers | Cycles with loop registers |
|---|---:|---:|
| bcmp | 87,152 | 37,562 |
| memcmp | 92,952 | 42,082 |
| strncmp | 97,372 | 49,602 |
| ffs | 119,478 | 58,078 |
| ls-mode | 194,783 | 187,762 |

### Known arguments

Before inlining, [call analysis](https://github.com/avwohl/uc_core/blob/main/src/uc_core/known_args.py) checks every
direct call to a function in the whole program. It removes a parameter
only if every caller supplies the same supported integer literal,
compatible object address or function designator and the parameter can
be safely replaced. Definitions, prototypes and calls change together.
The analysis can follow a value saved in a private static when a single
store at entry precedes every path to the readers, including recursive
ones. A constant address says nothing about the contents of the object.

The pass protects public entry points, indirect targets, escaped or
modified values, type-sensitive uses and arguments with side effects.
It skips assembly and builds with custom runtime interfaces. A separate
inliner fix preserves the difference between the size of a pointer
parameter and the size of the array supplied by a caller.

* `qsort` goes from 176,852 to 119,642 cycles and from 1,291 to 844
  bytes. Its width and comparison function are fixed. Its data still
  arrive at runtime. A separate check sorted 20 records of widths one,
  two and three in both directions, using sorted, reverse and eight
  shuffled orders. All 120 executions with the pass on and off matched
  an independent sort of the complete records.
* `icvt` goes from 432,768 to 285,030 cycles. `what` goes from 79,192
  to 72,480 cycles and from 868 to 822 bytes. The smaller image comes
  from the size build, which is timed separately.

[Compiler tests](../tests/test_peer_passes.py) exercise pointer updates,
different exits, zero trips, signed shifts, recursion, mismatched
callers, callbacks that change a global, and expressions with side effects.

As a separate sensitivity check, we set aside all 35 programs that use
the same [input helper](../bench/early_unix/streams.py). On the remaining
103 correct pairs, known arguments alone still saved 1.644% in cycles
and 1.144% in image bytes. The official means include all 138 pairs.

### Native math

The [native generator](../src/uc80/native_math.py) consumes the symbolic
instructions from the [math program compiler](../src/uc80/lib/gen_vm_modules.py).
It emits direct calls to the same arithmetic primitives, preserves the
order of polynomial operations and can keep intermediate results in DEHL.
Each procedure has temporary space above that required by its callees.
Siblings share storage. The call graph of these programs is acyclic.

Only whole-program CP/M speed builds with the standard embedded runtime
are eligible. Large programs, large generated kernels, custom startup,
assembly and interrupt handlers retain the interpreter. The estimate
limits the generated block, but cannot guarantee that an entire application
will fit. Use `--no-native-math` when a speed build needs more room.
The size preset always keeps the [shared interpreter](libm_vm.md).

Eleven speed builds linked the interpreter with the pass disabled.
The table separates the bytes of the individual bytecode modules,
including entry stubs and tables, from the **756 bytes** shared by all
functions in one image. Native bytes include all generated callees.
Image and BSS changes are measured with native code enabled relative to
the interpreter. BSS is uninitialized storage outside the image.

| Program | VM modules | Native bytes | Image change | BSS change | Fewer cycles |
|---|---:|---:|---:|---:|---:|
| asin | 180 | 1,050 | +114 | −223 | 23.77% |
| c_cos | 873 | 5,209 | +3,580 | −187 | 37.93% |
| c_exp | 530 | 3,181 | +1,895 | −203 | 31.82% |
| c_log | 622 | 4,003 | +2,625 | −183 | 39.49% |
| c_sin | 873 | 5,209 | +3,580 | −187 | 37.93% |
| d_lg10 | 179 | 1,237 | +302 | −199 | 33.58% |
| j0 | 354 | 2,123 | +1,013 | −203 | 0.66% |
| j1 | 354 | 2,123 | +1,013 | −203 | 0.64% |
| pow | 355 | 2,295 | +1,184 | −199 | 34.85% |
| sinh | 176 | 1,058 | +126 | −215 | 28.91% |
| tanh | 519 | 3,086 | +1,811 | −187 | 30.38% |

To reproduce the breakdown, take the `__V_*` entries in the disabled
link map, identify distinct `lc_*.mac` modules by their `;STACK` records
and assemble each with `um80`. Assemble the generated code segment before
`common /UC80MATH/` separately with external declarations for the
arithmetic helpers. In all eleven cases, native bytes minus VM module
bytes minus 756 equals the entire change in image size. No extra helper
bytes were linked. The native frame replaces the interpreter's scratch
storage. In particular, `j0` and `j1` pay about a kilobyte for very
little speed. These figures count every linked module, including cold
code.

[Bitwise checks](../tests/test_native_math.py) compared 23 functions
on 172 inputs each, including signed zeros, infinities, quiet and
signaling NaNs, subnormals, neighboring values around reduction
boundaries and deterministic random bit patterns. All 3,956 returned
words matched the interpreter. Separately, the [accuracy suite](../tests/test_libm.py)
checked 4,276 results across 28 functions against Python's math functions
in each of the default and speed builds. Both passed with the existing
[tolerances and treatment of subnormal results](libm.md).

## Experiments and controls

The category and target preset were chosen before measuring each
experiment. General changes need a 1% reduction across the Unix suite.
Specialized ones need 5% on each of at least three independent programs.

| Experiment | Category | Preset | What the control disables |
|---|---|---|---|
| Loop register allocation | General | Speed | Keeping loop variables in registers between iterations |
| Constant arguments | General | Both | Propagation through internal calls and their saved arguments |
| Dead paths | General | Both | Proving non-null addresses and known fields, then deleting dead code |
| Invariant bit tests | Specialized | Speed | Moving a bit mask outside a loop |
| Range checks | Specialized | Speed | Combining two comparisons into one unsigned test |
| Array bounds | General | Both | Folding a constant scaled address |
| Console output | Specialized | Speed | Passing a character in a register to the bundled console routine |
| Native math | General | Speed | Compiling math programs into Z80 instructions |
| Register reuse across calls | General | Speed | Keeping an automatic variable in BC across calls that preserve BC |
| Tested bytes | Specialized | Both | Reusing a byte tested before returning it and advancing a cursor |

### Experiments left out

The [prototype archive](../bench/results/peer_trials.csv.gz) contains
1,728 builds. Each trial starts from the original compiler at d385b78.
The 278 Unix control results matched the six-compiler run in source
hash, status, cycles, image and BSS. The five supplemental checks ran
with each preset as well. The prototypes were measured independently
and discarded. Only their records and the analysis remain. These
measurements cannot establish that a prototype is safe for arbitrary C.

* **Dead paths.** Propagate known non-null addresses across both arms
  of a conditional, retain assignment effects and track local and
  aggregate field values until a possible write. Removing unreachable
  branches and unused stores made `cat` shrink from 989 to 671 bytes
  and `rev` from 946 to 738. It cost `split` 58 cycles. Neither preset
  reached the 1% rule.
* **Array bounds.** Folding a constant size, division and scaled address
  into a base plus offset made `ls-mode` 7.89% faster. Only one program
  benefited. The means were well below 1%.
* **Invariant bit tests and range checks.** A hoisted unsigned mask for
  a shifted bit saved 15.75% on `bcd`. Replacing the separate negative
  and upper-bound checks with a single unsigned comparison saved 11.30%
  in a separate build. Only `bcd` reached 5% in either trial.
* **Console output.** Passing the character directly in E to
  `__conout` saved 9.89% on `fputs`, but made `puts` 9.95% slower.
  Only one program qualified.
* **Tested bytes.** Reusing an already tested byte while advancing its
  pointer saved at least 5% in 23 speed builds, including `what` at
  17.93%. All 23 execute the same [in-memory input routine](../bench/early_unix/streams.py#L46).
  They count as **one independent example**. The 1.745% speed mean
  cannot qualify a specialized rule. No size build saved 5%.
* **Registers across calls.** Carrying an automatic variable in BC
  through calls known to preserve BC saved 10.14% on `fputs`. It made
  no difference elsewhere. Calls through the statement form of
  `putchar` can destroy every register.

| Prototype | Preset | Improved | Regressed | Mean reduction | Programs saving ≥5% |
|---|---|---:|---:|---:|---:|
| Dead paths | Speed | 9 | 1 | 0.199% | 1 |
| Dead paths | Size | 19 | 0 | 0.823% | 4 |
| Array bounds | Speed | 1 | 0 | 0.060% | 1 |
| Array bounds | Size | 1 | 0 | 0.021% | 0 |
| Invariant bit tests | Speed | 1 | 0 | 0.124% | 1 |
| Range checks | Speed | 1 | 0 | 0.087% | 1 |
| Console output | Speed | 1 | 1 | 0.007% | 1 |
| Registers across calls | Speed | 1 | 0 | 0.077% | 1 |
| Tested bytes | Speed | 33 | 0 | 1.745% | 23 sharing one routine |
| Tested bytes | Size | 35 | 0 | 0.172% | 0 |

## Remaining gaps

The largest relative speed gap is `bcd`, at 544,953 cycles versus
337,876 for LLVM-Z80. The largest size gap is `cat`, at 989 bytes
versus 696 for LLVM-Z80. Both are examples where the prototypes improved
one application but did not qualify for inclusion. Even after native
math, `c_exp` still takes 1,420,504 cycles against sccz80's 1,043,548.
The [comparison tables](early_unix/peer_passes.md#speed-comparisons)
give the remaining gaps and the cases in which uc80 took the lead.

## Independent checks

The full test run passed 4,862 tests and skipped two checks involving
`__TIME__`. Both passed separately when the ordinary and debug builds
ran in the same second. The nine warnings comprised eight informational
host differences and one pytest deprecation. A focused run passed all
84 tests, including the archive and math checks added after the full
run started.

A second run of all 278 Unix builds matched the paired study's input
hashes, status, cycles, image bytes and BSS. The ModbusMaster driver
passed both presets. All 52 loop-analysis builds and the four
compile-time evaluation checks passed. The volatile input still forced
the computation to run at execution time.

The Z80 Bench snapshot at `ca6f364` passed all 119 checks. Across
the 17 workloads in both presets, cycles and image bytes were unchanged
from d385b78. All 85 C feature checks passed. These results have no
weight in the retention decisions.

The local editable installation reported stale version metadata
(`0.9.1`). We verified its compiler path and repeated the 119 checks
with a wheel built from the working sources. All results matched.
The wheel also reproduced the `bcmp`, `qsort` and `c_exp` speed binaries
and outputs byte for byte. The wheel was built locally for verification.

## Reproduction

The measurements used Python 3.15.3, uc_core 0.5.0, upeepz80 0.2.8,
um80 0.4.4 and z88dk-ticks 2.5. The [source setup](early_unix.md#test-every-program)
keeps third-party programs and ports in the ignored work directory.
Use these commands to check the archived reports without recompiling.

```sh
python3 bench/early_gaps.py --check
python3 bench/retention_report.py --saved --check resident-loops known-args native-math
python3 -m pytest tests/test_retention.py
```

To repeat the measurements for the retained changes, use the following
commands and run all [project checks](../AGENTS.md). Each comparison
disables the same decision as its command-line switch.

```sh
python3 bench/retention.py on resident-loops known-args native-math
python3 bench/retention_report.py --check resident-loops known-args native-math
```

The [options](compiler_options.md) are `--no-resident-loops`,
`--no-known-args` and `--no-native-math`. Use `--write` on the second
command only to replace the snapshot and regenerate the paired tables.
The discarded experiments have archived results only.
