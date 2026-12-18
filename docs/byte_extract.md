# Extracting a field from one byte

**Update for the expanded suite.** The [1,000-program review](retention_1000.md)
makes byte extraction opt-in and keeps short literal output replacement
in size mode only. The results below describe the earlier 500-program study.

17 December 2026 · [Policy](optimization_policy.md) · [Baseline audit](benchmark_behavior.md)

**Keep direct byte extraction in both presets.** The [paired builds](../bench/results/byte_extract.csv.gz)
saved 1.935% of speed cycles and 1.769% of size bytes across 500 programs.
The improvement in this corpus comes from formatting results. The
[independent checks](#does-this-help-outside-the-output-driver) also
show gains when storing integers to a byte stream and encoding UTF-8.

| Preset | Faster / slower | Cycles saved | Smaller / larger | Image saved | Primary saving with two best gains set to zero |
|---|---:|---:|---:|---:|---:|
| Speed | 275 / 0 | 1.935% | 194 / 0 | 1.340% | 1.865% |
| Size | 191 / 84 | 0.626% | 275 / 0 | 1.769% | 1.722% |

Both arms reproduced the known V7 `exp` mismatch in both presets.
The other 2,000 executions matched the expected results. All 1,002
disabled builds matched the [0.10.5 baseline](../bench/results/z80_controls.csv.gz)
including executable hashes. This also checks the combined effect of
turning off the three earlier rules on these inputs.

**Concentration matters.** All 275 changed programs use the same
[word output helper](../bench/modern/__init__.py). The 145 raymath
and CMSIS-DSP programs also use the same floating-point output code.
In speed mode the assembly changes were in these output functions.
The other 225 correct programs had identical binaries in both presets.
These numbers cannot establish a faster math or DSP implementation.

| Source | Correct pairs | Speed cycles saved | Size bytes saved |
|---|---:|---:|---:|
| TheAlgorithms/C | 136 | 3.361% | 3.305% |
| CMSIS-DSP | 82 | 3.090% | 3.551% |
| raymath | 63 | 3.962% | 2.178% |
| Unix, libc and Exercism | 219 | 0% | 0% |

Against the [same five archived peers](corpus_peers.md), speed wins
rose from 395 to 398 of 488 and size wins from 422 to 431, with one
size tie. The source hashes match. The peers were not rebuilt.

## Why 84 smaller programs took longer

In size mode, 45 DSP and 39 raymath programs used more cycles.
The largest increase was in `dsp-braycurtis_distance`. The image
shrank from 1,721 to 1,676 bytes, but cycles rose from 186,190 to
192,895 (+3.60%). The [outliner](../src/uc80/outline.py) trades calls
and returns for repeated instruction sequences. Changing the bytes
in the output routines also changes which sequences it shares.

To isolate that interaction, we rebuilt just those 84 programs with
the call to `outline.shrink` in [main.py](../src/uc80/main.py) bypassed
on both sides. All [168 runs](../bench/results/byte_extract_outline.csv.gz)
passed. With outlining off, byte extraction saved both cycles and bytes
on all 84 programs. The largest slowdown above became a saving of 234
cycles, from 170,088 to 169,854. This diagnostic leaves the preset and
the full-suite score unchanged.

## Scope and control

Classify this as a general instruction selection change in the CP/M
speed and size presets. Measure the effect of `--no-byte-extract` alone
on all 501 inputs with the three unqualified rules disabled. Keep the
change in each preset only if the geometric mean falls at least 1% in
speed cycles or size image bytes, respectively, with no correctness
regressions. Check both quantities and report separately how much gain
comes from repeated use of the same output routine.

## How the compiler selects the load

When an expression needs only its low byte, the
[code generator](../src/uc80/codegen.py) can work back from the requested
bits to the source bytes. For a shift by `k` and a mask `m`, it computes
`(m & 255) << k` at compile time. For an unsigned source it drops bits
above the width that must be zero. For a signed source it declines if
the answer needs copies of the sign bit.

If all remaining bits lie in one byte, load that byte straight into A.
Rotate by the shorter route, then mask out unwanted bits. With
`(v >> 13) & 0x58`, the selected source bits are 16, 17 and 19.
The load comes from offset two of a little-endian 32-bit value.
Three `RLCA` instructions put the bits in positions 3, 4 and 6.
With `(v >> 7) & 3`, the two requested bits straddle a byte boundary
and the ordinary lowering remains in use.

The address must be fixed relative to a label or stack frame. Variables,
structure members and constant array indices can qualify. The rule
leaves volatile reads, atomic translation units, variable counts,
expressions with side effects, bit-fields and `_BitInt` to the original
code. It adds no runtime helpers and makes no assumption about BDOS
or alternate registers.

## Does this help outside the output driver?

We froze the selector before choosing these three examples. The
[independent runner](../bench/check_byte_extract.py) extracts unchanged
functions from the same source revisions used by earlier studies. A
driver processes 64 values starting from a runtime seed. Each executable
runs on three seeds. The driver prints both halves of each **byte**,
with no extraction from wider integers in the output routine.
Every one of the [36 runs](../bench/results/byte_extract_inputs.csv)
matched the native output. All seeds gave distinct outputs within
each example and took the same number of cycles.

| Function | Speed cycles off → on | Saved | Size bytes off → on | Saved |
|---|---:|---:|---:|---:|
| [SQLite, write a big-endian word](https://github.com/sqlite/sqlite/blob/version-3.55.0/src/util.c#L1788) | 138,704 → 125,840 | 9.27% | 278 → 264 | 5.04% |
| [sdefl, write a 16-bit length](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/external/sdefl.h#L508) | 73,232 → 70,864 | 3.23% | 237 → 232 | 2.11% |
| [utf8.h, encode a code point](https://github.com/sheredom/utf8.h/blob/470c80dabf32bbb92ec98aa8efe423f72c2d877e/utf8.h#L1716) | 156,304 → 144,272 | 7.70% | 573 → 555 | 3.14% |

These examples exercise the operation deliberately. They give no
estimate of its frequency in applications and earn no score.

## Development benchmark costs

The three older [experimental rules](optimization_switches.md#opt-in-experiments)
are now off by default. All 17 Z80 Bench workloads passed in both
presets and all 85 language probes passed. Disabling the old decisions
increases the time and sometimes the bytes of six workloads. The table
compares 0.10.5 with the revised presets, using the upstream timing
markers and bytes above the empty harness.

| Workload | Speed cycles before → after | Size bytes before → after |
|---|---:|---:|
| CRC8 | 237,863 → 770,276 | 45 → 66 |
| CRC16 | 536,867 → 1,155,313 | 60 → 86 |
| CRC32 | 864,677 → 2,171,239 | 124 → 171 |
| AES-256 | 24,385,474 → 33,224,430 | 1,388 → 1,436 |
| Sieve | 1,528,587 → 1,969,861 | 129 → 138 |
| Bit sieve | 14,536,047 → 14,648,481 | 199 → 214 |

A separate run disabling only byte extraction reproduced these six
workload costs. The new selector itself saved 1,464 cycles and added
two bytes on CoreMark in each preset. Its other changes were eight
bytes removed from both the speed harness and total image for AES,
Puff and ZX0. No other benchmark cycles or net bytes changed.
Re-enabling the older rules reproduced the timing of all 50 original
and rewritten pairs in the [source sensitivity study](benchmark_behavior.md).

## Reproduce

Use the [CP/M setup](early_unix.md#test-every-program). The first command
rebuilds the pairs and the second checks the archive offline.

```sh
python3 bench/corpus.py --check --disable byte-extract
python3 bench/corpus.py --saved bench/results/byte_extract.csv.gz --disable byte-extract
python3 bench/check_byte_extract.py
python3 -m pytest tests/test_byte_extract.py
```
