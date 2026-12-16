# Optimization gains on 111 early Unix programs

[Early Unix comparison](../early_unix.md)

The speed preset is compared on cycles and the size preset on image bytes. Each baseline is one binary per program. The current default already optimizes. `-O0` disables several passes, including peephole optimization. The comparison with 0.8.0 also includes changes to the runtime and libraries.

## How many programs benefited?

The 5% and 10% cutoffs illustrate practical gains. Counts use exact measurements before rounding. A program in the last column qualifies if either preset reached the threshold. It counts once even when both did.

| Baseline | Reduction | Cycles | Bytes | Both | Either |
| --- | --- | ---: | ---: | ---: | ---: |
| default | Any gain | 89 | 100 | 81 | 108 |
| default | ≥5% | 48 | 39 | 27 | 60 |
| default | ≥10% | 37 | 13 | 8 | 42 |
| -O0 | Any gain | 108 | 111 | 108 | 111 |
| -O0 | ≥5% | 69 | 58 | 41 | 86 |
| -O0 | ≥10% | 46 | 18 | 10 | 54 |
| 0.8.0 | Any gain | 93 | 101 | 85 | 109 |
| 0.8.0 | ≥5% | 48 | 38 | 26 | 60 |
| 0.8.0 | ≥10% | 37 | 13 | 8 | 42 |

## Where did the gains occur?

Programs reaching each threshold in either metric compared with the current default.

| Group | Programs | Any gain | ≥5% | ≥10% |
| --- | ---: | ---: | ---: | ---: |
| Commands and games | 32 | 32 | 11 | 4 |
| Extracts | 11 | 10 | 3 | 3 |
| Library drivers | 68 | 66 | 46 | 35 |

## How large were the gains?

Median and geometric mean savings give each program equal weight. The last column is a two-sided sign test under an independent 50/50 model, ignoring ties. It measures consistency of direction. These programs share code and libraries and were chosen for portability, so the p-values cannot establish the odds of a gain on an arbitrary new program.

| Baseline | Metric | Better | Tied | Worse | Median saved | Geometric mean saved | Sign test p |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| default | Cycles | 89 | 5 | 17 | 3.19% | 14.22% | 5.9e-13 |
| default | Bytes | 100 | 7 | 4 | 1.72% | 4.36% | 4.7e-25 |
| -O0 | Cycles | 108 | 0 | 3 | 8.09% | 16.32% | 1.8e-28 |
| -O0 | Bytes | 111 | 0 | 0 | 5.24% | 6.36% | 7.7e-34 |
| 0.8.0 | Cycles | 93 | 1 | 17 | 3.19% | 14.61% | 7.2e-14 |
| 0.8.0 | Bytes | 101 | 6 | 4 | 1.74% | 4.35% | 2.5e-25 |

## Current presets compared with current defaults

Positive savings mean fewer cycles or bytes. Negative values show regressions. Follow a program name for both control builds and the historical releases.

### Commands and games (32)

