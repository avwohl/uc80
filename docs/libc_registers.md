# Register arguments for CP/M library calls

20 December 2026 · [Policy](optimization_policy.md) · [Corpus](corpus.md) · [Paired results](../bench/results/libc_registers.csv.gz)

Keep register arguments in both presets for direct calls to 13
library routines. Across 1,000 programs, the speed preset used
**0.723% fewer cycles** and the size preset used **0.195% fewer bytes**.
Neither reached 1%. The policy permits this published general method
below that threshold. The largest gains in complete applications came
from repeated calls in the Partcl interpreter and the inih parser.

## What changed in applications

The [Partcl interpreter](https://github.com/zserge/partcl/blob/1ed1df73907875ee770ac65e6546bd56fbc6f637/tcl.c)
checks for a null pointer in `tcl_length`. Otherwise, it calls
`strlen`. The string pointer is already in HL. Previously the caller
pushed HL and the library fetched the pointer from the stack. The
caller then had to discard the argument and return.

In the speed build of `tcl-demo`, the non-null path now jumps directly
to `__strlen_hl`. The same library loop finds the end of the string.
Its return takes control straight back to the caller of `tcl_length`.
This also saves the two instructions that copied HL to BC.

The [C Algorithms queue](https://github.com/fragglet/c-algorithms/blob/90c1c80a2907cc098308a8cc519c1adef657f82c/src/queue.c)
needs memory for new entries. The allocator already accepts a size
in DE from other library routines. The compiler now puts the size
in DE for direct C calls too. It uses the same allocation code,
including its test for available space. The new entry for `free`
takes the pointer in HL and still saves and restores IX.

## Tests with complete programs

The [application runner](../bench/check_local_values.py) compares
CP/M output with the output from the original C sources on the host.
The [earlier tests](local_values.md#evidence-outside-the-corpus)
cover the Partcl interpreter, the jsmn examples and tests, and
tiny-regex-c. Each build of Partcl and `jsondump` runs three inputs.
These programs have no weight in the 1,000-program averages.

The runner now also builds the [inih example](https://github.com/benhoyt/inih/blob/523093ea012a3591550a676f9d811557a1243ee0/examples/ini_example.c)
and the upstream tests for the string parser. The host example reads
`test.ini` from the example directory. The CP/M port passes the same contents
from the console to `ini_parse_string`. The handler and output code
stay intact. The CP/M builds use the `isspace` function because the
macro can evaluate `*--end` more than once.

All 44 executions from 28 builds matched the host. The speed preset
saved 3.99% to 4.83% in the full Partcl interpreter. The configuration
example saved 3.20% in cycles and 49 bytes in the size preset.
The regular expression tests tied. `jsondump` saved only
59 cycles per run on all three inputs.

| Program | Preset | Cycles off | Cycles on | Bytes off | Bytes on |
| --- | --- | ---: | ---: | ---: | ---: |
| jsondump, manifest | speed | 708699 | 708640 | 5695 | 5692 |
| jsondump, nested array | speed | 21492 | 21433 | 5695 | 5692 |
| jsondump, order | speed | 311800 | 311741 | 5695 | 5692 |
| jsondump, manifest | size | 743206 | 743147 | 5410 | 5407 |
| jsondump, nested array | size | 23221 | 23162 | 5410 | 5407 |
| jsondump, order | size | 333941 | 333882 | 5410 | 5407 |
| simple | speed | 154399 | 153706 | 4518 | 4514 |
| simple | size | 167764 | 167071 | 4201 | 4197 |
| jsmn tests | speed | 1823937 | 1805812 | 12098 | 12051 |
| jsmn tests | size | 2044499 | 2026374 | 11652 | 11592 |
| Partcl, product | speed | 1429338 | 1366155 | 9878 | 9785 |
| Partcl, loop | speed | 11283909 | 10738926 | 9878 | 9785 |
| Partcl, procedure | speed | 1742291 | 1672725 | 9878 | 9785 |
| Partcl, product | size | 1521590 | 1465870 | 9520 | 9429 |
| Partcl, loop | size | 11939128 | 11478828 | 9520 | 9429 |
| Partcl, procedure | size | 1866305 | 1805039 | 9520 | 9429 |
| tiny-regex-c | speed | 1243701 | 1243701 | 6922 | 6922 |
| tiny-regex-c | size | 1310454 | 1310454 | 6723 | 6723 |
| inih, test.ini | speed | 600328 | 581127 | 2908 | 2871 |
| inih, test.ini | size | 612019 | 593493 | 2897 | 2848 |
| inih, strings | speed | 353657 | 339767 | 2258 | 2236 |
| inih, strings | size | 359192 | 345302 | 2247 | 2225 |

## Scripted programs

The [25 scripted programs](../bench/results/libc_register_apps.csv)
are a separate test of the same compiler switch. They include Unix
utilities and interactive programs from [the tier 3 collection](compiler_survey.md#scripted-applications).
The [runner](../bench/run.py) measures the entire session, including
startup and console calls. Each build used the same input script.
All 100 configurations matched the expected output in both runs.

| Preset | Wins | Ties | Losses | Cycles saved | Bytes saved |
|---|---:|---:|---:|---:|---:|
| Speed | 14 | 11 | 0 | 0.157% | 0.144% |
| Size | 19 | 6 | 0 | 0.155% | 0.139% |

The BSD text filter `pig` used 1,275,600 cycles, down from 1,302,971.
Its calls to `strlen` and `strchr` now pass arguments in registers.
The size preset saved 121 bytes in `fuzix-startrek` and 83 bytes
in `empire-trefonas`. No program used more cycles, image bytes or
BSS bytes in either preset.

## Published general method

The [LLVM `fastcc` convention](https://llvm.org/docs/LangRef.html#calling-conventions)
uses registers for arguments when the caller and callee agree on
the interface. The [uc80 table](../src/uc80/regcc.py) lists the
result type, argument types, registers and entry label for each
supported routine. The [compiler](../src/uc80/codegen.py) checks the
prototype and selects that label for a direct call. The ordinary
stack entry remains available, including for calls through pointers.

A label after the stack argument loads lets the two paths share
every instruction of the routine body. No new helper or instruction
is necessary in the library. The compiler uses its existing argument
loader for the first two values. If the routine needs the two pointers
in the opposite order, a single `EX DE,HL` exchanges them.

For a third argument, the routine expects a byte count in BC. The
compiler can load a constant or variable last. If the count needs a
calculation, the compiler saves the result on the stack and restores
it to BC before the call. The [register allocator](../src/uc80/reglocals.py)
uses the same table to determine which registers each call reads.

Both presets use this convention for whole CP/M programs with the
standard startup and runtime. The pass skips local definitions, hidden
names, assembly code, volatile arguments and calls with no
compatible prototype. It excludes interrupt handlers, atomic and
bit-precise types, and absolute objects. Separately compiled modules
keep the public convention. The [tests](../tests/test_libc_regs.py)
check all 13 routines, including overlap in `memmove`, an argument
with a side effect and direct and indirect calls to the same routine.

The [existing block operations](blockops.md) and
[literal output rules](address_optimization.md) run first. The
register convention affects calls that remain. A store to a device
still uses the original device path.

## Results across all programs

The [runner](../bench/corpus.py) used the same compiler, libraries,
source and input for each pair. The control added only
`--no-libc-regs`. All 1,001 programs ran in each configuration.
The four V7 `exp` runs had the known difference of 2116 versus 2117.
All other outputs matched.

Each preset has 1,000 correct pairs. Each program has equal weight.
Savings equal one minus the geometric mean of enabled values divided
by disabled values. Wins and losses use cycles for speed and linked
image bytes for size. The [checker](../bench/retention_report.py)
uses the original integers for the inclusive 1% test.

| Group | Preset | Pairs | Wins | Ties | Losses | Cycles saved | Bytes saved | At least 1% |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Combined | speed | 1,000 | 540 | 459 | 1 | 0.723% | 0.254% | No |
| Combined | size | 1,000 | 319 | 675 | 6 | 0.570% | 0.195% | No |
| Original | speed | 500 | 387 | 113 | 0 | 0.995% | 0.346% | No |
| Original | size | 500 | 173 | 324 | 3 | 0.691% | 0.233% | No |
| Added | speed | 500 | 153 | 346 | 1 | 0.450% | 0.162% | No |
| Added | size | 500 | 146 | 351 | 3 | 0.449% | 0.157% | No |

With the switch off, all 2,002 binaries matched the
[previous defaults](../bench/results/local_values.csv.gz).
Of the 1,000 scored programs, 33 saved at least 5% in speed mode.
None saved 5% in size mode.

Against the [stored peer results](../bench/corpus_peers.py),
uc80 beat the fastest correct peer in 708 of 831 programs, up from 704.
It gained wins on `algo-32`, `algo-709`, `algo-771` and
`rc-sorting-algorithms-permutation-sort`. The size preset won
755 of 830 comparisons, up from 754. It now wins on `strtok` and
ties on `alg-int_to_string`. The peer builds did not change.

### Tradeoffs

In both presets, `lc-159` saved 13 bytes but used 14 more cycles.
In speed mode, the count rose from 6,698 to 6,712. After the change
to the `strlen` call, the compiler kept a loop counter in BC.
It had to save and restore registers in the loop. With
`--no-register-locals` on both sides, the same program used 6,983
cycles with register arguments and 7,046 without them.

In size mode, `lib-memset` saved two bytes but used 231 more cycles.
Only the call to `puts` changed. The shorter code moved the buffer
by two bytes. The loop processes unaligned bytes separately.

Two unused bytes after the return restored the alignment.
The cycle count then fell from 15,586 to 15,289, below the original
15,355. Neither diagnostic changed the scored runs.

The table lists every larger image. Each of these builds ran faster.
For example, in `calg-sortedarray`, the register allocator moved a
counter from BC to shared storage. The compiler also chose different
sequences to share between functions.

| Program | Extra bytes for speed | Extra bytes for size |
|---|---:|---:|
| `calg-arraylist` | 3 | 4 |
| `calg-sortedarray` | 7 | 5 |
| `ex-phone-number` | 3 | — |
| `ex-sublist` | 6 | 9 |
| `ptx` | — | 2 |
| `rc-forward-difference` | 1 | 1 |
| `spell` | — | 2 |

### Effect outside common output routines

For 274 of the 540 faster programs, `puts` was the only routine
that used the new convention. This includes calls from test drivers.
To check the effect elsewhere, exclude every program that used
the register entry for `puts`, even if it also used other entries.

Of the 614 remaining speed builds, 162 ran faster and one ran slower.
The group used 0.423% fewer cycles. Of those programs, 163 used
other register entries. Those 163 used 1.585% fewer cycles.
Of the 906 remaining size builds, 225 were smaller and six were
larger. The group used 0.125% fewer bytes.

The first three groups below formed the initial trial. The last row
is a separate check that excludes 136 TheAlgorithms/C programs and
145 DSP and raymath programs. These families share test code.

| Group | Pairs | Speed wins | Speed losses | Cycles saved for speed | Size wins | Size losses | Bytes saved for size |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unix commands | 38 | 12 | 0 | 0.225% | 18 | 0 | 0.165% |
| Embedded libraries | 8 | 6 | 0 | 1.512% | 6 | 0 | 0.419% |
| C Algorithms | 13 | 13 | 0 | 1.818% | 11 | 2 | 0.481% |
| All three groups | 59 | 31 | 0 | 0.753% | 35 | 2 | 0.269% |
| Other programs | 941 | 509 | 1 | 0.721% | 284 | 4 | 0.190% |
| Without three families | 719 | 259 | 1 | 0.586% | 246 | 6 | 0.223% |

### Library code and use

I assembled the library modules before and after the change.
The instruction sequences and code sizes matched. The new entries
add no code or data. The only call to a separate console helper here
is the existing call from `__puts_s` to `__conout` (47 bytes).
The two allocator routines still share the same free list.

The linker included the same routines with the switch on and off.
At least one of the 13 routines was present in 560 speed builds and
341 size builds. These groups saved 1.287% in cycles and 0.569% in
bytes, respectively.

Links count programs with the entry in the symbol table. Uses count
programs with a call or jump to the entry in the final assembly.
The savings columns apply to all programs that link the routine.
Groups overlap, so each row includes the effects of other calls
in those programs.

| Routine | Entry | Code bytes | Speed links | Speed uses | Size links | Size uses | Cycles saved for speed | Bytes saved for size |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `malloc` | `__malloc_de` | 123 | 179 | 129 | 179 | 129 | 2.021% | 0.499% |
| `free` | `__free_reg` | 168 | 133 | 127 | 133 | 127 | 1.829% | 0.563% |
| `puts` | `__puts_s_hl` | 28 | 387 | 386 | 95 | 94 | 1.195% | 0.853% |
| `strlen` | `__strlen_hl` | 15 | 108 | 101 | 108 | 101 | 2.068% | 0.710% |
| `strchr` | `__strchr_reg` | 16 | 10 | 9 | 10 | 9 | 7.017% | 1.447% |
| `strcmp` | `__strcmp_reg` | 23 | 34 | 33 | 34 | 33 | 3.420% | 0.808% |
| `strcpy` | `__strcpy_reg` | 15 | 17 | 15 | 17 | 15 | 2.479% | 0.986% |
| `strcat` | `__strcat_reg` | 22 | 4 | 4 | 4 | 4 | 5.951% | 1.530% |
| `memchr` | `__memchr_reg` | 23 | 1 | 1 | 1 | 1 | 2.088% | 3.586% |
| `memset` | `__memset_reg` | 25 | 11 | 6 | 11 | 6 | 1.084% | 0.781% |
| `memcmp` | `__memcmp_reg` | 31 | 13 | 12 | 13 | 12 | 2.568% | 1.208% |
| `memcpy` | `__memcpy_reg` | 17 | 18 | 18 | 18 | 18 | 2.394% | 1.446% |
| `memmove` | `__memmove_reg` | 33 | 5 | 5 | 5 | 5 | 0.863% | 0.301% |

In total, 549 speed builds and 327 size builds called or jumped to a
register entry. They saved 1.313% in cycles and 0.594% in bytes,
respectively. All other binaries stayed identical.

## Separate Z80 Bench results

The [34 workload measurements](../bench/results/z80_libc_registers.csv)
tied with the register entries on and off. All 85 C feature checks
also passed on both runs of the
[project snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2).
The [upstream revision](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9)
reproduced all 34 results and passed its 84 feature checks.
The speed preset still uses 7.74% fewer cycles across the 13 scored
workloads than uc80 0.14.0. The [earlier passes](local_values.md#separate-z80-bench-results)
account for that reduction.

## Verification

The test suite passed 5,295 tests. Two tests skipped a comparison.
Both programs contain the build time. Eight warnings
reported known differences from the host. One warning concerned
a pytest fixture.

The separate early Unix run matched 276 of 278 outputs. Only the two
V7 `exp` runs differed. The Modbus, loop IR, loop evaluation, call
evaluation and literal output checks all passed. The application
tests also passed with the earlier `--no-local-values` control.
The check of the stored preset results passed.

## Reproduce the checks

Use the [test setup](early_unix.md#test-every-program). Rebuild the
libraries in an editable checkout to install the new entry labels.
Use the [shared parser correction](local_values.md#shared-parser-correction)
in uc_core for the full application checks.

```sh
uc80 --build-libs
python3 bench/corpus.py --saved bench/results/libc_registers.csv.gz --disable libc-regs
python3 bench/corpus.py --check --disable libc-regs
python3 bench/check_local_values.py --disable libc-regs
python3 bench/check_z80_bench.py --source snapshot
python3 bench/check_z80_bench.py --source snapshot --disable libc-regs
```

Use the stored inventory to repeat the scripted applications.
Write both sets of results to the work directory.

```sh
cut -d, -f1 bench/results/libc_register_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_FLAGS=--no-libc-regs UC80_BENCH_RESULTS=bench/_work/libc_off.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
cut -d, -f1 bench/results/libc_register_apps.csv | tail -n +2 | sort -u |
  UC80_BENCH_RESULTS=bench/_work/libc_on.csv \
  xargs python3 bench/run.py -c uc80 -m speed -m size --tier 3
```
