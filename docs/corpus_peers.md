# How often does uc80 beat the five other Z80 compilers?

**At [2eecb1c](https://github.com/avwohl/uc80/tree/2eecb1c), uc80 won 395
speed comparisons (80.9%) and 422 size comparisons (86.5%) out of 488.**
It won both on 366 programs and lost both on 36. The comparison uses
the [latest uc80 builds](address_results.md#best-passing-peer-per-program)
and the [five archived peers](../bench/results/corpus_peers.csv.gz).
Source hashes match across runs. The other compilers were not rebuilt.

| Compared with | Speed wins | Ties | Losses | Size wins | Ties | Losses |
|---|---:|---:|---:|---:|---:|---:|
| Best correct peer per program | 395 | 0 | 93 | 422 | 1 | 65 |
| All six pass both presets, 228 programs | 183 | 0 | 45 | 185 | 1 | 42 |
| LLVM-Z80 | 402 | 0 | 76 | 415 | 1 | 62 |
| 80cc | 263 | 0 | 5 | 270 | 0 | 0 |
| zsdcc | 322 | 0 | 4 | 325 | 0 | 0 |
| SDCC | 391 | 0 | 35 | 414 | 0 | 11 |
| sccz80 | 307 | 0 | 6 | 313 | 0 | 0 |
| **All 1,811 scored pairings per preset** | **1,685** | **0** | **126** | **1,737** | **1** | **73** |

The [inventory](corpus.md) has 501 programs. V7 `exp` still misses the
reference and 12 others have no passing peer. Each head-to-head row
uses only programs that passed on both sides. The last row sums the
five individual peer rows, so the same program can contribute up to
five pairings per preset. A speed win means fewer
cycles including startup and I/O. A size win means fewer linked image
bytes excluding BSS. See [the output driver analysis](address_optimization.md#where-the-output-savings-came-from)
before attributing these differences to the library algorithms.

To reproduce this table from the checkout, use the `on` builds in
[the paired archive](../bench/results/address_trials.csv.gz). This
checks the source hashes before replacing uc80 in the comparison.

```sh
PYTHONPATH=bench python3 - <<'PY'
import address_trials as trials
import corpus
import corpus_peers as peers

matrix = peers.load()
rows = corpus.load(trials.SAVED, trials.CONTROLS)
for (control, mode, name), row in rows.items():
    if control == "on":
        key = "uc80", mode, name
        assert row["source"] == matrix[key]["source"]
        matrix[key] = row
print(peers.summary(matrix))
PY
```

## Original six-compiler run at d9d5acd

16 December 2026 · [uc80 d9d5acd](https://github.com/avwohl/uc80/tree/d9d5acd) · [Results for each program](corpus_peer_results.md) · [All 6,012 records](../bench/results/corpus_peers.csv.gz)

**uc80 was fastest on 383 of 488 programs (78.5%) and smallest on
375 (76.8%)** against the best correct competitor on each program.
It won both measures on 328 programs, speed alone on 55 and size alone
on 47. It lost both on 58. There were no ties.

The [optimization plan](optimization_plan.md) used these instruction
profiles to prioritize the later experiments. The measurements and
verification notes that follow describe the original run.

| Comparison | Speed wins | Speed losses | Size wins | Size losses |
|---|---:|---:|---:|---:|
| Best passing peer, 488 programs | 383 | 105 | 375 | 113 |
| Best peer where all six passed both presets, 228 programs | 171 | 57 | 145 | 83 |
| LLVM-Z80 | 389 | 89 | 368 | 110 |
| 80cc | 263 | 5 | 270 | 0 |
| zsdcc | 322 | 4 | 325 | 0 |
| SDCC | 389 | 37 | 387 | 38 |
| sccz80 | 307 | 6 | 313 | 0 |
| **All head-to-head pairings** | **1,670** | **141** | **1,663** | **148** |

The first row answers how often uc80 beats every successful alternative.
The last row combines the five individual comparisons. Of 2,505 possible
pairings per preset, 1,811 were scored and 694 were unscored. uc80 won
92.2% of those head-to-head speed comparisons and 91.8% for size.
Twelve programs had no successful peer in either preset. Their passing
uc80 builds earned no wins.

LLVM-Z80 was the best peer on 77 of the 105 speed losses and 106 of the
113 size losses. TheAlgorithms/C accounts for 76 of the 113 size losses.
The [individual rows](corpus_peer_results.md#individual-programs) give
the winning compiler and the gap for each measure.

## What counts as a comparison?

The [CP/M inventory](corpus.md) has **501 C programs**. The 139 Unix
inputs include V7 `exp`, which uc80 still runs but whose known output
difference prevents a score. The remaining 138 Unix programs and 362
modern programs give uc80 500 correct results per preset.

There are **5,010 potential pairings** with competitors. Each program
has five peers and two presets. Separately, `pytest --collect-only
tests/` found 4,888 project checks at the tested revision. These include
diagnostics, assembly assertions, ROM checks and multiple configurations
of one source. For example, [the wide integer tests](../tests/test_wide_ints.py)
exercise 22 programs with five switch combinations. Those 4,888 checks
have no common size or timing unit.

Each comparison uses two separately built executables. For speed,
compare Z80 T-states including startup, driver and output. For size,
compare linked image bytes, excluding BSS. Both executables have to fit
the CP/M memory limit and produce the expected output. A lower number
wins, equality ties and a higher number loses. A build failure, missing
map, oversize program, wrong answer or timeout gets no score.

The best-peer comparison takes the lowest valid result from the five
compilers for each program and preset. The number of competitors can
vary by program, which matters particularly for modern C. The
[results](corpus_peer_results.md) also show the stricter subsets with
all six compilers passing one preset or both. The head-to-head totals
give one vote per valid pairing, so programs supported by more compilers
carry more weight there.

## Tools and limits

The [Z80 Bench results for 16 December](https://zlfn.github.io/z80-bench/data/runs/2026-12-16.json)
and [rankings](https://zlfn.github.io/z80-bench/data/index.json) show
the same five distinct competitors completing all 13 scored Z80
workloads for both speed and minimum size. Count SDCC once, excluding
the extra fixed-version baseline. The benchmark selects the compilers.
All figures here come from local builds of the CP/M inventory.

The [earlier Unix study](peer_gaps.md#reproducing-the-comparison)
describes the presets. Local toolchains use LLVM-Z80 Clang 23.1.6
(`2d65f68`), standalone SDCC 4.6.0 #16555, and z88dk
`26997-37960a1a59-20261111` for 80cc, zsdcc (4.6.0 #16639) and
sccz80. These local builds differ from the leaderboard’s nightly builds.
Both SDCC variants allow 200,000 allocations per node. The build
timeout is 1,800 seconds per command. The emulator gets 60 seconds per
program. Wall-clock time never enters the score.

All six builds use the same verified C input, including the driver and
the relative filename `unix.c`. Each compiler links its own runtime.
Different language dialects, library interfaces and floating-point
representations can affect coverage. For example, the raymath and DSP
drivers inspect rounded IEEE binary32 fields. A different representation
may fail the check even when the numerical result is similar. A program
that passes only on uc80 establishes no comparative speed or size result.

## Reproduce the results

The saved comparison here uses d9d5acd. The command near the top of
this page updates its uc80 rows to 2eecb1c in memory.

The [runner](../bench/corpus_peers.py) validates the compiler and
preset inventory, program identities and source hashes, then checks
successful output hashes, binary digest format, memory fit and metrics.
The first command works offline. The second requires the
[uc80 setup](corpus.md) and [peer toolchains](early_unix.md).

```sh
python3 bench/corpus_peers.py --saved --markdown docs/corpus_peer_results.md
python3 bench/corpus_peers.py --check -j 6 -o bench/_work/peers.csv.gz
```

Each fresh comparison uses one attempt per configuration. Compiler
failures can vary between runs. The [previous study](peer_gaps.md#how-much-do-intermittent-build-failures-matter)
documents examples with zsdcc. The archive preserves failures alongside
successful runs so the published counts can be verified exactly.

## Verification

The d9d5acd measurements matched the previous [optimization trials](corpus_trials.md)
for all 1,002 records. A separate SQL aggregation reproduced the counts
against the best passing peer, the best of all five where every compiler
passed that preset, and all valid head-to-head pairings.

Six of 1,390 historical peer builds changed status compared with the
[previous results](../bench/results/early_current.csv). zsdcc crashed
on `c_log` and `pow_zi` for speed and `c_sin`, `look` and `rev` for size.
Its size build of `strncpy` now passed. All measurements where both runs
passed agreed. Substituting the older peer results for all historical
programs leaves the 383 speed wins and 375 size wins unchanged.
Standalone SDCC and zsdcc again timed out building `cb` in both presets.

The d9d5acd project run passed 4,886 tests, with nine warnings and two skips
involving `__TIME__`. The skipped comparisons passed separately with
synchronized build times. The historical, expanded, Modbus, loop and
Z80 Bench checks also passed with the known V7 `exp` difference.
