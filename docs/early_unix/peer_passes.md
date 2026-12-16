# Individual optimization checks for the six-compiler follow-up

[Retention policy](../optimization_policy.md) · [Analysis](../peer_passes.md) · [Original comparison](current.md) · [Build records](../../bench/results/peer_passes.csv.gz)

We tested 3 compiler decisions. Of 4 optimization and preset combinations, **4 met the measured rule, 0 fell short and 0 required further review**.

The experiment used 864 builds. Each disabled build changes one decision in a temporary copy of the compiler. The enabled builds are shared.

Each row covers all 139 Unix inputs with the indicated preset. Wins and losses count Unix programs using fewer or more cycles for speed, or image bytes for size. Ties stay in the geometric mean. The ≥5% column also includes the separate ModbusMaster driver and four loop extracts. Benchmark scores never enter either threshold.

All three changes are general optimizations. Each must improve its preset's geometric mean by at least 1% with no correctness regressions. The [controls](../../bench/retention.py) keep the other passes enabled.

| Control | Preset | Kind | Unix pairs | Wins | Losses | Mean reduction | ≥5% | Decision |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `resident-loops` | speed | general | 138 | 5 | 0 | 2.198% | 4 | Meets |
| `known-args` | speed | general | 138 | 40 | 0 | 1.876% | 14 | Meets |
| `known-args` | size | general | 138 | 40 | 0 | 1.218% | 9 | Meets |
| `native-math` | speed | general | 138 | 11 | 0 | 2.621% | 9 | Meets |

The same known V7 `exp` output mismatch occurred on both sides of 4 comparisons. It contributes no score. No other failure is eligible for this exclusion.

No new build, execution or output failure appeared in these comparisons.

## Combined changes compared with d385b78

All correct Unix pairs, with ties included in the geometric mean.

| Metric | Pairs | Improved | Regressed | Mean reduction |
| --- | ---: | ---: | ---: | ---: |
| cycles | 138 | 56 | 0 | 6.547% |
| image | 138 | 40 | 0 | 1.218% |

## Comparison with the five peers

Only the programs that passed every build in the [historical matrix](../../bench/results/early_current.csv) enter this comparison. Wins are strict. The ratio is the geometric mean of uc80 divided by the best peer for each program. Lower is better. The detailed tables include every program where a peer matched or beat either uc80 build.

| Metric | Build | Programs | Wins | Ratio |
| --- | --- | ---: | ---: | ---: |
| cycles | d385b78 | 112 | 81 | 0.669 |
| cycles | Combined | 112 | 92 | 0.630 |
| image | d385b78 | 112 | 98 | 0.451 |
| image | Combined | 112 | 99 | 0.445 |

### Speed comparisons

