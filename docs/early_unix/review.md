# What still needs evidence in uc80 0.10.4?

The release removed two targeted shortcuts. **We cannot yet claim that
every retained optimization has demonstrated a benefit outside Z80
Bench.** The [individual checks](retention.md) apply the [new thresholds](../optimization_policy.md)
to the shipped compiler. Five of the 64 combinations met the measured
rule, 58 fell short and one needs independent evidence. The audit changes
no compiler defaults.

## What changed in the source?

* [Startup selection](../../src/uc80/main.py) no longer looks for
  `TIMER_START`. The [regression test](../../tests/test_famj_startup.py)
  gives the same program both that label and an unrelated label and
  checks BSS initialization under four option combinations.
* The [change to CRC handling](https://github.com/avwohl/uc80/commit/796edf9)
  removed a rule for a terminal CRC-16 loop with a carry variable. That
  cost 5.7% more cycles on CoreMark than 0.10.3. The replacement handles
  eight equal shift and conditional XOR steps, with either shift direction,
  multiple polynomials and 8-, 16- or 32-bit unsigned state. The
  [tests](../../tests/test_byte_loops.py) vary those properties, retain
  the final counter and reject unsafe cases such as volatile state.
* A separate, older [stream recognizer](../../src/uc80/byte_loops.py)
  still expects a post-decrementing length, input from a post-incrementing
  pointer, an XOR and an inner eight-round loop. The code checks types
  and address exposure. These guards explain some restrictions. They
  do not establish that the recognized pattern is common in applications.

The regression tests establish behavior on related examples. They earn
no performance credit. The [release audit](audit.md) gives the earlier
trace and whole-release results.

## What carries over?

The register-pair pass (`fast-pairs`) reduced cycles by **2.389%** across
the 138 correct Unix pairs. It sped up 87, tied 51 and slowed none.
22 gained at least 5%, including `colcrt`, `getenv`, `memcpy` and
`strcmp`. It [avoids redundant register and stack transfers](../../src/uc80/peep_flow.py)
when liveness permits. [Tests](../../tests/test_speed_pairs.py) cover
flags, calls, displacement limits and volatile accesses. Images also
shrank by 0.39% on average. This comparison measures the pass as a unit.
It cannot qualify each rewrite within it.

Sharing repeated straight-line instruction sequences (`outline-blocks`)
reduced the geometric mean image size by **1.589%**. 100 images got
smaller, 38 tied and none grew. The calls to the shared code cost 2.56%
more cycles on average. The [outliner](../../src/uc80/outline.py) checks
for positive savings and protects code reached by offset. Separate
[tests](../../tests/test_k2_size.py) cover both cases. This control keeps
tail sharing enabled.

Three [runtime substitutions](../../src/uc80/runtime.py) for the speed
preset also cleared 1%. They operate on the operands passed to arithmetic
routines, regardless of which source program called them. All three
helped `atof`, `fortune` and `sqrt`. None increased the cycle count of a
correct Unix pair. Both columns use the same 138 pairs and include ties.

| Routine | Cycle reduction | Image size change |
|---|---:|---:|
| [Integer to float](../../src/uc80/lib/rt_alt/rt_int_to_float.mac) | 2.506% | −0.226% |
| [Floating-point addition](../../src/uc80/lib/rt_alt/rt_fadd_registers.mac) | 2.217% | +0.760% |
| [Floating-point division](../../src/uc80/lib/rt_alt/rt_fdiv_digits.mac) | 1.239% | +0.001% |

These measurements compare each selected implementation with the
ordinary runtime in 0.10.4. They cannot isolate changes made to the
same implementation between two older releases.

The [compact floating-point product](multiply.md) helped all 32 correct
Unix programs that linked it. It missed the 1% suite-wide threshold. A
failure to reach that threshold is different from finding evidence of
a benchmark-specific shortcut.

The `crc-counted` rule saved **63.5%** of cycles on the independent
[ModbusMaster driver](audit.md#independent-crc-check), at a cost of
586 bytes. That is one qualifying application out of the three required.
Neither `crc-stream` nor `crc-unrolled` changed a single correct Unix or
ModbusMaster binary. The counted rule cannot supply evidence for them.

## Are three measured wins independent?

The [narrow bitwise operation](../../src/uc80/codegen.py) in speed mode
cleared 5% on three inputs. I left it **under review**. The generated
assembly shows a change in the original operations in each case, outside
the test adapters.

| Input | Operation | Cycle reduction |
|---|---|---:|
| [BSD uuencode](builds.md#uuencode) | Mask and combine bits to encode three bytes | 5.564% |
| [BSD uudecode extract](builds.md#uudecode) | Reconstruct bytes from encoded characters | 6.726% |
| [ModbusMaster](audit.md#independent-crc-check) | XOR a byte into a CRC word | 8.357% |

The two BSD sources have separate implementations. They are also
companion tools for the same format from the same distribution. Counting
them together gives two independent examples. Counting them separately
gives three. To avoid relying on this distinction, the audit withholds a
pass pending another independent example. The size preset had only one
qualifying input.

## Separate Z80 Bench diagnostic

These results show where benchmark scores depend on individual decisions.
They never enter the retention score. An unchanged result with one rule
disabled can mean another rule handled the same code.

Four controls affected Z80 Bench while leaving every correctly executing
Unix and ModbusMaster binary unchanged. They are the stream CRC loop,
indexed byte stores, forward byte copy and copy from a reader. In speed
mode the stream optimization alone cut the three CRC timings by 53.5%
to 69.1%. These four need independent evidence or removal before claiming
compliance. This sample cannot establish that they help only benchmarks.

The table includes every change in cycles or total bytes among eight
controls. Bytes include the harness and startup (`size_total`). The
upstream `minsize` preset selects uc80 size mode. All builds and probes
passed. Disabling `crc-counted`, `crc-unrolled` or `indexed-move` separately
changed neither measure on any workload.

| Control | Program | Preset | Cycles on | Cycles off | Bytes on | Bytes off |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `crc-stream` | crc16 | minsize | 2,041,828 | 3,569,663 | 273 | 299 |
| `crc-stream` | crc16 | speed | 536,867 | 1,155,313 | 1,026 | 1,026 |
| `crc-stream` | crc32 | minsize | 5,697,337 | 7,502,699 | 337 | 384 |
| `crc-stream` | crc32 | speed | 864,677 | 2,171,239 | 1,538 | 1,538 |
| `crc-stream` | crc8 | minsize | 1,282,049 | 2,326,589 | 258 | 279 |
| `crc-stream` | crc8 | speed | 237,863 | 770,276 | 770 | 770 |
| `byte-stores` | sieve | minsize | 2,170,290 | 2,682,340 | 212 | 221 |
| `byte-stores` | sieve | speed | 1,528,587 | 1,969,861 | 236 | 248 |
| `byte-stores` | sieve-bit | minsize | 18,700,666 | 19,066,868 | 282 | 297 |
| `byte-stores` | sieve-bit | speed | 14,536,047 | 14,648,481 | 307 | 308 |
| `byte-copy` | zx0 | minsize | 1,906,906 | 2,598,587 | 2,119 | 2,135 |
| `byte-copy` | zx0 | speed | 1,643,830 | 2,144,206 | 2,114 | 2,121 |
| `reader-copy` | zx0 | speed | 1,643,830 | 1,644,203 | 2,114 | 2,113 |
| `compact-fmul` | linsolve | minsize | 6,452,822 | 3,554,923 | 3,297 | 3,474 |
| `compact-fmul` | mandel | minsize | 357,271,791 | 176,733,382 | 1,636 | 1,811 |

## Reproduce the diagnostic

Use the [snapshot setup](../early_unix.md#test-every-program). Each run
uses the same source and libraries as the Unix controls. The upstream
harness checks 17 workloads in both presets and 85 C feature probes.
The workload source is Z80 Bench `ca6f364` with its ticks `c16b712`.
The released 0.10.4 wheel reproduced all 119 enabled source-build results.
These revisions identify the historical experiment. Use current sources
for new comparisons.

```sh
PYTHONPATH=bench python3 - <<'PY'
import subprocess
import sys
from retention import CONTROLS, WORK, isolated

WORK.mkdir(parents=True, exist_ok=True)
for name in ("on", "crc-stream", "crc-counted", "crc-unrolled", "byte-stores",
             "byte-copy", "reader-copy", "indexed-move", "compact-fmul"):
    with isolated(None if name == "on" else CONTROLS[name]):
        subprocess.run([sys.executable, "bench/check_z80_bench.py",
                        "--source", "snapshot", "-o", WORK / (name + ".json")],
                       check=True)
PY
```