| Program | Default cycles | Speed cycles | Cycles saved | Default bytes | Size bytes | Bytes saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [basename](builds.md#basename) | 6,825 | 6,423 | 5.89% | 444 | 418 | 5.86% |
| [bcd](builds.md#bcd) | 549,521 | 544,994 | 0.82% | 965 | 939 | 2.69% |
| [cal](builds.md#cal) | 150,694 | 132,446 | 12.11% | 3,203 | 3,095 | 3.37% |
| [cat](builds.md#cat) | 127,850 | 129,265 | -1.11% | 2,311 | 2,302 | 0.39% |
| [checkeq](builds.md#checkeq) | 313,577 | 308,463 | 1.63% | 2,958 | 2,926 | 1.08% |
| [chmod](builds.md#chmod) | 63,826 | 62,236 | 2.49% | 2,544 | 2,489 | 2.16% |
| [cmp](builds.md#cmp) | 138,390 | 140,290 | -1.37% | 3,747 | 3,514 | 6.22% |
| [col](builds.md#col) | 262,778 | 260,275 | 0.95% | 3,769 | 3,704 | 1.72% |
| [colcrt](builds.md#colcrt) | 3,192,612 | 2,120,569 | 33.58% | 2,978 | 2,796 | 6.11% |
| [colrm](builds.md#colrm) | 85,638 | 86,835 | -1.40% | 742 | 735 | 0.94% |
| [comm](builds.md#comm) | 133,500 | 133,825 | -0.24% | 2,599 | 2,538 | 2.35% |
| [echo](builds.md#echo) | 8,609 | 8,249 | 4.18% | 357 | 354 | 0.84% |
| [expand](builds.md#expand) | 148,384 | 149,017 | -0.43% | 1,275 | 1,199 | 5.96% |
| [fold](builds.md#fold) | 136,068 | 137,153 | -0.80% | 973 | 946 | 2.77% |
| [fortune](builds.md#fortune) | 380,237 | 265,784 | 30.10% | 2,482 | 2,355 | 5.12% |
| [hangman](builds.md#hangman) | 355,793 | 340,444 | 4.31% | 6,597 | 6,146 | 6.84% |
| [head](builds.md#head) | 49,729 | 48,851 | 1.77% | 2,205 | 2,182 | 1.04% |
| [join](builds.md#join) | 242,260 | 235,252 | 2.89% | 4,197 | 3,968 | 5.46% |
| [number](builds.md#number) | 104,509 | 103,644 | 0.83% | 5,664 | 5,653 | 0.19% |
| [od](builds.md#od) | 680,130 | 665,535 | 2.15% | 4,352 | 3,756 | 13.69% |
| [printenv](builds.md#printenv) | 5,335 | 5,315 | 0.37% | 421 | 415 | 1.43% |
| [rev](builds.md#rev) | 237,905 | 240,120 | -0.93% | 2,271 | 2,259 | 0.53% |
| [soelim](builds.md#soelim) | 142,539 | 143,748 | -0.85% | 2,608 | 2,599 | 0.35% |
| [split](builds.md#split) | 42,618 | 42,084 | 1.25% | 1,120 | 1,092 | 2.50% |
| [sum](builds.md#sum) | 347,377 | 343,807 | 1.03% | 3,370 | 3,359 | 0.33% |
| [tr](builds.md#tr) | 338,810 | 340,043 | -0.36% | 1,621 | 1,565 | 3.45% |
| [tsort](builds.md#tsort) | 95,533 | 89,458 | 6.36% | 2,932 | 2,869 | 2.15% |
| [unexpand](builds.md#unexpand) | 237,287 | 217,922 | 8.16% | 2,440 | 2,399 | 1.68% |
| [uniq](builds.md#uniq) | 203,863 | 197,020 | 3.36% | 2,560 | 2,528 | 1.25% |
| [uuencode](builds.md#uuencode) | 543,346 | 516,244 | 4.99% | 2,895 | 2,868 | 0.93% |
| [wc](builds.md#wc) | 226,928 | 229,098 | -0.96% | 3,342 | 3,302 | 1.20% |
| [what](builds.md#what) | 78,057 | 79,192 | -1.45% | 880 | 868 | 1.36% |

### Extracts (11)

| Program | Default cycles | Speed cycles | Cycles saved | Default bytes | Size bytes | Bytes saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [backgammon](builds.md#backgammon) | 325,089 | 323,157 | 0.59% | 2,403 | 2,401 | 0.08% |
| [cribbage](builds.md#cribbage) | 388,442 | 377,106 | 2.92% | 2,372 | 2,344 | 1.18% |
| [dd](builds.md#dd) | 57,695 | 58,072 | -0.65% | 2,822 | 2,526 | 10.49% |
| [ls-mode](builds.md#ls-mode) | 200,546 | 194,783 | 2.87% | 318 | 313 | 1.57% |
| [make-suffix](builds.md#make-suffix) | 18,453 | 16,014 | 13.22% | 405 | 388 | 4.20% |
| [quiz](builds.md#quiz) | 105,979 | 103,552 | 2.29% | 2,128 | 2,091 | 1.74% |
| [refer-shell](builds.md#refer-shell) | 444,641 | 438,161 | 1.46% | 436 | 430 | 1.38% |
| [sh-glob](builds.md#sh-glob) | 160,919 | 166,465 | -3.45% | 2,016 | 2,021 | -0.25% |
| [spell](builds.md#spell) | 51,516 | 51,164 | 0.68% | 1,793 | 1,782 | 0.61% |
| [units-hash](builds.md#units-hash) | 59,009 | 57,600 | 2.39% | 1,810 | 1,798 | 0.66% |
| [wump](builds.md#wump) | 223,507 | 188,145 | 15.82% | 2,026 | 2,017 | 0.44% |

### Library drivers (68)

| Program | Default cycles | Speed cycles | Cycles saved | Default bytes | Size bytes | Bytes saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [abs](builds.md#abs) | 20,127 | 20,119 | 0.04% | 1,538 | 1,538 | 0.00% |
| [asin](builds.md#asin) | 2,041,028 | 1,424,789 | 30.19% | 5,397 | 4,987 | 7.60% |
| [atan](builds.md#atan) | 1,408,020 | 740,809 | 47.39% | 4,666 | 3,901 | 16.40% |
| [atoi](builds.md#atoi) | 12,354 | 11,584 | 6.23% | 1,668 | 1,659 | 0.54% |
| [atol](builds.md#atol) | 43,371 | 43,810 | -1.01% | 2,337 | 2,332 | 0.21% |
| [b_char](builds.md#b_char) | 97,033 | 81,350 | 16.16% | 274 | 253 | 7.66% |
| [bcmp](builds.md#bcmp) | 101,187 | 89,659 | 11.39% | 1,678 | 1,679 | -0.06% |
| [bzero](builds.md#bzero) | 21,088 | 20,792 | 1.40% | 238 | 237 | 0.42% |
| [c_exp](builds.md#c_exp) | 2,748,476 | 2,130,805 | 22.47% | 5,491 | 5,311 | 3.28% |
| [c_sqrt](builds.md#c_sqrt) | 695,489 | 424,161 | 39.01% | 4,889 | 4,288 | 12.29% |
| [cabs](builds.md#cabs) | 835,128 | 526,036 | 37.01% | 4,519 | 3,975 | 12.04% |
| [d_abs](builds.md#d_abs) | 435,792 | 204,313 | 53.12% | 2,897 | 2,580 | 10.94% |
| [d_cnjg](builds.md#d_cnjg) | 241,709 | 116,551 | 51.78% | 2,767 | 2,572 | 7.05% |
| [d_int](builds.md#d_int) | 509,464 | 240,819 | 52.73% | 2,630 | 2,415 | 8.17% |
| [d_lg10](builds.md#d_lg10) | 1,410,855 | 906,307 | 35.76% | 4,389 | 4,141 | 5.65% |
| [d_mod](builds.md#d_mod) | 747,850 | 351,907 | 52.94% | 3,756 | 3,414 | 9.11% |
| [d_nint](builds.md#d_nint) | 593,473 | 265,394 | 55.28% | 3,474 | 3,138 | 9.67% |
| [d_prod](builds.md#d_prod) | 503,645 | 231,060 | 54.12% | 2,692 | 2,447 | 9.10% |
| [ffs](builds.md#ffs) | 127,136 | 123,076 | 3.19% | 1,695 | 1,690 | 0.29% |
| [fgets](builds.md#fgets) | 128,915 | 118,728 | 7.90% | 472 | 466 | 1.27% |
| [fputs](builds.md#fputs) | 62,242 | 60,745 | 2.41% | 227 | 227 | 0.00% |
| [getenv](builds.md#getenv) | 9,557 | 9,047 | 5.34% | 375 | 366 | 2.40% |
| [getopt](builds.md#getopt) | 10,830 | 10,738 | 0.85% | 2,078 | 2,065 | 0.63% |
| [gets](builds.md#gets) | 97,714 | 88,037 | 9.90% | 439 | 418 | 4.78% |
| [hypot](builds.md#hypot) | 731,949 | 479,607 | 34.48% | 4,501 | 3,784 | 15.93% |
| [i_dim](builds.md#i_dim) | 291,721 | 291,721 | 0.00% | 2,226 | 2,226 | 0.00% |
| [i_indx](builds.md#i_indx) | 139,535 | 133,835 | 4.08% | 1,786 | 1,778 | 0.45% |
| [i_mod](builds.md#i_mod) | 287,149 | 287,149 | 0.00% | 2,608 | 2,326 | 10.81% |
| [i_sign](builds.md#i_sign) | 438,201 | 438,201 | 0.00% | 2,233 | 2,225 | 0.36% |
| [icvt](builds.md#icvt) | 433,268 | 432,768 | 0.12% | 1,030 | 633 | 38.54% |
| [index](builds.md#index) | 33,772 | 25,224 | 25.31% | 1,591 | 1,589 | 0.13% |
| [inet_addr](builds.md#inet_addr) | 75,023 | 74,582 | 0.59% | 2,661 | 2,405 | 9.62% |
| [inet_lnaof](builds.md#inet_lnaof) | 38,914 | 38,277 | 1.64% | 1,644 | 1,621 | 1.40% |
| [inet_makeaddr](builds.md#inet_makeaddr) | 49,874 | 49,285 | 1.18% | 1,740 | 1,695 | 2.59% |
| [inet_netof](builds.md#inet_netof) | 36,669 | 36,032 | 1.74% | 1,652 | 1,629 | 1.39% |
| [inet_network](builds.md#inet_network) | 80,870 | 80,157 | 0.88% | 2,441 | 2,228 | 8.73% |
| [inet_ntoa](builds.md#inet_ntoa) | 70,888 | 70,407 | 0.68% | 1,694 | 1,694 | 0.00% |
| [j0](builds.md#j0) | 1,949,698 | 885,308 | 54.59% | 7,021 | 6,449 | 8.15% |
| [memccpy](builds.md#memccpy) | 60,428 | 55,262 | 8.55% | 335 | 335 | 0.00% |
| [memchr](builds.md#memchr) | 76,952 | 64,874 | 15.70% | 1,642 | 1,642 | 0.00% |
| [memcpy](builds.md#memcpy) | 56,658 | 48,038 | 15.21% | 310 | 306 | 1.29% |
| [memset](builds.md#memset) | 54,442 | 48,442 | 11.02% | 266 | 263 | 1.13% |
| [mktemp](builds.md#mktemp) | 12,777 | 12,827 | -0.39% | 331 | 337 | -1.81% |
| [pow](builds.md#pow) | 3,369,676 | 2,378,916 | 29.40% | 5,048 | 4,672 | 7.45% |
| [pow_di](builds.md#pow_di) | 958,601 | 460,350 | 51.98% | 3,571 | 2,979 | 16.58% |
| [pow_ii](builds.md#pow_ii) | 395,293 | 395,293 | 0.00% | 2,555 | 2,356 | 7.79% |
| [pow_zi](builds.md#pow_zi) | 666,959 | 257,658 | 61.37% | 3,890 | 3,353 | 13.80% |
| [puts](builds.md#puts) | 35,172 | 33,759 | 4.02% | 221 | 221 | 0.00% |
| [qsort](builds.md#qsort) | 191,210 | 176,852 | 7.51% | 1,404 | 1,291 | 8.05% |
| [rand](builds.md#rand) | 280,142 | 279,342 | 0.29% | 1,818 | 1,636 | 10.01% |
| [rdwr](builds.md#rdwr) | 146,969 | 136,115 | 7.39% | 537 | 523 | 2.61% |
| [rindex](builds.md#rindex) | 59,312 | 42,374 | 28.56% | 1,596 | 1,597 | -0.06% |
| [s_cat](builds.md#s_cat) | 110,515 | 100,776 | 8.81% | 594 | 550 | 7.41% |
| [s_cmp](builds.md#s_cmp) | 57,080 | 56,980 | 0.18% | 1,779 | 1,749 | 1.69% |
| [s_copy](builds.md#s_copy) | 101,008 | 86,314 | 14.55% | 369 | 341 | 7.59% |
| [sin](builds.md#sin) | 1,346,486 | 733,720 | 45.51% | 6,014 | 5,555 | 7.63% |
| [sinh](builds.md#sinh) | 2,316,280 | 1,294,119 | 44.13% | 5,679 | 5,093 | 10.32% |
| [strcat](builds.md#strcat) | 54,654 | 41,776 | 23.56% | 313 | 296 | 5.43% |
| [strcpy](builds.md#strcpy) | 50,242 | 38,104 | 24.16% | 289 | 285 | 1.38% |
| [strcspn](builds.md#strcspn) | 121,502 | 125,264 | -3.10% | 1,638 | 1,637 | 0.06% |
| [strlen](builds.md#strlen) | 38,618 | 29,226 | 24.32% | 1,590 | 1,578 | 0.75% |
| [strncpy](builds.md#strncpy) | 63,466 | 56,196 | 11.45% | 374 | 357 | 4.55% |
| [strpbrk](builds.md#strpbrk) | 102,242 | 102,074 | 0.16% | 1,635 | 1,621 | 0.86% |
| [strspn](builds.md#strspn) | 151,477 | 155,239 | -2.48% | 1,647 | 1,646 | 0.06% |
| [strtok](builds.md#strtok) | 25,360 | 25,270 | 0.35% | 336 | 333 | 0.89% |
| [swab](builds.md#swab) | 111,244 | 111,244 | 0.00% | 313 | 312 | 0.32% |
| [tanh](builds.md#tanh) | 2,938,381 | 2,225,224 | 24.27% | 5,492 | 5,153 | 6.17% |
| [timezone](builds.md#timezone) | 72,440 | 69,540 | 4.00% | 2,080 | 2,053 | 1.30% |