| Program | d385b78 | Combined | Best peer | Peer result | Ratio |
| --- | ---: | ---: | --- | ---: | ---: |
| [bcd](builds.md#bcd) | 544994 | 544953 | llvm-z80 | 337876 | 1.613 |
| [ls-mode](builds.md#ls-mode) | 194783 | 187762 | sdcc | 136038 | 1.380 |
| [c_exp](builds.md#c_exp) | 2083413 | 1420504 | z88dk-sccz80 | 1043548 | 1.361 |
| [fputs](builds.md#fputs) | 60745 | 60745 | sdcc | 45671 | 1.330 |
| [basename](builds.md#basename) | 6423 | 6061 | sdcc | 4709 | 1.287 |
| [what](builds.md#what) | 79192 | 72480 | llvm-z80 | 57515 | 1.260 |
| [strtok](builds.md#strtok) | 25270 | 25270 | llvm-z80 | 20859 | 1.211 |
| [getenv](builds.md#getenv) | 9047 | 9047 | llvm-z80 | 7730 | 1.170 |
| [cat](builds.md#cat) | 129223 | 129223 | llvm-z80 | 111500 | 1.159 |
| [s_cat](builds.md#s_cat) | 90365 | 90365 | llvm-z80 | 79538 | 1.136 |
| [mktemp](builds.md#mktemp) | 12827 | 12827 | llvm-z80 | 11291 | 1.136 |
| [memccpy](builds.md#memccpy) | 55262 | 55262 | sdcc | 49348 | 1.120 |
| [number](builds.md#number) | 103644 | 102998 | llvm-z80 | 92754 | 1.110 |
| [tr](builds.md#tr) | 340043 | 329341 | llvm-z80 | 300770 | 1.095 |
| [soelim](builds.md#soelim) | 143706 | 143706 | sdcc | 133113 | 1.080 |
| [b_char](builds.md#b_char) | 81350 | 81350 | sdcc | 77030 | 1.056 |
| [make-suffix](builds.md#make-suffix) | 16014 | 16014 | llvm-z80 | 15262 | 1.049 |
| [pow](builds.md#pow) | 2328358 | 1516913 | z88dk-80cc | 1446749 | 1.048 |
| [s_copy](builds.md#s_copy) | 86314 | 86314 | sdcc | 83347 | 1.036 |
| [swab](builds.md#swab) | 111244 | 111244 | sdcc | 109920 | 1.012 |
| [d_lg10](builds.md#d_lg10) | 874119 | 580610 | z88dk-sccz80 | 616175 | 0.942 |
| [gets](builds.md#gets) | 88037 | 79600 | llvm-z80 | 87843 | 0.906 |
| [asin](builds.md#asin) | 1371432 | 1045392 | z88dk-80cc | 1209971 | 0.864 |
| [c_log](builds.md#c_log) | 1455534 | 880673 | z88dk-sccz80 | 1024670 | 0.859 |
| [tanh](builds.md#tanh) | 2173128 | 1512900 | z88dk-80cc | 1815857 | 0.833 |
| [qsort](builds.md#qsort) | 176852 | 119642 | sdcc | 151460 | 0.790 |
| [icvt](builds.md#icvt) | 432768 | 285030 | llvm-z80 | 372777 | 0.765 |
| [sinh](builds.md#sinh) | 1241802 | 882835 | z88dk-80cc | 1170074 | 0.755 |
| [ffs](builds.md#ffs) | 119478 | 58078 | sdcc | 82279 | 0.706 |
| [refer-shell](builds.md#refer-shell) | 438161 | 240335 | llvm-z80 | 354422 | 0.678 |
| [bcmp](builds.md#bcmp) | 87152 | 37562 | sdcc | 65550 | 0.573 |

### Image size comparisons

| Program | d385b78 | Combined | Best peer | Peer result | Ratio |
| --- | ---: | ---: | --- | ---: | ---: |
| [cat](builds.md#cat) | 989 | 989 | llvm-z80 | 696 | 1.421 |
| [split](builds.md#split) | 1092 | 1070 | llvm-z80 | 801 | 1.336 |
| [number](builds.md#number) | 5653 | 5636 | sdcc | 4495 | 1.254 |
| [what](builds.md#what) | 868 | 822 | llvm-z80 | 694 | 1.184 |
| [rev](builds.md#rev) | 946 | 946 | llvm-z80 | 809 | 1.169 |
| [getenv](builds.md#getenv) | 366 | 366 | llvm-z80 | 321 | 1.140 |
| [fold](builds.md#fold) | 946 | 938 | llvm-z80 | 857 | 1.095 |
| [printenv](builds.md#printenv) | 415 | 415 | llvm-z80 | 386 | 1.075 |
| [bcd](builds.md#bcd) | 939 | 920 | llvm-z80 | 864 | 1.065 |
| [puts](builds.md#puts) | 221 | 221 | llvm-z80 | 214 | 1.033 |
| [strtok](builds.md#strtok) | 333 | 333 | llvm-z80 | 327 | 1.018 |
| [basename](builds.md#basename) | 418 | 369 | sdcc | 364 | 1.014 |
| [ls-mode](builds.md#ls-mode) | 313 | 313 | sdcc | 311 | 1.006 |
| [qsort](builds.md#qsort) | 1291 | 844 | llvm-z80 | 1119 | 0.754 |

## Changed executables

All correctly executing pairs with different binary hashes are shown. On means enabled, off means disabled. Both cycle counts and image sizes are reported so that tradeoffs are visible.

| Control | Preset | Program | Cycles on | Cycles off | Bytes on | Bytes off |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `resident-loops` | speed | bcmp | 37562 | 87152 | 424 | 425 |
| `resident-loops` | speed | ffs | 58078 | 119478 | 455 | 451 |
| `resident-loops` | speed | ls-mode | 187762 | 194783 | 310 | 317 |
| `resident-loops` | speed | memcmp | 42082 | 92952 | 451 | 437 |
| `resident-loops` | speed | strncmp | 49602 | 97372 | 469 | 455 |
| `known-args` | speed | awk-fields | 1461283 | 1471675 | 5961 | 5993 |
| `known-args` | speed | basename | 6061 | 6423 | 388 | 441 |
| `known-args` | speed | bcd | 544953 | 544994 | 937 | 959 |
| `known-args` | speed | cal | 132376 | 132446 | 3937 | 3953 |
| `known-args` | speed | cb | 135173 | 136721 | 3208 | 3224 |
| `known-args` | speed | checkeq | 179727 | 184401 | 1721 | 1735 |
| `known-args` | speed | chmod | 40478 | 40978 | 1259 | 1304 |
| `known-args` | speed | col | 258089 | 260233 | 2401 | 2442 |
| `known-args` | speed | colcrt | 510385 | 511343 | 1664 | 1675 |
| `known-args` | speed | colrm | 80181 | 86835 | 703 | 746 |
| `known-args` | speed | cribbage | 339768 | 341624 | 1079 | 1115 |
| `known-args` | speed | dd | 57582 | 58072 | 2903 | 2930 |
| `known-args` | speed | expand | 145131 | 149017 | 1253 | 1261 |
| `known-args` | speed | factor | 114244 | 114305 | 1153 | 1170 |
| `known-args` | speed | fgets | 112323 | 118728 | 442 | 461 |
| `known-args` | speed | fold | 131779 | 137153 | 979 | 987 |
| `known-args` | speed | fortune | 252941 | 265784 | 2628 | 2654 |
| `known-args` | speed | getopt | 9640 | 10696 | 725 | 763 |
| `known-args` | speed | gets | 79600 | 88037 | 413 | 428 |
| `known-args` | speed | grep | 696885 | 726922 | 6075 | 6113 |
| `known-args` | speed | hangman | 338532 | 340444 | 9319 | 9319 |
| `known-args` | speed | head | 30215 | 31829 | 875 | 894 |
| `known-args` | speed | icvt | 285030 | 432768 | 978 | 1029 |
| `known-args` | speed | join | 230831 | 235252 | 4145 | 4147 |
| `known-args` | speed | l3 | 29267 | 29998 | 206 | 245 |
| `known-args` | speed | number | 102998 | 103644 | 5665 | 5682 |
| `known-args` | speed | od | 654061 | 664964 | 2998 | 3031 |
| `known-args` | speed | qsort | 119642 | 176852 | 857 | 1363 |
| `known-args` | speed | rand | 2665 | 2665 | 245 | 245 |
| `known-args` | speed | rdwr | 125829 | 136115 | 490 | 526 |
| `known-args` | speed | refer-shell | 240335 | 438161 | 343 | 432 |
| `known-args` | speed | split | 41958 | 42084 | 1109 | 1128 |
| `known-args` | speed | strncpy | 52552 | 56196 | 339 | 381 |
| `known-args` | speed | sum | 343667 | 343807 | 3342 | 3382 |
| `known-args` | speed | tr | 329341 | 340043 | 1663 | 1671 |
| `known-args` | speed | tsort | 73678 | 73766 | 1578 | 1607 |
| `known-args` | speed | unexpand | 177629 | 188264 | 1077 | 1110 |
| `known-args` | speed | uniq | 190638 | 197020 | 2547 | 2567 |
| `known-args` | speed | uudecode | 72461 | 72513 | 726 | 734 |
| `known-args` | speed | uuencode | 476648 | 516244 | 2835 | 2867 |
| `known-args` | speed | what | 72480 | 79192 | 829 | 845 |
| `known-args` | size | awk-fields | 1485513 | 1498909 | 5935 | 5975 |
| `known-args` | size | basename | 6365 | 6835 | 369 | 418 |
| `known-args` | size | bcd | 549809 | 549850 | 920 | 939 |
| `known-args` | size | cal | 145087 | 145157 | 3079 | 3095 |
| `known-args` | size | cb | 138021 | 139569 | 2731 | 2747 |
| `known-args` | size | checkeq | 181399 | 188243 | 1681 | 1703 |
| `known-args` | size | chmod | 44883 | 45598 | 1216 | 1259 |
| `known-args` | size | col | 290273 | 292449 | 2354 | 2398 |
| `known-args` | size | colcrt | 3049214 | 3050172 | 1472 | 1483 |
| `known-args` | size | colrm | 85151 | 91859 | 690 | 735 |
| `known-args` | size | cribbage | 362204 | 364060 | 1059 | 1095 |
| `known-args` | size | dd | 78633 | 78853 | 2505 | 2526 |
| `known-args` | size | expand | 164403 | 168289 | 1191 | 1199 |
| `known-args` | size | factor | 128657 | 128718 | 1055 | 1072 |
| `known-args` | size | fgets | 117908 | 124313 | 447 | 466 |
| `known-args` | size | fold | 136958 | 142332 | 938 | 946 |
| `known-args` | size | fortune | 364236 | 381443 | 2321 | 2355 |
| `known-args` | size | getopt | 9974 | 10848 | 703 | 752 |
| `known-args` | size | gets | 86625 | 95062 | 408 | 418 |
| `known-args` | size | grep | 744839 | 774876 | 5644 | 5684 |
| `known-args` | size | hangman | 355464 | 358225 | 6078 | 6146 |
| `known-args` | size | head | 30454 | 32068 | 850 | 869 |
| `known-args` | size | icvt | 1576060 | 2979389 | 631 | 633 |
| `known-args` | size | join | 243710 | 250508 | 3924 | 3968 |
| `known-args` | size | l3 | 31833 | 33001 | 229 | 258 |
| `known-args` | size | number | 103932 | 104578 | 5636 | 5653 |
| `known-args` | size | od | 5177856 | 5194807 | 2382 | 2443 |
| `known-args` | size | qsort | 143461 | 198274 | 844 | 1291 |
| `known-args` | size | rand | 651747 | 651747 | 370 | 370 |
| `known-args` | size | rdwr | 138859 | 159581 | 491 | 523 |
| `known-args` | size | refer-shell | 272987 | 472451 | 345 | 430 |
| `known-args` | size | split | 42708 | 42866 | 1070 | 1092 |
| `known-args` | size | strncpy | 62328 | 67510 | 328 | 357 |
| `known-args` | size | sum | 347237 | 347431 | 3322 | 3359 |
| `known-args` | size | tr | 357769 | 368471 | 1557 | 1565 |
| `known-args` | size | tsort | 83011 | 83099 | 1528 | 1556 |
| `known-args` | size | unexpand | 185693 | 199590 | 1045 | 1086 |
| `known-args` | size | uniq | 195761 | 200967 | 2514 | 2528 |
| `known-args` | size | uudecode | 75953 | 76005 | 705 | 713 |
| `known-args` | size | uuencode | 485324 | 524920 | 2836 | 2868 |
| `known-args` | size | what | 71377 | 78111 | 822 | 868 |
| `native-math` | speed | asin | 1045392 | 1371432 | 7515 | 7401 |
| `native-math` | speed | c_cos | 1017130 | 1638645 | 11350 | 7770 |
| `native-math` | speed | c_exp | 1420504 | 2083413 | 9506 | 7611 |
| `native-math` | speed | c_log | 880673 | 1455534 | 10350 | 7725 |
| `native-math` | speed | c_sin | 1016909 | 1638424 | 11350 | 7770 |
| `native-math` | speed | d_lg10 | 580610 | 874119 | 5939 | 5637 |
| `native-math` | speed | j0 | 828112 | 833635 | 10223 | 9210 |
| `native-math` | speed | j1 | 852124 | 857647 | 10223 | 9210 |
| `native-math` | speed | pow | 1516913 | 2328358 | 7505 | 6321 |
| `native-math` | speed | sinh | 882835 | 1241802 | 7727 | 7601 |
| `native-math` | speed | tanh | 1512900 | 2173128 | 8700 | 6889 |
