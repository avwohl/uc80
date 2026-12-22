# Equivalent integer loops in uc80

16 December 2026 · [Optimization policy](optimization_policy.md) · [Paired builds](../bench/results/loop_ir.csv.gz) · [Source variations](../bench/results/loop_ir_variants.csv)

**Current builds require `--opt-code-speed --crc-tables`.** The
[current measurements](crc_tables.md) separate the two standard presets
from the optional lookup. The results below describe the original implementation.

The speed preset in this study used a small intermediate representation (IR) to
prove what a counted integer loop computes. Its first use is a **specialized
optimization** for shift registers with constant feedback, including CRCs.
Three independent application extracts used **45.70% to 94.29% fewer
cycles**. Their CP/M images grew by **517 to 1,058 bytes**. All 278 early
Unix binaries stayed identical to 0.10.4.

## What the compiler proves

The [Z80 adapter](../src/uc80/ir_loops.py) supplies types and costs.
The [shared C frontend](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_lower.py)
runs after the AST passes and before instruction selection. It converts a
small class of `for` loops and initialized `while` loops into typed
three-address operations. A reversed comparison, an equivalent increment
or a local variable holding a single bit can yield the same operations.

The [shared analysis](https://github.com/avwohl/uc_core/blob/main/src/uc_core/loop_ir.py) represents entry, header,
body and exit as basic blocks. In static single assignment form, two
phi nodes carry the counter and unsigned state around the loop. The
analysis computes the number of iterations and the final counter value
without relying on overflow. It then expresses each state bit as an XOR
of input bits and a constant. This proves the update for every possible
input, including when a branch, a conditional expression or multiplication
by a single bit selects the feedback. The polynomial and direction come
from those expressions.

The Z80 backend selects a table only for a proven 8-, 16-, 24- or 32-step
update on an 8-, 16- or 32-bit state. It orders byte reads before the
stores that would overwrite them. For multiple lookups it keeps intermediate
bytes in BC and DE, with HL addressing the table. It writes back the
counter if it was declared outside the loop. Matching tables share storage
and cost 256 bytes per result byte plus alignment. These choices affect
the speed preset only.

Volatile accesses, exposed addresses, calls, unproved bounds, unsupported
conversions and other side effects prevent this transformation. The
existing code generator handles loops the analysis declines. This is a
first use of SSA for pure integer loops. General control flow, memory
operations and register allocation still use the existing compiler.

Both targets use `uc_core.loop_ir`. The translator can track a local
variable that saves masked bits before a shift. It checks that the mask
fits the variable and that the test uses only bits in the model.
The [Z80 tests](../tests/test_loop_ir.py) check the result in the emulator.
See the [shared AST review](shared_ast.md) for the measurements.

## Independent measurements

For each pair, the enabled and disabled compilers differ only in the new
loop path. The original AST optimizations stay available on both sides.
The [drivers](../bench/check_loop_ir.py) check the outputs against a host
C compiler and fixed references. Measurements cover the whole CP/M driver
including initialization, input generation and output. The figures apply
only to these extracts on fixed data. Full firmware performance is unknown.

| Speed build | Cycles off | Cycles on | Fewer cycles | Image off | Image on |
|---|---:|---:|---:|---:|---:|
| Sensirion I²C sensor CRC8 | 352,758 | 191,562 | 45.70% | 1,597 | 2,114 |
| Betaflight CRC16-CCITT | 298,389 | 159,637 | 46.50% | 1,582 | 2,114 |
| Teensy crash report CRC32 | 2,507,588 | 143,132 | 94.29% | 2,593 | 3,651 |
| STM32 XMODEM cross-check | 161,284 | 87,640 | 45.66% | 1,592 | 2,114 |

The first three each clear the 5% threshold. They come from separate
projects, implement different checksums and exercise different operations.

- [Sensirion](https://github.com/Sensirion/embedded-common/blob/f1766fefcb65b0724ae85d9cf75e6ae3eec69533/i2c/sensirion_i2c.c#L37-L53)
  counts down from eight. The driver takes its constants from the
  [upstream header](https://github.com/Sensirion/embedded-common/blob/f1766fefcb65b0724ae85d9cf75e6ae3eec69533/i2c/sensirion_i2c.h)
  and checks nine lengths from 1 through 256 bytes.
- [Betaflight](https://github.com/betaflight/betaflight/blob/48cc1b605358b2dcc1f03dec1e244659bf247f54/src/main/common/crc.c#L29-L40)
  declares the counter in the loop. The driver checks four intermediate
  results while processing 256 bytes.
- [Teensy](https://github.com/PaulStoffregen/cores/blob/27adf000f85619481a47233bb977b64ac41f71d8/teensy4/startup.c#L669-L677)
  shifts right and multiplies a bit by a constant for 32 rounds per word.
  The driver supplies 64 words in place of the hardware crash record.
- [STM32 XMODEM](https://github.com/ferenc-nemeth/stm32-bootloader/blob/8848449728ca38db6924e130c035f3b379671ba3/Src/xmodem.c#L114-L136)
  uses a 128-byte block. Its CRC16 update duplicates the Betaflight
  algorithm. The checker reports four wins and counts only three toward
  the independent minimum.

## Sensitivity to the C source

The [compiler discussion](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7756854917)
prompted a check with the [ModbusMaster routine](https://github.com/4-20ma/ModbusMaster/blob/3a05ff87677a9bdd8e027d6906dc05ca15ca8ade/src/util/crc16.h).
Each driver processes 1,024 bytes and prints `ecfe`. These are nine forms
of one routine. The unmodified original already used a table. None of
these measurements contributes to the three independent wins.

| Speed build | Cycles off | Cycles on | Image off | Image on |
|---|---:|---:|---:|---:|
| Original | 303,193 | 303,193 | 2,114 | 2,114 |
| `i != 8` | 303,193 | 303,193 | 2,114 | 2,114 |
| `8 > i` | 831,120 | 303,193 | 1,528 | 2,114 |
| `i += 1` | 831,120 | 303,193 | 1,528 | 2,114 |
| Count down from eight | 1,117,840 | 303,193 | 1,539 | 2,114 |
| Equivalent `while` | 1,166,992 | 303,193 | 1,552 | 2,114 |
| Explicit nonzero test | 831,120 | 303,193 | 1,528 | 2,114 |
| Temporary low bit | 1,261,200 | 303,193 | 1,541 | 2,114 |
| Conditional expression | 276,569 | 276,569 | 2,114 | 2,114 |

The conditional expression already benefited from another optimization.
The new check also verifies byte-for-byte equality with the original for
the reversed comparison, alternative increment and explicit nonzero test.

## Coverage and reproduction

All 13 size builds were byte-identical with the option on and off.
All 26 disabled builds matched the released 0.10.4 binaries. Across
[139 historical Unix inputs](early_unix.md), 138 passed in each preset.
V7 `exp` repeated its recorded 2116 versus 2117 difference in both
presets and received no timing. The speed reduction across the 138
valid Unix pairs was **0.000%**. All 119 Z80 Bench results matched the
release, including 85 feature probes. Benchmark results are excluded
from the retention calculation.

The [emulator tests](../tests/test_loop_ir.py) also check left and right
shifts against a bit-at-a-time Python implementation. For one pair of
polynomials at each width they exercise all 256 byte values, all 65,536
word values and 1,024 distinct 32-bit inputs. Other tests cover live exit
counters, shadowed names, stack and shared storage, and cases where
the compiler must decline a transformation.

The original comparison used Python 3.15.3, upeepz80 0.2.8, um80 0.4.4,
uplox 3.3.2 and z88dk-ticks 2.5. A clean uc80 wheel with the released
uc_core 0.5.0 reproduced all 52 source-variation builds.

Use the [project setup](early_unix.md#test-every-program). The scripts
verify fixed source revisions and hashes so the comparison can be
repeated. Third-party sources and generated C stay in the ignored work
directory. To use different upstream revisions, update the source hashes
and review the extracts and host outputs together.

```sh
python3 bench/check_loop_ir.py
python3 bench/retention_report.py --saved --check loop-ir
```

The last command verifies the 432 recorded builds offline. An enabled
build covers 144 inputs in both presets. The disabled build covers those
same inputs in speed mode. The first command checks both presets today.
It compares the standard build, the optional lookup and the lookup without
register allocation. To reproduce the release comparison, run
`python3 bench/check_loop_ir.py --baseline` with the original 0.10.4 wheel.
