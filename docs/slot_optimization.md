# Local loads and registers at table lookups

20 December 2026 · [Policy](optimization_policy.md) · [Program inventory](corpus.md) · [Paired measurements](../bench/results/slot_controls.csv.gz)

**Keep both changes.** On 1,000 programs, dead load elimination saved
0.184% in cycles for speed and 0.184% in bytes for size. The gains
come partly from shared output code. Register allocation after a
table lookup helped three independent applications outside the corpus.

In the [separate Z80 Bench check](#separate-z80-bench-check), the
speed preset used **7.71% fewer cycles** across 13 scored workloads.
The load change helped CoreMark. The register change helped CRC8,
CRC16 and CRC32.

## How the comparisons work

The [corpus runner](../bench/corpus.py) built each of 1,001 programs
three times per preset. Each comparison used the same enabled build.
One control disabled only the removal of unused loads. The other
skipped the register allocator after loop replacement. The compiler
kept all other settings fixed.

The suite covers 139 historical Unix inputs and 862 modern inputs.
Each of the six configurations had the same V7 `exp` discrepancy
(2116 versus 2117). All other outputs matched. Each comparison has
1,000 scored pairs. Every input ran, including those for
which other compilers failed.

Each program has equal weight. Savings are one minus the geometric mean
of the enabled value divided by the disabled value. Wins and losses use
cycles for speed and linked image bytes for size. The tables include
ties in the pair count. The [checker](../bench/retention_report.py)
compares the original integers with the thresholds before rounding.

## Published general method

[LLVM removes dead machine instructions](https://llvm.org/doxygen/DeadMachineInstructionElim_8cpp_source.html).
It works backwards through the code to track which registers are live.
It removes an instruction only if the results are dead and the
instruction has no other observable effect.

The [uc80 implementation](../src/uc80/peep_flow.py) applies that test to
loads from stack slots and shared automatic storage. It joins the live
register bytes from all successors and traces each byte through
`EX DE,HL`. If either half of a pair remains live, the load stays.

After each change, the pass checks liveness again. It keeps loads that
can affect flags and reads that have a volatile access marker.
It assumes that an unknown call reads every register. It excludes
arbitrary pointers, global symbols and absolute addresses. The
[driver](../src/uc80/main.py) disables both new optimizations for
translation units that use atomic or bit-precise types.

The size preset now checks for `_Atomic` as the speed preset did.
This also activates the existing restrictions on call evaluation
and optional byte extraction in such files.

The [tests](../tests/test_dead_slot_loads.py) check branches, register
exchanges, partial uses and volatile reads. For example, `show_int`
calls `show_word` once for each half of a 32-bit value. In `algo-7`,
each call needs only two of the four stack bytes. In the speed preset,
the compiler can remove four indexed loads. This saves 12 bytes and
76 cycles per call to `show_int`.

### Results with and without `--no-dead-slot-loads`

Neither preset reached 1%. The [policy](optimization_policy.md)
permits this published general method below that threshold. With
the pass off, all 2,002 binaries matched the previous local run of
uc80 at `2642add`, including the two incorrect `exp` runs.

| Programs | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | Speed | 1,000 | 171 | 829 | 0 | 0.184% | 0.279% | No |
| Combined | Size | 1,000 | 159 | 833 | 8 | 0.296% | 0.184% | No |
| Original | Speed | 500 | 138 | 362 | 0 | 0.295% | 0.518% | No |
| Original | Size | 500 | 133 | 362 | 5 | 0.493% | 0.349% | No |
| Added | Speed | 500 | 33 | 467 | 0 | 0.074% | 0.040% | No |
| Added | Size | 500 | 26 | 471 | 3 | 0.098% | 0.018% | No |

No program ran more slowly in either preset. No speed image grew.
Eight size images grew by 3 to 11 bytes. The increase affected
`algo-50` (+6), `dd` (+10), `fix-exp` (+4), `fix-log` (+4),
`gsl-uni` (+3), `icvt` (+3), `od` (+11) and `s_cat` (+3).
All eight ran faster.

In `s_cat`, two local loads replaced a call
to a shared four-load sequence. The other calls still needed the
shared code.

### Effect of shared output code

In 99 of the 136 TheAlgorithms/C programs, the speed build changed
only in [`show_int`](../bench/modern/__init__.py). The other 37 speed
binaries in this family stayed identical. The first row below omits
all 136 programs. The second also omits the 145 DSP and raymath cases
that share the floating-point output routine `emit`. These checks
omit whole families, so they also remove gains in application code.

| Programs left | Speed wins | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---:|---:|---:|---:|---:|---:|
| 864 | 72 | 0.071% | 61 | 7 | 0.035% |
| 719 | 52 | 0.073% | 41 | 7 | 0.029% |

For example, `fix-log` fell from 5,744,735 to 5,522,682 speed cycles.
The size image for `tcl-demo` fell from 7,635 to 7,598 bytes.
Against the best correct result from the [archived peers](speed_review.md),
speed wins rose from 702 to 704 of 831 and size wins from 749 to 754
of 830. Both new speed wins used `show_int`. The peer results are
historical and do not affect the decision.

## Specialized register allocation

With [integer loop analysis](loop_ir.md), the compiler can prove
when a table lookup can replace a loop. Previously the compiler skipped register
allocation for the whole function after this change. The table lookup
has no backward jump. The [allocator](../src/uc80/reglocals.py) can
see the registers that the lookup reads and writes.

In that case, the [code generator](../src/uc80/codegen.py) now
runs the allocator. It still skips allocation if another generated byte loop
can carry private register values across a jump. The control
`--no-loop-ir-regs` keeps the table, the proof and the instruction
selection rules. The broader `--no-loop-ir` switch disables the
analysis itself. The [tests](../tests/test_loop_ir.py) check the state
and final counter for both `for` and `while` loops.

The speed and size results tied on each of the original 500 and
the added 500 programs. The register change saved **0%** in both
metrics for both presets. No binary changed. The decision to keep
this specialized change for speed depends on the separate application
results below.

### Independent applications

The [30 builds](../bench/results/slot_applications.csv.gz) use
code from five applications. The drivers check fixed inputs and
outputs. The numbers include the driver. They do not measure the full
firmware. These cases have no weight in the 1,000-program averages.

For a second check, each control used its own copy of the compiler.
All 30 binaries, outputs and measurements matched the first run.

| Speed build | Cycles off | Cycles on | Cycles saved | Bytes off | Bytes on | Counts toward 5% |
|---|---:|---:|---:|---:|---:|---|
| Sensirion sensor | 191,562 | 165,384 | 13.67% | 2,114 | 1,858 | Yes |
| Betaflight | 159,637 | 134,037 | 16.04% | 2,114 | 2,114 | Yes |
| ModbusMaster | 330,841 | 207,929 | 37.15% | 2,114 | 2,114 | Yes |
| STM32 XMODEM | 90,973 | 77,996 | 14.26% | 2,114 | 2,114 | No |
| Teensy crash report | 143,132 | 143,132 | 0% | 3,651 | 3,651 | No |

Three independent implementations each saved at least 5%. The
[original sources and drivers](loop_ir.md#independent-measurements)
show how the updates differ. Sensirion counts down through a CRC8.
Betaflight tests the high bit of a CRC16 and shifts left with polynomial
`0x1021`. The [ModbusMaster routine](https://github.com/4-20ma/ModbusMaster/blob/3a05ff87677a9bdd8e027d6906dc05ca15ca8ade/src/util/crc16.h)
tests the low bit and shifts right with polynomial `0xa001`.

The STM32 update repeats the Betaflight algorithm. The Teensy 32-bit
update showed no gain. Each implementation counts at most once.

In ModbusMaster, the compiler now keeps the checksum in registers
across updates. Both builds use the same two table pages. In Sensirion,
the shorter code moves the same 256-byte table from address `0x0800`
to `0x0700`. Alignment accounts for the full page of savings.

For size, the register control had no effect. The load control changed
only the Teensy size build in these five applications. It reduced
the image from 2,580 to 2,576 bytes and cycles from 2,737,439 to 2,696,479.

## Separate Z80 Bench check

The [local measurements](../bench/results/z80_slots.csv) compare
[uc80 before the changes](https://github.com/avwohl/uc80/tree/2642addb67b0fc6432bad3b0c10eb2e425f358ed)
with the new defaults and each separate control. The
[Z80 Bench snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2)
has 13 scored workloads and four extra workloads. Its size metric
subtracts the empty harness and the input bytes. Each run passed all 34 workload checks
and 85 C feature checks. The [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
gave the same 34 measurements with the new defaults. All 84 of its
feature checks passed.

| Workload | Preset | Cycles before | Cycles after | Cycles saved | Bytes before | Bytes after | Control that restores the old result |
|---|---|---:|---:|---:|---:|---:|---|
| CoreMark | Speed | 24,204,482 | 23,525,554 | 2.80% | 13,018 | 12,736 | `--no-dead-slot-loads` |
| CoreMark | Size | 25,828,359 | 24,957,191 | 3.37% | 11,747 | 11,609 | `--no-dead-slot-loads` |
| CRC8 | Speed | 770,276 | 463,022 | 39.89% | 559 | 559 | `--no-loop-ir-regs` |
| CRC16 | Speed | 1,261,814 | 831,705 | 34.09% | 815 | 815 | `--no-loop-ir-regs` |
| CRC32 | Speed | 2,208,108 | 2,019,664 | 8.53% | 1,327 | 1,327 | `--no-loop-ir-regs` |

The other 29 workload measurements tied. Across the 13 scored
workloads, the speed preset used **7.713% fewer cycles** and
0.168% fewer bytes. The size preset used **0.091% fewer bytes**
and 0.264% fewer cycles. Including all 17 workloads gives 5.953%
fewer speed cycles and 0.069% fewer size bytes. These local geometric
means do not enter either retention decision.

All [86 builds of equivalent source forms](../bench/results/z80_slot_variants.csv)
passed the upstream output checks. The variant runner reports the full
image size. Each change of name produced identical machine code.
The reversed CRC loop test and the swapped branches gave the same
speed timings as the original code. The CRC8 countdown and saved high
bit also took 463,022 cycles.

The outer test `len-- > 0` still affects timing.
It took 454,828 cycles for CRC8, 856,287 for CRC16 and 2,011,470 for CRC32.

## Correctness checks

All required program checks completed. The historical Unix check
had 276 correct runs and the two known V7 `exp` differences.
The Modbus, integer loop, loop evaluation, call evaluation and
literal output checks passed.

The full pytest run had 5,265 passes. Two tests skipped comparisons
because the programs embed their build time. Eight warnings reported
host differences for implementation-defined conversions in the
[generated tests](../tests/test_gen3_family.py). All eight uc80
option sets agreed. One warning concerned a deprecated pytest fixture.

A separate check ran all 75 generated integer and pointer programs
with each preset and the load control. All 375 builds agreed with
the reference build that disables local register allocation.
The [offline test](../tests/test_retention.py) also checks the
recorded comparisons against the policy.

## Reproduce the comparison

For current builds, use the [CRC table comparison](crc_tables.md#repeat-the-comparison).
The register control now requires the optional lookup.

For the original commands below, use the [test setup](early_unix.md#test-every-program)
and the compiler from this study. The runs used Python 3.15.3, uc_core at `e16c5cd`,
upeepz80 0.2.8, um80 0.4.4 and z88dk-ticks at `c16b712`.
The upstream version probe read stale package metadata for two editable
installs. It reported uc80 0.9.1 and uc_core 0.5.0. The imported source
trees were uc80 0.14.0 and uc_core 0.6.0.

Run the first command to verify the stored pairs. Run the second to
rebuild them. Each `--disable` option makes a separate comparison.

```sh
python3 bench/corpus.py --saved bench/results/slot_controls.csv.gz --disable dead-slot-loads --disable loop-ir-regs
python3 bench/corpus.py --check --disable dead-slot-loads --disable loop-ir-regs
```

Run the application checks with the Unix inventory. Use the full
corpus above for the general result.

```sh
python3 bench/retention.py on dead-slot-loads loop-ir-regs
python3 bench/retention_report.py --check dead-slot-loads loop-ir-regs
```

Run the independent benchmark checks. The harness changes only
the uc80 flags in a temporary copy.

```sh
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable dead-slot-loads
python3 bench/check_z80_bench.py --source snapshot --disable loop-ir-regs
python3 bench/check_z80_variants.py --defaults --source snapshot
```
