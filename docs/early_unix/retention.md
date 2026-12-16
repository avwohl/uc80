# Individual optimization checks for uc80 0.10.4

[Retention policy](../optimization_policy.md) · [Release comparison](audit.md) · [Build records](../../bench/results/retention.csv.gz)

We tested 59 compiler decisions. Of 64 optimization and preset combinations, **5 met the measured rule, 58 fell short and 1 required further review**. In 35 comparisons all correctly executing binaries were identical. A shortfall alone does not establish that a rule targets a benchmark.

16 December 2026. The compiler source is [uc80 0.10.4](https://github.com/avwohl/uc80/tree/3008722798167bd3c8538e660bd8e8c381ace2fc), with Python 3.15, uc_core 0.5.0, upeepz80 0.2.8, um80 0.4.4 and z88dk-ticks 2.5. The experiment used 9,240 builds. Each disabled build changes one decision in a temporary copy of the compiler. The enabled builds are shared.

Each row covers all 139 Unix inputs with the indicated preset. Wins and losses count Unix programs using fewer or more cycles for speed, or image bytes for size. Ties stay in the geometric mean. The ≥5% column also includes the separate ModbusMaster driver. Benchmark scores never enter either threshold.

The controls cover the loop recognizers and selected code generation, runtime and preset decisions in [the control list](../../bench/retention.py). The check does not cover every compiler transformation. Source review remains necessary even for a measured pass. See the [source review and Z80 Bench checks](review.md) and the [multiply routine breakdown](multiply.md).

| Control | Preset | Kind | Unix pairs | Wins | Losses | Mean reduction | ≥5% | Decision |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `crc-stream` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `crc-stream` | size | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `crc-counted` | speed | specialized | 138 | 0 | 0 | 0.000% | 1 | Below |
| `crc-unrolled` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `byte-stores` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `byte-stores` | size | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `byte-copy` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `byte-copy` | size | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `reader-copy` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `byte-range` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `stride` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `indexed-move` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `difference` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `equal-prefix` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `word-fields` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `unsigned-updates` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `loop-registers` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `leaf` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `count` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `reuse-address` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `word-mutators` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `carry-pointer` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `unroll-copy` | speed | specialized | 138 | 2 | 0 | 0.006% | 0 | Below |
| `fast-pairs` | speed | general | 138 | 87 | 0 | 2.389% | 22 | Meets |
| `stack-copies` | speed | general | 138 | 0 | 0 | 0.000% | 0 | Below |
| `speed-unroll` | speed | general | 138 | 22 | 0 | 0.271% | 2 | Below |
| `loop-parameters` | speed | general | 138 | 7 | 0 | 0.038% | 0 | Below |
| `tail-calls` | speed | general | 138 | 0 | 0 | 0.000% | 0 | Below |
| `rotate-speed` | speed | general | 138 | 19 | 0 | 0.143% | 0 | Below |
| `outline-blocks` | size | general | 138 | 100 | 0 | 1.589% | 11 | Meets |
| `outline-tails` | size | general | 138 | 49 | 0 | 0.061% | 0 | Below |
| `avoid-inline` | size | general | 138 | 2 | 10 | -0.020% | 0 | Below |
| `avoid-rotation` | size | general | 138 | 51 | 0 | 0.446% | 2 | Below |
| `size-helpers` | size | general | 138 | 5 | 0 | 0.092% | 0 | Below |
| `small-startup` | size | general | 138 | 1 | 0 | 0.019% | 0 | Below |
| `fast-div16` | speed | general | 138 | 7 | 0 | 0.168% | 3 | Below |
| `fast-fadd` | speed | general | 138 | 22 | 0 | 2.217% | 19 | Meets |
| `fast-fdiv` | speed | general | 138 | 19 | 0 | 1.239% | 13 | Meets |
| `int-to-float` | speed | general | 138 | 21 | 0 | 2.506% | 18 | Meets |
| `compact-mul32` | size | general | 138 | 7 | 0 | 0.374% | 6 | Below |
| `compact-mul64` | size | general | 138 | 0 | 0 | 0.000% | 0 | Below |
| `compact-div64` | size | general | 138 | 0 | 0 | 0.000% | 0 | Below |
| `compact-fcmp` | size | general | 138 | 23 | 0 | 0.168% | 0 | Below |
| `compact-div32` | size | general | 138 | 3 | 0 | 0.410% | 3 | Below |
| `compact-sdivmod32` | size | general | 138 | 2 | 1 | 0.036% | 0 | Below |
| `compact-fmul` | size | general | 138 | 32 | 0 | 0.942% | 6 | Below |
| `fast-startup` | speed | general | 138 | 1 | 0 | 0.074% | 1 | Below |
| `fast-mul64` | speed | general | 138 | 0 | 0 | 0.000% | 0 | Below |
| `fast-fsub` | speed | general | 138 | 11 | 0 | 0.017% | 0 | Below |
| `fast-unpack` | speed | general | 138 | 33 | 0 | 0.154% | 0 | Below |
| `wide-divmod` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `widen-word` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `float-square` | speed | specialized | 138 | 7 | 6 | 0.082% | 0 | Below |
| `float-unit` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `float-compare` | speed | specialized | 138 | 21 | 0 | 0.153% | 0 | Below |
| `mul-pages` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `bit-field` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `adjusted-return` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `mask-return` | speed | specialized | 138 | 0 | 0 | 0.000% | 0 | Below |
| `early-return` | speed | general | 138 | 2 | 34 | -0.135% | 0 | Below |
| `narrow-bitwise` | speed | specialized | 138 | 2 | 0 | 0.092% | 3 | Review |
| `narrow-bitwise` | size | specialized | 138 | 2 | 0 | 0.054% | 1 | Below |
| `literal-division` | speed | general | 138 | 0 | 0 | 0.000% | 0 | Below |
| `literal-division` | size | general | 138 | 0 | 0 | 0.000% | 0 | Below |

The same known V7 `exp` output mismatch occurred on both sides of 64 comparisons. It contributes no score. No other failure is eligible for this exclusion.

No new build, execution or output failure appeared in these comparisons.

## Changed executables

All correctly executing pairs with different binary hashes are shown. On means enabled, off means disabled. Both cycle counts and image sizes are reported so that tradeoffs are visible.

| Control | Preset | Program | Cycles on | Cycles off | Bytes on | Bytes off |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `crc-counted` | speed | modbus | 303193 | 831120 | 2114 | 1528 |
| `unroll-copy` | speed | cal | 132446 | 132446 | 3953 | 3829 |
| `unroll-copy` | speed | mktemp | 12827 | 12902 | 374 | 344 |
| `unroll-copy` | speed | tr | 340043 | 341003 | 1671 | 1640 |
| `fast-pairs` | speed | abs | 20119 | 20127 | 1536 | 1538 |
| `fast-pairs` | speed | apply | 40444 | 41407 | 2486 | 2495 |
| `fast-pairs` | speed | atan | 740809 | 740881 | 7609 | 7865 |
| `fast-pairs` | speed | atof | 154107 | 154283 | 8334 | 8334 |
| `fast-pairs` | speed | awk-fields | 1538011 | 1547065 | 7242 | 7260 |
| `fast-pairs` | speed | b_char | 81350 | 86027 | 278 | 282 |
| `fast-pairs` | speed | basename | 6423 | 6465 | 441 | 443 |
| `fast-pairs` | speed | bcd | 544994 | 547298 | 959 | 960 |
| `fast-pairs` | speed | bcmp | 89659 | 100737 | 1674 | 1679 |
| `fast-pairs` | speed | bzero | 20792 | 21128 | 236 | 237 |
| `fast-pairs` | speed | c_cos | 1678966 | 1679094 | 9122 | 9122 |
| `fast-pairs` | speed | c_div | 300572 | 300780 | 8832 | 8832 |
| `fast-pairs` | speed | c_log | 1494811 | 1494875 | 8821 | 8821 |
| `fast-pairs` | speed | c_sin | 1678734 | 1678862 | 9122 | 9122 |
| `fast-pairs` | speed | c_sqrt | 424161 | 424225 | 7555 | 7555 |
| `fast-pairs` | speed | cal | 132446 | 134486 | 3953 | 3959 |
| `fast-pairs` | speed | cb | 172091 | 172456 | 4530 | 4540 |
| `fast-pairs` | speed | checkeq | 308463 | 309147 | 2958 | 2959 |
| `fast-pairs` | speed | chmod | 62236 | 62321 | 2534 | 2536 |
| `fast-pairs` | speed | cmp | 140290 | 140290 | 3742 | 3744 |
| `fast-pairs` | speed | col | 260275 | 260275 | 3748 | 3753 |
| `fast-pairs` | speed | colcrt | 2120569 | 2834293 | 2965 | 2974 |
| `fast-pairs` | speed | comm | 133825 | 133945 | 2589 | 2597 |
| `fast-pairs` | speed | cribbage | 377106 | 381490 | 2364 | 2369 |
| `fast-pairs` | speed | ecvt | 168446 | 168782 | 8807 | 8807 |
| `fast-pairs` | speed | expand | 149017 | 149017 | 1261 | 1263 |
| `fast-pairs` | speed | factor | 129791 | 131100 | 2419 | 2425 |
| `fast-pairs` | speed | fgets | 118728 | 125238 | 461 | 466 |
| `fast-pairs` | speed | fgrep | 521822 | 525122 | 4907 | 4915 |
| `fast-pairs` | speed | fortune | 265784 | 267630 | 2654 | 2657 |
| `fast-pairs` | speed | getenv | 9047 | 9621 | 374 | 381 |
| `fast-pairs` | speed | gets | 88037 | 94337 | 428 | 433 |
| `fast-pairs` | speed | grep | 726922 | 754486 | 6113 | 6179 |
| `fast-pairs` | speed | hangman | 340444 | 340718 | 9319 | 9319 |
| `fast-pairs` | speed | head | 48851 | 49067 | 2207 | 2211 |
| `fast-pairs` | speed | i_indx | 133835 | 138290 | 1784 | 1787 |
| `fast-pairs` | speed | icvt | 432768 | 433268 | 1029 | 1030 |
| `fast-pairs` | speed | index | 25224 | 29492 | 1579 | 1589 |
| `fast-pairs` | speed | j0 | 885308 | 885308 | 10306 | 10306 |
| `fast-pairs` | speed | j1 | 907119 | 907239 | 10562 | 10562 |
| `fast-pairs` | speed | join | 235252 | 236284 | 4147 | 4162 |
| `fast-pairs` | speed | l3 | 29998 | 32446 | 245 | 270 |
| `fast-pairs` | speed | log | 670854 | 671094 | 8113 | 8113 |
| `fast-pairs` | speed | look | 88344 | 89560 | 2819 | 2824 |
| `fast-pairs` | speed | ls-mode | 194783 | 200546 | 317 | 318 |
| `fast-pairs` | speed | make-suffix | 16014 | 16938 | 556 | 566 |
| `fast-pairs` | speed | memccpy | 55262 | 58412 | 328 | 333 |
| `fast-pairs` | speed | memchr | 64874 | 66782 | 1628 | 1633 |
| `fast-pairs` | speed | memcmp | 95570 | 106648 | 1686 | 1691 |
| `fast-pairs` | speed | memcpy | 48038 | 53722 | 298 | 306 |
| `fast-pairs` | speed | memset | 48442 | 51682 | 260 | 263 |
| `fast-pairs` | speed | mktemp | 12827 | 12923 | 374 | 378 |
| `fast-pairs` | speed | number | 103644 | 103660 | 5682 | 5683 |
| `fast-pairs` | speed | od | 665535 | 666281 | 4344 | 4347 |
| `fast-pairs` | speed | pow_zi | 257658 | 258074 | 6528 | 6528 |
| `fast-pairs` | speed | printenv | 5315 | 5327 | 416 | 419 |
| `fast-pairs` | speed | qsort | 176852 | 185954 | 1363 | 1386 |
| `fast-pairs` | speed | rand | 279342 | 280142 | 1816 | 1818 |
| `fast-pairs` | speed | rdwr | 136115 | 140149 | 526 | 530 |
| `fast-pairs` | speed | refer-shell | 438161 | 444641 | 432 | 436 |
| `fast-pairs` | speed | rindex | 42374 | 50842 | 1587 | 1597 |
| `fast-pairs` | speed | s_cat | 100776 | 105850 | 899 | 907 |
| `fast-pairs` | speed | s_cmp | 56980 | 57048 | 1775 | 1777 |
| `fast-pairs` | speed | s_copy | 86314 | 91972 | 367 | 375 |
| `fast-pairs` | speed | sinh | 1294119 | 1294175 | 8697 | 8697 |
| `fast-pairs` | speed | soelim | 143748 | 143769 | 2605 | 2607 |
| `fast-pairs` | speed | sort-lines | 403488 | 419051 | 1965 | 1972 |
| `fast-pairs` | speed | split | 42084 | 42132 | 1128 | 1130 |
| `fast-pairs` | speed | strcat | 41776 | 50508 | 298 | 303 |
| `fast-pairs` | speed | strcmp | 53290 | 67708 | 1665 | 1675 |
| `fast-pairs` | speed | strcpy | 38104 | 46556 | 286 | 285 |
| `fast-pairs` | speed | strcspn | 125264 | 125272 | 1655 | 1657 |
| `fast-pairs` | speed | strlen | 29226 | 37214 | 1577 | 1585 |
| `fast-pairs` | speed | strncat | 36906 | 42254 | 337 | 342 |
| `fast-pairs` | speed | strncmp | 99990 | 114408 | 1704 | 1712 |
| `fast-pairs` | speed | strncpy | 56196 | 61366 | 381 | 387 |
| `fast-pairs` | speed | strpbrk | 102074 | 102242 | 1631 | 1635 |
| `fast-pairs` | speed | strspn | 155239 | 155247 | 1664 | 1666 |
| `fast-pairs` | speed | sum | 343807 | 343815 | 3382 | 3384 |
| `fast-pairs` | speed | tanh | 2225224 | 2225344 | 8241 | 8241 |
| `fast-pairs` | speed | timezone | 69540 | 69572 | 2110 | 2112 |
| `fast-pairs` | speed | tr | 340043 | 340051 | 1671 | 1674 |
| `fast-pairs` | speed | tsort | 89458 | 91563 | 2920 | 2936 |
| `fast-pairs` | speed | unexpand | 217922 | 220640 | 2423 | 2426 |
| `fast-pairs` | speed | uniq | 197020 | 200161 | 2567 | 2572 |
| `fast-pairs` | speed | units-hash | 57600 | 57796 | 1807 | 1813 |
| `fast-pairs` | speed | uucp | 42947 | 44822 | 684 | 702 |
| `fast-pairs` | speed | uudecode | 72513 | 73053 | 734 | 735 |
| `fast-pairs` | speed | uuencode | 516244 | 516252 | 2867 | 2869 |
| `fast-pairs` | speed | what | 79192 | 79332 | 845 | 847 |
| `fast-pairs` | speed | wump | 188145 | 188825 | 2043 | 2045 |
| `speed-unroll` | speed | atof | 154107 | 154602 | 8334 | 8334 |
| `speed-unroll` | speed | atoi | 11584 | 12159 | 1680 | 1667 |
| `speed-unroll` | speed | atol | 43810 | 44331 | 2422 | 2341 |
| `speed-unroll` | speed | backgammon | 323157 | 324641 | 2606 | 2400 |
| `speed-unroll` | speed | c_div | 300572 | 301073 | 8832 | 8064 |
| `speed-unroll` | speed | c_exp | 2130805 | 2133271 | 8963 | 8195 |
| `speed-unroll` | speed | cal | 132446 | 132948 | 3953 | 3184 |
| `speed-unroll` | speed | cribbage | 377106 | 383298 | 2364 | 2382 |
| `speed-unroll` | speed | dd | 58072 | 58581 | 2930 | 2839 |
| `speed-unroll` | speed | fputs | 60745 | 61082 | 265 | 227 |
| `speed-unroll` | speed | inet_addr | 74582 | 75023 | 2730 | 2661 |
| `speed-unroll` | speed | inet_lnaof | 38277 | 38914 | 1729 | 1644 |
| `speed-unroll` | speed | inet_makeaddr | 49285 | 49874 | 1865 | 1740 |
| `speed-unroll` | speed | inet_netof | 36032 | 36669 | 1737 | 1652 |
| `speed-unroll` | speed | inet_network | 80157 | 80598 | 2507 | 2438 |
| `speed-unroll` | speed | inet_ntoa | 70407 | 70888 | 1730 | 1694 |
| `speed-unroll` | speed | make-suffix | 16014 | 16915 | 556 | 417 |
| `speed-unroll` | speed | puts | 33759 | 34012 | 243 | 221 |
| `speed-unroll` | speed | quiz | 103552 | 104509 | 2244 | 2125 |
| `speed-unroll` | speed | s_cat | 100776 | 101517 | 899 | 578 |
| `speed-unroll` | speed | sqrt | 725541 | 733806 | 7821 | 7565 |
| `speed-unroll` | speed | wump | 188145 | 211027 | 2043 | 2047 |
| `loop-parameters` | speed | awk-fields | 1538011 | 1541015 | 7242 | 7250 |
| `loop-parameters` | speed | checkeq | 308463 | 310633 | 2958 | 2966 |
| `loop-parameters` | speed | fortune | 265784 | 270148 | 2654 | 2662 |
| `loop-parameters` | speed | grep | 726922 | 726922 | 6113 | 6118 |
| `loop-parameters` | speed | hangman | 340444 | 341257 | 9319 | 9319 |
| `loop-parameters` | speed | join | 235252 | 237549 | 4147 | 4188 |
| `loop-parameters` | speed | od | 665535 | 665535 | 4344 | 4377 |
| `loop-parameters` | speed | unexpand | 217922 | 221184 | 2423 | 2431 |
| `loop-parameters` | speed | what | 79192 | 79227 | 845 | 878 |
| `rotate-speed` | speed | b_char | 81350 | 83282 | 278 | 264 |
| `rotate-speed` | speed | cat | 129265 | 129265 | 2325 | 2311 |
| `rotate-speed` | speed | checkeq | 308463 | 308477 | 2958 | 2944 |
| `rotate-speed` | speed | dd | 58072 | 58186 | 2930 | 2921 |
| `rotate-speed` | speed | ecvt | 168446 | 168446 | 8807 | 8807 |
| `rotate-speed` | speed | factor | 129791 | 129791 | 2419 | 2413 |
| `rotate-speed` | speed | ffs | 123076 | 127136 | 1700 | 1695 |
| `rotate-speed` | speed | fold | 137153 | 137173 | 987 | 973 |
| `rotate-speed` | speed | head | 48851 | 48865 | 2207 | 2198 |
| `rotate-speed` | speed | look | 88344 | 88344 | 2819 | 2808 |
| `rotate-speed` | speed | make-suffix | 16014 | 16287 | 556 | 535 |
| `rotate-speed` | speed | od | 665535 | 666867 | 4344 | 4330 |
| `rotate-speed` | speed | s_copy | 86314 | 86830 | 367 | 358 |
| `rotate-speed` | speed | strcspn | 125264 | 127694 | 1655 | 1640 |
| `rotate-speed` | speed | strncpy | 56196 | 57900 | 381 | 367 |
| `rotate-speed` | speed | strspn | 155239 | 157669 | 1664 | 1649 |
| `rotate-speed` | speed | sum | 343807 | 351804 | 3382 | 3368 |
| `rotate-speed` | speed | timezone | 69540 | 69866 | 2110 | 2100 |
| `rotate-speed` | speed | tr | 340043 | 340057 | 1671 | 1647 |
| `rotate-speed` | speed | tsort | 89458 | 90088 | 2920 | 2898 |
| `rotate-speed` | speed | uniq | 197020 | 197404 | 2567 | 2552 |
| `rotate-speed` | speed | units-hash | 57600 | 58005 | 1807 | 1801 |
| `rotate-speed` | speed | uucp | 42947 | 43210 | 684 | 678 |
| `outline-blocks` | size | apply | 42828 | 41424 | 2462 | 2483 |
| `outline-blocks` | size | asin | 3474456 | 3363891 | 4987 | 5146 |
| `outline-blocks` | size | atan | 2886318 | 2764872 | 3901 | 4171 |
| `outline-blocks` | size | atof | 530812 | 498034 | 4655 | 4859 |
| `outline-blocks` | size | awk-fields | 1565245 | 1552528 | 7224 | 7260 |
| `outline-blocks` | size | b_char | 94937 | 88619 | 253 | 254 |
| `outline-blocks` | size | backgammon | 326277 | 325089 | 2401 | 2403 |
| `outline-blocks` | size | basename | 6835 | 6727 | 418 | 422 |
| `outline-blocks` | size | bcd | 549850 | 547366 | 939 | 940 |
| `outline-blocks` | size | c_cos | 4440982 | 4333495 | 6187 | 6245 |
| `outline-blocks` | size | c_div | 841665 | 804172 | 4291 | 4675 |
| `outline-blocks` | size | c_exp | 4855320 | 4802103 | 5311 | 5339 |
| `outline-blocks` | size | c_log | 3714220 | 3564883 | 5717 | 5799 |
| `outline-blocks` | size | c_sin | 4440885 | 4333398 | 6183 | 6241 |
| `outline-blocks` | size | c_sqrt | 933102 | 899160 | 4288 | 4550 |
| `outline-blocks` | size | cabs | 1176740 | 1129325 | 3975 | 4209 |
| `outline-blocks` | size | cal | 145157 | 145130 | 3095 | 3098 |
| `outline-blocks` | size | cat | 128012 | 127850 | 2302 | 2311 |
| `outline-blocks` | size | cb | 174939 | 172455 | 4053 | 4500 |
| `outline-blocks` | size | checkeq | 312305 | 311954 | 2926 | 2943 |
| `outline-blocks` | size | chmod | 66856 | 62401 | 2489 | 2539 |
| `outline-blocks` | size | cmp | 138579 | 138390 | 3514 | 3549 |
| `outline-blocks` | size | col | 292491 | 266949 | 3704 | 3743 |
| `outline-blocks` | size | colcrt | 3066804 | 3061539 | 2796 | 2871 |
| `outline-blocks` | size | colrm | 91859 | 85730 | 735 | 746 |
| `outline-blocks` | size | comm | 134904 | 134310 | 2538 | 2579 |
| `outline-blocks` | size | cribbage | 399542 | 398894 | 2344 | 2352 |
| `outline-blocks` | size | d_abs | 641052 | 612486 | 2580 | 2629 |
| `outline-blocks` | size | d_cnjg | 345373 | 328255 | 2572 | 2610 |
| `outline-blocks` | size | d_int | 728600 | 679676 | 2415 | 2450 |
| `outline-blocks` | size | d_lg10 | 2716705 | 2659519 | 4141 | 4176 |
| `outline-blocks` | size | d_mod | 1090271 | 1022433 | 3414 | 3544 |
| `outline-blocks` | size | d_nint | 834464 | 772796 | 3138 | 3214 |
| `outline-blocks` | size | d_prod | 830401 | 799162 | 2447 | 2484 |
| `outline-blocks` | size | dd | 78853 | 76207 | 2526 | 2635 |
| `outline-blocks` | size | echo | 8276 | 8249 | 354 | 356 |
| `outline-blocks` | size | ecvt | 330023 | 312542 | 5540 | 5744 |
| `outline-blocks` | size | expand | 168289 | 148282 | 1199 | 1232 |
| `outline-blocks` | size | ffs | 139691 | 127136 | 1690 | 1695 |
| `outline-blocks` | size | fgrep | 607805 | 530450 | 4744 | 4902 |
| `outline-blocks` | size | floor | 380155 | 363766 | 4504 | 4593 |
| `outline-blocks` | size | fold | 142332 | 136068 | 946 | 969 |
| `outline-blocks` | size | fortune | 381443 | 374720 | 2355 | 2397 |
| `outline-blocks` | size | getopt | 10890 | 10755 | 2065 | 2077 |
| `outline-blocks` | size | grep | 774876 | 751413 | 5684 | 6038 |
| `outline-blocks` | size | hangman | 358225 | 349721 | 6146 | 6298 |
| `outline-blocks` | size | head | 49090 | 48901 | 2182 | 2202 |
| `outline-blocks` | size | hypot | 1161182 | 1129583 | 3784 | 3984 |
| `outline-blocks` | size | i_dim | 295485 | 293703 | 2226 | 2240 |
| `outline-blocks` | size | i_mod | 497097 | 495909 | 2326 | 2328 |
| `outline-blocks` | size | i_sign | 439983 | 438201 | 2225 | 2233 |
| `outline-blocks` | size | icvt | 2979389 | 2952200 | 633 | 705 |
| `outline-blocks` | size | inet_addr | 155413 | 154549 | 2405 | 2457 |
| `outline-blocks` | size | inet_lnaof | 39076 | 38914 | 1621 | 1644 |
| `outline-blocks` | size | inet_makeaddr | 50360 | 49874 | 1695 | 1740 |
| `outline-blocks` | size | inet_netof | 36831 | 36669 | 1629 | 1652 |
| `outline-blocks` | size | inet_network | 161566 | 160540 | 2228 | 2244 |
| `outline-blocks` | size | j0 | 4447290 | 4223472 | 6449 | 6776 |
| `outline-blocks` | size | j1 | 4105506 | 3876690 | 6555 | 6887 |
| `outline-blocks` | size | join | 250508 | 242489 | 3968 | 4167 |
| `outline-blocks` | size | log | 2314580 | 2206247 | 4339 | 4572 |
| `outline-blocks` | size | look | 94311 | 89910 | 2776 | 2798 |
| `outline-blocks` | size | number | 104578 | 104119 | 5653 | 5661 |
| `outline-blocks` | size | od | 5195378 | 4827989 | 3756 | 3824 |
| `outline-blocks` | size | pow | 6103554 | 5961804 | 4672 | 4780 |
| `outline-blocks` | size | pow_di | 1623345 | 1584660 | 2979 | 3066 |
| `outline-blocks` | size | pow_ii | 761665 | 759613 | 2356 | 2360 |
| `outline-blocks` | size | pow_zi | 1221960 | 1178139 | 3353 | 3500 |
| `outline-blocks` | size | ptx | 74820 | 74793 | 2031 | 2045 |
| `outline-blocks` | size | qsort | 198274 | 186844 | 1291 | 1351 |
| `outline-blocks` | size | quiz | 110792 | 106769 | 2091 | 2122 |
| `outline-blocks` | size | rdwr | 159581 | 142733 | 523 | 536 |
| `outline-blocks` | size | refer-shell | 472451 | 444641 | 430 | 436 |
| `outline-blocks` | size | rev | 233064 | 233010 | 2259 | 2267 |
| `outline-blocks` | size | s_cat | 118545 | 108582 | 550 | 579 |
| `outline-blocks` | size | s_cmp | 60418 | 57718 | 1749 | 1757 |
| `outline-blocks` | size | s_copy | 98544 | 94224 | 341 | 347 |
| `outline-blocks` | size | sh-glob | 174625 | 170116 | 2021 | 2027 |
| `outline-blocks` | size | sin | 2785492 | 2663128 | 5555 | 5774 |
| `outline-blocks` | size | sinh | 4341786 | 4140381 | 5093 | 5347 |
| `outline-blocks` | size | soelim | 149436 | 142524 | 2599 | 2607 |
| `outline-blocks` | size | sort-lines | 456175 | 418942 | 1866 | 1953 |
| `outline-blocks` | size | spell | 51986 | 51446 | 1782 | 1787 |
| `outline-blocks` | size | split | 42866 | 42596 | 1092 | 1103 |
| `outline-blocks` | size | sqrt | 2519631 | 2426550 | 4275 | 4511 |
| `outline-blocks` | size | strncpy | 67510 | 63190 | 357 | 358 |
| `outline-blocks` | size | strtok | 26242 | 25270 | 333 | 335 |
| `outline-blocks` | size | sum | 347431 | 347377 | 3359 | 3370 |
| `outline-blocks` | size | tan | 2887651 | 2782450 | 5436 | 5641 |
| `outline-blocks` | size | tanh | 5217519 | 5132637 | 5153 | 5247 |
| `outline-blocks` | size | tr | 368471 | 339824 | 1565 | 1591 |
| `outline-blocks` | size | tsort | 98791 | 93850 | 2869 | 2902 |
| `outline-blocks` | size | unexpand | 229248 | 223497 | 2399 | 2421 |
| `outline-blocks` | size | uniq | 200967 | 200886 | 2528 | 2540 |
| `outline-blocks` | size | uucp | 48550 | 45499 | 659 | 672 |
| `outline-blocks` | size | uudecode | 76005 | 72603 | 713 | 735 |
| `outline-blocks` | size | uuencode | 524920 | 512932 | 2868 | 2869 |
| `outline-blocks` | size | wc | 238952 | 226883 | 3302 | 3341 |
| `outline-blocks` | size | what | 78111 | 78057 | 868 | 871 |
| `outline-blocks` | size | wump | 225617 | 223565 | 2017 | 2025 |
| `outline-tails` | size | asin | 3474456 | 3470626 | 4987 | 4994 |
| `outline-tails` | size | atan | 2886318 | 2882478 | 3901 | 3908 |
| `outline-tails` | size | atof | 530812 | 530042 | 4655 | 4667 |
| `outline-tails` | size | awk-fields | 1565245 | 1565065 | 7224 | 7231 |
| `outline-tails` | size | c_cos | 4440982 | 4438422 | 6187 | 6192 |
| `outline-tails` | size | c_div | 841665 | 840245 | 4291 | 4303 |
| `outline-tails` | size | c_log | 3714220 | 3710310 | 5717 | 5723 |
| `outline-tails` | size | c_sin | 4440885 | 4438325 | 6183 | 6188 |
| `outline-tails` | size | c_sqrt | 933102 | 931792 | 4288 | 4301 |
| `outline-tails` | size | cabs | 1176740 | 1175440 | 3975 | 3987 |
| `outline-tails` | size | cb | 174939 | 174929 | 4053 | 4056 |
| `outline-tails` | size | comm | 134904 | 134874 | 2538 | 2539 |
| `outline-tails` | size | d_abs | 641052 | 640652 | 2580 | 2585 |
| `outline-tails` | size | d_cnjg | 345373 | 345153 | 2572 | 2577 |
| `outline-tails` | size | d_int | 728600 | 728220 | 2415 | 2420 |
| `outline-tails` | size | d_lg10 | 2716705 | 2714965 | 4141 | 4146 |
| `outline-tails` | size | d_mod | 1090271 | 1088671 | 3414 | 3426 |
| `outline-tails` | size | d_nint | 834464 | 833644 | 3138 | 3144 |
| `outline-tails` | size | d_prod | 830401 | 829801 | 2447 | 2452 |
| `outline-tails` | size | ecvt | 330023 | 329693 | 5540 | 5547 |
| `outline-tails` | size | factor | 144204 | 144204 | 2321 | 2325 |
| `outline-tails` | size | floor | 380155 | 379855 | 4504 | 4505 |
| `outline-tails` | size | fold | 142332 | 142332 | 946 | 950 |
| `outline-tails` | size | fortune | 381443 | 381103 | 2355 | 2361 |
| `outline-tails` | size | getenv | 9755 | 9735 | 366 | 367 |
| `outline-tails` | size | hangman | 358225 | 358215 | 6146 | 6158 |
| `outline-tails` | size | hypot | 1161182 | 1159832 | 3784 | 3791 |
| `outline-tails` | size | inet_addr | 155413 | 155413 | 2405 | 2413 |
| `outline-tails` | size | inet_network | 161566 | 161566 | 2228 | 2236 |
| `outline-tails` | size | j0 | 4447290 | 4441140 | 6449 | 6456 |
| `outline-tails` | size | j1 | 4105506 | 4099056 | 6555 | 6562 |
| `outline-tails` | size | log | 2314580 | 2310920 | 4339 | 4351 |
| `outline-tails` | size | look | 94311 | 94311 | 2776 | 2777 |
| `outline-tails` | size | od | 5195378 | 5194978 | 3756 | 3758 |
| `outline-tails` | size | pow | 6103554 | 6100054 | 4672 | 4677 |
| `outline-tails` | size | pow_di | 1623345 | 1620965 | 2979 | 2985 |
| `outline-tails` | size | pow_zi | 1221960 | 1220760 | 3353 | 3354 |
| `outline-tails` | size | quiz | 110792 | 110002 | 2091 | 2097 |
| `outline-tails` | size | sin | 2785492 | 2781592 | 5555 | 5567 |
| `outline-tails` | size | sinh | 4341786 | 4336666 | 5093 | 5105 |
| `outline-tails` | size | sort-lines | 456175 | 455905 | 1866 | 1867 |
| `outline-tails` | size | spell | 51986 | 51946 | 1782 | 1784 |
| `outline-tails` | size | sqrt | 2519631 | 2515331 | 4275 | 4287 |
| `outline-tails` | size | tan | 2887651 | 2883571 | 5436 | 5443 |
| `outline-tails` | size | tanh | 5217519 | 5211619 | 5153 | 5159 |
| `outline-tails` | size | tr | 368471 | 368471 | 1565 | 1566 |
| `outline-tails` | size | tsort | 98791 | 98631 | 2869 | 2871 |
| `outline-tails` | size | uniq | 200967 | 200967 | 2528 | 2529 |
| `outline-tails` | size | uucp | 48550 | 48800 | 659 | 660 |
| `avoid-inline` | size | colcrt | 3066804 | 3066804 | 2796 | 2810 |
| `avoid-inline` | size | d_int | 728600 | 799160 | 2415 | 2415 |
| `avoid-inline` | size | d_lg10 | 2716705 | 2716605 | 4141 | 4137 |
| `avoid-inline` | size | d_mod | 1090271 | 1088799 | 3414 | 3404 |
| `avoid-inline` | size | d_nint | 834464 | 833475 | 3138 | 3130 |
| `avoid-inline` | size | d_prod | 830401 | 829498 | 2447 | 2438 |
| `avoid-inline` | size | ecvt | 330023 | 329391 | 5540 | 5495 |
| `avoid-inline` | size | hangman | 358225 | 358406 | 6146 | 6144 |
| `avoid-inline` | size | i_dim | 295485 | 293503 | 2226 | 2212 |
| `avoid-inline` | size | i_mod | 497097 | 496151 | 2326 | 2317 |
| `avoid-inline` | size | join | 250508 | 249870 | 3968 | 3983 |
| `avoid-inline` | size | rand | 657508 | 653029 | 1636 | 1629 |
| `avoid-inline` | size | sin | 2785492 | 2782042 | 5555 | 5534 |
| `avoid-rotation` | size | apply | 42828 | 42811 | 2462 | 2477 |
| `avoid-rotation` | size | atof | 530812 | 530789 | 4655 | 4664 |
| `avoid-rotation` | size | atoi | 12296 | 12159 | 1659 | 1667 |
| `avoid-rotation` | size | atol | 44572 | 44331 | 2332 | 2341 |
| `avoid-rotation` | size | awk-fields | 1565245 | 1565245 | 7224 | 7230 |
| `avoid-rotation` | size | b_char | 94937 | 92345 | 253 | 271 |
| `avoid-rotation` | size | basename | 6835 | 6591 | 418 | 427 |
| `avoid-rotation` | size | bcd | 549850 | 549782 | 939 | 954 |
| `avoid-rotation` | size | cal | 145157 | 143033 | 3095 | 3111 |
| `avoid-rotation` | size | cb | 174939 | 174933 | 4053 | 4084 |
| `avoid-rotation` | size | checkeq | 312305 | 311144 | 2926 | 2931 |
| `avoid-rotation` | size | col | 292491 | 291875 | 3704 | 3716 |
| `avoid-rotation` | size | colcrt | 3066804 | 3066574 | 2796 | 2813 |
| `avoid-rotation` | size | comm | 134904 | 134124 | 2538 | 2555 |
| `avoid-rotation` | size | cribbage | 399542 | 389090 | 2344 | 2364 |
| `avoid-rotation` | size | expand | 168289 | 168229 | 1199 | 1208 |
| `avoid-rotation` | size | factor | 144204 | 143727 | 2321 | 2344 |
| `avoid-rotation` | size | getenv | 9755 | 9641 | 366 | 380 |
| `avoid-rotation` | size | gets | 95062 | 93412 | 418 | 433 |
| `avoid-rotation` | size | grep | 774876 | 771522 | 5684 | 5728 |
| `avoid-rotation` | size | hangman | 358225 | 358017 | 6146 | 6175 |
| `avoid-rotation` | size | i_indx | 138905 | 138290 | 1778 | 1787 |
| `avoid-rotation` | size | join | 250508 | 249702 | 3968 | 3989 |
| `avoid-rotation` | size | l3 | 33001 | 32910 | 258 | 259 |
| `avoid-rotation` | size | look | 94311 | 93541 | 2776 | 2790 |
| `avoid-rotation` | size | ls-mode | 202321 | 200546 | 313 | 318 |
| `avoid-rotation` | size | make-suffix | 18686 | 18112 | 388 | 406 |
| `avoid-rotation` | size | mktemp | 13138 | 12998 | 337 | 348 |
| `avoid-rotation` | size | modbus | 842384 | 831120 | 1527 | 1528 |
| `avoid-rotation` | size | od | 5195378 | 5195378 | 3756 | 3770 |
| `avoid-rotation` | size | printenv | 5485 | 5335 | 415 | 421 |
| `avoid-rotation` | size | s_cmp | 60418 | 59780 | 1749 | 1757 |
| `avoid-rotation` | size | s_copy | 98544 | 96292 | 341 | 359 |
| `avoid-rotation` | size | sort-lines | 456175 | 454024 | 1866 | 1884 |
| `avoid-rotation` | size | split | 42866 | 42810 | 1092 | 1102 |
| `avoid-rotation` | size | strcat | 50672 | 50508 | 296 | 303 |
| `avoid-rotation` | size | strcmp | 71318 | 67708 | 1661 | 1675 |
| `avoid-rotation` | size | strcspn | 139312 | 127702 | 1637 | 1642 |
| `avoid-rotation` | size | strlen | 42264 | 37214 | 1578 | 1585 |
| `avoid-rotation` | size | strncat | 42418 | 42254 | 335 | 342 |
| `avoid-rotation` | size | strncpy | 67510 | 67390 | 357 | 367 |
| `avoid-rotation` | size | strpbrk | 116282 | 102242 | 1621 | 1635 |
| `avoid-rotation` | size | strspn | 172312 | 157677 | 1646 | 1651 |
| `avoid-rotation` | size | swab | 111367 | 111244 | 312 | 313 |
| `avoid-rotation` | size | tr | 368471 | 367457 | 1565 | 1580 |
| `avoid-rotation` | size | tsort | 98791 | 98189 | 2869 | 2886 |
| `avoid-rotation` | size | unexpand | 229248 | 228548 | 2399 | 2402 |
| `avoid-rotation` | size | uniq | 200967 | 200071 | 2528 | 2544 |
| `avoid-rotation` | size | units-hash | 58291 | 58201 | 1798 | 1807 |
| `avoid-rotation` | size | uucp | 48550 | 48378 | 659 | 663 |
| `avoid-rotation` | size | what | 78111 | 78111 | 868 | 877 |
| `avoid-rotation` | size | wump | 225617 | 225559 | 2017 | 2018 |
| `size-helpers` | size | cal | 145157 | 144252 | 3095 | 3168 |
| `size-helpers` | size | expand | 168289 | 168289 | 1199 | 1241 |
| `size-helpers` | size | factor | 144204 | 142410 | 2321 | 2387 |
| `size-helpers` | size | qsort | 198274 | 198296 | 1291 | 1331 |
| `size-helpers` | size | timezone | 72917 | 72440 | 2053 | 2076 |
| `small-startup` | size | colcrt | 3066804 | 2839835 | 2796 | 2870 |
| `fast-div16` | speed | cal | 132446 | 139439 | 3953 | 3981 |
| `fast-div16` | speed | expand | 149017 | 149017 | 1261 | 1281 |
| `fast-div16` | speed | factor | 129791 | 138920 | 2419 | 2439 |
| `fast-div16` | speed | number | 103644 | 104223 | 5682 | 5660 |
| `fast-div16` | speed | qsort | 176852 | 177647 | 1363 | 1383 |
| `fast-div16` | speed | split | 42084 | 42392 | 1128 | 1106 |
| `fast-div16` | speed | timezone | 69540 | 72082 | 2110 | 2088 |
| `fast-div16` | speed | wump | 188145 | 199605 | 2043 | 2021 |
| `fast-fadd` | speed | asin | 1424789 | 1619895 | 8753 | 8497 |
| `fast-fadd` | speed | atan | 740809 | 955773 | 7609 | 7353 |
| `fast-fadd` | speed | atof | 154107 | 177773 | 8334 | 8078 |
| `fast-fadd` | speed | c_div | 300572 | 327392 | 8832 | 8320 |
| `fast-fadd` | speed | c_log | 1494811 | 1703313 | 8821 | 8532 |
| `fast-fadd` | speed | c_sqrt | 424161 | 440880 | 7555 | 7043 |
| `fast-fadd` | speed | cabs | 526036 | 562477 | 7552 | 7296 |
| `fast-fadd` | speed | d_mod | 351907 | 371690 | 6527 | 6271 |
| `fast-fadd` | speed | d_nint | 265394 | 289235 | 6015 | 5759 |
| `fast-fadd` | speed | ecvt | 168446 | 181859 | 8807 | 8551 |
| `fast-fadd` | speed | floor | 155412 | 176860 | 7789 | 7244 |
| `fast-fadd` | speed | fortune | 265784 | 285598 | 2654 | 2304 |
| `fast-fadd` | speed | hangman | 340444 | 341954 | 9319 | 8807 |
| `fast-fadd` | speed | hypot | 479607 | 497047 | 7556 | 7300 |
| `fast-fadd` | speed | j0 | 885308 | 1273723 | 10306 | 10050 |
| `fast-fadd` | speed | j1 | 907119 | 1296627 | 10562 | 10050 |
| `fast-fadd` | speed | log | 670854 | 828341 | 8113 | 7601 |
| `fast-fadd` | speed | pow_zi | 257658 | 297957 | 6528 | 6272 |
| `fast-fadd` | speed | sin | 733720 | 920599 | 9332 | 9076 |
| `fast-fadd` | speed | sinh | 1294119 | 1549645 | 8697 | 8441 |
| `fast-fadd` | speed | sqrt | 725541 | 812643 | 7821 | 7309 |
| `fast-fadd` | speed | tan | 744194 | 899499 | 9072 | 8816 |
| `fast-fdiv` | speed | asin | 1424789 | 1489883 | 8753 | 8753 |
| `fast-fdiv` | speed | atan | 740809 | 808132 | 7609 | 7609 |
| `fast-fdiv` | speed | atof | 154107 | 165332 | 8334 | 8334 |
| `fast-fdiv` | speed | c_div | 300572 | 363744 | 8832 | 8832 |
| `fast-fdiv` | speed | c_sqrt | 424161 | 462521 | 7555 | 7555 |
| `fast-fdiv` | speed | cabs | 526036 | 569896 | 7552 | 7552 |
| `fast-fdiv` | speed | d_mod | 351907 | 405289 | 6527 | 6527 |
| `fast-fdiv` | speed | ecvt | 168446 | 176624 | 8807 | 8807 |
| `fast-fdiv` | speed | fortune | 265784 | 313573 | 2654 | 2651 |
| `fast-fdiv` | speed | hangman | 340444 | 340444 | 9319 | 9319 |
| `fast-fdiv` | speed | hypot | 479607 | 521943 | 7556 | 7556 |
| `fast-fdiv` | speed | j0 | 885308 | 927828 | 10306 | 10306 |
| `fast-fdiv` | speed | j1 | 907119 | 950155 | 10562 | 10562 |
| `fast-fdiv` | speed | log | 670854 | 743719 | 8113 | 8113 |
| `fast-fdiv` | speed | pow_di | 460350 | 492798 | 6013 | 6013 |
| `fast-fdiv` | speed | sin | 733720 | 772511 | 9332 | 9332 |
| `fast-fdiv` | speed | sinh | 1294119 | 1333579 | 8697 | 8697 |
| `fast-fdiv` | speed | sqrt | 725541 | 955132 | 7821 | 7821 |
| `fast-fdiv` | speed | tan | 744194 | 794889 | 9072 | 9072 |
| `fast-fdiv` | speed | tanh | 2225224 | 2306176 | 8241 | 8241 |
| `int-to-float` | speed | atof | 154107 | 209509 | 8334 | 8590 |
| `int-to-float` | speed | c_cos | 1678966 | 1909057 | 9122 | 8993 |
| `int-to-float` | speed | c_div | 300572 | 303980 | 8832 | 8832 |
| `int-to-float` | speed | c_log | 1494811 | 1721548 | 8821 | 9044 |
| `int-to-float` | speed | c_sin | 1678734 | 1908825 | 9122 | 8993 |
| `int-to-float` | speed | c_sqrt | 424161 | 448870 | 7555 | 7555 |
| `int-to-float` | speed | cabs | 526036 | 581163 | 7552 | 7808 |
| `int-to-float` | speed | d_abs | 204313 | 272594 | 5247 | 5247 |
| `int-to-float` | speed | d_cnjg | 116551 | 141260 | 5248 | 5504 |
| `int-to-float` | speed | d_int | 240819 | 421888 | 5247 | 5247 |
| `int-to-float` | speed | d_lg10 | 906307 | 1000655 | 6989 | 6956 |
| `int-to-float` | speed | d_mod | 351907 | 477019 | 6527 | 6783 |
| `int-to-float` | speed | d_nint | 265394 | 402190 | 6015 | 6271 |
| `int-to-float` | speed | d_prod | 231060 | 299341 | 5247 | 5247 |
| `int-to-float` | speed | fortune | 265784 | 297176 | 2654 | 2798 |
| `int-to-float` | speed | hangman | 340444 | 343619 | 9319 | 9319 |
| `int-to-float` | speed | log | 670854 | 710046 | 8113 | 8113 |
| `int-to-float` | speed | pow | 2378916 | 2606661 | 7417 | 7640 |
| `int-to-float` | speed | sin | 733720 | 759415 | 9332 | 9492 |
| `int-to-float` | speed | sinh | 1294119 | 1481969 | 8697 | 8953 |
| `int-to-float` | speed | sqrt | 725541 | 779076 | 7821 | 7821 |
| `compact-mul32` | size | cmp | 138579 | 138579 | 3514 | 3703 |
| `compact-mul32` | size | dd | 78853 | 60690 | 2526 | 2721 |
| `compact-mul32` | size | inet_addr | 155413 | 75743 | 2405 | 2594 |
| `compact-mul32` | size | inet_network | 161566 | 81896 | 2228 | 2417 |
| `compact-mul32` | size | od | 5195378 | 4858958 | 3756 | 3936 |
| `compact-mul32` | size | pow_ii | 761665 | 393361 | 2356 | 2545 |
| `compact-mul32` | size | rand | 657508 | 284621 | 1636 | 1825 |
| `compact-fcmp` | size | asin | 3474456 | 3469594 | 4987 | 5026 |
| `compact-fcmp` | size | atan | 2886318 | 2885415 | 3901 | 3940 |
| `compact-fcmp` | size | atof | 530812 | 531026 | 4655 | 4694 |
| `compact-fcmp` | size | c_div | 841665 | 841389 | 4291 | 4330 |
| `compact-fcmp` | size | c_sqrt | 933102 | 933022 | 4288 | 4327 |
| `compact-fcmp` | size | cabs | 1176740 | 1173816 | 3975 | 4014 |
| `compact-fcmp` | size | d_abs | 641052 | 639001 | 2580 | 2638 |
| `compact-fcmp` | size | d_nint | 834464 | 832413 | 3138 | 3196 |
| `compact-fcmp` | size | ecvt | 330023 | 329514 | 5540 | 5579 |
| `compact-fcmp` | size | floor | 380155 | 378090 | 4504 | 4562 |
| `compact-fcmp` | size | fortune | 381443 | 381409 | 2355 | 2394 |
| `compact-fcmp` | size | hangman | 358225 | 358188 | 6146 | 6185 |
| `compact-fcmp` | size | hypot | 1161182 | 1158591 | 3784 | 3823 |
| `compact-fcmp` | size | j0 | 4447290 | 4446330 | 6449 | 6488 |
| `compact-fcmp` | size | j1 | 4105506 | 4104546 | 6555 | 6594 |
| `compact-fcmp` | size | log | 2314580 | 2314203 | 4339 | 4378 |
| `compact-fcmp` | size | pow | 6103554 | 6090324 | 4672 | 4730 |
| `compact-fcmp` | size | pow_di | 1623345 | 1623285 | 2979 | 3018 |
| `compact-fcmp` | size | sin | 2785492 | 2784532 | 5555 | 5594 |
| `compact-fcmp` | size | sinh | 4341786 | 4335697 | 5093 | 5132 |
| `compact-fcmp` | size | sqrt | 2519631 | 2522692 | 4275 | 4314 |
| `compact-fcmp` | size | tan | 2887651 | 2887561 | 5436 | 5475 |
| `compact-fcmp` | size | tanh | 5217519 | 5210380 | 5153 | 5192 |
| `compact-div32` | size | i_mod | 497097 | 290229 | 2326 | 2614 |
| `compact-div32` | size | icvt | 2979389 | 461457 | 633 | 921 |
| `compact-div32` | size | od | 5195378 | 710664 | 3756 | 4051 |
| `compact-sdivmod32` | size | i_mod | 497097 | 496063 | 2326 | 2323 |
| `compact-sdivmod32` | size | icvt | 2979389 | 2978389 | 633 | 661 |
| `compact-sdivmod32` | size | od | 5195378 | 5193762 | 3756 | 3784 |
| `compact-fmul` | size | asin | 3474456 | 2109025 | 4987 | 5162 |
| `compact-fmul` | size | atan | 2886318 | 1480347 | 3901 | 4076 |
| `compact-fmul` | size | atof | 530812 | 347721 | 4655 | 4752 |
| `compact-fmul` | size | c_cos | 4440982 | 2528764 | 6187 | 6362 |
| `compact-fmul` | size | c_div | 841665 | 549101 | 4291 | 4466 |
| `compact-fmul` | size | c_exp | 4855320 | 2722289 | 5311 | 5486 |
| `compact-fmul` | size | c_log | 3714220 | 2408149 | 5717 | 5892 |
| `compact-fmul` | size | c_sin | 4440885 | 2528390 | 6183 | 6358 |
| `compact-fmul` | size | c_sqrt | 933102 | 647613 | 4288 | 4463 |
| `compact-fmul` | size | cabs | 1176740 | 826781 | 3975 | 4150 |
| `compact-fmul` | size | d_abs | 641052 | 398852 | 2580 | 2755 |
| `compact-fmul` | size | d_cnjg | 345373 | 209255 | 2572 | 2747 |
| `compact-fmul` | size | d_int | 728600 | 497280 | 2415 | 2590 |
| `compact-fmul` | size | d_lg10 | 2716705 | 1438463 | 4141 | 4316 |
| `compact-fmul` | size | d_mod | 1090271 | 752799 | 3414 | 3589 |
| `compact-fmul` | size | d_nint | 834464 | 591380 | 3138 | 3313 |
| `compact-fmul` | size | d_prod | 830401 | 470407 | 2447 | 2622 |
| `compact-fmul` | size | ecvt | 330023 | 245770 | 5540 | 5715 |
| `compact-fmul` | size | floor | 380155 | 252675 | 4504 | 4679 |
| `compact-fmul` | size | hangman | 358225 | 358225 | 6146 | 6321 |
| `compact-fmul` | size | hypot | 1161182 | 711087 | 3784 | 3959 |
| `compact-fmul` | size | j0 | 4447290 | 2125561 | 6449 | 6624 |
| `compact-fmul` | size | j1 | 4105506 | 2238437 | 6555 | 6730 |
| `compact-fmul` | size | log | 2314580 | 1325236 | 4339 | 4514 |
| `compact-fmul` | size | pow | 6103554 | 3473616 | 4672 | 4847 |
| `compact-fmul` | size | pow_di | 1623345 | 779941 | 2979 | 3154 |
| `compact-fmul` | size | pow_zi | 1221960 | 581244 | 3353 | 3528 |
| `compact-fmul` | size | sin | 2785492 | 1420850 | 5555 | 5730 |
| `compact-fmul` | size | sinh | 4341786 | 2446754 | 5093 | 5268 |
| `compact-fmul` | size | sqrt | 2519631 | 1528971 | 4275 | 4450 |
| `compact-fmul` | size | tan | 2887651 | 1413938 | 5436 | 5611 |
| `compact-fmul` | size | tanh | 5217519 | 2987867 | 5153 | 5328 |
| `fast-startup` | speed | colcrt | 2120569 | 2347538 | 2965 | 2891 |
| `fast-fsub` | speed | asin | 1424789 | 1425929 | 8753 | 8733 |
| `fast-fsub` | speed | atan | 740809 | 741349 | 7609 | 7865 |
| `fast-fsub` | speed | c_div | 300572 | 301052 | 8832 | 8832 |
| `fast-fsub` | speed | c_sqrt | 424161 | 424161 | 7555 | 7555 |
| `fast-fsub` | speed | d_mod | 351907 | 353167 | 6527 | 6527 |
| `fast-fsub` | speed | d_nint | 265394 | 265994 | 6015 | 6015 |
| `fast-fsub` | speed | floor | 155412 | 156312 | 7789 | 7769 |
| `fast-fsub` | speed | j0 | 885308 | 885308 | 10306 | 10286 |
| `fast-fsub` | speed | j1 | 907119 | 907119 | 10562 | 10542 |
| `fast-fsub` | speed | log | 670854 | 671754 | 8113 | 8113 |
| `fast-fsub` | speed | pow_zi | 257658 | 259218 | 6528 | 6528 |
| `fast-fsub` | speed | sin | 733720 | 734620 | 9332 | 9312 |
| `fast-fsub` | speed | sinh | 1294119 | 1294539 | 8697 | 8677 |
| `fast-fsub` | speed | tan | 744194 | 744374 | 9072 | 9052 |
| `fast-unpack` | speed | asin | 1424789 | 1427839 | 8753 | 8753 |
| `fast-unpack` | speed | atan | 740809 | 743959 | 7609 | 7865 |
| `fast-unpack` | speed | atof | 154107 | 154757 | 8334 | 8334 |
| `fast-unpack` | speed | awk-fields | 1538011 | 1539061 | 7242 | 7252 |
| `fast-unpack` | speed | c_cos | 1678966 | 1698716 | 9122 | 9122 |
| `fast-unpack` | speed | c_div | 300572 | 303622 | 8832 | 8832 |
| `fast-unpack` | speed | c_exp | 2130805 | 2154605 | 8963 | 8963 |
| `fast-unpack` | speed | c_log | 1494811 | 1496561 | 8821 | 8821 |
| `fast-unpack` | speed | c_sin | 1678734 | 1698484 | 9122 | 9122 |
| `fast-unpack` | speed | c_sqrt | 424161 | 426311 | 7555 | 7555 |
| `fast-unpack` | speed | cabs | 526036 | 528486 | 7552 | 7552 |
| `fast-unpack` | speed | d_abs | 204313 | 205313 | 5247 | 5247 |
| `fast-unpack` | speed | d_cnjg | 116551 | 117301 | 5248 | 5248 |
| `fast-unpack` | speed | d_int | 240819 | 242719 | 5247 | 5247 |
| `fast-unpack` | speed | d_lg10 | 906307 | 920407 | 6989 | 6989 |
| `fast-unpack` | speed | d_mod | 351907 | 355907 | 6527 | 6527 |
| `fast-unpack` | speed | d_nint | 265394 | 267444 | 6015 | 6015 |
| `fast-unpack` | speed | d_prod | 231060 | 232060 | 5247 | 5247 |
| `fast-unpack` | speed | ecvt | 168446 | 169296 | 8807 | 8807 |
| `fast-unpack` | speed | floor | 155412 | 155762 | 7789 | 7789 |
| `fast-unpack` | speed | fortune | 265784 | 267484 | 2654 | 2664 |
| `fast-unpack` | speed | hangman | 340444 | 340444 | 9319 | 9319 |
| `fast-unpack` | speed | hypot | 479607 | 481857 | 7556 | 7556 |
| `fast-unpack` | speed | j0 | 885308 | 887558 | 10306 | 10306 |
| `fast-unpack` | speed | j1 | 907119 | 909369 | 10562 | 10562 |
| `fast-unpack` | speed | log | 670854 | 674204 | 8113 | 8113 |
| `fast-unpack` | speed | pow | 2378916 | 2416216 | 7417 | 7673 |
| `fast-unpack` | speed | pow_di | 460350 | 462800 | 6013 | 6269 |
| `fast-unpack` | speed | pow_zi | 257658 | 258458 | 6528 | 6528 |
| `fast-unpack` | speed | sin | 733720 | 736720 | 9332 | 9332 |
| `fast-unpack` | speed | sinh | 1294119 | 1297769 | 8697 | 8697 |
| `fast-unpack` | speed | sqrt | 725541 | 734491 | 7821 | 7821 |
| `fast-unpack` | speed | tan | 744194 | 746894 | 9072 | 9072 |
| `fast-unpack` | speed | tanh | 2225224 | 2252724 | 8241 | 8241 |
| `float-square` | speed | asin | 1424789 | 1416504 | 8753 | 8497 |
| `float-square` | speed | atan | 740809 | 747433 | 7609 | 7353 |
| `float-square` | speed | atof | 154107 | 152861 | 8334 | 8078 |
| `float-square` | speed | c_div | 300572 | 300040 | 8832 | 8320 |
| `float-square` | speed | cabs | 526036 | 536418 | 7552 | 7296 |
| `float-square` | speed | hypot | 479607 | 489418 | 7556 | 7300 |
| `float-square` | speed | j0 | 885308 | 877121 | 10306 | 10050 |
| `float-square` | speed | j1 | 907119 | 897702 | 10562 | 10050 |
| `float-square` | speed | log | 670854 | 683154 | 8113 | 7601 |
| `float-square` | speed | pow_di | 460350 | 480376 | 6013 | 5757 |
| `float-square` | speed | sin | 733720 | 749563 | 9332 | 9076 |
| `float-square` | speed | sinh | 1294119 | 1289424 | 8697 | 8441 |
| `float-square` | speed | tan | 744194 | 760080 | 9072 | 8816 |
| `float-compare` | speed | asin | 1424789 | 1430746 | 8753 | 8753 |
| `float-compare` | speed | atan | 740809 | 744259 | 7609 | 7609 |
| `float-compare` | speed | c_div | 300572 | 307466 | 8832 | 8832 |
| `float-compare` | speed | c_sqrt | 424161 | 428937 | 7555 | 7555 |
| `float-compare` | speed | cabs | 526036 | 533870 | 7552 | 7552 |
| `float-compare` | speed | d_abs | 204313 | 209491 | 5247 | 5247 |
| `float-compare` | speed | d_nint | 265394 | 270236 | 6015 | 6271 |
| `float-compare` | speed | ecvt | 168446 | 171124 | 8807 | 9063 |
| `float-compare` | speed | floor | 155412 | 159287 | 7789 | 7789 |
| `float-compare` | speed | hangman | 340444 | 340696 | 9319 | 9319 |
| `float-compare` | speed | hypot | 479607 | 489957 | 7556 | 7556 |
| `float-compare` | speed | j0 | 885308 | 890273 | 10306 | 10392 |
| `float-compare` | speed | j1 | 907119 | 912084 | 10562 | 10392 |
| `float-compare` | speed | log | 670854 | 676312 | 8113 | 8113 |
| `float-compare` | speed | pow | 2378916 | 2381376 | 7417 | 7673 |
| `float-compare` | speed | pow_di | 460350 | 463110 | 6013 | 6269 |
| `float-compare` | speed | sin | 733720 | 737170 | 9332 | 9332 |
| `float-compare` | speed | sinh | 1294119 | 1300278 | 8697 | 8697 |
| `float-compare` | speed | sqrt | 725541 | 730999 | 7821 | 7821 |
| `float-compare` | speed | tan | 744194 | 747104 | 9072 | 9328 |
| `float-compare` | speed | tanh | 2225224 | 2227534 | 8241 | 8241 |
| `early-return` | speed | awk-fields | 1538011 | 1537041 | 7242 | 7242 |
| `early-return` | speed | bcd | 544994 | 544994 | 959 | 959 |
| `early-return` | speed | bcmp | 89659 | 89519 | 1674 | 1674 |
| `early-return` | speed | cat | 129265 | 127850 | 2325 | 2325 |
| `early-return` | speed | cb | 172091 | 171786 | 4530 | 4530 |
| `early-return` | speed | checkeq | 308463 | 307898 | 2958 | 2958 |
| `early-return` | speed | cmp | 140290 | 138390 | 3742 | 3742 |
| `early-return` | speed | col | 260275 | 259880 | 3748 | 3748 |
| `early-return` | speed | colcrt | 2120569 | 2120384 | 2965 | 2965 |
| `early-return` | speed | colrm | 86835 | 85730 | 746 | 746 |
| `early-return` | speed | comm | 133825 | 133380 | 2589 | 2589 |
| `early-return` | speed | expand | 149017 | 148222 | 1261 | 1261 |
| `early-return` | speed | fgets | 118728 | 117803 | 461 | 461 |
| `early-return` | speed | fgrep | 521822 | 521822 | 4907 | 4907 |
| `early-return` | speed | fold | 137153 | 136048 | 987 | 987 |
| `early-return` | speed | fortune | 265784 | 264364 | 2654 | 2654 |
| `early-return` | speed | gets | 88037 | 87112 | 428 | 428 |
| `early-return` | speed | grep | 726922 | 723597 | 6113 | 6113 |
| `early-return` | speed | hangman | 340444 | 340259 | 9319 | 9319 |
| `early-return` | speed | head | 48851 | 48671 | 2207 | 2207 |
| `early-return` | speed | join | 235252 | 234672 | 4147 | 4147 |
| `early-return` | speed | look | 88344 | 87924 | 2819 | 2819 |
| `early-return` | speed | number | 103644 | 103524 | 5682 | 5682 |
| `early-return` | speed | quiz | 103552 | 105022 | 2244 | 2247 |
| `early-return` | speed | rdwr | 136115 | 135195 | 526 | 526 |
| `early-return` | speed | rev | 240120 | 237905 | 2271 | 2271 |
| `early-return` | speed | soelim | 143748 | 142503 | 2605 | 2605 |
| `early-return` | speed | sort-lines | 403488 | 400958 | 1965 | 1965 |
| `early-return` | speed | spell | 51164 | 51516 | 1785 | 1793 |
| `early-return` | speed | split | 42084 | 41774 | 1128 | 1128 |
| `early-return` | speed | sum | 343807 | 339372 | 3382 | 3382 |
| `early-return` | speed | tr | 340043 | 337828 | 1671 | 1671 |
| `early-return` | speed | unexpand | 217922 | 216817 | 2423 | 2423 |
| `early-return` | speed | uniq | 197020 | 196465 | 2567 | 2567 |
| `early-return` | speed | uudecode | 72513 | 72063 | 734 | 734 |
| `early-return` | speed | uuencode | 516244 | 512924 | 2867 | 2867 |
| `early-return` | speed | wc | 229098 | 226883 | 3341 | 3341 |
| `early-return` | speed | what | 79192 | 77882 | 845 | 845 |
| `narrow-bitwise` | speed | modbus | 303193 | 330841 | 2114 | 2114 |
| `narrow-bitwise` | speed | uudecode | 72513 | 77742 | 734 | 788 |
| `narrow-bitwise` | speed | uuencode | 516244 | 546658 | 2867 | 2893 |
| `narrow-bitwise` | size | modbus | 842384 | 861840 | 1527 | 1532 |
| `narrow-bitwise` | size | uudecode | 76005 | 82935 | 713 | 761 |
| `narrow-bitwise` | size | uuencode | 524920 | 555334 | 2868 | 2894 |
