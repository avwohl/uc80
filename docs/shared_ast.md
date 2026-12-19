# Shared AST optimizations

The uc80 and uc386 compilers use the same C integer rules and AST optimizer
in [uc_core](https://github.com/avwohl/uc_core). Each compiler supplies its
type widths. An optimization must preserve the type and value of an
expression and all observable effects.

| Shared operation | Target decision |
|---|---|
| Literal types, promotions, arithmetic conversions and constant folding | Integer and pointer widths |
| Expression simplification, small loop unrolling and dead code removal | Code size estimates and limits |
| Direct calls, argument propagation, inlining and reachability | Entry points, external calls, interrupts and costs |
| Store removal, constant pointers, address reuse and value ranges | Symbol and type information |
| Loop-invariant code motion, repeated rows, string lengths and square updates | Local storage, register costs and enabled passes |
| Typed integer loop translation and proof | Table or instructions, space and time costs |

The Z80 [cost estimates](../src/uc80/ast_opt.py) and
[instruction selection](../src/uc80/ir_loops.py) stay in uc80.
The 386 compiler has its own cost estimates and instruction selection.
An additional pass can be useful on one target and cost more on the other.

Only uc80 calls four of the shared passes. These passes handle
row reuse, repeated string lengths, square updates and invariant array loads.
The 386 tests cover 12 optional passes. They do not establish the cost or
correctness of those four transformations on the 386.

## Evidence for uc80

This change moves existing passes. The [retention report](preset_retention.md)
contains the paired trials for the 1,000 scored programs. A check of the
saved trials reproduced the following results. The speed column gives the
reduction in cycles for the speed preset. The size column gives the
reduction in bytes for the size preset.

| Pass | Class | Speed | Size |
|---|---|---:|---:|
| Direct call evaluation | General | 3.731% | 1.973% |
| Constant arguments | Published general method | 1.001% | 0.883% |
| Invariant loads | Published general method | 0.126% | Off |

The [policy](optimization_policy.md) reports published methods separately.
The other general methods must save at least 1% in the applicable metric.
The saved trials measure each control separately. A comparison of releases
cannot measure the effect of one pass.

We classify the [loop transformation](loop_ir.md) as a specialized
optimization. We used `--no-loop-ir` for the control. New speed builds saved 45.70%, 46.50% and 94.29% of the
cycles for the independent sensor, flight and crash report examples.
The images grew by 517, 532 and 1,058 bytes. Each example exceeds the
5% threshold. The size preset keeps the original loops.

The translator can now model a local variable that saves masked bits
before a shift. It must prove the assignment and the subsequent test.

All seven CRC8 source forms gave the host result of 178. The original
loop and the form that saved the high bit each took 770,276 cycles.
With the transformation off, the second form took 3,063,253 cycles.
These variations check the implementation. They do not count as independent
programs for retention.

### Differences from uc80 0.13.0

All 1,000 scored programs passed with both presets. The historical Unix
`exp` test kept its two known output differences. All 2,002 output
checksums matched the previous release. The two images for `algo-2222`
were the only images that changed.

The inliner now sees 64-bit types in both type representations.
It keeps the function call in `algo-2222` to preserve the 64-bit return
conversion. This costs 7 image bytes and 32 cycles with either preset.

The address pass checks for index changes in both representations of an
operator. It now recalculates two addresses in CoreMark. The image grew
by 47 bytes for size and 57 bytes for speed. The cycle counts stayed
the same. All 119 Z80 Bench runs gave the expected result.

## Evidence for uc386

The 386 tests check division by an unsigned constant, mixed conditional
operands, multiplication by zero and two comparisons of different widths.
They run with and without the shared AST optimizer. The
[program tests](https://github.com/avwohl/uc386/blob/main/docs/optimizer_testing.md)
use the same C sources, runtime inputs and expected outputs as uc80.
The 386 measurements are independent of the Z80 retention decisions.
