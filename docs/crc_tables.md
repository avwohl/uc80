# Optional CRC tables in uc80

22 December 2026 · [Compiler options](compiler_options.md#optional-crc-tables) · [Policy](optimization_policy.md)

**Both standard presets leave CRC tables off.** Use
`--opt-code-speed --crc-tables` to request the behavior of uc80 0.15.0.
This choice applies to every input.

The [earlier review](retention_1000.md#three-specialized-decisions)
counted extracts from three applications. Neither the lookup nor the
[register optimization](slot_optimization.md) changed a binary in the
1,000 scored programs. The application results explain why we kept the
option. We excluded those extracts from the program scores.

## What changed in the code

The [driver](../src/uc80/main.py) requires the speed preset and the
new option before it enables `gen.loop_ir`. The register optimization
for these lookups also requires `gen.loop_ir`. Other code still uses
the normal register allocator. The [tests](../tests/test_loop_ir.py)
check the output and the assembly for both shift directions.

The compiler still optimizes the C syntax tree. For some counted loops,
the [loop analysis](loop_ir.md) can prove that the state follows a CRC
recurrence. The [code generator](../src/uc80/ir_loops.py) can then use
a table in place of the bit loop. This changes the work that a speed
test measures.

The compiler can still miss equivalent C expressions.
For example, the option recognized the CRC8 test `crc & 0x80` but
missed `crc >= 128u`. Both forms gave the same checksum.

The suite includes a [CRC32 program](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/hash/hash_crc32.c).
Its expression `0xEDB88320 & (-(crc & 1))` kept the bit loop even
with tables on. In separate tests, multiplication by the low bit and
a conditional expression both allowed a lookup. Each executable gave
the correct checksums for two different inputs at runtime. We scored
only the original program.

## CP/M programs

The [paired builds](../bench/results/crc_tables.csv.gz) used the same
source, tools, libraries and inputs for each comparison. The enabled
build requested tables. One control canceled that request. The other
kept the lookup and disabled register allocation after it.

| Disabled decision | Preset | Wins | Ties | Losses | Cycles saved | Bytes saved | Mean ≥1% | Wins ≥1% |
|---|---|---:|---:|---:|---:|---:|---|---|
| Tables | Speed | 0 | 1,000 | 0 | 0% | 0% | No | No |
| Tables | Size | 0 | 1,000 | 0 | 0% | 0% | No | No |
| Registers after lookup | Speed | 0 | 1,000 | 0 | 0% | 0% | No | No |
| Registers after lookup | Size | 0 | 1,000 | 0 | 0% | 0% | No | No |

The [inventory](corpus.md) contains 139 Unix inputs and 862 modern
inputs. Each group of 500 scored programs had 500 ties. V7 `exp`
printed 2116 where the reference expects 2117 in every configuration.
We excluded this input from all scores. The separate standard run
matched the control without tables on all 1,001 inputs in each preset.

## Z80 Bench

Each build passed the 17 workloads in both presets and all 85 C probes
in the [snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2).
Only these three workloads changed in the [measurements](../bench/results/crc_tables_z80.csv).
Bytes include the full linked image.

| Speed workload | Standard cycles | Optional cycles | Standard bytes | Optional bytes |
|---|---:|---:|---:|---:|
| CRC8 | 2,043,916 | 430,246 | 267 | 514 |
| CRC16 | 3,336,158 | 696,509 | 292 | 1,026 |
| CRC32 | 5,648,641 | 1,900,853 | 359 | 1,538 |

Across the 13 scored workloads, the standard speed preset took
**38.28% more cycles** than the optional build. In the reverse
comparison, tables saved **27.69%**. Both figures use geometric means.
All ten other scored workloads and all four extra workloads kept the
same measurements. The size results stayed the same throughout.

With tables on, register allocation saved **8.75%** of cycles across
the same 13 workloads. The first comparison already includes that gain.
Both decisions have a large benchmark advantage under the policy.

## Separate application extracts

The [drivers](../bench/check_loop_ir.py) check code from five projects.
The [results](../bench/results/crc_tables_apps.csv) include driver costs.
They measure each extract, without the rest of its application.

| Extract | Standard cycles | Optional cycles | Cycles saved | Extra bytes | Cycles saved by registers alone |
|---|---:|---:|---:|---:|---:|
| Sensirion CRC8 | 350,678 | 165,348 | 52.85% | 263 | 13.68% |
| Betaflight CRC16 | 296,597 | 131,989 | 55.50% | 534 | 17.32% |
| Teensy CRC32 | 2,460,006 | 141,118 | 94.26% | 1,079 | 0.00% |
| ModbusMaster CRC16 | 844,432 | 207,929 | 75.38% | 583 | 37.15% |
| STM32 CRC16 | 157,544 | 72,748 | 53.82% | 531 | 16.99% |

For tables, we counted [Sensirion, Betaflight and Teensy](loop_ir.md).
They use different widths and update operations. For registers, we
counted Sensirion, Betaflight and the reflected ModbusMaster update.
STM32 repeats the Betaflight algorithm. The eight variations of
ModbusMaster add no independent programs.

Each decision meets the 5% requirement on three independent extracts.
Both qualify as **specialized options**. Neither qualifies as a
standard preset optimization under the [current test](../bench/retention_policy.py).

## Repeat the comparison

Use the [project setup](early_unix.md#test-every-program) and the
compiler from this checkout. The comparison used [uc_core at e93452a](https://github.com/avwohl/uc_core/tree/e93452a3a26c007a85e17aedc425c2242d72a748).
The Z80 Bench version probe read old metadata from the editable installs.
It reported uc80 0.9.1 and uc_core 0.5.0. The source was
[uc80 0.15.0](https://github.com/avwohl/uc80/tree/2cd2bb358756c4bdd4765fcab1e8a1e440e17757)
with this change and uc_core 0.6.1.

Run the standard checks first. Keep the optional measurements in separate files.

```sh
python3 bench/corpus.py --check
python3 bench/check_z80_bench.py --source snapshot -o bench/_work/standard.json
python3 bench/corpus.py --check --crc-tables --disable crc-tables --disable loop-ir-regs
python3 bench/check_loop_ir.py
python3 bench/check_z80_bench.py --source snapshot --crc-tables -o bench/_work/tables.json
python3 bench/check_z80_bench.py --source snapshot --crc-tables --disable loop-ir-regs -o bench/_work/registers-off.json
```

| Build | Program and benchmark files | Application file |
|---|---|---|
| Standard or tables explicitly off | `crc-tables` | `loop-off` |
| Optional tables | `on` | `loop-on` |
| Optional tables without register allocation after the lookup | `loop-ir-regs` | `loop-no-regs` |

To verify the saved program measurements, run the following command.

```sh
python3 bench/corpus.py --saved bench/results/crc_tables.csv.gz --disable crc-tables --disable loop-ir-regs
```
