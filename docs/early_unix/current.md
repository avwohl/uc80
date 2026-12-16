# Six Z80 compilers on the early Unix programs

[Analysis and reproduction](../peer_gaps.md) · [All builds](../../bench/results/early_current.csv) · [Cycle profiles](../../bench/results/early_profile.csv)

139 programs × 6 compilers × two presets gave **1,668 builds**. All twelve builds passed for **112 programs**. The common set uses only the current matrix. Program links point to source paths and the earlier build history. The two tables at the end of this page give the new results for every input.

The speed preset competes on cycles and the size preset on image bytes without BSS. Wins are strict. Ratios are geometric means of uc80 divided by the best passing peer on each input. Lower is better. The last two rows include every input where uc80 and at least one peer passed in the indicated preset.

| Set | Metric | Pairs | Won | Tied | Lost | Ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| All twelve pass | image | 112 | 98 | 0 | 14 | 0.451 |
| All twelve pass | cycles | 112 | 81 | 0 | 31 | 0.669 |
| Commands and games | image | 32 | 23 | 0 | 9 | 0.674 |
| Commands and games | cycles | 32 | 25 | 0 | 7 | 0.793 |
| Extracts | image | 11 | 10 | 0 | 1 | 0.388 |
| Extracts | cycles | 11 | 8 | 0 | 3 | 0.561 |
| Library drivers | image | 69 | 65 | 0 | 4 | 0.384 |
| Library drivers | cycles | 69 | 48 | 0 | 21 | 0.636 |
| Any passing peer | image | 138 | 123 | 0 | 15 | 0.461 |
| Any passing peer | cycles | 138 | 98 | 0 | 40 | 0.694 |

## Results by compiler

Pass counts cover the entire inventory. The last two columns count each compiler’s outright first places on the common set. Equal leaders share no outright win.

| Compiler | Speed passes | Size passes | Fastest | Smallest |
| --- | ---: | ---: | ---: | ---: |
| uc80 | 138 | 138 | 81 | 98 |
| llvm-z80 | 136 | 136 | 13 | 11 |
| z88dk-80cc | 127 | 127 | 4 | 0 |
| z88dk-zsdcc | 127 | 127 | 0 | 0 |
| sdcc | 134 | 134 | 11 | 3 |
| z88dk-sccz80 | 138 | 138 | 3 | 0 |

### Head to head on the common set

| Peer | Metric | uc80 won | Tied | uc80 lost | uc80 / peer |
| --- | --- | ---: | ---: | ---: | ---: |
| llvm-z80 | image | 99 | 0 | 13 | 0.431 |
| llvm-z80 | cycles | 95 | 0 | 17 | 0.480 |
| z88dk-80cc | image | 112 | 0 | 0 | 0.135 |
| z88dk-80cc | cycles | 105 | 0 | 7 | 0.401 |
| z88dk-zsdcc | image | 112 | 0 | 0 | 0.141 |
| z88dk-zsdcc | cycles | 110 | 0 | 2 | 0.374 |
| sdcc | image | 105 | 0 | 7 | 0.401 |
| sdcc | cycles | 96 | 0 | 16 | 0.400 |
| z88dk-sccz80 | image | 112 | 0 | 0 | 0.134 |
| z88dk-sccz80 | cycles | 105 | 0 | 7 | 0.352 |

## Where a peer matched or beat uc80

Each row uses the best correct peer for that metric. The ratio divides uc80’s measurement by the peer’s. The cut needed to tie divides the gap by uc80’s measurement. ‘All pass’ means the program belongs to the twelve-build common set.

### Speed

All 800 successful speed builds reproduced their exact output and cycle counts under profiling. Indexed columns count cycles spent on memory operands through IX or IY with displacement. Math VM counts cycles inside uc80’s math interpreter, excluding external callees. The two categories overlap. Neither is an estimate of savings.

