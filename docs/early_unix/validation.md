# uc80 0.10.4 application and compiler checks

The [release audit](audit.md) covers the 139 historical inputs, the independent ModbusMaster check and the changes to Z80 Bench. These additional checks used the installed 0.10.4 wheel, um80 0.4.4 and z88dk-ticks 2.5. A negative cycle change means less time. The speed and size presets are separate builds.

## Imported tests and scripted applications

In each preset 215 of 260 imported tests passed, 31 failed to build and 14 printed unexpected output. Every status matched the [0.10.3 comparison](https://github.com/avwohl/uc80/blob/v0.10.3/bench/results/peer_tests.csv). All 25 scripted applications passed. The one-program control also passed. In the separate c-testsuite run with the default integer widths all 220 passed.

| Suite | Preset | Passed | Build failed | Wrong output |
|---|---|---:|---:|---:|
| control | size | 1 | 0 | 0 |
| control | speed | 1 | 0 | 0 |
| dcc | size | 30 | 2 | 2 |
| dcc | speed | 30 | 2 | 2 |
| fcc | size | 35 | 0 | 0 |
| fcc | speed | 35 | 0 | 0 |
| games | size | 25 | 0 | 0 |
| games | speed | 25 | 0 | 0 |
| hitech | size | 2 | 0 | 0 |
| hitech | speed | 2 | 0 | 0 |
| llvm-z80 | size | 60 | 14 | 3 |
| llvm-z80 | speed | 60 | 14 | 3 |
| sccz80 | size | 47 | 15 | 9 |
| sccz80 | speed | 47 | 15 | 9 |
| z88dk | size | 41 | 0 | 0 |
| z88dk | speed | 41 | 0 | 0 |

### All changes to cycles or image length

The z88dk speed build of `charbench` took 54.4% more cycles. The old compiler recognized its entire eight-bit CRC loop. The general rule can handle either bit order and multiple integer widths. It also improved `crcbench` and `intbench`. Against the previously measured peers uc80 won 40 of 41 z88dk speed comparisons. LLVM-Z80 used 18,227,241 cycles on `charbench`.

| Program | Preset | 0.10.3 cycles | 0.10.4 cycles | Cycle change | 0.10.3 bytes | 0.10.4 bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| games/bsd-wump | size | 4,417,206 | 4,605,747 | +4.27% | 10,665 | 10,591 |
| games/v7-backgammon | size | 145,537,983 | 145,650,079 | +0.08% | 10,865 | 10,791 |
| sccz80/mulscale | size | 672,282 | 778,129 | +15.74% | 2,748 | 2,674 |
| z88dk/charbench | speed | 12,079,715 | 18,655,844 | +54.44% | 780 | 1,036 |
| z88dk/crcbench | speed | 81,108,841 | 26,099,934 | -67.82% | 793 | 1,804 |
| z88dk/intbench | speed | 32,380,666 | 19,331,224 | -40.30% | 721 | 1,292 |
| z88dk/matrixbench | size | 18,530,051 | 18,618,626 | +0.48% | 696 | 622 |
| z88dk/sieve | size | 3,167,461 | 3,278,236 | +3.50% | 478 | 404 |

## CP/M manifest

All 105 runnable entries passed in each preset. The tables list every change in cycles or image length relative to the [0.10.3 results](https://github.com/avwohl/uc80/blob/v0.10.3/bench/results/results.csv). Scripted applications also appear in the imported-test run. The counts overlap. The CP/M CoreMark run is an unofficial test with different startup and harness code from Z80 Bench.

| Program | Preset | 0.10.3 cycles | 0.10.4 cycles | Cycle change | 0.10.3 bytes | 0.10.4 bytes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| bsd-wump | size | 4,417,206 | 4,605,747 | +4.27% | 10,665 | 10,591 |
| coremark-unofficial | speed | 20,556,353 | 21,724,352 | +5.68% | 16,242 | 15,445 |
| crc | speed | 4,013,306 | 1,608,495 | -59.92% | 1,444 | 3,240 |
| davidly-sieve | speed | 31,076,586 | 31,076,586 | 0 | 1,664 | 1,738 |
| embench-huffbench | speed | 9,487,075 | 9,487,075 | 0 | 3,396 | 3,470 |
| embench-matmult-int | speed | 14,343,097 | 14,343,097 | 0 | 6,786 | 6,860 |
| embench-tarfind | speed | 3,101,456 | 3,101,459 | +3 cycles | 1,309 | 1,383 |
| lz4 | speed | 4,236,073 | 4,236,073 | 0 | 7,455 | 8,021 |
| sieve | speed | 2,042,896 | 2,042,896 | 0 | 192 | 266 |
| sieve+static | speed | 2,743,116 | 2,743,116 | 0 | 221 | 295 |
| snd-cmdq | speed | 7,865,363 | 7,865,363 | 0 | 2,487 | 3,204 |
| snd-fnum | speed | 9,728,624 | 9,728,624 | 0 | 2,408 | 3,176 |
| snd-seq | speed | 9,299,515 | 9,299,515 | 0 | 3,413 | 4,209 |
| snd-ymreg | speed | 13,735,913 | 13,735,913 | 0 | 2,267 | 2,945 |
| sort-equ-5000 | speed | 1,484,921 | 1,484,921 | 0 | 592 | 666 |
| sort-ord-5000 | speed | 1,384,946 | 1,384,946 | 0 | 590 | 664 |
| sort-ran-5000 | speed | 27,554,306 | 27,554,306 | 0 | 735 | 809 |
| sort-rev-5000 | speed | 1,929,989 | 1,929,989 | 0 | 601 | 675 |
| stanford-bubble | speed | 412,699,462 | 412,699,462 | 0 | 1,026 | 1,100 |
| stanford-intmm | speed | 332,158,282 | 332,158,282 | 0 | 899 | 973 |
| stanford-puzzle | speed | 279,483,587 | 279,483,587 | 0 | 1,751 | 1,825 |
| stanford-quick | speed | 275,452,867 | 275,452,867 | 0 | 1,273 | 1,347 |
| stanford-tree | speed | 569,806,273 | 569,806,273 | 0 | 1,757 | 1,831 |
| v7-backgammon | size | 145,537,983 | 145,650,079 | +0.08% | 10,865 | 10,791 |
| zx0 | speed | 6,774,379 | 6,774,379 | 0 | 7,149 | 7,973 |

### Large applications checked only for size

These seven entries test how much memory a program needs. They have no execution result. Their previous measurements used an earlier compiler, so only current results appear here.

The original Rogue 3.6 recipe failed on both 0.10.3 and 0.10.4. In C23 the empty argument list in a redundant declaration of `killname` conflicts with the one-argument calls in `rip.c`. The [updated recipe](../../bench/programs.d/games_big.toml) supplies the same parameter type as the header and definition. The result still exceeds 64 KiB.

| Application | Status | Image bytes | BSS bytes |
|---|---|---:|---:|
| adventure-size | TOO-BIG | 32,886 | 64,100 |
| battlestar-size | TOO-BIG | 131,687 | 5,913 |
| curses-demo-size | FITS | 5,146 | 4,140 |
| mojozork-size | FITS | 22,460 | 5,874 |
| monop-size | FITS | 33,761 | 1,899 |
| rogue36-size | TOO-BIG | 77,940 | 8,179 |
| trek-size | TOO-BIG | 55,832 | 2,707 |

## Reproduction

See the [compiler survey](../compiler_survey.md) for the required tools and snapshots. To keep the committed performance tables intact, choose a new output path. The imported-test command returns a nonzero status for the known failures above.

```sh
python3 run_ctests.py
out=$(mktemp -d)
for mode in size speed
do
    python3 bench/peer_tests.py --source snapshot sccz80 dcc fcc llvm-z80 z88dk hitech control games -c uc80 -m "$mode" -o "$out/peer-$mode.csv"
    UC80_BENCH_RESULTS="$out/manifest.csv" python3 bench/run.py --tier 0 --tier 1 --tier 2 -c uc80 -m "$mode"
done
UC80_BENCH_RESULTS="$out/manifest.csv" python3 bench/run.py --tier 3 -c uc80 -m size
```

The games in the imported-test command cover the runnable tier 3 entries in both presets. The release checks used the same manifest runner for all 217 builds, including the seven size-only entries in size mode.
