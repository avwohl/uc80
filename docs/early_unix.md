# Does the Z80 Bench speedup carry over to early Unix?

## Unix subset of the 1,001-program suite

At [2eecb1c](https://github.com/avwohl/uc80/tree/2eecb1c) uc80 passed 138
of 139 Unix inputs in each preset. V7 `exp` has the known discrepancy.
Against the best passing [archived peer](corpus_peers.md) on each of
those 138, uc80 won **112 speed** and **124 size** comparisons, with
26 and 14 losses respectively and no ties. These counts include cases
where some competitors failed. The earlier 111- and 112-program studies
require every compiler in their comparison to pass. See [required checks](../AGENTS.md)
for the full suite and [setup](#retrieve-the-programs) for the Unix inputs.

## Earlier comparisons

The [report index](early_unix/README.md) identifies the build and
purpose of each saved Unix study, including the file named `current.md`.

The [six-compiler comparison](peer_gaps.md)
covers all 139 programs with uc80 d385b78 and five peers. It includes
[every result and the remaining gaps](early_unix/current.md), instruction
profiles and separate experiments on ways to close the gaps. The
[follow-up](peer_passes.md) measures three compiler changes against
that baseline and [checks each change separately](early_unix/peer_passes.md).
The [optimization survey](optimization_survey.md) compares 45 techniques
with uc80 at 3e5ff47 and [measures six more controls](early_unix/optimization_survey.md).
The release comparisons below retain their original measurements.

15 December 2026 · [Preset gains](early_unix/optimizations.md) · [By program](early_unix/programs.md) · [All builds](early_unix/builds.md) · [CRC experiment](early_unix/crc.md) · [Compiler survey](compiler_survey.md)

**Yes, with a smaller advantage than the development benchmarks suggest.**
On the 111 programs that passed every build, uc80 0.9.0 used 9.1% fewer
cycles and 4.3% fewer image bytes than 0.8.0. The revised compiler used
14.6% fewer cycles and 4.3% fewer bytes than 0.8.0. The gains were largest
on library drivers. On the 32 command ports the cycle reductions were
2.0% for 0.9.0 and 4.3% for the revised compiler.

Disabling the two CRC optimizations in 0.9.0 left **all 278 Unix binaries
byte-for-byte unchanged**. On Z80 Bench, disabling the same optimizations
raised the geometric mean cycle count of the 13 scored workloads by 62%.
Three of those workloads are CRCs. The Unix improvements therefore came
from other changes. The Unix set has no dedicated CRC test and says little
about applications that spend most of their time computing CRCs.

The [release audit](early_unix/audit.md) isolates the changes from 0.10.2
to 0.10.3 and checks the new CRC rule with a serial communications library.
The speed gains from 0.10.3 carried over to 0.10.4 on all 138 passing inputs.

The [individual checks](early_unix/retention.md) compare builds with each
selected optimization enabled and disabled. Only five of the 64 tested
combinations of optimization and preset cleared the new
[retention policy](optimization_policy.md). The [multiply example](early_unix/multiply.md)
separates savings in a routine from savings in complete programs.
The subsequent [integer loop analysis](loop_ir.md) improved three
independent application extracts. All 278 Unix binaries stayed identical.
The [next comparison](peer_improvements.md) uses the same peer results
to measure compile-time evaluation, block transfers and a smaller formatter.
The new speed build won 81 of 111 comparisons and the size build won 97.

## Did 100 programs see a substantial improvement?

**108 of 111 improved on at least one measure compared with the
defaults in the original study. Of those, 60 gained at least 5% and 42 gained at least 10%.**
Using 5% as a practical threshold, the count falls short of 100 even
when comparing with `-O0`. The [preset report](early_unix/optimizations.md)
shows the exact counts, sign tests and per-program changes.

| Baseline | Fewer cycles | Smaller image | Either improved | Either ≥5% | Either ≥10% |
|---|---:|---:|---:|---:|---:|
| Study default | 89 | 100 | 108 | 60 | 42 |
| Study `-O0` | 108 | 111 | 111 | 86 | 54 |
| 0.8.0 default | 93 | 101 | 109 | 60 | 42 |

The speed preset saved a median 3.19% of cycles compared with the
study default. The size preset saved a median 1.72% of image bytes.
These are separate builds. A program that improved in both appears
once in each “either” count. The default already enables optimization.
`-O0` disables several passes, including peephole optimization. The
0.8.0 comparison also captures runtime and library changes.

Most of the larger gains came from library drivers. Against the study
default, 46 of 68 drivers, three of 11 extracts and 11 of 32 command
ports improved by at least 5% on one measure. `i_dim` tied the default on both measures.
`mktemp` and `sh-glob` got slower in speed mode and larger in size mode.

## How often did uc80 beat the five peers?

Each program has its own fastest peer and smallest peer. A win means
strictly faster in the speed build or strictly smaller in the size build.
The ratios are geometric means of uc80 divided by the best peer on each
program. A ratio of 0.81 means 19% fewer cycles or bytes. Each input
gets equal weight. The two presets produce separate binaries.

| uc80 build | Fastest | Cycle ratio | Smallest | Image ratio |
|---|---:|---:|---:|---:|
| 0.8.0 default (`56208ad`) | 55/111 | 0.948 | 92/111 | 0.744 |
| 0.9.0 (`9d78a10`) | 70/111 | 0.862 | 97/111 | 0.712 |
| 0.10.3 (`b3212b4`) | 76/111 | 0.810 | 97/111 | 0.711 |
| Revised (`796edf9`, labeled `uc80` in the CSV) | 76/111 | 0.810 | 97/111 | 0.711 |

| Revised compiler by source | Fastest | Cycle ratio | Smallest | Image ratio |
|---|---:|---:|---:|---:|
| Commands and games | 24/32 | 0.909 | 23/32 | 0.883 |
| Extracts | 8/11 | 0.663 | 10/11 | 0.669 |
| Library drivers | 44/68 | 0.792 | 64/68 | 0.649 |

The V7 `hangman` session took 340,444 T-states against 528,833 for
LLVM-Z80. `join` was close at 235,252 vs 236,870. The V7 `qsort` driver
lost on both measures. It used 176,852 T-states against 151,460 for SDCC
and 1,291 bytes against 1,119 for LLVM-Z80. The largest time loss was
V7 `rand`, about six times the LLVM-Z80 time. The `cat` image was 2,302
bytes against 696 for LLVM-Z80.

Startup, I/O, library selection, drivers and printing results all count.
Even a small `printf` can dominate a tiny library program. These whole
CP/M measurements cannot isolate code generation, predict a general win
rate or establish correctness on other inputs.

## Retrieve the programs

In a checkout with Python 3.11 or later, run `python3 bench/early.py --prepare`.
This downloads only the two recorded source archives, verifies their
SHA-256 hashes and applies the recipes without compiling or running C.
The command checks each port against the exact source digest in the
host references. Pass individual names such as `qsort hangman` to prepare
a subset. Rerunning the command reuses the verified local archives.

The ignored directory `bench/_work/early/sources/` contains the original
source files and archive notices under `original/` and the standalone
compiler inputs under `ported/`. Each port is named after its program.
The [build report](early_unix/builds.md) gives the original path for each
one. Keep the archive notices with the originals. The repository and PyPI
distributions omit these downloaded and generated sources.

## Test every program

The [expanded suite](corpus.md) includes these 139 Unix programs and
862 modern C inputs. Run both the historical check and the full suite
for new work. The additional cases leave the historical reports intact.

With uc80, its libraries, um80 and z88dk-ticks available, run
`python3 bench/early.py --check`. It always checks every input with both
uc80 presets, independent of peer results. The command reports the known
V7 `exp` output difference as `WRONG`, with no timing. It accepts only the
exact [recorded mismatch](../bench/early_unix/known/exp.txt) or a correct
result. Any new difference, build failure or timeout fails the check.
The CSV goes to `bench/_work/early/run.csv` by default. Use `-o` for a
different file.

CI runs these checks on pushes to main and on pull requests. For the
[required local checks](../AGENTS.md), install uc80 and build its
libraries. Use Python 3.11 or newer for the benchmark tools. The following
commands build the reference emulator on Linux from the comparison snapshot.

```sh
python3 -m pytest tests/
suite=$(python3 bench/import_suites.py --source snapshot z80-bench)
"$suite/tools/build-ticks.sh"
export Z88DK="$suite/.cache"
python3 bench/early.py --check
python3 bench/corpus.py --check
python3 bench/check_modbus.py
python3 bench/check_loop_ir.py
python3 bench/check_loop_eval.py
python3 bench/check_call_eval.py
python3 bench/check_literal_output.py
python3 bench/check_z80_bench.py --source snapshot
```

The [loop checks](loop_ir.md) include four additional application extracts
and nine variations of ModbusMaster. [Direct-call evaluation](optimization_next.md)
and [literal output](address_optimization.md) also have independent tests.
These checks stay separate from the Unix inventory and benchmark scores.

For peer comparisons, set `Z88DK` back to a complete z88dk installation.

## Coverage and failures

The [source recipes](../bench/early_unix/) use 139 different historical C
files. There are 104 from [Seventh Edition Unix](https://github.com/dspinellis/unix-history-repo/tree/e005199fcbe9d3676ddf72c1d31dd42f7216ad8a/usr/src)
and 35 from the [Berkeley archive](https://github.com/dspinellis/unix-history-repo/tree/515282d08337a5f1c65b9121691b41a7850ba8b2)
including its 4.2 and 4.3 BSD reference trees. The fixed archive revisions
and checksums preserve the historical inputs. Downloaded source stays in
the ignored work directory.

* 38 command ports exercise utilities and games with fixed arguments,
  in-memory files, scripted play or deterministic random inputs.
* 16 extracts exercise parts of larger programs. These include `awk`
  field splitting, `ls` permissions, the in-memory sort and comparator
  from `sort`, shell globbing and parts of several games. The full `awk`,
  `ls`, `sort` and `Rogue` were outside this run.
* 85 standalone drivers use 45 libc sources, 14 libm sources and 26 C
  implementations from the Fortran runtime. The 68 shared passes include
  38 libc, eight libm and 22 Fortran runtime drivers.

The harness translates old function declarations to prototypes, supplies
missing declarations, redirects system calls and shrinks some buffers.
The [individual edits](../bench/early_unix/commands.py) record the porting
decisions. Each compiler receives the same source, including conditional
declarations for platform headers. A SHA-256 digest ties each result to
its [host reference](../bench/early_unix/golden.json). All 139 references
from `cc -std=c99 -O0 -fno-builtin` also matched a second host build
with `-O1 -fsanitize=address,undefined`.

A pass requires a successful build, a memory map and the complete expected
output under z88dk-ticks, allowing CP/M carriage returns and eight-column
tab expansion. The harness checks the larger of file length and image plus
BSS at address 0x100 against the CP/M stack at 0xC9FE, reserving 2 KiB.
The largest shared image plus BSS was 25,151 bytes. Image comparisons
exclude BSS. Each program has a six-second emulator limit. Build tools
have a 1,800-second timeout.

The [build report](early_unix/builds.md) includes all 2,363 comparison
results and 278 additional controls. Both controls passed on the same
111 programs used for the peer comparison. A failed build, timeout, bad
map, excessive footprint or output difference in any
of the original 17 configurations removes that program from **all** shared
comparisons. Failures have no scored cycles. They can reflect unsupported
APIs, port limitations, runtime differences or compiler defects.

* Revised uc80 passed 138/139 in both presets. V7 `exp` printed 2116
  where the host printed 2117 after scaling and truncation. This is
  consistent with a precision difference. The check stays exact. Version
  0.8.0 also missed the expected `grep` output.
* All three z88dk backends printed 0 for the `+2e2` field in `awk-fields`
  where the host printed 200. 80cc failed to compile `sort-lines`.
  Both programs passed with uc80, LLVM-Z80 and SDCC.
* The C beautifier `cb` exceeded the build timeout on SDCC and zsdcc.
  Both compiled and passed in both modes in a separate diagnostic run
  with `--max-allocs-per-node` reduced from 200,000 to 3,000. These
  fallback results stay outside the comparison.

Two checks show the effect of this inclusion rule. Across the 137 programs
all uc80 versions passed, 0.9.0 saved 11.7% in cycles and 4.6% in bytes
against 0.8.0. The revised compiler saved 17.6% and 4.6%. Against the
best available passing peer on each of the 138 revised uc80 passes, the
revised compiler was fastest on 92 and smallest on 122.

## What changed in the compiler?

* Startup formerly inspected a `TIMER_START` assembly label when choosing
  how to clear a large BSS. This rule predates 0.9.0. Startup now follows
  [BSS size and the preset](startup_fast.md) regardless of label names.
  The only Unix measurement changed from 0.10.3 was `colcrt` in size mode.
  Its image shrank from 2,870 to 2,796 bytes and the full run took
  3,066,804 cycles instead of 2,839,835. The speed build stayed unchanged.
* The speed preset had a rule for a particular five-statement reflected
  CRC-16 loop immediately before a return. That rule is gone. The
  [replacement](../src/uc80/byte_loops.py) recognizes eight identical
  shift and conditional XOR steps on unsigned 8-, 16- or 32-bit state.
  It handles either shift direction, branches or conditional expressions,
  counted loops and unrolled statements. It checks exposed addresses
  and volatile objects and preserves the final counter. [Tests](../tests/test_byte_loops.py)
  cover alternate polynomials, storage layouts, later uses and near misses.

The [control run](early_unix/crc.md) disables only
`try_emit_crc` and `try_emit_reflected_crc` in 0.9.0. In speed mode only
four Z80 Bench workloads changed.

| Workload | 0.9.0 cycles | CRC rules disabled | Revised compiler |
|---|---:|---:|---:|
| `crc8` | 237,891 | 2,076,692 | 237,863 |
| `crc16` | 536,879 | 3,524,607 | 536,867 |
| `crc32` | 864,677 | 7,457,643 | 864,677 |
| `coremark` | 21,071,585 | 21,932,076 | 21,727,678 |

The revised compiler passed 17 workloads with each preset and all 85 C
probes in the December snapshot. Compared with [0.10.3](../bench/results/z80_bench.csv),
CoreMark took 5.7% more cycles and its speed image shrank by 731 bytes.
All other speed timings and all 17 size results stayed the same.
Z80 Bench times only the marked region and subtracts an empty program
from each image. Its numbers cannot be pooled with the Unix measurements.

## Peers and reproduction

The [December 15 run](https://zlfn.github.io/z80-bench/data/runs/2026-12-15.json)
has five distinct non-uc80 compilers that passed all 13 scored Z80 workloads
in both `speed` and `minsize`, after dropping the duplicate fixed SDCC
baseline. In order of geometric mean speed they are LLVM-Z80, 80cc,
zsdcc, SDCC and sccz80. The experiment uses the published optimization
flags with the project's CP/M adapters. The local tools are stable releases
and the published runs use nightlies.

| Peer | uc80 faster | uc80 smaller | Size flags | Speed flags |
|---|---:|---:|---|---|
| LLVM-Z80 | 90/111 | 98/111 | `-Oz` | `-O2` |
| z88dk 80cc | 105/111 | 111/111 | `-O2 --opt-code-size` | `-O2 -fframe-pointer` |
| z88dk zsdcc | 107/111 | 111/111 | `-SO3 --opt-code-size` | `-SO2 --opt-code-speed` |
| SDCC | 92/111 | 104/111 | `--opt-code-size` | `--opt-code-speed` |
| z88dk sccz80 | 105/111 | 111/111 | `-O3` | `-O2 --opt-code-speed` |

Both SDCC variants use 200,000 allocations per node. The run used
[LLVM-Z80 23.1.6-r1](https://github.com/llvm-z80/llvm-z80/releases),
[SDCC 4.6.0](https://sdcc.sourceforge.net/) build 16555 and
[z88dk 2.5](https://github.com/z88dk/z88dk/releases) build
`37960a1a59` including zsdcc 4.6.0 build 16639 and z88dk-ticks.
The uc80 revisions share Python 3.15, uc_core 0.5.0, uplox 3.3.2,
upeepz80 0.2.8 and um80/ul80 0.4.4. Each uses its own runtime and libc.

Run `python3 bench/early_markdown.py` to regenerate all four Markdown
reports offline. The checked measurements are stored as CSV inputs for
the [peer comparison](../bench/results/early_unix.csv), [controls](../bench/results/early_unix_controls.csv)
and [CRC experiment](../bench/results/early_z80_bench.csv).

To check the saved matrix offline run `python3 bench/early_report.py`.
Add `--summary summary.csv` to see the source, winning peers and
exclusion reasons for each program.
To rebuild, install this checkout in editable mode, put SDCC and the
uc80 tools on PATH and set `LLVMZ80` and `Z88DK` to the release roots
that contain `bin/`. Use Python 3.11 or later. The first run downloads
the verified archives. Only `--golden` compiles and executes host C.

```sh
export Z88DK80CC="$Z88DK"
uc80 --build-libs
d="$PWD/bench/_work/early"
mkdir -p "$d"
python3 bench/early.py --golden
python3 bench/early.py -j 6 -o "$d/six.csv"
python3 bench/early_report.py --current "$d/six.csv"
python3 bench/early.py -c uc80 -m default -m O0 -o "$d/controls.csv"
```

For a quick check use `python3 bench/early.py -c uc80 qsort hangman`.
The full historical comparison needs a checkout with the release commits.
Run the following in the same shell.

```sh
run_release() (
    v="$1"
    dir="$d/$v"
    mkdir -p "$dir"
    git archive "$2" src | tar -x -C "$dir"
    shift 2
    export PYTHONPATH="$dir/src"
    uc80 --build-libs
    python3 bench/early.py -c uc80 --label "uc80-$v" "$@" -o "$d/$v.csv"
)
run_release 0.8.0 56208ad -m default
run_release 0.9.0 9d78a10
run_release 0.10.3 b3212b4
python3 bench/early_report.py "$d/six.csv" "$d"/0.*.csv -o "$d/combined.csv"
```

To repeat the CRC experiment, create an isolated copy of the exported
0.9.0 source and disable the two lowering functions there. The check
below compares the input and executable bytes for both presets.

```sh
control=$(mktemp -d "$d/control.XXXXXX")
cp -R "$d/0.9.0/." "$control/"
python3 - "$control/src/uc80/byte_loops.py" <<'PYTHON'
from pathlib import Path
import sys

p = Path(sys.argv[1])
text = p.read_text()
for name in ("try_emit_crc", "try_emit_reflected_crc"):
    signature = f"def {name}(gen, stmt):\n"
    assert text.count(signature) == 1
    text = text.replace(signature, signature + "    return False\n")
p.write_text(text)
PYTHON
PYTHONPATH="$control/src" python3 bench/early.py -c uc80 --label uc80-no-crc -o "$d/control.csv"
python3 - "$d/builds" <<'PYTHON'
import json
from pathlib import Path
import sys

for name in json.loads(Path("bench/early_unix/golden.json").read_text()):
    base = Path(sys.argv[1]) / name
    for mode in ("size", "speed"):
        for file in ("unix.c", "prog.com"):
            a = base / "uc80-0.9.0" / mode / file
            b = base / "uc80-no-crc" / mode / file
            assert a.read_bytes() == b.read_bytes(), (name, mode, file)
PYTHON
```

Run `python3 bench/check_z80_bench.py --source snapshot -o results.json`
with each compiler's `PYTHONPATH`, saving each JSON under a different name.
This uses Z80 Bench `ca6f364` and upstream ticks `c16b712`.