| Program | All pass | uc80 | Best peer | Peer | Ratio | Cut needed | Indexed uc80 | Indexed peer | Math VM |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [c_exp](builds.md#c_exp) | yes | 2083413 | z88dk-sccz80 | 1043548 | 1.996 | 49.91% | 188430 | 34191 | 757971 |
| [bcd](builds.md#bcd) | yes | 544994 | llvm-z80 | 337876 | 1.613 | 38.00% | 0 | 77596 | 0 |
| [pow](builds.md#pow) | yes | 2328358 | z88dk-80cc | 1446749 | 1.609 | 37.86% | 259863 | 59572 | 944437 |
| [ffs](builds.md#ffs) | yes | 119478 | sdcc | 82279 | 1.452 | 31.13% | 77776 | 20963 | 0 |
| [ls-mode](builds.md#ls-mode) | yes | 194783 | sdcc | 136038 | 1.432 | 30.16% | 23826 | 0 | 0 |
| [c_log](builds.md#c_log) | yes | 1455534 | z88dk-sccz80 | 1024670 | 1.420 | 29.60% | 122377 | 38606 | 663908 |
| [d_lg10](builds.md#d_lg10) | yes | 874119 | z88dk-sccz80 | 616175 | 1.419 | 29.51% | 97698 | 29098 | 339046 |
| [what](builds.md#what) | yes | 79192 | llvm-z80 | 57515 | 1.377 | 27.37% | 418 | 114 | 0 |
| [basename](builds.md#basename) | yes | 6423 | sdcc | 4709 | 1.364 | 26.69% | 0 | 380 | 0 |
| [fputs](builds.md#fputs) | yes | 60745 | sdcc | 45671 | 1.330 | 24.82% | 0 | 0 | 0 |
| [bcmp](builds.md#bcmp) | yes | 87152 | sdcc | 65550 | 1.330 | 24.79% | 31236 | 24295 | 0 |
| [memcmp](builds.md#memcmp) | no | 92952 | sdcc | 73729 | 1.261 | 20.68% | 31236 | 31859 | 0 |
| [c_sin](builds.md#c_sin) | no | 1638424 | z88dk-sccz80 | 1303257 | 1.257 | 20.46% | 165971 | 38866 | 715478 |
| [c_cos](builds.md#c_cos) | no | 1638645 | z88dk-sccz80 | 1305220 | 1.255 | 20.35% | 165971 | 39024 | 715478 |
| [refer-shell](builds.md#refer-shell) | yes | 438161 | llvm-z80 | 354422 | 1.236 | 19.11% | 74100 | 121296 | 0 |
| [strtok](builds.md#strtok) | yes | 25270 | llvm-z80 | 20859 | 1.211 | 17.46% | 0 | 0 | 0 |
| [tanh](builds.md#tanh) | yes | 2173128 | z88dk-80cc | 1815857 | 1.197 | 16.44% | 199107 | 55211 | 759390 |
| [getenv](builds.md#getenv) | yes | 9047 | llvm-z80 | 7730 | 1.170 | 14.56% | 0 | 0 | 0 |
| [qsort](builds.md#qsort) | yes | 176852 | sdcc | 151460 | 1.168 | 14.36% | 77520 | 75328 | 0 |
| [icvt](builds.md#icvt) | yes | 432768 | llvm-z80 | 372777 | 1.161 | 13.86% | 58938 | 41225 | 0 |
| [cat](builds.md#cat) | yes | 129223 | llvm-z80 | 111500 | 1.159 | 13.72% | 0 | 11514 | 0 |
| [uucp](builds.md#uucp) | no | 42947 | llvm-z80 | 37143 | 1.156 | 13.51% | 1748 | 38 | 0 |
| [s_cat](builds.md#s_cat) | yes | 90365 | llvm-z80 | 79538 | 1.136 | 11.98% | 14326 | 1178 | 0 |
| [mktemp](builds.md#mktemp) | yes | 12827 | llvm-z80 | 11291 | 1.136 | 11.97% | 0 | 38 | 0 |
| [asin](builds.md#asin) | yes | 1371432 | z88dk-80cc | 1209971 | 1.133 | 11.77% | 118726 | 42005 | 374353 |
| [uudecode](builds.md#uudecode) | no | 72513 | llvm-z80 | 64120 | 1.131 | 11.57% | 7809 | 12369 | 0 |
| [tr](builds.md#tr) | yes | 340043 | llvm-z80 | 300770 | 1.131 | 11.55% | 152 | 7106 | 0 |
| [memccpy](builds.md#memccpy) | yes | 55262 | sdcc | 49348 | 1.120 | 10.70% | 10260 | 7068 | 0 |
| [number](builds.md#number) | yes | 103644 | llvm-z80 | 92754 | 1.117 | 10.51% | 1482 | 30850 | 0 |
| [strncat](builds.md#strncat) | no | 36906 | sdcc | 33030 | 1.117 | 10.50% | 6688 | 152 | 0 |
| [soelim](builds.md#soelim) | yes | 143706 | sdcc | 133113 | 1.080 | 7.37% | 43096 | 10165 | 0 |
| [sinh](builds.md#sinh) | yes | 1241802 | z88dk-80cc | 1170074 | 1.061 | 5.78% | 67488 | 46024 | 411712 |
| [b_char](builds.md#b_char) | yes | 81350 | sdcc | 77030 | 1.056 | 5.31% | 8892 | 8892 | 0 |
| [make-suffix](builds.md#make-suffix) | yes | 16014 | llvm-z80 | 15262 | 1.049 | 4.70% | 1254 | 38 | 0 |
| [grep](builds.md#grep) | no | 726922 | llvm-z80 | 694599 | 1.047 | 4.45% | 67735 | 257381 | 0 |
| [s_copy](builds.md#s_copy) | yes | 86314 | sdcc | 83347 | 1.036 | 3.44% | 3800 | 9500 | 0 |
| [ecvt](builds.md#ecvt) | no | 160963 | z88dk-80cc | 159047 | 1.012 | 1.19% | 10640 | 18703 | 0 |
| [swab](builds.md#swab) | yes | 111244 | sdcc | 109920 | 1.012 | 1.19% | 5016 | 2470 | 0 |
| [strcmp](builds.md#strcmp) | no | 50672 | sdcc | 50210 | 1.009 | 0.91% | 76 | 13999 | 0 |
| [gets](builds.md#gets) | yes | 88037 | llvm-z80 | 87843 | 1.002 | 0.22% | 0 | 532 | 0 |

### Size

| Program | All pass | uc80 | Best peer | Peer | Ratio | Cut needed |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| [cat](builds.md#cat) | yes | 989 | llvm-z80 | 696 | 1.421 | 29.63% |
| [split](builds.md#split) | yes | 1092 | llvm-z80 | 801 | 1.363 | 26.65% |
| [number](builds.md#number) | yes | 5653 | sdcc | 4495 | 1.258 | 20.48% |
| [what](builds.md#what) | yes | 868 | llvm-z80 | 694 | 1.251 | 20.05% |
| [rev](builds.md#rev) | yes | 946 | llvm-z80 | 809 | 1.169 | 14.48% |
| [qsort](builds.md#qsort) | yes | 1291 | llvm-z80 | 1119 | 1.154 | 13.32% |
| [basename](builds.md#basename) | yes | 418 | sdcc | 364 | 1.148 | 12.92% |
| [getenv](builds.md#getenv) | yes | 366 | llvm-z80 | 321 | 1.140 | 12.30% |
| [fold](builds.md#fold) | yes | 946 | llvm-z80 | 857 | 1.104 | 9.41% |
| [bcd](builds.md#bcd) | yes | 939 | llvm-z80 | 864 | 1.087 | 7.99% |
| [printenv](builds.md#printenv) | yes | 415 | llvm-z80 | 386 | 1.075 | 6.99% |
| [puts](builds.md#puts) | yes | 221 | llvm-z80 | 214 | 1.033 | 3.17% |
| [strtok](builds.md#strtok) | yes | 333 | llvm-z80 | 327 | 1.018 | 1.80% |
| [ls-mode](builds.md#ls-mode) | yes | 313 | sdcc | 311 | 1.006 | 0.64% |
| [sort-lines](builds.md#sort-lines) | no | 1866 | llvm-z80 | 1860 | 1.003 | 0.32% |

## Unscored builds

**68** builds received no timing. BUILD 8, BUILD-TIMEOUT 4, TIMEOUT 3, WRONG 53.

| Program | Compiler, preset and outcome |
| --- | --- |
| [apply](builds.md#apply) | z88dk-80cc (size) WRONG |
| [atof](builds.md#atof) | z88dk-zsdcc (both) WRONG |
| [awk-fields](builds.md#awk-fields) | z88dk-80cc (both) WRONG, z88dk-zsdcc (both) WRONG, z88dk-sccz80 (both) WRONG |
| [c_cos](builds.md#c_cos) | llvm-z80 (both) WRONG, sdcc (both) WRONG |
| [c_div](builds.md#c_div) | z88dk-zsdcc (both) WRONG |
| [c_sin](builds.md#c_sin) | llvm-z80 (both) WRONG, sdcc (both) WRONG |
| [cb](builds.md#cb) | z88dk-zsdcc (both) BUILD-TIMEOUT, sdcc (both) BUILD-TIMEOUT |
| [col](builds.md#col) | z88dk-zsdcc (speed) BUILD |
| [ecvt](builds.md#ecvt) | z88dk-zsdcc (both) WRONG |
| [exp](builds.md#exp) | uc80 (both) WRONG, llvm-z80 (both) WRONG, z88dk-zsdcc (both) WRONG, sdcc (both) WRONG |
| [fgrep](builds.md#fgrep) | z88dk-80cc (both) WRONG |
| [floor](builds.md#floor) | z88dk-80cc (size) TIMEOUT, z88dk-zsdcc (both) WRONG |
| [grep](builds.md#grep) | z88dk-80cc (both) WRONG, z88dk-zsdcc (size) BUILD |
| [l3](builds.md#l3) | z88dk-80cc (both) WRONG |
| [log](builds.md#log) | z88dk-zsdcc (both) WRONG |
| [look](builds.md#look) | z88dk-80cc (size) TIMEOUT, z88dk-80cc (speed) WRONG, z88dk-zsdcc (speed) BUILD |
| [memcmp](builds.md#memcmp) | z88dk-80cc (both) WRONG |
| [ptx](builds.md#ptx) | z88dk-80cc (both) WRONG |
| [sort-lines](builds.md#sort-lines) | z88dk-80cc (both) BUILD |
| [sqrt](builds.md#sqrt) | z88dk-zsdcc (both) WRONG |
| [strcmp](builds.md#strcmp) | z88dk-80cc (both) WRONG |
| [strncat](builds.md#strncat) | z88dk-80cc (both) WRONG |
| [strncmp](builds.md#strncmp) | z88dk-80cc (speed) WRONG |
| [strncpy](builds.md#strncpy) | z88dk-zsdcc (size) BUILD |
| [tan](builds.md#tan) | z88dk-zsdcc (both) WRONG |
| [uucp](builds.md#uucp) | z88dk-80cc (speed) TIMEOUT |
| [uudecode](builds.md#uudecode) | sdcc (both) BUILD |

## All image results

Failures show the recorded outcome in place of a score.

| Program | uc80 | llvm-z80 | z88dk-80cc | z88dk-zsdcc | sdcc | z88dk-sccz80 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [abs](builds.md#abs) | 289 | 3118 | 6570 | 6560 | 3083 | 6589 |
| [apply](builds.md#apply) | 1153 | 4068 | WRONG | 7375 | 4028 | 7566 |
| [asin](builds.md#asin) | 3738 | 11000 | 10356 | 8293 | 8293 | 10315 |
| [atan](builds.md#atan) | 2652 | 7159 | 9624 | 8537 | 7965 | 9395 |
| [atof](builds.md#atof) | 3406 | 7072 | 9752 | WRONG | 7884 | 9622 |
| [atoi](builds.md#atoi) | 410 | 3196 | 6751 | 6712 | 3171 | 6763 |
| [atol](builds.md#atol) | 2332 | 3534 | 7019 | 6922 | 3617 | 6875 |
| [awk-fields](builds.md#awk-fields) | 5975 | 7437 | WRONG | WRONG | 7850 | WRONG |
| [b_char](builds.md#b_char) | 253 | 389 | 5968 | 5921 | 291 | 6037 |
| [backgammon](builds.md#backgammon) | 2401 | 4031 | 7847 | 7714 | 3881 | 7909 |
| [basename](builds.md#basename) | 418 | 392 | 6074 | 6042 | 364 | 6149 |
| [bcd](builds.md#bcd) | 939 | 864 | 6714 | 6589 | 921 | 6837 |
| [bcmp](builds.md#bcmp) | 430 | 3334 | 6718 | 6703 | 3232 | 6761 |
| [bzero](builds.md#bzero) | 237 | 330 | 5999 | 5979 | 335 | 6010 |
| [c_cos](builds.md#c_cos) | 4938 | WRONG | 11797 | 8453 | WRONG | 11790 |
| [c_div](builds.md#c_div) | 3042 | 6866 | 9286 | WRONG | 7706 | 9127 |
| [c_exp](builds.md#c_exp) | 4062 | 10065 | 11640 | 8266 | 8962 | 11559 |
| [c_log](builds.md#c_log) | 4468 | 11036 | 11492 | 8571 | 9426 | 11401 |
| [c_sin](builds.md#c_sin) | 4934 | WRONG | 11770 | 8423 | WRONG | 11786 |
| [c_sqrt](builds.md#c_sqrt) | 3039 | 10561 | 10197 | 8245 | 8031 | 10001 |
| [cabs](builds.md#cabs) | 2726 | 10277 | 9852 | 7823 | 7631 | 9771 |
| [cal](builds.md#cal) | 3095 | 4574 | 8646 | 8453 | 4682 | 8655 |
| [cat](builds.md#cat) | 989 | 696 | 7071 | 7035 | 3878 | 7132 |
| [cb](builds.md#cb) | 2747 | 5681 | 9813 | BUILD-TIMEOUT | BUILD-TIMEOUT | 9772 |
| [checkeq](builds.md#checkeq) | 1703 | 4764 | 8392 | 8357 | 4828 | 8370 |
| [chmod](builds.md#chmod) | 1259 | 3988 | 7823 | 7641 | 4029 | 7825 |
| [cmp](builds.md#cmp) | 3514 | 4758 | 8715 | 8606 | 4867 | 8590 |
| [col](builds.md#col) | 2398 | 5354 | 8719 | 8565 | 5530 | 8835 |
| [colcrt](builds.md#colcrt) | 1483 | 4433 | 7953 | 7698 | 4391 | 8057 |
| [colrm](builds.md#colrm) | 735 | 837 | 6576 | 6449 | 815 | 6650 |
| [comm](builds.md#comm) | 1225 | 4096 | 7603 | 7565 | 4212 | 7597 |
| [cribbage](builds.md#cribbage) | 1095 | 3865 | 7695 | 7500 | 4089 | 7719 |
| [d_abs](builds.md#d_abs) | 1331 | 4643 | 7492 | 7207 | 5057 | 7536 |
| [d_cnjg](builds.md#d_cnjg) | 1323 | 4293 | 7456 | 7343 | 5182 | 7486 |
| [d_int](builds.md#d_int) | 1166 | 4289 | 7312 | 7234 | 5036 | 7366 |
| [d_lg10](builds.md#d_lg10) | 2892 | 8488 | 9658 | 7707 | 7638 | 9712 |
| [d_mod](builds.md#d_mod) | 2165 | 5947 | 8509 | 7714 | 6940 | 8430 |
| [d_nint](builds.md#d_nint) | 1889 | 5487 | 7944 | 7556 | 6037 | 7964 |
| [d_prod](builds.md#d_prod) | 1198 | 4298 | 7346 | 7229 | 5097 | 7374 |
| [dd](builds.md#dd) | 2526 | 3849 | 7156 | 7029 | 3725 | 7172 |
| [echo](builds.md#echo) | 354 | 416 | 6076 | 6025 | 368 | 6055 |
| [ecvt](builds.md#ecvt) | 4291 | 7154 | 9160 | WRONG | 7785 | 9032 |
| [exp](builds.md#exp) | WRONG | WRONG | 9273 | WRONG | WRONG | 9205 |
| [expand](builds.md#expand) | 1199 | 1225 | 6912 | 6798 | 1216 | 8556 |
| [factor](builds.md#factor) | 1072 | 3720 | 7184 | 7276 | 3851 | 7121 |
| [ffs](builds.md#ffs) | 441 | 3255 | 6659 | 6629 | 3130 | 6685 |
| [fgets](builds.md#fgets) | 466 | 521 | 6247 | 6166 | 535 | 6177 |
| [fgrep](builds.md#fgrep) | 4744 | 6550 | WRONG | 10281 | 6624 | 10214 |
| [floor](builds.md#floor) | 3255 | 5753 | TIMEOUT | WRONG | 6208 | 8370 |
| [fold](builds.md#fold) | 946 | 857 | 6691 | 6708 | 988 | 8396 |
| [fortune](builds.md#fortune) | 2355 | 2828 | 8077 | 7433 | 3107 | 9681 |
| [fputs](builds.md#fputs) | 227 | 249 | 6062 | 6043 | 429 | 6063 |
| [getenv](builds.md#getenv) | 366 | 321 | 6069 | 6008 | 339 | 6056 |
| [getopt](builds.md#getopt) | 752 | 3572 | 6799 | 6830 | 3594 | 6838 |
| [gets](builds.md#gets) | 418 | 487 | 6193 | 6127 | 502 | 6137 |
| [grep](builds.md#grep) | 5684 | 6887 | WRONG | BUILD | 7630 | 11624 |
| [hangman](builds.md#hangman) | 6146 | 6499 | 13646 | 11391 | 8240 | 13700 |
| [head](builds.md#head) | 869 | 3683 | 7126 | 6982 | 3757 | 7127 |
| [hypot](builds.md#hypot) | 2535 | 10280 | 9850 | 7809 | 7623 | 9794 |
| [i_dim](builds.md#i_dim) | 2226 | 3369 | 6811 | 6758 | 3270 | 6697 |
| [i_indx](builds.md#i_indx) | 529 | 3331 | 6857 | 6811 | 3338 | 6910 |
| [i_mod](builds.md#i_mod) | 2326 | 3571 | 6753 | 6797 | 3492 | 6699 |
| [i_sign](builds.md#i_sign) | 2225 | 3345 | 6761 | 6746 | 3258 | 6689 |
| [icvt](builds.md#icvt) | 633 | 966 | 6549 | 6485 | 1119 | 6474 |
| [index](builds.md#index) | 340 | 3218 | 6665 | 6666 | 3197 | 6746 |
| [inet_addr](builds.md#inet_addr) | 1139 | 4074 | 7752 | 7625 | 4222 | 7788 |
| [inet_lnaof](builds.md#inet_lnaof) | 355 | 3219 | 6708 | 6657 | 3161 | 6779 |
| [inet_makeaddr](builds.md#inet_makeaddr) | 429 | 3518 | 6772 | 6728 | 3236 | 6831 |
| [inet_netof](builds.md#inet_netof) | 363 | 3418 | 6726 | 6665 | 3169 | 6792 |
| [inet_network](builds.md#inet_network) | 962 | 4016 | 7589 | 7616 | 4204 | 7613 |
| [inet_ntoa](builds.md#inet_ntoa) | 1694 | 3235 | 6769 | 6766 | 3243 | 6810 |
| [j0](builds.md#j0) | 5200 | 13923 | 13558 | 9814 | 11041 | 13168 |
| [j1](builds.md#j1) | 5306 | 14063 | 13741 | 10040 | 11152 | 13329 |
| [join](builds.md#join) | 3968 | 5414 | 9654 | 9428 | 6198 | 9619 |
| [l3](builds.md#l3) | 258 | 436 | WRONG | 5931 | 382 | 6141 |
| [log](builds.md#log) | 3090 | 6827 | 9161 | WRONG | 7513 | 9117 |
| [look](builds.md#look) | 1463 | 1490 | TIMEOUT | 7818 | 4521 | 7872 |
| [ls-mode](builds.md#ls-mode) | 313 | 362 | 6010 | 5971 | 311 | 6006 |
| [make-suffix](builds.md#make-suffix) | 388 | 416 | 6125 | 6086 | 494 | 6207 |
| [memccpy](builds.md#memccpy) | 335 | 423 | 6043 | 6021 | 381 | 6045 |
| [memchr](builds.md#memchr) | 393 | 3334 | 6703 | 6688 | 3234 | 6758 |
| [memcmp](builds.md#memcmp) | 442 | 3381 | WRONG | 6705 | 3233 | 6792 |
| [memcpy](builds.md#memcpy) | 306 | 374 | 6024 | 6005 | 352 | 6041 |
| [memset](builds.md#memset) | 263 | 306 | 6012 | 5987 | 350 | 6021 |
| [mktemp](builds.md#mktemp) | 337 | 404 | 6130 | 6034 | 469 | 6029 |
| [number](builds.md#number) | 5653 | 4539 | 9044 | 8994 | 4495 | 9015 |
| [od](builds.md#od) | 2443 | 5716 | 9332 | 8928 | 5970 | 9082 |
| [pow](builds.md#pow) | 3423 | 10440 | 10733 | 8289 | 9049 | 10659 |
| [pow_di](builds.md#pow_di) | 1730 | 5437 | 8184 | 7505 | 5983 | 8175 |
| [pow_ii](builds.md#pow_ii) | 2356 | 3539 | 6927 | 6916 | 3606 | 6921 |
| [pow_zi](builds.md#pow_zi) | 2104 | 5598 | 8133 | 7937 | 6638 | 8139 |
| [printenv](builds.md#printenv) | 415 | 386 | 6540 | 6509 | 3351 | 6563 |
| [ptx](builds.md#ptx) | 782 | 3407 | WRONG | 6858 | 3449 | 7093 |
| [puts](builds.md#puts) | 221 | 214 | 6041 | 6030 | 419 | 6052 |
| [qsort](builds.md#qsort) | 1291 | 1119 | 6975 | 6718 | 1191 | 6958 |
| [quiz](builds.md#quiz) | 842 | 3785 | 7256 | 7241 | 3668 | 7373 |
| [rand](builds.md#rand) | 370 | 3298 | 6702 | 6690 | 3358 | 6740 |
| [rdwr](builds.md#rdwr) | 523 | 627 | 6305 | 6238 | 638 | 6237 |
| [refer-shell](builds.md#refer-shell) | 430 | 493 | 6178 | 6048 | 487 | 6192 |
| [rev](builds.md#rev) | 946 | 809 | 7002 | 6953 | 3780 | 6960 |
| [rindex](builds.md#rindex) | 348 | 3241 | 6668 | 6666 | 3196 | 6749 |
| [s_cat](builds.md#s_cat) | 550 | 606 | 6299 | 6232 | 603 | 6237 |
| [s_cmp](builds.md#s_cmp) | 500 | 3360 | 6927 | 6758 | 3245 | 6961 |
| [s_copy](builds.md#s_copy) | 341 | 383 | 6108 | 6001 | 347 | 6154 |
| [sh-glob](builds.md#sh-glob) | 772 | 3534 | 7114 | 7021 | 3491 | 7172 |
| [sin](builds.md#sin) | 4306 | 7084 | 9673 | 8480 | 7760 | 9606 |
| [sinh](builds.md#sinh) | 3844 | 11605 | 10847 | 8435 | 8521 | 10746 |
| [soelim](builds.md#soelim) | 1286 | 3773 | 7226 | 7079 | 3831 | 7286 |
| [sort-lines](builds.md#sort-lines) | 1866 | 1860 | BUILD | 7629 | 2225 | 7975 |
| [spell](builds.md#spell) | 533 | 3385 | 6896 | 6839 | 3295 | 6884 |
| [split](builds.md#split) | 1092 | 801 | 6783 | 6554 | 994 | 8298 |
| [sqrt](builds.md#sqrt) | 3026 | 6931 | 9232 | WRONG | 7538 | 9099 |
| [strcat](builds.md#strcat) | 296 | 358 | 6005 | 6008 | 340 | 6056 |
| [strcmp](builds.md#strcmp) | 412 | 3295 | WRONG | 6657 | 3166 | 6752 |
| [strcpy](builds.md#strcpy) | 285 | 339 | 5998 | 5985 | 334 | 6023 |
| [strcspn](builds.md#strcspn) | 388 | 3170 | 6733 | 6691 | 3224 | 6779 |
| [strlen](builds.md#strlen) | 329 | 3131 | 6635 | 6612 | 3142 | 6682 |
| [strncat](builds.md#strncat) | 335 | 423 | WRONG | 6025 | 369 | 6099 |
| [strncmp](builds.md#strncmp) | 463 | 3409 | 6756 | 6743 | 3279 | 6791 |
| [strncpy](builds.md#strncpy) | 357 | 442 | 6111 | BUILD | 444 | 6119 |
| [strpbrk](builds.md#strpbrk) | 372 | 3235 | 6736 | 6699 | 3232 | 6762 |
| [strspn](builds.md#strspn) | 397 | 3177 | 6739 | 6700 | 3233 | 6801 |
| [strtok](builds.md#strtok) | 333 | 327 | 6050 | 6159 | 504 | 6061 |
| [sum](builds.md#sum) | 3359 | 4330 | 8305 | 8359 | 4506 | 8368 |
| [swab](builds.md#swab) | 312 | 456 | 5981 | 5936 | 368 | 5974 |
| [tan](builds.md#tan) | 4187 | 6960 | 9686 | WRONG | 7656 | 9504 |
| [tanh](builds.md#tanh) | 3904 | 10843 | 10449 | 7961 | 8571 | 10446 |
| [timezone](builds.md#timezone) | 2053 | 3509 | 7317 | 7293 | 3530 | 7313 |
| [tr](builds.md#tr) | 1565 | 1591 | 7519 | 7375 | 1808 | 7804 |
| [tsort](builds.md#tsort) | 1556 | 4570 | 8024 | 7800 | 4558 | 8149 |
| [unexpand](builds.md#unexpand) | 1086 | 3829 | 7317 | 7297 | 4077 | 7360 |
| [uniq](builds.md#uniq) | 2528 | 3919 | 7975 | 7787 | 3971 | 7929 |
| [units-hash](builds.md#units-hash) | 549 | 3348 | 6832 | 6803 | 3371 | 6899 |
| [uucp](builds.md#uucp) | 659 | 701 | 6341 | 6347 | 699 | 6606 |
| [uudecode](builds.md#uudecode) | 713 | 715 | 6573 | 6439 | BUILD | 8128 |
| [uuencode](builds.md#uuencode) | 2868 | 4457 | 8187 | 8092 | 4442 | 8288 |
| [wc](builds.md#wc) | 3302 | 4455 | 8353 | 8325 | 4471 | 8234 |
| [what](builds.md#what) | 868 | 694 | 7151 | 7038 | 3748 | 7125 |
| [wump](builds.md#wump) | 768 | 3419 | 6897 | 6816 | 3410 | 6875 |

## All cycles results

Failures show the recorded outcome in place of a score.

| Program | uc80 | llvm-z80 | z88dk-80cc | z88dk-zsdcc | sdcc | z88dk-sccz80 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [abs](builds.md#abs) | 14593 | 58503 | 53645 | 55289 | 57180 | 68016 |
| [apply](builds.md#apply) | 40402 | 46060 | 84652 | 88007 | 46336 | 100922 |
| [asin](builds.md#asin) | 1371432 | 4406218 | 1209971 | 2945603 | 5234586 | 1219263 |
| [atan](builds.md#atan) | 688675 | 2456535 | 905573 | 2091177 | 4587745 | 920851 |
| [atof](builds.md#atof) | 134321 | 484799 | 244278 | WRONG | 877082 | 250850 |
| [atoi](builds.md#atoi) | 7269 | 42236 | 44287 | 40896 | 42218 | 48037 |
| [atol](builds.md#atol) | 43810 | 129916 | 110997 | 113226 | 180007 | 86267 |
| [awk-fields](builds.md#awk-fields) | 1471675 | 2063095 | WRONG | WRONG | 2138535 | WRONG |
| [b_char](builds.md#b_char) | 81350 | 79588 | 226306 | 199362 | 77030 | 294403 |
| [backgammon](builds.md#backgammon) | 323157 | 770258 | 802529 | 778979 | 766260 | 830055 |
| [basename](builds.md#basename) | 6423 | 7876 | 26931 | 24934 | 4709 | 30533 |
| [bcd](builds.md#bcd) | 544994 | 337876 | 1092873 | 974465 | 518158 | 1518055 |
| [bcmp](builds.md#bcmp) | 87152 | 101754 | 138769 | 79644 | 65550 | 168161 |
| [bzero](builds.md#bzero) | 19600 | 21651 | 86792 | 77792 | 23794 | 84520 |
| [c_cos](builds.md#c_cos) | 1638645 | WRONG | 1309101 | 3410226 | WRONG | 1305220 |
| [c_div](builds.md#c_div) | 257558 | 1002559 | 485875 | WRONG | 1729564 | 493859 |
| [c_exp](builds.md#c_exp) | 2083413 | 5056606 | 1052499 | 2714374 | 5425608 | 1043548 |
| [c_log](builds.md#c_log) | 1455534 | 3783593 | 1031791 | 2290914 | 4121707 | 1024670 |
| [c_sin](builds.md#c_sin) | 1638424 | WRONG | 1307138 | 3408076 | WRONG | 1303257 |
| [c_sqrt](builds.md#c_sqrt) | 383860 | 2099827 | 773115 | 1483973 | 2708977 | 740943 |
| [cabs](builds.md#cabs) | 465687 | 2727466 | 942095 | 1845281 | 3413028 | 955107 |
| [cal](builds.md#cal) | 132446 | 142531 | 275367 | 255351 | 209273 | 289106 |
| [cat](builds.md#cat) | 129223 | 111500 | 333739 | 344740 | 152535 | 359172 |
| [cb](builds.md#cb) | 136721 | 163952 | 319700 | BUILD-TIMEOUT | BUILD-TIMEOUT | 333753 |
| [checkeq](builds.md#checkeq) | 184401 | 632901 | 699206 | 677396 | 616783 | 733963 |
| [chmod](builds.md#chmod) | 40978 | 167078 | 130607 | 120962 | 165758 | 138290 |
| [cmp](builds.md#cmp) | 140290 | 175905 | 238109 | 258578 | 234414 | 287797 |
| [col](builds.md#col) | 260233 | 271149 | 478138 | BUILD | 559456 | 749203 |
| [colcrt](builds.md#colcrt) | 511343 | 1175762 | 2710030 | 1282228 | 1247122 | 4379031 |
| [colrm](builds.md#colrm) | 86835 | 87165 | 247998 | 250036 | 121483 | 297774 |
| [comm](builds.md#comm) | 72496 | 168677 | 245899 | 234177 | 185821 | 264600 |
| [cribbage](builds.md#cribbage) | 341624 | 462505 | 696947 | 460002 | 577626 | 763616 |
| [d_abs](builds.md#d_abs) | 122036 | 1010712 | 455816 | 633149 | 1392728 | 431595 |
| [d_cnjg](builds.md#d_cnjg) | 76238 | 336084 | 252447 | 349019 | 739580 | 247590 |
| [d_int](builds.md#d_int) | 160481 | 996721 | 488038 | 645971 | 1424304 | 467282 |
| [d_lg10](builds.md#d_lg10) | 874119 | 2233601 | 633931 | 1415908 | 2467946 | 616175 |
| [d_mod](builds.md#d_mod) | 282190 | 1273729 | 628259 | 964922 | 2125617 | 596158 |
| [d_nint](builds.md#d_nint) | 178997 | 1121250 | 542570 | 724762 | 1652612 | 516551 |
| [d_prod](builds.md#d_prod) | 137353 | 1192314 | 513592 | 785193 | 1707709 | 488616 |
| [dd](builds.md#dd) | 58072 | 281763 | 155308 | 146351 | 273574 | 147498 |
| [echo](builds.md#echo) | 8249 | 10063 | 43850 | 43572 | 9402 | 47719 |
| [ecvt](builds.md#ecvt) | 160963 | 248859 | 159047 | WRONG | 580928 | 162914 |
| [exp](builds.md#exp) | WRONG | WRONG | 886438 | WRONG | WRONG | 862497 |
| [expand](builds.md#expand) | 149017 | 162976 | 401890 | 345866 | 212604 | 475874 |
| [factor](builds.md#factor) | 114305 | 225700 | 254468 | 267318 | 283240 | 270539 |
| [ffs](builds.md#ffs) | 119478 | 359231 | 183118 | 136979 | 82279 | 289243 |
| [fgets](builds.md#fgets) | 118728 | 121362 | 286458 | 268035 | 145161 | 296563 |
| [fgrep](builds.md#fgrep) | 521822 | 1014960 | WRONG | 886783 | 759646 | 1218298 |
| [floor](builds.md#floor) | 107456 | 626425 | 310170 | WRONG | 969694 | 319783 |
| [fold](builds.md#fold) | 137153 | 144484 | 546250 | 420296 | 213030 | 583081 |
| [fortune](builds.md#fortune) | 265784 | 341368 | 382787 | 429837 | 695772 | 475155 |
| [fputs](builds.md#fputs) | 60745 | 45963 | 175407 | 157186 | 45671 | 172955 |
| [getenv](builds.md#getenv) | 9047 | 7730 | 41313 | 38107 | 8132 | 44351 |
| [getopt](builds.md#getopt) | 10696 | 11592 | 42335 | 41841 | 10796 | 43872 |
| [gets](builds.md#gets) | 88037 | 87843 | 243947 | 233345 | 119408 | 247665 |
| [grep](builds.md#grep) | 726922 | 694599 | WRONG | 1312495 | 1066147 | 1400634 |
| [hangman](builds.md#hangman) | 340444 | 528833 | 807541 | 742136 | 550608 | 829869 |
| [head](builds.md#head) | 31829 | 53498 | 102385 | 95708 | 64395 | 110582 |
| [hypot](builds.md#hypot) | 425596 | 2593337 | 876904 | 1781107 | 3252375 | 888888 |
| [i_dim](builds.md#i_dim) | 291721 | 756747 | 380744 | 371527 | 759311 | 384125 |
| [i_indx](builds.md#i_indx) | 98979 | 336176 | 265549 | 236986 | 335366 | 351478 |
| [i_mod](builds.md#i_mod) | 287149 | 656254 | 373801 | 378323 | 743955 | 381571 |
| [i_sign](builds.md#i_sign) | 438201 | 1207733 | 569809 | 566917 | 1206987 | 581517 |
| [icvt](builds.md#icvt) | 432768 | 372777 | 839651 | 838810 | 2236393 | 904520 |
| [index](builds.md#index) | 21599 | 47835 | 60368 | 65634 | 63838 | 114011 |
| [inet_addr](builds.md#inet_addr) | 43773 | 308636 | 187674 | 187304 | 341716 | 192357 |
| [inet_lnaof](builds.md#inet_lnaof) | 14287 | 195521 | 110602 | 109435 | 197880 | 113413 |
| [inet_makeaddr](builds.md#inet_makeaddr) | 17778 | 253662 | 135744 | 134429 | 256754 | 138807 |
| [inet_netof](builds.md#inet_netof) | 13727 | 178455 | 103990 | 102707 | 180884 | 106607 |
| [inet_network](builds.md#inet_network) | 48499 | 319961 | 196437 | 199952 | 358816 | 210062 |
| [inet_ntoa](builds.md#inet_ntoa) | 70407 | 336394 | 190705 | 190439 | 338701 | 193248 |
| [j0](builds.md#j0) | 833635 | 3206547 | 1267613 | 3136140 | 6703454 | 1267525 |
| [j1](builds.md#j1) | 857647 | 3312504 | 1288888 | 3243066 | 6861723 | 1292955 |
| [join](builds.md#join) | 235252 | 236870 | 357288 | 336856 | 302798 | 441877 |
| [l3](builds.md#l3) | 29998 | 30663 | WRONG | 128082 | 72153 | 156208 |
| [log](builds.md#log) | 613457 | 2108897 | 853270 | WRONG | 3761825 | 848288 |
| [look](builds.md#look) | 88302 | 111116 | WRONG | BUILD | 106641 | 192317 |
| [ls-mode](builds.md#ls-mode) | 194783 | 269545 | 459308 | 441168 | 136038 | 560407 |
| [make-suffix](builds.md#make-suffix) | 16014 | 15262 | 47696 | 44206 | 17478 | 58843 |
| [memccpy](builds.md#memccpy) | 55262 | 62168 | 141051 | 133100 | 49348 | 155290 |
| [memchr](builds.md#memchr) | 61249 | 120210 | 79858 | 62074 | 72228 | 128461 |
| [memcmp](builds.md#memcmp) | 92952 | 178963 | WRONG | 81506 | 73729 | 175183 |
| [memcpy](builds.md#memcpy) | 35190 | 44400 | 131737 | 129922 | 43730 | 157614 |
| [memset](builds.md#memset) | 35218 | 37414 | 140014 | 128418 | 42398 | 156046 |
| [mktemp](builds.md#mktemp) | 12827 | 11291 | 44369 | 44141 | 17992 | 46704 |
| [number](builds.md#number) | 103644 | 92754 | 238756 | 218737 | 100248 | 250499 |
| [od](builds.md#od) | 664964 | 714820 | 1417823 | 1405645 | 3394949 | 1457627 |
| [pow](builds.md#pow) | 2328358 | 5807711 | 1446749 | 3538740 | 6161570 | 1451296 |
| [pow_di](builds.md#pow_di) | 359053 | 1866885 | 802903 | 1402521 | 2894171 | 823141 |
| [pow_ii](builds.md#pow_ii) | 395293 | 1055425 | 571212 | 579299 | 1195776 | 598600 |
| [pow_zi](builds.md#pow_zi) | 217094 | 1148112 | 426879 | 947753 | 2048813 | 425492 |
| [printenv](builds.md#printenv) | 5315 | 5661 | 29793 | 28336 | 9229 | 33970 |
| [ptx](builds.md#ptx) | 38856 | 328687 | WRONG | 189244 | 340024 | 207719 |
| [puts](builds.md#puts) | 33759 | 39162 | 172538 | 154417 | 38600 | 168521 |
| [qsort](builds.md#qsort) | 176852 | 154767 | 258504 | 219256 | 151460 | 331994 |
| [quiz](builds.md#quiz) | 88398 | 221527 | 196520 | 174544 | 181320 | 205306 |
| [rand](builds.md#rand) | 2665 | 46641 | 434741 | 444519 | 493489 | 466590 |
| [rdwr](builds.md#rdwr) | 136115 | 137064 | 330296 | 331725 | 190284 | 354102 |
| [refer-shell](builds.md#refer-shell) | 438161 | 354422 | 627966 | 421552 | 490932 | 885175 |
| [rev](builds.md#rev) | 240078 | 301168 | 759123 | 624390 | 337809 | 793120 |
| [rindex](builds.md#rindex) | 38749 | 76344 | 83858 | 91164 | 88618 | 187983 |
| [s_cat](builds.md#s_cat) | 90365 | 79538 | 222150 | 182672 | 85992 | 245085 |
| [s_cmp](builds.md#s_cmp) | 32655 | 203889 | 148800 | 127878 | 191120 | 160679 |
| [s_copy](builds.md#s_copy) | 86314 | 88646 | 265358 | 219651 | 83347 | 294807 |
| [sh-glob](builds.md#sh-glob) | 129773 | 339474 | 239161 | 250613 | 321642 | 304176 |
| [sin](builds.md#sin) | 681895 | 2435146 | 872228 | 1986046 | 4277082 | 886549 |
| [sinh](builds.md#sinh) | 1241802 | 4152763 | 1170074 | 2457917 | 5372371 | 1176337 |
| [soelim](builds.md#soelim) | 143706 | 141217 | 314906 | 299562 | 133113 | 343690 |
| [sort-lines](builds.md#sort-lines) | 403488 | 512473 | BUILD | 892755 | 574544 | 1141123 |
| [spell](builds.md#spell) | 32232 | 142978 | 124885 | 109209 | 144876 | 128576 |
| [split](builds.md#split) | 42084 | 42619 | 128699 | 127852 | 61361 | 140489 |
| [sqrt](builds.md#sqrt) | 672491 | 2494301 | 1097726 | WRONG | 4713837 | 947832 |
| [strcat](builds.md#strcat) | 41776 | 45157 | 134087 | 134040 | 45302 | 161850 |
| [strcmp](builds.md#strcmp) | 50672 | 115671 | WRONG | 59347 | 50210 | 180833 |
| [strcpy](builds.md#strcpy) | 38104 | 39457 | 123171 | 122736 | 41294 | 149046 |
| [strcspn](builds.md#strcspn) | 121639 | 142146 | 241039 | 212995 | 231669 | 523051 |
| [strlen](builds.md#strlen) | 25616 | 59498 | 59275 | 59621 | 56041 | 117637 |
| [strncat](builds.md#strncat) | 36906 | 44964 | WRONG | 96622 | 33030 | 120506 |
| [strncmp](builds.md#strncmp) | 97372 | 151363 | WRONG | 143266 | 129649 | 212553 |
| [strncpy](builds.md#strncpy) | 56196 | 58599 | 157847 | 159428 | 71042 | 197582 |
| [strpbrk](builds.md#strpbrk) | 98449 | 122761 | 231228 | 140394 | 131548 | 505561 |
| [strspn](builds.md#strspn) | 151614 | 170806 | 308489 | 271745 | 287669 | 730586 |
| [strtok](builds.md#strtok) | 25270 | 20859 | 59795 | 63171 | 22186 | 64747 |
| [sum](builds.md#sum) | 343807 | 655349 | 620230 | 537999 | 487639 | 805845 |
| [swab](builds.md#swab) | 111244 | 118551 | 200332 | 168892 | 109920 | 237259 |
| [tan](builds.md#tan) | 689970 | 2441586 | 906492 | WRONG | 4314219 | 894118 |
| [tanh](builds.md#tanh) | 2173128 | 5634454 | 1815857 | 3452770 | 6160754 | 1820509 |
| [timezone](builds.md#timezone) | 69540 | 139165 | 161757 | 167510 | 163881 | 170568 |
| [tr](builds.md#tr) | 340043 | 300770 | 700379 | 703935 | 628261 | 1062351 |
| [tsort](builds.md#tsort) | 73766 | 96664 | 158461 | 142455 | 120510 | 202798 |
| [unexpand](builds.md#unexpand) | 188264 | 225539 | 368568 | 358266 | 302476 | 506930 |
| [uniq](builds.md#uniq) | 197020 | 347212 | 422056 | 382366 | 366576 | 418432 |
| [units-hash](builds.md#units-hash) | 39792 | 148291 | 113327 | 108439 | 147564 | 144175 |
| [uucp](builds.md#uucp) | 42947 | 37143 | TIMEOUT | 88390 | 37354 | 133831 |
| [uudecode](builds.md#uudecode) | 72513 | 64120 | 162665 | 146150 | BUILD | 203064 |
| [uuencode](builds.md#uuencode) | 516244 | 719539 | 1327040 | 1344840 | 769669 | 1902155 |
| [wc](builds.md#wc) | 229098 | 452458 | 379529 | 378381 | 365345 | 411747 |
| [what](builds.md#what) | 79192 | 57515 | 142969 | 152440 | 111173 | 183084 |
| [wump](builds.md#wump) | 114803 | 622570 | 504822 | 455391 | 677485 | 539034 |
