# Individual optimization checks for the peer comparison

[Retention policy](../optimization_policy.md) · [Analysis](../peer_improvements.md) · [Build records](../../bench/results/peer_improvements.csv.gz)

We tested 3 compiler decisions. Of 4 optimization and preset combinations, **4 met the measured rule, 0 fell short and 0 required further review**.

The experiment used 864 builds. Each disabled build changes one decision in a temporary copy of the compiler. The enabled builds are shared.

Each row covers all 139 Unix inputs with the indicated preset. Wins and losses count Unix programs using fewer or more cycles for speed, or image bytes for size. Ties stay in the geometric mean. The ≥5% column also includes the separate ModbusMaster driver and four loop extracts. Benchmark scores never enter either threshold.

The [source review](../peer_improvements.md#what-changed) explains which inputs can be evaluated at compile time and which three byte transfer examples count as independent. The [control list](../../bench/retention.py) shows how to disable each optimization.

| Control | Preset | Kind | Unix pairs | Wins | Losses | Mean reduction | ≥5% | Decision |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `loop-eval` | speed | general | 138 | 1 | 0 | 3.300% | 1 | Meets |
| `byte-transfer` | speed | specialized | 138 | 5 | 0 | 1.591% | 5 | Meets |
| `small-printf` | speed | general | 138 | 78 | 0 | 11.874% | 50 | Meets |
| `small-printf` | size | general | 138 | 78 | 0 | 35.562% | 78 | Meets |

The same known V7 `exp` output mismatch occurred on both sides of 4 comparisons. It contributes no score. No other failure is eligible for this exclusion.

No new build, execution or output failure appeared in these comparisons.

## Combined changes compared with 0.10.4

All correct Unix pairs, with ties included in the geometric mean.

| Metric | Pairs | Improved | Regressed | Mean reduction |
| --- | ---: | ---: | ---: | ---: |
| cycles | 138 | 82 | 0 | 15.434% |
| image | 138 | 78 | 0 | 35.562% |

## Comparison with the five peers

Only the programs that passed every build in the [historical matrix](../../bench/results/early_unix.csv) enter this comparison. Wins are strict. The ratio is the geometric mean of uc80 divided by the best peer for each program. Lower is better. The detailed tables include every program where a peer matched or beat either uc80 build.

| Metric | Build | Programs | Wins | Ratio |
| --- | --- | ---: | ---: | ---: |
| cycles | 0.10.4 | 111 | 76 | 0.810 |
| cycles | Combined | 111 | 81 | 0.671 |
| image | 0.10.4 | 111 | 97 | 0.711 |
| image | Combined | 111 | 97 | 0.454 |

### Speed comparisons

| Program | 0.10.4 | Combined | Best peer | Peer result | Ratio |
| --- | ---: | ---: | --- | ---: | ---: |
| [c_exp](builds.md#c_exp) | 2130805 | 2083413 | z88dk-sccz80 | 1043548 | 1.996 |
| [bcd](builds.md#bcd) | 544994 | 544994 | llvm-z80 | 337876 | 1.613 |
| [pow](builds.md#pow) | 2378916 | 2328358 | z88dk-80cc | 1446749 | 1.609 |
| [ffs](builds.md#ffs) | 123076 | 119478 | sdcc | 82279 | 1.452 |
| [ls-mode](builds.md#ls-mode) | 194783 | 194783 | sdcc | 136038 | 1.432 |
| [d_lg10](builds.md#d_lg10) | 906307 | 874119 | z88dk-sccz80 | 616175 | 1.419 |
| [what](builds.md#what) | 79192 | 79192 | llvm-z80 | 57515 | 1.377 |
| [basename](builds.md#basename) | 6423 | 6423 | sdcc | 4709 | 1.364 |
| [fputs](builds.md#fputs) | 60745 | 60745 | sdcc | 45671 | 1.330 |
| [bcmp](builds.md#bcmp) | 89659 | 87152 | sdcc | 65550 | 1.330 |
| [refer-shell](builds.md#refer-shell) | 438161 | 438161 | llvm-z80 | 354422 | 1.236 |
| [strtok](builds.md#strtok) | 25270 | 25270 | llvm-z80 | 20859 | 1.211 |
| [tanh](builds.md#tanh) | 2225224 | 2173128 | z88dk-80cc | 1815857 | 1.197 |
| [getenv](builds.md#getenv) | 9047 | 9047 | llvm-z80 | 7730 | 1.170 |
| [qsort](builds.md#qsort) | 176852 | 176852 | sdcc | 151460 | 1.168 |
| [icvt](builds.md#icvt) | 432768 | 432768 | llvm-z80 | 372777 | 1.161 |
| [cat](builds.md#cat) | 129265 | 129223 | llvm-z80 | 111500 | 1.159 |
| [s_cat](builds.md#s_cat) | 100776 | 90365 | llvm-z80 | 79538 | 1.136 |
| [mktemp](builds.md#mktemp) | 12827 | 12827 | llvm-z80 | 11291 | 1.136 |
| [asin](builds.md#asin) | 1424789 | 1371432 | z88dk-80cc | 1209971 | 1.133 |
| [tr](builds.md#tr) | 340043 | 340043 | llvm-z80 | 300770 | 1.131 |
| [memccpy](builds.md#memccpy) | 55262 | 55262 | sdcc | 49348 | 1.120 |
| [number](builds.md#number) | 103644 | 103644 | llvm-z80 | 92754 | 1.117 |
| [soelim](builds.md#soelim) | 143748 | 143706 | sdcc | 133113 | 1.080 |
| [sinh](builds.md#sinh) | 1294119 | 1241802 | z88dk-80cc | 1170074 | 1.061 |
| [b_char](builds.md#b_char) | 81350 | 81350 | sdcc | 77030 | 1.056 |
| [make-suffix](builds.md#make-suffix) | 16014 | 16014 | llvm-z80 | 15262 | 1.049 |
| [s_copy](builds.md#s_copy) | 86314 | 86314 | sdcc | 83347 | 1.036 |
| [swab](builds.md#swab) | 111244 | 111244 | sdcc | 109920 | 1.012 |
| [gets](builds.md#gets) | 88037 | 88037 | llvm-z80 | 87843 | 1.002 |
| [memchr](builds.md#memchr) | 64874 | 61249 | z88dk-zsdcc | 62074 | 0.987 |
| [memset](builds.md#memset) | 48442 | 35218 | llvm-z80 | 37414 | 0.941 |
| [memcpy](builds.md#memcpy) | 48038 | 35190 | sdcc | 43730 | 0.805 |
| [colcrt](builds.md#colcrt) | 2120569 | 511343 | llvm-z80 | 1175762 | 0.435 |
| [rand](builds.md#rand) | 279342 | 2665 | llvm-z80 | 46641 | 0.057 |

### Image size comparisons

| Program | 0.10.4 | Combined | Best peer | Peer result | Ratio |
| --- | ---: | ---: | --- | ---: | ---: |
| [cat](builds.md#cat) | 2302 | 989 | llvm-z80 | 696 | 1.421 |
| [split](builds.md#split) | 1092 | 1092 | llvm-z80 | 801 | 1.363 |
| [number](builds.md#number) | 5653 | 5653 | sdcc | 4495 | 1.258 |
| [what](builds.md#what) | 868 | 868 | llvm-z80 | 694 | 1.251 |
| [rev](builds.md#rev) | 2259 | 946 | llvm-z80 | 809 | 1.169 |
| [qsort](builds.md#qsort) | 1291 | 1291 | llvm-z80 | 1119 | 1.154 |
| [basename](builds.md#basename) | 418 | 418 | sdcc | 364 | 1.148 |
| [getenv](builds.md#getenv) | 366 | 366 | llvm-z80 | 321 | 1.140 |
| [fold](builds.md#fold) | 946 | 946 | llvm-z80 | 857 | 1.104 |
| [bcd](builds.md#bcd) | 939 | 939 | llvm-z80 | 864 | 1.087 |
| [printenv](builds.md#printenv) | 415 | 415 | llvm-z80 | 386 | 1.075 |
| [puts](builds.md#puts) | 221 | 221 | llvm-z80 | 214 | 1.033 |
| [strtok](builds.md#strtok) | 333 | 333 | llvm-z80 | 327 | 1.018 |
| [ls-mode](builds.md#ls-mode) | 313 | 313 | sdcc | 311 | 1.006 |

## Changed executables

All correctly executing pairs with different binary hashes are shown. On means enabled, off means disabled. Both cycle counts and image sizes are reported so that tradeoffs are visible.

| Control | Preset | Program | Cycles on | Cycles off | Bytes on | Bytes off |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `loop-eval` | speed | rand | 2665 | 273581 | 245 | 550 |
| `byte-transfer` | speed | bzero | 19600 | 20792 | 254 | 236 |
| `byte-transfer` | speed | colcrt | 511343 | 2104313 | 1675 | 1652 |
| `byte-transfer` | speed | memcpy | 35190 | 48038 | 314 | 298 |
| `byte-transfer` | speed | memset | 35218 | 48442 | 278 | 260 |
| `byte-transfer` | speed | s_cat | 90365 | 100776 | 899 | 899 |
| `small-printf` | speed | abs | 14593 | 20119 | 287 | 1536 |
| `small-printf` | speed | apply | 40402 | 40444 | 1177 | 2486 |
| `small-printf` | speed | asin | 1371432 | 1424789 | 7401 | 8753 |
| `small-printf` | speed | atan | 688675 | 740809 | 6513 | 7609 |
| `small-printf` | speed | atof | 134321 | 154107 | 7238 | 8334 |
| `small-printf` | speed | atoi | 7269 | 11584 | 431 | 1680 |
| `small-printf` | speed | awk-fields | 1471675 | 1538011 | 5993 | 7242 |
| `small-printf` | speed | bcmp | 87152 | 89659 | 425 | 1674 |
| `small-printf` | speed | c_cos | 1638645 | 1678966 | 7770 | 9122 |
| `small-printf` | speed | c_div | 257558 | 300572 | 7480 | 8832 |
| `small-printf` | speed | c_exp | 2083413 | 2130805 | 7611 | 8963 |
| `small-printf` | speed | c_log | 1455534 | 1494811 | 7725 | 8821 |
| `small-printf` | speed | c_sin | 1638424 | 1678734 | 7770 | 9122 |
| `small-printf` | speed | c_sqrt | 383860 | 424161 | 6203 | 7555 |
| `small-printf` | speed | cabs | 465687 | 526036 | 6456 | 7552 |
| `small-printf` | speed | cat | 129223 | 129265 | 1012 | 2325 |
| `small-printf` | speed | cb | 136721 | 172091 | 3224 | 4530 |
| `small-printf` | speed | checkeq | 184401 | 308463 | 1735 | 2958 |
| `small-printf` | speed | chmod | 40978 | 62236 | 1304 | 2534 |
| `small-printf` | speed | col | 260233 | 260275 | 2442 | 3748 |
| `small-printf` | speed | colcrt | 511343 | 527599 | 1675 | 2988 |
| `small-printf` | speed | comm | 72496 | 133825 | 1276 | 2589 |
| `small-printf` | speed | cribbage | 341624 | 377106 | 1115 | 2364 |
| `small-printf` | speed | d_abs | 122036 | 204313 | 3895 | 5247 |
| `small-printf` | speed | d_cnjg | 76238 | 116551 | 4152 | 5248 |
| `small-printf` | speed | d_int | 160481 | 240819 | 3895 | 5247 |
| `small-printf` | speed | d_lg10 | 874119 | 906307 | 5637 | 6989 |
| `small-printf` | speed | d_mod | 282190 | 351907 | 5431 | 6527 |
| `small-printf` | speed | d_nint | 178997 | 265394 | 4919 | 6015 |
| `small-printf` | speed | d_prod | 137353 | 231060 | 3895 | 5247 |
| `small-printf` | speed | ecvt | 160963 | 168446 | 7455 | 8807 |
| `small-printf` | speed | factor | 114305 | 129791 | 1170 | 2419 |
| `small-printf` | speed | ffs | 119478 | 123076 | 451 | 1700 |
| `small-printf` | speed | floor | 107456 | 155412 | 6437 | 7789 |
| `small-printf` | speed | getopt | 10696 | 10738 | 763 | 2076 |
| `small-printf` | speed | head | 31829 | 48851 | 894 | 2207 |
| `small-printf` | speed | hypot | 425596 | 479607 | 6204 | 7556 |
| `small-printf` | speed | i_indx | 98979 | 133835 | 535 | 1784 |
| `small-printf` | speed | index | 21599 | 25224 | 330 | 1579 |
| `small-printf` | speed | inet_addr | 43773 | 74582 | 1464 | 2730 |
| `small-printf` | speed | inet_lnaof | 14287 | 38277 | 463 | 1729 |
| `small-printf` | speed | inet_makeaddr | 17778 | 49285 | 599 | 1865 |
| `small-printf` | speed | inet_netof | 13727 | 36032 | 471 | 1737 |
| `small-printf` | speed | inet_network | 48499 | 80157 | 1241 | 2507 |
| `small-printf` | speed | j0 | 833635 | 885308 | 9210 | 10306 |
| `small-printf` | speed | j1 | 857647 | 907119 | 9210 | 10562 |
| `small-printf` | speed | log | 613457 | 670854 | 6761 | 8113 |
| `small-printf` | speed | look | 88302 | 88344 | 1506 | 2819 |
| `small-printf` | speed | memchr | 61249 | 64874 | 379 | 1628 |
| `small-printf` | speed | memcmp | 92952 | 95570 | 437 | 1686 |
| `small-printf` | speed | od | 664964 | 665535 | 3031 | 4344 |
| `small-printf` | speed | pow | 2328358 | 2378916 | 6321 | 7417 |
| `small-printf` | speed | pow_di | 359053 | 460350 | 4917 | 6013 |
| `small-printf` | speed | pow_zi | 217094 | 257658 | 5432 | 6528 |
| `small-printf` | speed | ptx | 38856 | 75283 | 815 | 2064 |
| `small-printf` | speed | quiz | 88398 | 103552 | 995 | 2244 |
| `small-printf` | speed | rand | 2665 | 8426 | 245 | 1511 |
| `small-printf` | speed | rev | 240078 | 240120 | 958 | 2271 |
| `small-printf` | speed | rindex | 38749 | 42374 | 338 | 1587 |
| `small-printf` | speed | s_cmp | 32655 | 56980 | 526 | 1775 |
| `small-printf` | speed | sh-glob | 129773 | 166465 | 755 | 2004 |
| `small-printf` | speed | sin | 681895 | 733720 | 7980 | 9332 |
| `small-printf` | speed | sinh | 1241802 | 1294119 | 7601 | 8697 |
| `small-printf` | speed | soelim | 143706 | 143748 | 1292 | 2605 |
| `small-printf` | speed | spell | 32232 | 51164 | 536 | 1785 |
| `small-printf` | speed | sqrt | 672491 | 725541 | 6469 | 7821 |
| `small-printf` | speed | strcmp | 50672 | 53290 | 416 | 1665 |
| `small-printf` | speed | strcspn | 121639 | 125264 | 406 | 1655 |
| `small-printf` | speed | strlen | 25616 | 29226 | 328 | 1577 |
| `small-printf` | speed | strncmp | 97372 | 99990 | 455 | 1704 |
| `small-printf` | speed | strpbrk | 98449 | 102074 | 382 | 1631 |
| `small-printf` | speed | strspn | 151614 | 155239 | 415 | 1664 |
| `small-printf` | speed | tan | 689970 | 744194 | 7720 | 9072 |
| `small-printf` | speed | tanh | 2173128 | 2225224 | 6889 | 8241 |
| `small-printf` | speed | tsort | 73766 | 89458 | 1607 | 2920 |
| `small-printf` | speed | unexpand | 188264 | 217922 | 1110 | 2423 |
| `small-printf` | speed | units-hash | 39792 | 57600 | 558 | 1807 |
| `small-printf` | speed | wump | 114803 | 188145 | 794 | 2043 |
| `small-printf` | size | abs | 14601 | 20127 | 289 | 1538 |
| `small-printf` | size | apply | 42786 | 42828 | 1153 | 2462 |
| `small-printf` | size | asin | 3421099 | 3474456 | 3738 | 4987 |
| `small-printf` | size | atan | 2834184 | 2886318 | 2652 | 3901 |
| `small-printf` | size | atof | 511026 | 530812 | 3406 | 4655 |
| `small-printf` | size | atoi | 7981 | 12296 | 410 | 1659 |
| `small-printf` | size | awk-fields | 1498909 | 1565245 | 5975 | 7224 |
| `small-printf` | size | bcmp | 98090 | 100597 | 430 | 1679 |
| `small-printf` | size | c_cos | 4400661 | 4440982 | 4938 | 6187 |
| `small-printf` | size | c_div | 798651 | 841665 | 3042 | 4291 |
| `small-printf` | size | c_exp | 4807928 | 4855320 | 4062 | 5311 |
| `small-printf` | size | c_log | 3674943 | 3714220 | 4468 | 5717 |
| `small-printf` | size | c_sin | 4400575 | 4440885 | 4934 | 6183 |
| `small-printf` | size | c_sqrt | 892801 | 933102 | 3039 | 4288 |
| `small-printf` | size | cabs | 1116391 | 1176740 | 2726 | 3975 |
| `small-printf` | size | cat | 127970 | 128012 | 989 | 2302 |
| `small-printf` | size | cb | 139569 | 174939 | 2747 | 4053 |
| `small-printf` | size | checkeq | 188243 | 312305 | 1703 | 2926 |
| `small-printf` | size | chmod | 45598 | 66856 | 1259 | 2489 |
| `small-printf` | size | col | 292449 | 292491 | 2398 | 3704 |
| `small-printf` | size | colcrt | 3050172 | 3066804 | 1483 | 2796 |
| `small-printf` | size | comm | 73575 | 134904 | 1225 | 2538 |
| `small-printf` | size | cribbage | 364060 | 399542 | 1095 | 2344 |
| `small-printf` | size | d_abs | 558775 | 641052 | 1331 | 2580 |
| `small-printf` | size | d_cnjg | 305060 | 345373 | 1323 | 2572 |
| `small-printf` | size | d_int | 648262 | 728600 | 1166 | 2415 |
| `small-printf` | size | d_lg10 | 2684517 | 2716705 | 2892 | 4141 |
| `small-printf` | size | d_mod | 1020554 | 1090271 | 2165 | 3414 |
| `small-printf` | size | d_nint | 748067 | 834464 | 1889 | 3138 |
| `small-printf` | size | d_prod | 736694 | 830401 | 1198 | 2447 |
| `small-printf` | size | ecvt | 322540 | 330023 | 4291 | 5540 |
| `small-printf` | size | factor | 128718 | 144204 | 1072 | 2321 |
| `small-printf` | size | ffs | 136093 | 139691 | 441 | 1690 |
| `small-printf` | size | floor | 332199 | 380155 | 3255 | 4504 |
| `small-printf` | size | getopt | 10848 | 10890 | 752 | 2065 |
| `small-printf` | size | head | 32068 | 49090 | 869 | 2182 |
| `small-printf` | size | hypot | 1107171 | 1161182 | 2535 | 3784 |
| `small-printf` | size | i_indx | 104049 | 138905 | 529 | 1778 |
| `small-printf` | size | index | 25867 | 29492 | 340 | 1589 |
| `small-printf` | size | inet_addr | 124604 | 155413 | 1139 | 2405 |
| `small-printf` | size | inet_lnaof | 15086 | 39076 | 355 | 1621 |
| `small-printf` | size | inet_makeaddr | 18853 | 50360 | 429 | 1695 |
| `small-printf` | size | inet_netof | 14526 | 36831 | 363 | 1629 |
| `small-printf` | size | inet_network | 129908 | 161566 | 962 | 2228 |
| `small-printf` | size | j0 | 4395617 | 4447290 | 5200 | 6449 |
| `small-printf` | size | j1 | 4056034 | 4105506 | 5306 | 6555 |
| `small-printf` | size | log | 2257183 | 2314580 | 3090 | 4339 |
| `small-printf` | size | look | 94269 | 94311 | 1463 | 2776 |
| `small-printf` | size | memchr | 74287 | 77912 | 393 | 1642 |
| `small-printf` | size | memcmp | 104030 | 106648 | 442 | 1691 |
| `small-printf` | size | od | 5194807 | 5195378 | 2443 | 3756 |
| `small-printf` | size | pow | 6052996 | 6103554 | 3423 | 4672 |
| `small-printf` | size | pow_di | 1522048 | 1623345 | 1730 | 2979 |
| `small-printf` | size | pow_zi | 1181396 | 1221960 | 2104 | 3353 |
| `small-printf` | size | ptx | 38393 | 74820 | 782 | 2031 |
| `small-printf` | size | quiz | 95638 | 110792 | 842 | 2091 |
| `small-printf` | size | rand | 651747 | 657508 | 370 | 1636 |
| `small-printf` | size | rev | 233022 | 233064 | 946 | 2259 |
| `small-printf` | size | rindex | 47217 | 50842 | 348 | 1597 |
| `small-printf` | size | s_cmp | 36093 | 60418 | 500 | 1749 |
| `small-printf` | size | sh-glob | 137933 | 174625 | 772 | 2021 |
| `small-printf` | size | sin | 2733667 | 2785492 | 4306 | 5555 |
| `small-printf` | size | sinh | 4289469 | 4341786 | 3844 | 5093 |
| `small-printf` | size | soelim | 149394 | 149436 | 1286 | 2599 |
| `small-printf` | size | spell | 33054 | 51986 | 533 | 1782 |
| `small-printf` | size | sqrt | 2466581 | 2519631 | 3026 | 4275 |
| `small-printf` | size | strcmp | 68700 | 71318 | 412 | 1661 |
| `small-printf` | size | strcspn | 135687 | 139312 | 388 | 1637 |
| `small-printf` | size | strlen | 38654 | 42264 | 329 | 1578 |
| `small-printf` | size | strncmp | 111790 | 114408 | 463 | 1712 |
| `small-printf` | size | strpbrk | 112657 | 116282 | 372 | 1621 |
| `small-printf` | size | strspn | 168687 | 172312 | 397 | 1646 |
| `small-printf` | size | tan | 2833427 | 2887651 | 4187 | 5436 |
| `small-printf` | size | tanh | 5165423 | 5217519 | 3904 | 5153 |
| `small-printf` | size | tsort | 83099 | 98791 | 1556 | 2869 |
| `small-printf` | size | unexpand | 199590 | 229248 | 1086 | 2399 |
| `small-printf` | size | units-hash | 40483 | 58291 | 549 | 1798 |
| `small-printf` | size | wump | 152275 | 225617 | 768 | 2017 |
