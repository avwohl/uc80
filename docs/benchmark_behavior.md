# Which Z80 Bench gains carry over?

17 December 2026 · [Policy](optimization_policy.md) · [CP/M inventory](corpus.md)

The [0.10.6 follow-up](benchmark_recheck.md) compares the published
presets with the revision cited by the maintainer and checks additional
CRC and ZX0 rewrites. See the [500-program retention review](retention_0106.md)
for the individual controls on 0.10.6. The [preset cleanup](preset_retention.md)
records what changed after that release.

**Keep call evaluation. The other three rules do not qualify in either
preset.** Disabling any one of them left every CP/M executable unchanged.
After this review the compiler made the three rules
[opt-in](optimization_switches.md#opt-in-experiments). The separate,
qualified [inner loop optimization](loop_ir.md) remains enabled. See the
[follow-up](byte_extract.md) for the effect on the development benchmarks.

| Optimization | Speed cycles saved | Size bytes saved | Wins per preset | Result |
|---|---:|---:|---:|---|
| Outer CRC stream | 0% | 0% | 0 / 500 | Below |
| Byte shift and XOR used by AES | 0% | 0% | 0 / 500 | Below |
| Indexed byte stores | 0% | 0% | 0 / 500 | Below |
| Compile-time calls | 4.132% | 2.015% | 20 / 500 | Meets |

The [5,060 measurements](../bench/results/z80_controls.csv.gz) include
501 programs and five additional CRC checks, each in two presets with
the shipping compiler and four separate controls. Every build of V7
`exp` reproduced its known output mismatch. All other outputs matched.
General savings use the geometric mean over the 500 correct pairs,
including ties. No program regressed.

The three specialized rules also fell short of the alternative requirement
of at least 5% on each of three independent non-benchmark programs.
None changed a binary in ModbusMaster, Sensirion, Betaflight, Teensy or
the STM32 bootloader. These five checks are outside the general average.
The bootloader repeats the Betaflight recurrence.

## Which version was reviewed?

The [original question](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7721094722)
concerned 0.9.0. The maintainer later named
[CRC, AES and array fills](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7777225835).
The [last report](https://github.com/zlfn/z80-bench/pull/1#issuecomment-7793198589)
also raised the effect of known inputs in the CP/M suite. It cited
`9e35148` at 02:46:27 UTC on 17 December. GitHub published
[0.10.5](https://github.com/avwohl/uc80/releases/tag/v0.10.5) 19 seconds later.
The release number was accurate at the time.

We tested `1ae1ec0` (v0.10.5). The [one intervening commit](https://github.com/avwohl/uc80/compare/9e35148...1ae1ec0)
left the Git tree under `src/uc80` unchanged at `34aa0b1c`. The local
editable install reported stale 0.9.1 package metadata. We verified the
compiler path against the checkout and identified the code by Git revision.
The source archive used here is the
[December snapshot](https://github.com/zlfn/z80-bench/tree/ca6f364870d1fd48ec6359fc0a760ad41fa114f2).
Its driver, harness, uc80 startup, five program sources, benchmark
descriptions and tiny-AES-c revision match
[upstream at review time](https://github.com/zlfn/z80-bench/tree/3307ac3f684cab16cdff97120696186a9b5926d9).

## Individual decisions

All three pattern recognizers shipped in
[0.9.0 on 12 December](https://github.com/avwohl/uc80/commit/9d78a10).
The [16 December policy and audit](https://github.com/avwohl/uc80/commit/9463d66)
explicitly covered existing optimizations. That commit added measurement
tools and recorded results without changing compiler defaults. The
[historical report](early_unix/retention.md) already showed zero gains
for `crc-stream` and `byte-stores`. It had no separate control for the
byte reduction used in AES.

The [CI workflow](../.github/workflows/pytest.yml) runs correctness
checks. Its [archive tests](../tests/test_retention.py) verify that
the recorded results and calculations agree. The separate retention
check returns a failure for an unmet threshold, but CI does not run
that command. This explains how all three stayed enabled. The policy
provides no exemption for an older optimization.

Use the [full inventory](corpus.md) with the same data, libraries, tools
and preset on each side. Disable one decision at a time. These are the
controls used for both the application study and the source rewrites.

| Decision | Scope | What changes in the control |
|---|---|---|
| Stream CRC | Specialized | Bypass [`try_emit_crc`](../src/uc80/byte_loops.py) for the outer byte loop. Leave inner loop analysis enabled. |
| Byte shift and XOR | Specialized | Skip [`_emit_byte_shift_xor`](../src/uc80/codegen.py), which uses the carry from doubling an unsigned byte. |
| Indexed byte stores | Specialized | Bypass [`try_emit_store`](../src/uc80/byte_loops.py), including its strided case. Other fill and loop transforms remain available. |
| Compile-time calls | General | Pass `--no-call-eval` to disable [bounded interpretation](https://github.com/avwohl/uc_core/blob/main/src/uc_core/call_eval.py) of direct calls. |

## Equivalent source, different speed

The [variant runner](../bench/check_z80_variants.py) tested five forms of
each program, two presets and both arms. All 100 builds reproduced the
original native result. All ten unedited cases matched the normal suite
in cycles and total image bytes. Renaming alone preserved every enabled
binary. The [50 pairs](../bench/results/z80_variants.csv) include the
native result, both cycle counts, total image bytes before subtracting
the empty harness and SHA-256 hashes. The table uses speed cycles between
the upstream markers. The ratio compares the rewrite with the original,
both enabled.

| Program | Original | Original with rule off | Equivalent rewrite | Rewritten | Ratio |
|---|---:|---:|---|---:|---:|
| CRC8 | 237,863 | 770,276 | `while (len-- > 0)` | 794,858 | 3.34× |
| CRC8 | 237,863 | 770,276 | Invert condition and exchange branches | 770,276 | 3.24× |
| CRC16 | 536,867 | 1,155,313 | Invert condition and exchange branches | 1,155,313 | 2.15× |
| CRC32 | 864,677 | 2,171,239 | Invert condition and exchange branches | 2,171,239 | 2.51× |
| AES-256 | 24,385,474 | 33,224,430 | Remove redundant `& 1` after unsigned shift | 32,851,694 | 1.35× |
| AES-256 | 24,385,474 | 33,224,430 | Split into two byte temporaries | 34,875,118 | 1.43× |
| Sieve | 1,528,587 | 1,969,861 | Use `*(flags + i)` for the fill | 1,913,590 | 1.25× |
| Sieve | 1,528,587 | 1,969,861 | Use `i != size` for the fill | 1,991,417 | 1.30× |

* The stream rule expects unsigned post-decrement, a pointer increment,
  an XOR and eight feedback rounds. Even reversing `i < 8` to `8 > i`
  loses it. All three CRC rewrites at each width made the enabled and
  disabled binaries identical. The [inner loop analysis](loop_ir.md)
  still helps with the fallback. It has its own control and independent
  examples, so its wins cannot qualify the outer rule.
* The byte reduction accepts either multiplication or XOR operand order
  and a range of constants. Commuting both operations kept the same
  binary. Dropping the mask or splitting the expression eliminated the
  advantage. Our split cost 43%, compared with the reported 48%. The
  report did not supply its exact split. A [separate test](../tests/test_byte_reduction.py)
  checks all 256 byte values with a different polynomial and changes
  that must affect the answer.
* The fill accepts both `++i` and `i++`. The other rewrites affect
  only the first loop. The speed rule also handles the later strided
  stores, so disabling it still costs 56,271 cycles after either rewrite.

These are measurable sensitivities to spelling. They argue for testing
the underlying operation on independent code before extending a matcher.
The development workloads and rewrites contribute zero votes to either
performance threshold.

## Fixed and runtime inputs

Call evaluation cleared 1% with 20 wins and 480 ties in each preset.
All 20 are TheAlgorithms/C programs with known inputs. They make up
4% of the scored programs. The policy measures the geometric mean
change, so the fraction of programs helped alone cannot decide it.
Replacing the two largest gains with ties still gives 3.248% fewer
speed cycles and 1.594% fewer size bytes.

The [earlier call study](optimization_next.md) measured 3.900% and
1.616% before the [literal-output optimization](address_optimization.md).
All 1,002 enabled builds here reproduce the later study. Turning off
literal output in that study reproduces the earlier baseline. For the
20 affected programs we also disabled both changes on 0.10.5. All 40
builds then reproduced the earlier call-disabled measurements and
binary hashes. The current comparison keeps literal output on in both
arms, so it includes its interaction with call evaluation.

For context, against the [five archived peers](corpus_peers.md),
disabling call evaluation lowers speed wins from 395 to 386 and size
wins from 422 to 405 out of 488. Excluding the 20 inputs altogether
leaves 375 speed wins and 402 size wins out of 468 with either build.
Peer binaries were reused after matching source hashes. These results
describe the compiler as a whole. They cannot qualify an individual rule.

The [input check](../bench/check_call_inputs.py) keeps the function and
output code of every affected TheAlgorithms/C driver. It changes one
argument or selected array elements and requires a different native
answer. Then one executable per arm and preset uses `getchar()` to
choose the original or changed data. Both answers must agree with the
native executions, and the original must also match the recorded output.

All [240 runs](../bench/results/call_inputs.csv) matched. On the second
fixed inputs all 20 still benefited. Within these selected cases the
geometric mean fell **63.56% in cycles** for speed and **39.90% in image
bytes** for size. For runtime selection, all 40 enabled executables were
byte-identical to their disabled counterparts. The rule handles changed
constants. These measurements give no reason to expect the same gains
when the caller supplies data at runtime. Neither set of variants earns
additional votes.

## Reproduce

Use the [local setup](early_unix.md#test-every-program). The snapshot
keeps the historical comparison reproducible. Without `--source snapshot`
the normal path tracks upstream. Review changed source patterns before
using a newer harness. The runner explicitly enables the three experimental
rules in the enabled arm and disables one at a time in the controls.
Fresh runs use the current compiler. The archived controls below reflect
0.10.5 before the new byte extraction optimization.

```sh
git rev-parse 9e35148:src/uc80 v0.10.5:src/uc80
python3 bench/check_z80_variants.py --source snapshot
python3 bench/check_z80_variants.py --corpus
python3 bench/check_z80_variants.py --saved bench/results/z80_controls.csv.gz
python3 bench/check_call_inputs.py
```

Add `--check` to the `--corpus` or `--saved` command to require each
rule to meet its own threshold. The archived 0.10.5 comparison exits
with status 1 under that check. The ordinary command verifies the
measurements and prints the verdicts, including shortfalls.
