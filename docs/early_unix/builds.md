# All early Unix builds

[Early Unix comparison](../early_unix.md)

The 2,641 results include two additional uc80 controls per source. `uc80` means compiler revision `796edf9`. Cycles include startup and output. Image bytes exclude BSS, the space for zero-initialized data. A dash means no measurement was available or scored.

[By program](programs.md) · [Preset gains](optimizations.md)

## abs

libc · `v7/usr/src/libc/gen/abs.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,118 | 2 | 59,052 |
| llvm-z80 | speed | PASS | 3,136 | 2 | 58,503 |
| sdcc | size | PASS | 3,083 | 2 | 57,286 |
| sdcc | speed | PASS | 3,084 | 2 | 57,180 |
| uc80 | -O0 | PASS | 1,554 | 12 | 21,395 |
| uc80 | default | PASS | 1,538 | 12 | 20,127 |
| uc80 | size | PASS | 1,538 | 12 | 20,127 |
| uc80 | speed | PASS | 1,536 | 12 | 20,119 |
| uc80-0.10.3 | size | PASS | 1,538 | 12 | 20,127 |
| uc80-0.10.3 | speed | PASS | 1,536 | 12 | 20,119 |
| uc80-0.8.0 | default | PASS | 1,538 | 12 | 20,127 |
| uc80-0.9.0 | size | PASS | 1,538 | 12 | 20,127 |
| uc80-0.9.0 | speed | PASS | 1,538 | 12 | 20,127 |
| z88dk-80cc | size | PASS | 6,570 | 653 | 53,645 |
| z88dk-80cc | speed | PASS | 6,570 | 653 | 53,645 |
| z88dk-sccz80 | size | PASS | 6,589 | 653 | 70,918 |
| z88dk-sccz80 | speed | PASS | 6,596 | 653 | 68,016 |
| z88dk-zsdcc | size | PASS | 6,560 | 653 | 55,130 |
| z88dk-zsdcc | speed | PASS | 6,564 | 653 | 55,289 |

## apply

command · `bsd/.ref-BSD-4_2/usr/src/ucb/apply.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,068 | 574 | 52,168 |
| llvm-z80 | speed | PASS | 4,201 | 574 | 46,060 |
| sdcc | size | PASS | 4,028 | 612 | 46,316 |
| sdcc | speed | PASS | 4,037 | 612 | 46,336 |
| uc80 | -O0 | PASS | 2,568 | 611 | 45,859 |
| uc80 | default | PASS | 2,510 | 611 | 44,062 |
| uc80 | size | PASS | 2,462 | 611 | 42,828 |
| uc80 | speed | PASS | 2,486 | 611 | 40,444 |
| uc80-0.10.3 | size | PASS | 2,462 | 611 | 42,828 |
| uc80-0.10.3 | speed | PASS | 2,486 | 611 | 40,444 |
| uc80-0.8.0 | default | PASS | 2,510 | 611 | 44,062 |
| uc80-0.9.0 | size | PASS | 2,462 | 611 | 42,828 |
| uc80-0.9.0 | speed | PASS | 2,498 | 611 | 41,407 |
| z88dk-80cc | size | WRONG | 7,531 | 1,167 | — |
| z88dk-80cc | speed | PASS | 7,456 | 1,167 | 84,652 |
| z88dk-sccz80 | size | PASS | 7,566 | 1,167 | 114,784 |
| z88dk-sccz80 | speed | PASS | 7,640 | 1,167 | 100,922 |
| z88dk-zsdcc | size | PASS | 7,375 | 1,167 | 88,738 |
| z88dk-zsdcc | speed | PASS | 7,377 | 1,167 | 88,007 |

## asin

libm · `v7/usr/src/libm/asin.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 11,000 | 22 | 4,410,657 |
| llvm-z80 | speed | PASS | 11,066 | 22 | 4,406,218 |
| sdcc | size | PASS | 8,293 | 12 | 5,234,136 |
| sdcc | speed | PASS | 8,310 | 12 | 5,234,586 |
| uc80 | -O0 | PASS | 5,445 | 342 | 2,045,682 |
| uc80 | default | PASS | 5,397 | 342 | 2,041,028 |
| uc80 | size | PASS | 4,987 | 330 | 3,474,456 |
| uc80 | speed | PASS | 8,753 | 330 | 1,424,789 |
| uc80-0.10.3 | size | PASS | 4,987 | 330 | 3,474,456 |
| uc80-0.10.3 | speed | PASS | 8,753 | 330 | 1,424,789 |
| uc80-0.8.0 | default | PASS | 5,380 | 342 | 2,105,281 |
| uc80-0.9.0 | size | PASS | 4,987 | 330 | 3,474,456 |
| uc80-0.9.0 | speed | PASS | 8,497 | 330 | 1,494,211 |
| z88dk-80cc | size | PASS | 10,356 | 653 | 1,208,267 |
| z88dk-80cc | speed | PASS | 10,397 | 653 | 1,209,971 |
| z88dk-sccz80 | size | PASS | 10,315 | 653 | 1,220,343 |
| z88dk-sccz80 | speed | PASS | 10,298 | 653 | 1,219,263 |
| z88dk-zsdcc | size | PASS | 8,293 | 653 | 2,978,094 |
| z88dk-zsdcc | speed | PASS | 8,460 | 653 | 2,945,603 |

## atan

libm · `v7/usr/src/libm/atan.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 7,159 | 28 | 2,458,388 |
| llvm-z80 | speed | PASS | 7,358 | 28 | 2,456,535 |
| sdcc | size | PASS | 7,965 | 60 | 4,587,407 |
| sdcc | speed | PASS | 7,953 | 60 | 4,587,745 |
| uc80 | -O0 | PASS | 4,729 | 71 | 1,413,384 |
| uc80 | default | PASS | 4,666 | 71 | 1,408,020 |
| uc80 | size | PASS | 3,901 | 59 | 2,886,318 |
| uc80 | speed | PASS | 7,609 | 59 | 740,809 |
| uc80-0.10.3 | size | PASS | 3,901 | 59 | 2,886,318 |
| uc80-0.10.3 | speed | PASS | 7,609 | 59 | 740,809 |
| uc80-0.8.0 | default | PASS | 4,649 | 71 | 1,477,348 |
| uc80-0.9.0 | size | PASS | 3,901 | 59 | 2,886,318 |
| uc80-0.9.0 | speed | PASS | 7,609 | 59 | 819,263 |
| z88dk-80cc | size | PASS | 9,624 | 651 | 902,610 |
| z88dk-80cc | speed | PASS | 9,667 | 651 | 905,573 |
| z88dk-sccz80 | size | PASS | 9,395 | 651 | 922,624 |
| z88dk-sccz80 | speed | PASS | 9,381 | 651 | 920,851 |
| z88dk-zsdcc | size | PASS | 8,537 | 651 | 2,020,701 |
| z88dk-zsdcc | speed | PASS | 9,071 | 651 | 2,091,177 |

## atof

libc · `v7/usr/src/libc/gen/atof.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 7,072 | 19 | 511,196 |
| llvm-z80 | speed | PASS | 7,266 | 15 | 484,799 |
| sdcc | size | PASS | 7,884 | 10 | 877,122 |
| sdcc | speed | PASS | 7,890 | 10 | 877,082 |
| uc80 | -O0 | PASS | 5,154 | 91 | 445,746 |
| uc80 | default | PASS | 5,051 | 91 | 443,599 |
| uc80 | size | PASS | 4,655 | 79 | 530,812 |
| uc80 | speed | PASS | 8,334 | 77 | 154,107 |
| uc80-0.10.3 | size | PASS | 4,655 | 79 | 530,812 |
| uc80-0.10.3 | speed | PASS | 8,334 | 77 | 154,107 |
| uc80-0.8.0 | default | PASS | 5,034 | 91 | 451,222 |
| uc80-0.9.0 | size | PASS | 4,655 | 79 | 530,812 |
| uc80-0.9.0 | speed | PASS | 8,334 | 79 | 223,134 |
| z88dk-80cc | size | PASS | 9,752 | 651 | 245,572 |
| z88dk-80cc | speed | PASS | 9,687 | 651 | 244,278 |
| z88dk-sccz80 | size | PASS | 9,622 | 651 | 259,403 |
| z88dk-sccz80 | speed | PASS | 9,687 | 651 | 250,850 |
| z88dk-zsdcc | size | WRONG | 8,473 | 651 | — |
| z88dk-zsdcc | speed | WRONG | 8,652 | 651 | — |

## atoi

libc · `v7/usr/src/libc/gen/atoi.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,196 | 11 | 42,561 |
| llvm-z80 | speed | PASS | 3,295 | 13 | 42,236 |
| sdcc | size | PASS | 3,171 | 10 | 42,329 |
| sdcc | speed | PASS | 3,177 | 10 | 42,218 |
| uc80 | -O0 | PASS | 1,688 | 14 | 12,707 |
| uc80 | default | PASS | 1,668 | 14 | 12,354 |
| uc80 | size | PASS | 1,659 | 14 | 12,296 |
| uc80 | speed | PASS | 1,680 | 12 | 11,584 |
| uc80-0.10.3 | size | PASS | 1,659 | 14 | 12,296 |
| uc80-0.10.3 | speed | PASS | 1,680 | 12 | 11,584 |
| uc80-0.8.0 | default | PASS | 1,668 | 14 | 12,354 |
| uc80-0.9.0 | size | PASS | 1,659 | 14 | 12,296 |
| uc80-0.9.0 | speed | PASS | 1,667 | 14 | 12,159 |
| z88dk-80cc | size | PASS | 6,751 | 651 | 44,221 |
| z88dk-80cc | speed | PASS | 6,748 | 651 | 44,287 |
| z88dk-sccz80 | size | PASS | 6,763 | 651 | 49,630 |
| z88dk-sccz80 | speed | PASS | 6,767 | 651 | 48,037 |
| z88dk-zsdcc | size | PASS | 6,712 | 651 | 43,207 |
| z88dk-zsdcc | speed | PASS | 6,678 | 651 | 40,896 |

## atol

libc · `v7/usr/src/libc/gen/atol.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,534 | 15 | 132,719 |
| llvm-z80 | speed | PASS | 3,676 | 13 | 129,916 |
| sdcc | size | PASS | 3,617 | 10 | 180,396 |
| sdcc | speed | PASS | 3,627 | 10 | 180,007 |
| uc80 | -O0 | PASS | 2,357 | 30 | 43,986 |
| uc80 | default | PASS | 2,337 | 30 | 43,371 |
| uc80 | size | PASS | 2,332 | 30 | 44,572 |
| uc80 | speed | PASS | 2,422 | 28 | 43,810 |
| uc80-0.10.3 | size | PASS | 2,332 | 30 | 44,572 |
| uc80-0.10.3 | speed | PASS | 2,422 | 28 | 43,810 |
| uc80-0.8.0 | default | PASS | 2,342 | 30 | 43,391 |
| uc80-0.9.0 | size | PASS | 2,332 | 30 | 44,572 |
| uc80-0.9.0 | speed | PASS | 2,341 | 30 | 44,331 |
| z88dk-80cc | size | PASS | 7,019 | 651 | 112,441 |
| z88dk-80cc | speed | PASS | 7,011 | 651 | 110,997 |
| z88dk-sccz80 | size | PASS | 6,875 | 651 | 90,749 |
| z88dk-sccz80 | speed | PASS | 6,864 | 651 | 86,267 |
| z88dk-zsdcc | size | PASS | 6,922 | 651 | 107,064 |
| z88dk-zsdcc | speed | PASS | 6,973 | 651 | 113,226 |

## awk-fields

extract · `v7/usr/src/cmd/awk/lib.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 7,437 | 785 | 2,058,915 |
| llvm-z80 | speed | PASS | 7,807 | 788 | 2,063,095 |
| sdcc | size | PASS | 7,850 | 780 | 2,141,619 |
| sdcc | speed | PASS | 7,834 | 780 | 2,138,535 |
| uc80 | -O0 | PASS | 7,465 | 1,087 | 1,576,592 |
| uc80 | default | PASS | 7,300 | 1,087 | 1,565,197 |
| uc80 | size | PASS | 7,224 | 1,087 | 1,565,245 |
| uc80 | speed | PASS | 7,242 | 1,087 | 1,538,011 |
| uc80-0.10.3 | size | PASS | 7,224 | 1,087 | 1,565,245 |
| uc80-0.10.3 | speed | PASS | 7,242 | 1,087 | 1,538,011 |
| uc80-0.8.0 | default | PASS | 7,300 | 1,087 | 1,565,197 |
| uc80-0.9.0 | size | PASS | 7,224 | 1,087 | 1,565,245 |
| uc80-0.9.0 | speed | PASS | 7,263 | 1,087 | 1,549,693 |
| z88dk-80cc | size | WRONG | 11,012 | 1,423 | — |
| z88dk-80cc | speed | WRONG | 10,921 | 1,423 | — |
| z88dk-sccz80 | size | WRONG | 11,163 | 1,423 | — |
| z88dk-sccz80 | speed | WRONG | 11,247 | 1,423 | — |
| z88dk-zsdcc | size | WRONG | 9,820 | 1,423 | — |
| z88dk-zsdcc | speed | WRONG | 9,795 | 1,423 | — |

## b_char

libI77 · `v7/usr/src/libI77/util.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 389 | 4 | 78,809 |
| llvm-z80 | speed | PASS | 617 | 2 | 79,588 |
| sdcc | size | PASS | 291 | 0 | 77,529 |
| sdcc | speed | PASS | 289 | 0 | 77,030 |
| uc80 | -O0 | PASS | 267 | 51 | 97,731 |
| uc80 | default | PASS | 274 | 51 | 97,033 |
| uc80 | size | PASS | 253 | 51 | 94,937 |
| uc80 | speed | PASS | 278 | 51 | 81,350 |
| uc80-0.10.3 | size | PASS | 253 | 51 | 94,937 |
| uc80-0.10.3 | speed | PASS | 278 | 51 | 81,350 |
| uc80-0.8.0 | default | PASS | 274 | 51 | 97,033 |
| uc80-0.9.0 | size | PASS | 253 | 51 | 94,937 |
| uc80-0.9.0 | speed | PASS | 268 | 51 | 87,959 |
| z88dk-80cc | size | PASS | 5,968 | 651 | 229,654 |
| z88dk-80cc | speed | PASS | 5,978 | 651 | 226,306 |
| z88dk-sccz80 | size | PASS | 6,037 | 651 | 309,868 |
| z88dk-sccz80 | speed | PASS | 6,037 | 651 | 294,403 |
| z88dk-zsdcc | size | PASS | 5,921 | 651 | 199,925 |
| z88dk-zsdcc | speed | PASS | 5,923 | 651 | 199,362 |

## backgammon

extract · `v7/usr/src/games/backgammon.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,031 | 124 | 783,535 |
| llvm-z80 | speed | PASS | 4,284 | 124 | 770,258 |
| sdcc | size | PASS | 3,881 | 124 | 766,448 |
| sdcc | speed | PASS | 3,892 | 124 | 766,260 |
| uc80 | -O0 | PASS | 2,434 | 14 | 325,077 |
| uc80 | default | PASS | 2,403 | 14 | 325,089 |
| uc80 | size | PASS | 2,401 | 14 | 326,277 |
| uc80 | speed | PASS | 2,606 | 14 | 323,157 |
| uc80-0.10.3 | size | PASS | 2,401 | 14 | 326,277 |
| uc80-0.10.3 | speed | PASS | 2,606 | 14 | 323,157 |
| uc80-0.8.0 | default | PASS | 2,403 | 14 | 325,089 |
| uc80-0.9.0 | size | PASS | 2,401 | 14 | 326,277 |
| uc80-0.9.0 | speed | PASS | 2,403 | 14 | 325,089 |
| z88dk-80cc | size | PASS | 7,847 | 651 | 803,005 |
| z88dk-80cc | speed | PASS | 7,816 | 651 | 802,529 |
| z88dk-sccz80 | size | PASS | 7,909 | 651 | 839,651 |
| z88dk-sccz80 | speed | PASS | 7,923 | 651 | 830,055 |
| z88dk-zsdcc | size | PASS | 7,714 | 651 | 779,231 |
| z88dk-zsdcc | speed | PASS | 7,726 | 651 | 778,979 |

## basename

command · `v7/usr/src/cmd/basename.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 392 | 45 | 6,920 |
| llvm-z80 | speed | PASS | 420 | 45 | 7,876 |
| sdcc | size | PASS | 364 | 49 | 4,767 |
| sdcc | speed | PASS | 368 | 49 | 4,709 |
| uc80 | -O0 | PASS | 441 | 79 | 7,123 |
| uc80 | default | PASS | 444 | 79 | 6,825 |
| uc80 | size | PASS | 418 | 79 | 6,835 |
| uc80 | speed | PASS | 441 | 79 | 6,423 |
| uc80-0.10.3 | size | PASS | 418 | 79 | 6,835 |
| uc80-0.10.3 | speed | PASS | 441 | 79 | 6,423 |
| uc80-0.8.0 | default | PASS | 444 | 79 | 6,825 |
| uc80-0.9.0 | size | PASS | 418 | 79 | 6,835 |
| uc80-0.9.0 | speed | PASS | 443 | 79 | 6,465 |
| z88dk-80cc | size | PASS | 6,074 | 651 | 26,870 |
| z88dk-80cc | speed | PASS | 6,074 | 651 | 26,931 |
| z88dk-sccz80 | size | PASS | 6,149 | 651 | 31,352 |
| z88dk-sccz80 | speed | PASS | 6,141 | 651 | 30,533 |
| z88dk-zsdcc | size | PASS | 6,042 | 651 | 24,982 |
| z88dk-zsdcc | speed | PASS | 6,036 | 651 | 24,934 |

## bcd

command · `bsd/.ref-BSD-4_2/usr/src/games/bcd.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 864 | 278 | 347,269 |
| llvm-z80 | speed | PASS | 891 | 278 | 337,876 |
| sdcc | size | PASS | 921 | 301 | 521,838 |
| sdcc | speed | PASS | 936 | 301 | 518,158 |
| uc80 | -O0 | PASS | 982 | 147 | 551,544 |
| uc80 | default | PASS | 965 | 147 | 549,521 |
| uc80 | size | PASS | 939 | 147 | 549,850 |
| uc80 | speed | PASS | 959 | 147 | 544,994 |
| uc80-0.10.3 | size | PASS | 939 | 147 | 549,850 |
| uc80-0.10.3 | speed | PASS | 959 | 147 | 544,994 |
| uc80-0.8.0 | default | PASS | 965 | 147 | 549,521 |
| uc80-0.9.0 | size | PASS | 939 | 147 | 549,850 |
| uc80-0.9.0 | speed | PASS | 960 | 147 | 547,298 |
| z88dk-80cc | size | PASS | 6,714 | 779 | 1,131,678 |
| z88dk-80cc | speed | PASS | 6,709 | 779 | 1,092,873 |
| z88dk-sccz80 | size | PASS | 6,837 | 779 | 1,562,128 |
| z88dk-sccz80 | speed | PASS | 6,849 | 779 | 1,518,055 |
| z88dk-zsdcc | size | PASS | 6,589 | 779 | 975,814 |
| z88dk-zsdcc | speed | PASS | 6,598 | 779 | 974,465 |

## bcmp

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/bcmp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,334 | 78 | 105,014 |
| llvm-z80 | speed | PASS | 3,293 | 78 | 101,754 |
| sdcc | size | PASS | 3,232 | 76 | 65,621 |
| sdcc | speed | PASS | 3,230 | 76 | 65,550 |
| uc80 | -O0 | PASS | 1,695 | 16 | 101,519 |
| uc80 | default | PASS | 1,678 | 16 | 101,187 |
| uc80 | size | PASS | 1,679 | 16 | 100,597 |
| uc80 | speed | PASS | 1,674 | 16 | 89,659 |
| uc80-0.10.3 | size | PASS | 1,679 | 16 | 100,597 |
| uc80-0.10.3 | speed | PASS | 1,674 | 16 | 89,659 |
| uc80-0.8.0 | default | PASS | 1,678 | 16 | 101,187 |
| uc80-0.9.0 | size | PASS | 1,679 | 16 | 100,597 |
| uc80-0.9.0 | speed | PASS | 1,679 | 16 | 100,737 |
| z88dk-80cc | size | PASS | 6,718 | 653 | 156,759 |
| z88dk-80cc | speed | PASS | 6,713 | 653 | 138,769 |
| z88dk-sccz80 | size | PASS | 6,761 | 653 | 215,918 |
| z88dk-sccz80 | speed | PASS | 6,750 | 653 | 168,161 |
| z88dk-zsdcc | size | PASS | 6,703 | 653 | 81,934 |
| z88dk-zsdcc | speed | PASS | 6,696 | 653 | 79,644 |

## bzero

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/bzero.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 330 | 66 | 21,198 |
| llvm-z80 | speed | PASS | 358 | 66 | 21,651 |
| sdcc | size | PASS | 335 | 140 | 23,802 |
| sdcc | speed | PASS | 336 | 140 | 23,794 |
| uc80 | -O0 | PASS | 252 | 10 | 21,956 |
| uc80 | default | PASS | 238 | 10 | 21,088 |
| uc80 | size | PASS | 237 | 10 | 21,128 |
| uc80 | speed | PASS | 236 | 10 | 20,792 |
| uc80-0.10.3 | size | PASS | 237 | 10 | 21,128 |
| uc80-0.10.3 | speed | PASS | 236 | 10 | 20,792 |
| uc80-0.8.0 | default | PASS | 238 | 10 | 21,088 |
| uc80-0.9.0 | size | PASS | 237 | 10 | 21,128 |
| uc80-0.9.0 | speed | PASS | 237 | 10 | 21,128 |
| z88dk-80cc | size | PASS | 5,999 | 653 | 86,800 |
| z88dk-80cc | speed | PASS | 6,007 | 653 | 86,792 |
| z88dk-sccz80 | size | PASS | 6,010 | 653 | 84,520 |
| z88dk-sccz80 | speed | PASS | 6,010 | 653 | 84,520 |
| z88dk-zsdcc | size | PASS | 5,979 | 653 | 77,564 |
| z88dk-zsdcc | speed | PASS | 5,991 | 653 | 77,792 |

## c_cos

libF77 · `v7/usr/src/libF77/c_cos.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | WRONG | 10,759 | 16 | — |
| llvm-z80 | speed | WRONG | 10,797 | 16 | — |
| sdcc | size | WRONG | 9,646 | 2 | — |
| sdcc | speed | WRONG | 9,643 | 2 | — |
| uc80 | -O0 | PASS | 6,430 | 385 | 2,476,743 |
| uc80 | default | PASS | 6,402 | 385 | 2,468,509 |
| uc80 | size | PASS | 6,187 | 373 | 4,440,982 |
| uc80 | speed | PASS | 9,122 | 381 | 1,678,966 |
| uc80-0.10.3 | size | PASS | 6,187 | 373 | 4,440,982 |
| uc80-0.10.3 | speed | PASS | 9,122 | 381 | 1,678,966 |
| uc80-0.8.0 | default | PASS | 6,385 | 385 | 2,543,626 |
| uc80-0.9.0 | size | PASS | 6,187 | 373 | 4,440,982 |
| uc80-0.9.0 | speed | PASS | 8,993 | 381 | 1,923,859 |
| z88dk-80cc | size | PASS | 11,797 | 651 | 1,310,367 |
| z88dk-80cc | speed | PASS | 11,838 | 651 | 1,309,101 |
| z88dk-sccz80 | size | PASS | 11,790 | 651 | 1,305,548 |
| z88dk-sccz80 | speed | PASS | 11,793 | 651 | 1,305,220 |
| z88dk-zsdcc | size | BUILD | — | — | — |
| z88dk-zsdcc | speed | PASS | 8,472 | 651 | 3,410,226 |

## c_div

libF77 · `v7/usr/src/libF77/c_div.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 6,866 | 20 | 1,010,620 |
| llvm-z80 | speed | PASS | 7,622 | 20 | 1,002,559 |
| sdcc | size | PASS | 7,706 | 0 | 1,729,549 |
| sdcc | speed | PASS | 7,761 | 0 | 1,729,564 |
| uc80 | -O0 | PASS | 5,148 | 103 | 633,935 |
| uc80 | default | PASS | 5,036 | 103 | 631,345 |
| uc80 | size | PASS | 4,291 | 91 | 841,665 |
| uc80 | speed | PASS | 8,832 | 89 | 300,572 |
| uc80-0.10.3 | size | PASS | 4,291 | 91 | 841,665 |
| uc80-0.10.3 | speed | PASS | 8,832 | 89 | 300,572 |
| uc80-0.8.0 | default | PASS | 5,019 | 103 | 641,481 |
| uc80-0.9.0 | size | PASS | 4,291 | 91 | 841,665 |
| uc80-0.9.0 | speed | PASS | 8,064 | 91 | 335,666 |
| z88dk-80cc | size | PASS | 9,286 | 651 | 488,630 |
| z88dk-80cc | speed | PASS | 9,346 | 651 | 485,875 |
| z88dk-sccz80 | size | PASS | 9,127 | 651 | 494,187 |
| z88dk-sccz80 | speed | PASS | 9,133 | 651 | 493,859 |
| z88dk-zsdcc | size | WRONG | 8,336 | 651 | — |
| z88dk-zsdcc | speed | WRONG | 8,970 | 651 | — |

## c_exp

libF77 · `v7/usr/src/libF77/c_exp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 10,065 | 10 | 5,115,985 |
| llvm-z80 | speed | PASS | 10,712 | 10 | 5,056,606 |
| sdcc | size | PASS | 8,962 | 2 | 5,425,663 |
| sdcc | speed | PASS | 8,959 | 2 | 5,425,608 |
| uc80 | -O0 | PASS | 5,504 | 383 | 2,757,022 |
| uc80 | default | PASS | 5,491 | 383 | 2,748,476 |
| uc80 | size | PASS | 5,311 | 371 | 4,855,320 |
| uc80 | speed | PASS | 8,963 | 366 | 2,130,805 |
| uc80-0.10.3 | size | PASS | 5,311 | 371 | 4,855,320 |
| uc80-0.10.3 | speed | PASS | 8,963 | 366 | 2,130,805 |
| uc80-0.8.0 | default | PASS | 5,474 | 383 | 2,837,866 |
| uc80-0.9.0 | size | PASS | 5,311 | 371 | 4,855,320 |
| uc80-0.9.0 | speed | PASS | 8,195 | 368 | 2,136,657 |
| z88dk-80cc | size | PASS | 11,640 | 651 | 1,053,758 |
| z88dk-80cc | speed | PASS | 11,661 | 651 | 1,052,499 |
| z88dk-sccz80 | size | PASS | 11,559 | 651 | 1,043,876 |
| z88dk-sccz80 | speed | PASS | 11,562 | 651 | 1,043,548 |
| z88dk-zsdcc | size | PASS | 8,266 | 651 | 2,738,772 |
| z88dk-zsdcc | speed | PASS | 8,278 | 651 | 2,714,374 |

## c_log

libF77 · `v7/usr/src/libF77/c_log.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 11,036 | 14 | 3,782,519 |
| llvm-z80 | speed | PASS | 11,074 | 14 | 3,783,593 |
| sdcc | size | PASS | 9,426 | 2 | 4,121,762 |
| sdcc | speed | PASS | 9,423 | 2 | 4,121,707 |
| uc80 | -O0 | PASS | 5,981 | 354 | 2,310,456 |
| uc80 | default | PASS | 5,957 | 354 | 2,304,694 |
| uc80 | size | PASS | 5,717 | 342 | 3,714,220 |
| uc80 | speed | PASS | 8,821 | 350 | 1,494,811 |
| uc80-0.10.3 | size | PASS | 5,717 | 342 | 3,714,220 |
| uc80-0.10.3 | speed | PASS | 8,821 | 350 | 1,494,811 |
| uc80-0.8.0 | default | PASS | 5,940 | 354 | 2,377,193 |
| uc80-0.9.0 | size | PASS | 5,717 | 342 | 3,714,220 |
| uc80-0.9.0 | speed | PASS | 8,788 | 350 | 1,770,312 |
| z88dk-80cc | size | PASS | 11,492 | 651 | 1,032,273 |
| z88dk-80cc | speed | PASS | 11,547 | 651 | 1,031,791 |
| z88dk-sccz80 | size | PASS | 11,401 | 651 | 1,024,998 |
| z88dk-sccz80 | speed | PASS | 11,404 | 651 | 1,024,670 |
| z88dk-zsdcc | size | PASS | 8,571 | 651 | 2,306,788 |
| z88dk-zsdcc | speed | BUILD | — | — | — |

## c_sin

libF77 · `v7/usr/src/libF77/c_sin.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | WRONG | 10,757 | 16 | — |
| llvm-z80 | speed | WRONG | 10,795 | 16 | — |
| sdcc | size | WRONG | 9,638 | 2 | — |
| sdcc | speed | WRONG | 9,635 | 2 | — |
| uc80 | -O0 | PASS | 6,426 | 385 | 2,476,369 |
| uc80 | default | PASS | 6,398 | 385 | 2,468,135 |
| uc80 | size | PASS | 6,183 | 373 | 4,440,885 |
| uc80 | speed | PASS | 9,122 | 381 | 1,678,734 |
| uc80-0.10.3 | size | PASS | 6,183 | 373 | 4,440,885 |
| uc80-0.10.3 | speed | PASS | 9,122 | 381 | 1,678,734 |
| uc80-0.8.0 | default | PASS | 6,381 | 385 | 2,543,252 |
| uc80-0.9.0 | size | PASS | 6,183 | 373 | 4,440,885 |
| uc80-0.9.0 | speed | PASS | 8,993 | 381 | 1,923,627 |
| z88dk-80cc | size | PASS | 11,770 | 651 | 1,307,660 |
| z88dk-80cc | speed | PASS | 11,834 | 651 | 1,307,138 |
| z88dk-sccz80 | size | PASS | 11,786 | 651 | 1,303,585 |
| z88dk-sccz80 | speed | PASS | 11,789 | 651 | 1,303,257 |
| z88dk-zsdcc | size | BUILD | — | — | — |
| z88dk-zsdcc | speed | PASS | 8,459 | 651 | 3,408,076 |

## c_sqrt

libF77 · `v7/usr/src/libF77/c_sqrt.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 10,561 | 18 | 2,099,833 |
| llvm-z80 | speed | PASS | 10,614 | 18 | 2,099,827 |
| sdcc | size | PASS | 8,031 | 2 | 2,709,032 |
| sdcc | speed | PASS | 8,030 | 2 | 2,708,977 |
| uc80 | -O0 | PASS | 4,953 | 91 | 697,469 |
| uc80 | default | PASS | 4,889 | 91 | 695,489 |
| uc80 | size | PASS | 4,288 | 79 | 933,102 |
| uc80 | speed | PASS | 7,555 | 79 | 424,161 |
| uc80-0.10.3 | size | PASS | 4,288 | 79 | 933,102 |
| uc80-0.10.3 | speed | PASS | 7,555 | 79 | 424,161 |
| uc80-0.8.0 | default | PASS | 4,872 | 91 | 702,160 |
| uc80-0.9.0 | size | PASS | 4,288 | 79 | 933,102 |
| uc80-0.9.0 | speed | PASS | 7,555 | 79 | 472,084 |
| z88dk-80cc | size | PASS | 10,197 | 651 | 774,357 |
| z88dk-80cc | speed | PASS | 10,281 | 651 | 773,115 |
| z88dk-sccz80 | size | PASS | 10,001 | 651 | 741,271 |
| z88dk-sccz80 | speed | PASS | 10,007 | 651 | 740,943 |
| z88dk-zsdcc | size | PASS | 8,245 | 651 | 1,502,387 |
| z88dk-zsdcc | speed | PASS | 8,357 | 651 | 1,483,973 |

## cabs

libF77 · `v7/usr/src/libF77/cabs.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 10,277 | 12 | 2,729,426 |
| llvm-z80 | speed | PASS | 10,287 | 12 | 2,727,466 |
| sdcc | size | PASS | 7,631 | 2 | 3,409,344 |
| sdcc | speed | PASS | 7,707 | 2 | 3,413,028 |
| uc80 | -O0 | PASS | 4,589 | 69 | 838,769 |
| uc80 | default | PASS | 4,519 | 69 | 835,128 |
| uc80 | size | PASS | 3,975 | 57 | 1,176,740 |
| uc80 | speed | PASS | 7,552 | 57 | 526,036 |
| uc80-0.10.3 | size | PASS | 3,975 | 57 | 1,176,740 |
| uc80-0.10.3 | speed | PASS | 7,552 | 57 | 526,036 |
| uc80-0.8.0 | default | PASS | 4,502 | 69 | 849,058 |
| uc80-0.9.0 | size | PASS | 3,975 | 57 | 1,176,740 |
| uc80-0.9.0 | speed | PASS | 7,552 | 57 | 608,845 |
| z88dk-80cc | size | PASS | 9,852 | 651 | 939,681 |
| z88dk-80cc | speed | PASS | 9,882 | 651 | 942,095 |
| z88dk-sccz80 | size | PASS | 9,771 | 651 | 955,107 |
| z88dk-sccz80 | speed | PASS | 9,771 | 651 | 955,107 |
| z88dk-zsdcc | size | PASS | 7,823 | 651 | 1,878,429 |
| z88dk-zsdcc | speed | PASS | 7,938 | 651 | 1,845,281 |

## cal

command · `v7/usr/src/cmd/cal.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,574 | 521 | 141,562 |
| llvm-z80 | speed | PASS | 4,840 | 523 | 142,531 |
| sdcc | size | PASS | 4,682 | 513 | 209,716 |
| sdcc | speed | PASS | 4,683 | 513 | 209,273 |
| uc80 | -O0 | PASS | 3,248 | 537 | 153,991 |
| uc80 | default | PASS | 3,203 | 537 | 150,694 |
| uc80 | size | PASS | 3,095 | 537 | 145,157 |
| uc80 | speed | PASS | 3,953 | 533 | 132,446 |
| uc80-0.10.3 | size | PASS | 3,095 | 537 | 145,157 |
| uc80-0.10.3 | speed | PASS | 3,953 | 533 | 132,446 |
| uc80-0.8.0 | default | PASS | 3,203 | 537 | 150,694 |
| uc80-0.9.0 | size | PASS | 3,095 | 537 | 145,157 |
| uc80-0.9.0 | speed | PASS | 3,191 | 537 | 142,101 |
| z88dk-80cc | size | PASS | 8,646 | 1,083 | 274,033 |
| z88dk-80cc | speed | PASS | 8,583 | 1,083 | 275,367 |
| z88dk-sccz80 | size | PASS | 8,655 | 1,083 | 296,672 |
| z88dk-sccz80 | speed | PASS | 8,715 | 1,083 | 289,106 |
| z88dk-zsdcc | size | PASS | 8,453 | 1,083 | 255,252 |
| z88dk-zsdcc | speed | PASS | 8,484 | 1,083 | 255,351 |

## cat

command · `v7/usr/src/cmd/cat.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 696 | 536 | 112,235 |
| llvm-z80 | speed | PASS | 726 | 536 | 111,500 |
| sdcc | size | PASS | 3,878 | 536 | 153,781 |
| sdcc | speed | PASS | 3,888 | 536 | 152,535 |
| uc80 | -O0 | PASS | 2,375 | 538 | 131,958 |
| uc80 | default | PASS | 2,311 | 538 | 127,850 |
| uc80 | size | PASS | 2,302 | 538 | 128,012 |
| uc80 | speed | PASS | 2,325 | 538 | 129,265 |
| uc80-0.10.3 | size | PASS | 2,302 | 538 | 128,012 |
| uc80-0.10.3 | speed | PASS | 2,325 | 538 | 129,265 |
| uc80-0.8.0 | default | PASS | 2,311 | 538 | 127,850 |
| uc80-0.9.0 | size | PASS | 2,302 | 538 | 128,012 |
| uc80-0.9.0 | speed | PASS | 2,311 | 538 | 129,265 |
| z88dk-80cc | size | PASS | 7,071 | 1,163 | 337,233 |
| z88dk-80cc | speed | PASS | 7,066 | 1,163 | 333,739 |
| z88dk-sccz80 | size | PASS | 7,132 | 1,163 | 400,749 |
| z88dk-sccz80 | speed | PASS | 7,163 | 1,163 | 359,172 |
| z88dk-zsdcc | size | PASS | 7,035 | 1,163 | 353,428 |
| z88dk-zsdcc | speed | PASS | 7,029 | 1,163 | 344,740 |

## cb

command · `v7/usr/src/cmd/cb.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,681 | 1,565 | 176,361 |
| llvm-z80 | speed | PASS | 6,555 | 1,566 | 163,952 |
| sdcc | size | BUILD-TIMEOUT | — | — | — |
| sdcc | speed | BUILD-TIMEOUT | — | — | — |
| uc80 | -O0 | PASS | 4,742 | 1,484 | 178,285 |
| uc80 | default | PASS | 4,578 | 1,484 | 173,222 |
| uc80 | size | PASS | 4,053 | 1,484 | 174,939 |
| uc80 | speed | PASS | 4,530 | 1,484 | 172,091 |
| uc80-0.10.3 | size | PASS | 4,053 | 1,484 | 174,939 |
| uc80-0.10.3 | speed | PASS | 4,530 | 1,484 | 172,091 |
| uc80-0.8.0 | default | PASS | 4,578 | 1,484 | 173,222 |
| uc80-0.9.0 | size | PASS | 4,053 | 1,484 | 174,939 |
| uc80-0.9.0 | speed | PASS | 4,546 | 1,484 | 172,744 |
| z88dk-80cc | size | PASS | 9,813 | 2,120 | 323,505 |
| z88dk-80cc | speed | PASS | 9,639 | 2,120 | 319,700 |
| z88dk-sccz80 | size | PASS | 9,772 | 2,120 | 344,904 |
| z88dk-sccz80 | speed | PASS | 9,846 | 2,120 | 333,753 |
| z88dk-zsdcc | size | BUILD-TIMEOUT | — | — | — |
| z88dk-zsdcc | speed | BUILD-TIMEOUT | — | — | — |

## checkeq

command · `v7/usr/src/cmd/checkeq.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,764 | 34 | 656,904 |
| llvm-z80 | speed | PASS | 5,132 | 34 | 632,901 |
| sdcc | size | PASS | 4,828 | 30 | 626,315 |
| sdcc | speed | PASS | 4,800 | 30 | 616,783 |
| uc80 | -O0 | PASS | 3,047 | 701 | 317,240 |
| uc80 | default | PASS | 2,958 | 701 | 313,577 |
| uc80 | size | PASS | 2,926 | 701 | 312,305 |
| uc80 | speed | PASS | 2,958 | 699 | 308,463 |
| uc80-0.10.3 | size | PASS | 2,926 | 701 | 312,305 |
| uc80-0.10.3 | speed | PASS | 2,958 | 699 | 308,463 |
| uc80-0.8.0 | default | PASS | 2,958 | 701 | 313,577 |
| uc80-0.9.0 | size | PASS | 2,926 | 701 | 312,305 |
| uc80-0.9.0 | speed | PASS | 2,945 | 699 | 309,161 |
| z88dk-80cc | size | PASS | 8,392 | 653 | 703,608 |
| z88dk-80cc | speed | PASS | 8,354 | 653 | 699,206 |
| z88dk-sccz80 | size | PASS | 8,370 | 653 | 772,254 |
| z88dk-sccz80 | speed | PASS | 8,465 | 653 | 733,963 |
| z88dk-zsdcc | size | PASS | 8,357 | 653 | 686,489 |
| z88dk-zsdcc | speed | PASS | 8,346 | 653 | 677,396 |

## chmod

command · `v7/usr/src/cmd/chmod.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,988 | 50 | 168,672 |
| llvm-z80 | speed | PASS | 4,080 | 52 | 167,078 |
| sdcc | size | PASS | 4,029 | 52 | 166,961 |
| sdcc | speed | PASS | 4,063 | 52 | 165,758 |
| uc80 | -O0 | PASS | 2,650 | 99 | 65,751 |
| uc80 | default | PASS | 2,544 | 99 | 63,826 |
| uc80 | size | PASS | 2,489 | 99 | 66,856 |
| uc80 | speed | PASS | 2,534 | 99 | 62,236 |
| uc80-0.10.3 | size | PASS | 2,489 | 99 | 66,856 |
| uc80-0.10.3 | speed | PASS | 2,534 | 99 | 62,236 |
| uc80-0.8.0 | default | PASS | 2,545 | 99 | 63,826 |
| uc80-0.9.0 | size | PASS | 2,489 | 99 | 66,856 |
| uc80-0.9.0 | speed | PASS | 2,539 | 99 | 62,401 |
| z88dk-80cc | size | PASS | 7,823 | 657 | 129,437 |
| z88dk-80cc | speed | PASS | 7,824 | 657 | 130,607 |
| z88dk-sccz80 | size | PASS | 7,825 | 657 | 146,018 |
| z88dk-sccz80 | speed | PASS | 7,859 | 657 | 138,290 |
| z88dk-zsdcc | size | PASS | 7,641 | 657 | 121,968 |
| z88dk-zsdcc | speed | PASS | 7,660 | 657 | 120,962 |

## cmp

command · `v7/usr/src/cmd/cmp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,758 | 60 | 186,560 |
| llvm-z80 | speed | PASS | 4,865 | 60 | 175,905 |
| sdcc | size | PASS | 4,867 | 48 | 235,176 |
| sdcc | speed | PASS | 4,875 | 48 | 234,414 |
| uc80 | -O0 | PASS | 3,802 | 115 | 142,755 |
| uc80 | default | PASS | 3,747 | 115 | 138,390 |
| uc80 | size | PASS | 3,514 | 115 | 138,579 |
| uc80 | speed | PASS | 3,742 | 115 | 140,290 |
| uc80-0.10.3 | size | PASS | 3,514 | 115 | 138,579 |
| uc80-0.10.3 | speed | PASS | 3,742 | 115 | 140,290 |
| uc80-0.8.0 | default | PASS | 3,747 | 115 | 138,390 |
| uc80-0.9.0 | size | PASS | 3,514 | 115 | 138,579 |
| uc80-0.9.0 | speed | PASS | 3,744 | 115 | 140,290 |
| z88dk-80cc | size | PASS | 8,715 | 665 | 253,543 |
| z88dk-80cc | speed | PASS | 8,636 | 665 | 238,109 |
| z88dk-sccz80 | size | PASS | 8,590 | 665 | 332,760 |
| z88dk-sccz80 | speed | PASS | 8,628 | 665 | 287,797 |
| z88dk-zsdcc | size | PASS | 8,606 | 665 | 272,631 |
| z88dk-zsdcc | speed | PASS | 8,646 | 665 | 258,578 |

## col

command · `v7/usr/src/cmd/col.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,354 | 1,362 | 292,052 |
| llvm-z80 | speed | PASS | 5,571 | 1,361 | 271,149 |
| sdcc | size | PASS | 5,530 | 1,360 | 561,833 |
| sdcc | speed | PASS | 5,561 | 1,360 | 559,456 |
| uc80 | -O0 | PASS | 3,897 | 1,943 | 277,707 |
| uc80 | default | PASS | 3,769 | 1,943 | 262,778 |
| uc80 | size | PASS | 3,704 | 1,943 | 292,491 |
| uc80 | speed | PASS | 3,748 | 1,943 | 260,275 |
| uc80-0.10.3 | size | PASS | 3,704 | 1,943 | 292,491 |
| uc80-0.10.3 | speed | PASS | 3,748 | 1,943 | 260,275 |
| uc80-0.8.0 | default | PASS | 3,824 | 1,943 | 265,146 |
| uc80-0.9.0 | size | PASS | 3,759 | 1,943 | 294,859 |
| uc80-0.9.0 | speed | PASS | 3,816 | 1,943 | 262,691 |
| z88dk-80cc | size | PASS | 8,719 | 1,989 | 476,908 |
| z88dk-80cc | speed | PASS | 8,702 | 1,989 | 478,138 |
| z88dk-sccz80 | size | PASS | 8,835 | 1,989 | 814,880 |
| z88dk-sccz80 | speed | PASS | 8,882 | 1,989 | 749,203 |
| z88dk-zsdcc | size | PASS | 8,565 | 1,993 | 620,307 |
| z88dk-zsdcc | speed | PASS | 8,603 | 1,993 | 615,942 |

## colcrt

command · `bsd/.ref-BSD-4_2/usr/src/ucb/colcrt.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,433 | 16,387 | 1,181,854 |
| llvm-z80 | speed | PASS | 4,626 | 16,387 | 1,175,762 |
| sdcc | size | PASS | 4,391 | 16,383 | 1,248,153 |
| sdcc | speed | PASS | 4,411 | 16,383 | 1,247,122 |
| uc80 | -O0 | PASS | 3,115 | 16,460 | 3,175,100 |
| uc80 | default | PASS | 2,978 | 16,460 | 3,192,612 |
| uc80 | size | PASS | 2,796 | 16,460 | 3,066,804 |
| uc80 | speed | PASS | 2,965 | 16,460 | 2,120,569 |
| uc80-0.10.3 | size | PASS | 2,870 | 16,460 | 2,839,835 |
| uc80-0.10.3 | speed | PASS | 2,965 | 16,460 | 2,120,569 |
| uc80-0.8.0 | default | PASS | 2,978 | 16,460 | 3,192,612 |
| uc80-0.9.0 | size | PASS | 2,870 | 16,460 | 2,839,835 |
| uc80-0.9.0 | speed | PASS | 2,976 | 16,460 | 2,834,525 |
| z88dk-80cc | size | PASS | 7,953 | 17,013 | 4,227,556 |
| z88dk-80cc | speed | PASS | 7,892 | 17,013 | 2,710,030 |
| z88dk-sccz80 | size | PASS | 8,057 | 17,013 | 4,392,214 |
| z88dk-sccz80 | speed | PASS | 8,138 | 17,013 | 4,379,031 |
| z88dk-zsdcc | size | PASS | 7,698 | 17,013 | 1,285,696 |
| z88dk-zsdcc | speed | PASS | 7,726 | 17,013 | 1,282,228 |

## colrm

command · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/usr.bin/colrm/colrm.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 837 | 22 | 89,812 |
| llvm-z80 | speed | PASS | 877 | 22 | 87,165 |
| sdcc | size | PASS | 815 | 23 | 122,357 |
| sdcc | speed | PASS | 829 | 23 | 121,483 |
| uc80 | -O0 | PASS | 814 | 22 | 89,543 |
| uc80 | default | PASS | 742 | 22 | 85,638 |
| uc80 | size | PASS | 735 | 22 | 91,859 |
| uc80 | speed | PASS | 746 | 22 | 86,835 |
| uc80-0.10.3 | size | PASS | 735 | 22 | 91,859 |
| uc80-0.10.3 | speed | PASS | 746 | 22 | 86,835 |
| uc80-0.8.0 | default | PASS | 742 | 22 | 85,638 |
| uc80-0.9.0 | size | PASS | 735 | 22 | 91,859 |
| uc80-0.9.0 | speed | PASS | 746 | 22 | 86,835 |
| z88dk-80cc | size | PASS | 6,576 | 651 | 262,158 |
| z88dk-80cc | speed | PASS | 6,547 | 651 | 247,998 |
| z88dk-sccz80 | size | PASS | 6,650 | 651 | 323,589 |
| z88dk-sccz80 | speed | PASS | 6,681 | 651 | 297,774 |
| z88dk-zsdcc | size | PASS | 6,449 | 651 | 258,297 |
| z88dk-zsdcc | speed | PASS | 6,468 | 651 | 250,036 |

## comm

command · `v7/usr/src/cmd/comm.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,096 | 47 | 173,097 |
| llvm-z80 | speed | PASS | 4,440 | 45 | 168,677 |
| sdcc | size | PASS | 4,212 | 41 | 186,256 |
| sdcc | speed | PASS | 4,240 | 41 | 185,821 |
| uc80 | -O0 | PASS | 2,676 | 619 | 137,025 |
| uc80 | default | PASS | 2,599 | 619 | 133,500 |
| uc80 | size | PASS | 2,538 | 619 | 134,904 |
| uc80 | speed | PASS | 2,589 | 619 | 133,825 |
| uc80-0.10.3 | size | PASS | 2,538 | 619 | 134,904 |
| uc80-0.10.3 | speed | PASS | 2,589 | 619 | 133,825 |
| uc80-0.8.0 | default | PASS | 2,599 | 619 | 133,500 |
| uc80-0.9.0 | size | PASS | 2,538 | 619 | 134,904 |
| uc80-0.9.0 | speed | PASS | 2,597 | 619 | 133,945 |
| z88dk-80cc | size | PASS | 7,603 | 667 | 248,680 |
| z88dk-80cc | speed | PASS | 7,622 | 667 | 245,899 |
| z88dk-sccz80 | size | PASS | 7,597 | 667 | 279,114 |
| z88dk-sccz80 | speed | PASS | 7,628 | 667 | 264,600 |
| z88dk-zsdcc | size | PASS | 7,565 | 667 | 240,225 |
| z88dk-zsdcc | speed | PASS | 7,613 | 667 | 234,177 |

## cribbage

extract · `bsd/.ref-BSD-4_2/usr/src/games/cribbage/score.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,865 | 82 | 537,328 |
| llvm-z80 | speed | PASS | 4,825 | 80 | 462,505 |
| sdcc | size | PASS | 4,089 | 74 | 595,821 |
| sdcc | speed | PASS | 4,106 | 74 | 577,626 |
| uc80 | -O0 | PASS | 2,410 | 118 | 420,389 |
| uc80 | default | PASS | 2,372 | 118 | 388,442 |
| uc80 | size | PASS | 2,344 | 118 | 399,542 |
| uc80 | speed | PASS | 2,364 | 116 | 377,106 |
| uc80-0.10.3 | size | PASS | 2,344 | 118 | 399,542 |
| uc80-0.10.3 | speed | PASS | 2,364 | 116 | 377,106 |
| uc80-0.8.0 | default | PASS | 2,372 | 118 | 388,442 |
| uc80-0.9.0 | size | PASS | 2,344 | 118 | 399,542 |
| uc80-0.9.0 | speed | PASS | 2,369 | 116 | 381,490 |
| z88dk-80cc | size | PASS | 7,695 | 715 | 740,207 |
| z88dk-80cc | speed | PASS | 7,615 | 715 | 696,947 |
| z88dk-sccz80 | size | PASS | 7,719 | 715 | 1,044,124 |
| z88dk-sccz80 | speed | PASS | 7,872 | 715 | 763,616 |
| z88dk-zsdcc | size | PASS | 7,500 | 715 | 471,056 |
| z88dk-zsdcc | speed | PASS | 7,500 | 715 | 460,002 |

## d_abs

libF77 · `v7/usr/src/libF77/d_abs.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,643 | 6 | 1,011,789 |
| llvm-z80 | speed | PASS | 4,622 | 6 | 1,010,712 |
| sdcc | size | PASS | 5,057 | 2 | 1,392,801 |
| sdcc | speed | PASS | 5,053 | 2 | 1,392,728 |
| uc80 | -O0 | PASS | 2,923 | 46 | 437,850 |
| uc80 | default | PASS | 2,897 | 46 | 435,792 |
| uc80 | size | PASS | 2,580 | 34 | 641,052 |
| uc80 | speed | PASS | 5,247 | 31 | 204,313 |
| uc80-0.10.3 | size | PASS | 2,580 | 34 | 641,052 |
| uc80-0.10.3 | speed | PASS | 5,247 | 31 | 204,313 |
| uc80-0.8.0 | default | PASS | 2,897 | 46 | 435,792 |
| uc80-0.9.0 | size | PASS | 2,580 | 34 | 641,052 |
| uc80-0.9.0 | speed | PASS | 5,247 | 31 | 288,000 |
| z88dk-80cc | size | PASS | 7,492 | 651 | 454,300 |
| z88dk-80cc | speed | PASS | 7,540 | 651 | 455,816 |
| z88dk-sccz80 | size | PASS | 7,536 | 651 | 432,441 |
| z88dk-sccz80 | speed | PASS | 7,532 | 651 | 431,595 |
| z88dk-zsdcc | size | PASS | 7,207 | 651 | 630,143 |
| z88dk-zsdcc | speed | PASS | 7,236 | 651 | 633,149 |

## d_cnjg

libF77 · `v7/usr/src/libF77/d_cnjg.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,293 | 2 | 445,893 |
| llvm-z80 | speed | PASS | 3,220 | 2 | 336,084 |
| sdcc | size | PASS | 5,182 | 0 | 739,635 |
| sdcc | speed | PASS | 5,179 | 0 | 739,580 |
| uc80 | -O0 | PASS | 2,785 | 62 | 242,743 |
| uc80 | default | PASS | 2,767 | 62 | 241,709 |
| uc80 | size | PASS | 2,572 | 50 | 345,373 |
| uc80 | speed | PASS | 5,248 | 47 | 116,551 |
| uc80-0.10.3 | size | PASS | 2,572 | 50 | 345,373 |
| uc80-0.10.3 | speed | PASS | 5,248 | 47 | 116,551 |
| uc80-0.8.0 | default | PASS | 2,767 | 62 | 241,709 |
| uc80-0.9.0 | size | PASS | 2,572 | 50 | 345,373 |
| uc80-0.9.0 | speed | PASS | 5,504 | 47 | 145,930 |
| z88dk-80cc | size | PASS | 7,456 | 651 | 252,089 |
| z88dk-80cc | speed | PASS | 7,516 | 651 | 252,447 |
| z88dk-sccz80 | size | PASS | 7,486 | 651 | 247,918 |
| z88dk-sccz80 | speed | PASS | 7,489 | 651 | 247,590 |
| z88dk-zsdcc | size | PASS | 7,343 | 651 | 345,427 |
| z88dk-zsdcc | speed | PASS | 7,354 | 651 | 349,019 |

## d_int

libF77 · `v7/usr/src/libF77/d_int.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,289 | 2 | 1,002,693 |
| llvm-z80 | speed | PASS | 4,241 | 2 | 996,721 |
| sdcc | size | PASS | 5,036 | 2 | 1,424,377 |
| sdcc | speed | PASS | 5,032 | 2 | 1,424,304 |
| uc80 | -O0 | PASS | 2,643 | 44 | 510,861 |
| uc80 | default | PASS | 2,630 | 44 | 509,464 |
| uc80 | size | PASS | 2,415 | 34 | 728,600 |
| uc80 | speed | PASS | 5,247 | 29 | 240,819 |
| uc80-0.10.3 | size | PASS | 2,415 | 34 | 728,600 |
| uc80-0.10.3 | speed | PASS | 5,247 | 29 | 240,819 |
| uc80-0.8.0 | default | PASS | 2,630 | 44 | 509,464 |
| uc80-0.9.0 | size | PASS | 2,415 | 34 | 728,600 |
| uc80-0.9.0 | speed | PASS | 5,247 | 29 | 432,414 |
| z88dk-80cc | size | PASS | 7,312 | 651 | 487,089 |
| z88dk-80cc | speed | PASS | 7,338 | 651 | 488,038 |
| z88dk-sccz80 | size | PASS | 7,366 | 651 | 468,128 |
| z88dk-sccz80 | speed | PASS | 7,362 | 651 | 467,282 |
| z88dk-zsdcc | size | PASS | 7,234 | 651 | 641,440 |
| z88dk-zsdcc | speed | PASS | 7,254 | 651 | 645,971 |

## d_lg10

libF77 · `v7/usr/src/libF77/d_lg10.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 8,488 | 4 | 2,236,548 |
| llvm-z80 | speed | PASS | 8,452 | 4 | 2,233,601 |
| sdcc | size | PASS | 7,638 | 4 | 2,467,997 |
| sdcc | speed | PASS | 7,634 | 4 | 2,467,946 |
| uc80 | -O0 | PASS | 4,404 | 326 | 1,416,057 |
| uc80 | default | PASS | 4,389 | 326 | 1,410,855 |
| uc80 | size | PASS | 4,141 | 316 | 2,716,705 |
| uc80 | speed | PASS | 6,989 | 311 | 906,307 |
| uc80-0.10.3 | size | PASS | 4,141 | 316 | 2,716,705 |
| uc80-0.10.3 | speed | PASS | 6,989 | 311 | 906,307 |
| uc80-0.8.0 | default | PASS | 4,372 | 326 | 1,468,542 |
| uc80-0.9.0 | size | PASS | 4,141 | 316 | 2,716,705 |
| uc80-0.9.0 | speed | PASS | 6,956 | 311 | 1,007,151 |
| z88dk-80cc | size | PASS | 9,658 | 651 | 633,444 |
| z88dk-80cc | speed | PASS | 9,684 | 651 | 633,931 |
| z88dk-sccz80 | size | PASS | 9,712 | 651 | 616,592 |
| z88dk-sccz80 | speed | PASS | 9,708 | 651 | 616,175 |
| z88dk-zsdcc | size | PASS | 7,707 | 651 | 1,420,108 |
| z88dk-zsdcc | speed | PASS | 7,735 | 651 | 1,415,908 |

## d_mod

libF77 · `v7/usr/src/libF77/d_mod.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,947 | 8 | 1,281,942 |
| llvm-z80 | speed | PASS | 5,922 | 8 | 1,273,729 |
| sdcc | size | PASS | 6,940 | 2 | 2,125,690 |
| sdcc | speed | PASS | 6,936 | 2 | 2,125,617 |
| uc80 | -O0 | PASS | 3,774 | 67 | 749,316 |
| uc80 | default | PASS | 3,756 | 67 | 747,850 |
| uc80 | size | PASS | 3,414 | 59 | 1,090,271 |
| uc80 | speed | PASS | 6,527 | 55 | 351,907 |
| uc80-0.10.3 | size | PASS | 3,414 | 59 | 1,090,271 |
| uc80-0.10.3 | speed | PASS | 6,527 | 55 | 351,907 |
| uc80-0.8.0 | default | PASS | 3,739 | 67 | 756,264 |
| uc80-0.9.0 | size | PASS | 3,414 | 59 | 1,090,271 |
| uc80-0.9.0 | speed | PASS | 6,527 | 55 | 524,981 |
| z88dk-80cc | size | PASS | 8,509 | 651 | 626,983 |
| z88dk-80cc | speed | PASS | 8,541 | 651 | 628,259 |
| z88dk-sccz80 | size | PASS | 8,430 | 651 | 597,004 |
| z88dk-sccz80 | speed | PASS | 8,426 | 651 | 596,158 |
| z88dk-zsdcc | size | PASS | 7,714 | 651 | 961,563 |
| z88dk-zsdcc | speed | PASS | 7,709 | 651 | 964,922 |

## d_nint

libF77 · `v7/usr/src/libF77/d_nint.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,487 | 8 | 1,125,130 |
| llvm-z80 | speed | PASS | 5,542 | 8 | 1,121,250 |
| sdcc | size | PASS | 6,037 | 2 | 1,652,707 |
| sdcc | speed | PASS | 6,034 | 2 | 1,652,612 |
| uc80 | -O0 | PASS | 3,498 | 63 | 595,616 |
| uc80 | default | PASS | 3,474 | 63 | 593,473 |
| uc80 | size | PASS | 3,138 | 53 | 834,464 |
| uc80 | speed | PASS | 6,015 | 48 | 265,394 |
| uc80-0.10.3 | size | PASS | 3,138 | 53 | 834,464 |
| uc80-0.10.3 | speed | PASS | 6,015 | 48 | 265,394 |
| uc80-0.8.0 | default | PASS | 3,457 | 63 | 602,279 |
| uc80-0.9.0 | size | PASS | 3,138 | 53 | 834,464 |
| uc80-0.9.0 | speed | PASS | 6,271 | 48 | 418,726 |
| z88dk-80cc | size | PASS | 7,944 | 651 | 541,474 |
| z88dk-80cc | speed | PASS | 7,986 | 651 | 542,570 |
| z88dk-sccz80 | size | PASS | 7,964 | 651 | 517,397 |
| z88dk-sccz80 | speed | PASS | 7,960 | 651 | 516,551 |
| z88dk-zsdcc | size | PASS | 7,556 | 651 | 715,041 |
| z88dk-zsdcc | speed | PASS | 7,600 | 651 | 724,762 |

## d_prod

libF77 · `v7/usr/src/libF77/d_prod.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,298 | 6 | 1,193,308 |
| llvm-z80 | speed | PASS | 4,274 | 6 | 1,192,314 |
| sdcc | size | PASS | 5,097 | 2 | 1,707,782 |
| sdcc | speed | PASS | 5,093 | 2 | 1,707,709 |
| uc80 | -O0 | PASS | 2,707 | 48 | 505,999 |
| uc80 | default | PASS | 2,692 | 48 | 503,645 |
| uc80 | size | PASS | 2,447 | 40 | 830,401 |
| uc80 | speed | PASS | 5,247 | 33 | 231,060 |
| uc80-0.10.3 | size | PASS | 2,447 | 40 | 830,401 |
| uc80-0.10.3 | speed | PASS | 5,247 | 33 | 231,060 |
| uc80-0.8.0 | default | PASS | 2,692 | 48 | 503,645 |
| uc80-0.9.0 | size | PASS | 2,447 | 40 | 830,401 |
| uc80-0.9.0 | speed | PASS | 5,247 | 33 | 320,561 |
| z88dk-80cc | size | PASS | 7,346 | 651 | 513,198 |
| z88dk-80cc | speed | PASS | 7,380 | 651 | 513,592 |
| z88dk-sccz80 | size | PASS | 7,374 | 651 | 489,462 |
| z88dk-sccz80 | speed | PASS | 7,370 | 651 | 488,616 |
| z88dk-zsdcc | size | PASS | 7,229 | 651 | 794,130 |
| z88dk-zsdcc | speed | PASS | 7,192 | 651 | 785,193 |

## dd

extract · `v7/usr/src/cmd/dd.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,849 | 2 | 282,408 |
| llvm-z80 | speed | PASS | 4,009 | 2 | 281,763 |
| sdcc | size | PASS | 3,725 | 14 | 273,592 |
| sdcc | speed | PASS | 3,729 | 14 | 273,574 |
| uc80 | -O0 | PASS | 2,841 | 20 | 57,932 |
| uc80 | default | PASS | 2,822 | 20 | 57,695 |
| uc80 | size | PASS | 2,526 | 20 | 78,853 |
| uc80 | speed | PASS | 2,930 | 18 | 58,072 |
| uc80-0.10.3 | size | PASS | 2,526 | 20 | 78,853 |
| uc80-0.10.3 | speed | PASS | 2,930 | 18 | 58,072 |
| uc80-0.8.0 | default | PASS | 2,822 | 20 | 57,695 |
| uc80-0.9.0 | size | PASS | 2,526 | 20 | 78,853 |
| uc80-0.9.0 | speed | PASS | 2,830 | 20 | 58,695 |
| z88dk-80cc | size | PASS | 7,156 | 653 | 154,953 |
| z88dk-80cc | speed | PASS | 7,161 | 653 | 155,308 |
| z88dk-sccz80 | size | PASS | 7,172 | 653 | 151,171 |
| z88dk-sccz80 | speed | PASS | 7,163 | 653 | 147,498 |
| z88dk-zsdcc | size | PASS | 7,029 | 665 | 145,434 |
| z88dk-zsdcc | speed | PASS | 7,049 | 665 | 146,351 |

## echo

command · `v7/usr/src/cmd/echo.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 416 | 51 | 10,405 |
| llvm-z80 | speed | PASS | 391 | 51 | 10,063 |
| sdcc | size | PASS | 368 | 55 | 9,480 |
| sdcc | speed | PASS | 371 | 55 | 9,402 |
| uc80 | -O0 | PASS | 368 | 79 | 8,734 |
| uc80 | default | PASS | 357 | 79 | 8,609 |
| uc80 | size | PASS | 354 | 79 | 8,276 |
| uc80 | speed | PASS | 356 | 79 | 8,249 |
| uc80-0.10.3 | size | PASS | 354 | 79 | 8,276 |
| uc80-0.10.3 | speed | PASS | 356 | 79 | 8,249 |
| uc80-0.8.0 | default | PASS | 357 | 79 | 8,609 |
| uc80-0.9.0 | size | PASS | 354 | 79 | 8,276 |
| uc80-0.9.0 | speed | PASS | 356 | 79 | 8,249 |
| z88dk-80cc | size | PASS | 6,076 | 651 | 43,776 |
| z88dk-80cc | speed | PASS | 6,051 | 651 | 43,850 |
| z88dk-sccz80 | size | PASS | 6,055 | 651 | 49,282 |
| z88dk-sccz80 | speed | PASS | 6,063 | 651 | 47,719 |
| z88dk-zsdcc | size | PASS | 6,025 | 651 | 43,909 |
| z88dk-zsdcc | speed | PASS | 6,029 | 651 | 43,572 |

## ecvt

libc · `v7/usr/src/libc/gen/ecvt.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 7,154 | 104 | 252,455 |
| llvm-z80 | speed | PASS | 7,222 | 108 | 248,859 |
| sdcc | size | PASS | 7,785 | 80 | 581,820 |
| sdcc | speed | PASS | 7,723 | 80 | 580,928 |
| uc80 | -O0 | PASS | 6,270 | 197 | 309,067 |
| uc80 | default | PASS | 6,211 | 197 | 308,336 |
| uc80 | size | PASS | 5,540 | 187 | 330,023 |
| uc80 | speed | PASS | 8,807 | 185 | 168,446 |
| uc80-0.10.3 | size | PASS | 5,540 | 187 | 330,023 |
| uc80-0.10.3 | speed | PASS | 8,807 | 185 | 168,446 |
| uc80-0.8.0 | default | PASS | 6,194 | 197 | 314,230 |
| uc80-0.9.0 | size | PASS | 5,540 | 187 | 330,023 |
| uc80-0.9.0 | speed | PASS | 8,551 | 185 | 178,163 |
| z88dk-80cc | size | PASS | 9,160 | 731 | 159,777 |
| z88dk-80cc | speed | PASS | 9,148 | 731 | 159,047 |
| z88dk-sccz80 | size | PASS | 9,032 | 731 | 164,289 |
| z88dk-sccz80 | speed | PASS | 9,052 | 731 | 162,914 |
| z88dk-zsdcc | size | WRONG | 8,483 | 731 | — |
| z88dk-zsdcc | speed | WRONG | 8,636 | 731 | — |

## exp

libm · `v7/usr/src/libm/exp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | WRONG | 6,870 | 18 | — |
| llvm-z80 | speed | WRONG | 6,886 | 18 | — |
| sdcc | size | WRONG | 7,607 | 42 | — |
| sdcc | speed | WRONG | 7,623 | 42 | — |
| uc80 | -O0 | WRONG | 5,838 | 111 | — |
| uc80 | default | WRONG | 5,773 | 111 | — |
| uc80 | size | WRONG | 5,269 | 99 | — |
| uc80 | speed | WRONG | 8,950 | 99 | — |
| uc80-0.10.3 | size | WRONG | 5,269 | 99 | — |
| uc80-0.10.3 | speed | WRONG | 8,950 | 99 | — |
| uc80-0.8.0 | default | WRONG | 5,756 | 111 | — |
| uc80-0.9.0 | size | WRONG | 5,269 | 99 | — |
| uc80-0.9.0 | speed | WRONG | 8,854 | 99 | — |
| z88dk-80cc | size | PASS | 9,273 | 653 | 885,089 |
| z88dk-80cc | speed | PASS | 9,279 | 653 | 886,438 |
| z88dk-sccz80 | size | PASS | 9,205 | 653 | 863,577 |
| z88dk-sccz80 | speed | PASS | 9,185 | 653 | 862,497 |
| z88dk-zsdcc | size | WRONG | 8,185 | 653 | — |
| z88dk-zsdcc | speed | WRONG | 8,445 | 653 | — |

## expand

command · `bsd/.ref-BSD-4_2/usr/src/ucb/expand.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 1,225 | 738 | 203,903 |
| llvm-z80 | speed | PASS | 1,323 | 738 | 162,976 |
| sdcc | size | PASS | 1,216 | 740 | 184,601 |
| sdcc | speed | PASS | 1,351 | 740 | 212,604 |
| uc80 | -O0 | PASS | 1,330 | 799 | 152,250 |
| uc80 | default | PASS | 1,275 | 799 | 148,384 |
| uc80 | size | PASS | 1,199 | 799 | 168,289 |
| uc80 | speed | PASS | 1,261 | 799 | 149,017 |
| uc80-0.10.3 | size | PASS | 1,199 | 799 | 168,289 |
| uc80-0.10.3 | speed | PASS | 1,261 | 799 | 149,017 |
| uc80-0.8.0 | default | PASS | 1,275 | 799 | 148,384 |
| uc80-0.9.0 | size | PASS | 1,199 | 799 | 168,289 |
| uc80-0.9.0 | speed | PASS | 1,283 | 799 | 149,017 |
| z88dk-80cc | size | PASS | 6,912 | 1,365 | 407,462 |
| z88dk-80cc | speed | PASS | 6,885 | 1,365 | 401,890 |
| z88dk-sccz80 | size | PASS | 8,556 | 1,365 | 499,784 |
| z88dk-sccz80 | speed | PASS | 8,568 | 1,365 | 475,874 |
| z88dk-zsdcc | size | PASS | 6,798 | 1,365 | 368,576 |
| z88dk-zsdcc | speed | PASS | 6,793 | 1,365 | 345,866 |

## factor

command · `bsd/.ref-BSD-4_2/usr/src/games/factor.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,720 | 85 | 246,307 |
| llvm-z80 | speed | PASS | 3,768 | 72 | 225,700 |
| sdcc | size | PASS | 3,851 | 73 | 281,882 |
| sdcc | speed | PASS | 3,929 | 73 | 283,240 |
| uc80 | -O0 | PASS | 2,440 | 84 | 143,669 |
| uc80 | default | PASS | 2,422 | 84 | 142,010 |
| uc80 | size | PASS | 2,321 | 84 | 144,204 |
| uc80 | speed | PASS | 2,419 | 84 | 129,791 |
| uc80-0.10.3 | size | PASS | 2,321 | 84 | 144,204 |
| uc80-0.10.3 | speed | PASS | 2,419 | 84 | 129,791 |
| uc80-0.8.0 | default | PASS | 2,422 | 84 | 142,010 |
| uc80-0.9.0 | size | PASS | 2,321 | 84 | 144,204 |
| uc80-0.9.0 | speed | PASS | 2,439 | 84 | 140,229 |
| z88dk-80cc | size | PASS | 7,184 | 701 | 257,532 |
| z88dk-80cc | speed | PASS | 7,171 | 701 | 254,468 |
| z88dk-sccz80 | size | PASS | 7,121 | 701 | 286,233 |
| z88dk-sccz80 | speed | PASS | 7,124 | 701 | 270,539 |
| z88dk-zsdcc | size | BUILD | — | — | — |
| z88dk-zsdcc | speed | PASS | 7,292 | 701 | 267,318 |

## ffs

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/ffs.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,255 | 2 | 309,802 |
| llvm-z80 | speed | PASS | 3,271 | 6 | 359,231 |
| sdcc | size | PASS | 3,130 | 2 | 83,240 |
| sdcc | speed | PASS | 3,129 | 2 | 82,279 |
| uc80 | -O0 | PASS | 1,707 | 12 | 127,789 |
| uc80 | default | PASS | 1,695 | 12 | 127,136 |
| uc80 | size | PASS | 1,690 | 12 | 139,691 |
| uc80 | speed | PASS | 1,700 | 12 | 123,076 |
| uc80-0.10.3 | size | PASS | 1,690 | 12 | 139,691 |
| uc80-0.10.3 | speed | PASS | 1,700 | 12 | 123,076 |
| uc80-0.8.0 | default | PASS | 1,695 | 12 | 127,136 |
| uc80-0.9.0 | size | PASS | 1,690 | 12 | 139,691 |
| uc80-0.9.0 | speed | PASS | 1,695 | 12 | 127,136 |
| z88dk-80cc | size | PASS | 6,659 | 653 | 172,406 |
| z88dk-80cc | speed | PASS | 6,686 | 653 | 183,118 |
| z88dk-sccz80 | size | PASS | 6,685 | 653 | 291,253 |
| z88dk-sccz80 | speed | PASS | 6,690 | 653 | 289,243 |
| z88dk-zsdcc | size | PASS | 6,629 | 653 | 136,939 |
| z88dk-zsdcc | speed | PASS | 6,625 | 653 | 136,979 |

## fgets

libc · `v7/usr/src/libc/stdio/fgets.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 521 | 10 | 115,277 |
| llvm-z80 | speed | PASS | 575 | 10 | 121,362 |
| sdcc | size | PASS | 535 | 4 | 146,101 |
| sdcc | speed | PASS | 536 | 4 | 145,161 |
| uc80 | -O0 | PASS | 494 | 32 | 131,852 |
| uc80 | default | PASS | 472 | 32 | 128,915 |
| uc80 | size | PASS | 466 | 32 | 124,313 |
| uc80 | speed | PASS | 461 | 32 | 118,728 |
| uc80-0.10.3 | size | PASS | 466 | 32 | 124,313 |
| uc80-0.10.3 | speed | PASS | 461 | 32 | 118,728 |
| uc80-0.8.0 | default | PASS | 472 | 32 | 128,915 |
| uc80-0.9.0 | size | PASS | 466 | 32 | 124,313 |
| uc80-0.9.0 | speed | PASS | 466 | 32 | 125,238 |
| z88dk-80cc | size | PASS | 6,247 | 651 | 294,683 |
| z88dk-80cc | speed | PASS | 6,219 | 651 | 286,458 |
| z88dk-sccz80 | size | PASS | 6,177 | 651 | 307,179 |
| z88dk-sccz80 | speed | PASS | 6,167 | 651 | 296,563 |
| z88dk-zsdcc | size | PASS | 6,166 | 651 | 275,789 |
| z88dk-zsdcc | speed | PASS | 6,167 | 651 | 268,035 |

## fgrep

command · `v7/usr/src/cmd/fgrep.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 6,550 | 4,186 | 1,121,529 |
| llvm-z80 | speed | PASS | 6,935 | 4,186 | 1,014,960 |
| sdcc | size | PASS | 6,624 | 4,182 | 758,736 |
| sdcc | speed | PASS | 6,643 | 4,182 | 759,646 |
| uc80 | -O0 | PASS | 5,154 | 5,263 | 563,846 |
| uc80 | default | PASS | 4,910 | 5,263 | 551,807 |
| uc80 | size | PASS | 4,744 | 5,263 | 607,805 |
| uc80 | speed | PASS | 4,907 | 5,263 | 521,822 |
| uc80-0.10.3 | size | PASS | 4,744 | 5,263 | 607,805 |
| uc80-0.10.3 | speed | PASS | 4,907 | 5,263 | 521,822 |
| uc80-0.8.0 | default | PASS | 4,910 | 5,263 | 551,807 |
| uc80-0.9.0 | size | PASS | 4,744 | 5,263 | 607,805 |
| uc80-0.9.0 | speed | PASS | 4,915 | 5,263 | 525,122 |
| z88dk-80cc | size | WRONG | 10,162 | 4,787 | — |
| z88dk-80cc | speed | WRONG | 10,043 | 4,787 | — |
| z88dk-sccz80 | size | PASS | 10,214 | 4,787 | 1,522,618 |
| z88dk-sccz80 | speed | PASS | 10,508 | 4,787 | 1,218,298 |
| z88dk-zsdcc | size | PASS | 10,281 | 4,787 | 884,831 |
| z88dk-zsdcc | speed | PASS | 10,325 | 4,787 | 886,783 |

## floor

libm · `v7/usr/src/libm/floor.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,753 | 16 | 626,922 |
| llvm-z80 | speed | PASS | 5,763 | 16 | 626,425 |
| sdcc | size | PASS | 6,208 | 4 | 969,308 |
| sdcc | speed | PASS | 6,217 | 4 | 969,694 |
| uc80 | -O0 | PASS | 5,013 | 107 | 317,486 |
| uc80 | default | PASS | 4,983 | 107 | 316,412 |
| uc80 | size | PASS | 4,504 | 95 | 380,155 |
| uc80 | speed | PASS | 7,789 | 92 | 155,412 |
| uc80-0.10.3 | size | PASS | 4,504 | 95 | 380,155 |
| uc80-0.10.3 | speed | PASS | 7,789 | 92 | 155,412 |
| uc80-0.8.0 | default | PASS | 4,966 | 107 | 324,672 |
| uc80-0.9.0 | size | PASS | 4,504 | 95 | 380,155 |
| uc80-0.9.0 | speed | PASS | 7,533 | 92 | 167,944 |
| z88dk-80cc | size | TIMEOUT | 8,403 | 651 | — |
| z88dk-80cc | speed | PASS | 8,386 | 651 | 310,170 |
| z88dk-sccz80 | size | PASS | 8,370 | 651 | 320,368 |
| z88dk-sccz80 | speed | PASS | 8,364 | 651 | 319,783 |
| z88dk-zsdcc | size | WRONG | 7,663 | 651 | — |
| z88dk-zsdcc | speed | WRONG | 7,719 | 651 | — |

## fold

command · `bsd/.ref-BSD-4_2/usr/src/ucb/fold.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 857 | 21 | 144,956 |
| llvm-z80 | speed | PASS | 880 | 21 | 144,484 |
| sdcc | size | PASS | 988 | 23 | 282,577 |
| sdcc | speed | PASS | 1,000 | 23 | 213,030 |
| uc80 | -O0 | PASS | 1,031 | 593 | 143,966 |
| uc80 | default | PASS | 973 | 593 | 136,068 |
| uc80 | size | PASS | 946 | 593 | 142,332 |
| uc80 | speed | PASS | 987 | 593 | 137,153 |
| uc80-0.10.3 | size | PASS | 946 | 593 | 142,332 |
| uc80-0.10.3 | speed | PASS | 987 | 593 | 137,153 |
| uc80-0.8.0 | default | PASS | 973 | 593 | 136,068 |
| uc80-0.9.0 | size | PASS | 946 | 593 | 142,332 |
| uc80-0.9.0 | speed | PASS | 973 | 593 | 137,173 |
| z88dk-80cc | size | PASS | 6,691 | 653 | 536,204 |
| z88dk-80cc | speed | PASS | 6,726 | 653 | 546,250 |
| z88dk-sccz80 | size | PASS | 8,396 | 653 | 624,190 |
| z88dk-sccz80 | speed | PASS | 8,439 | 653 | 583,081 |
| z88dk-zsdcc | size | PASS | 6,708 | 653 | 477,144 |
| z88dk-zsdcc | speed | PASS | 6,729 | 653 | 420,296 |

## fortune

command · `v7/usr/src/games/fortune.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 2,828 | 1,004 | 352,235 |
| llvm-z80 | speed | PASS | 2,839 | 1,004 | 341,368 |
| sdcc | size | PASS | 3,107 | 1,022 | 696,455 |
| sdcc | speed | PASS | 3,108 | 1,022 | 695,772 |
| uc80 | -O0 | PASS | 2,535 | 1,130 | 383,774 |
| uc80 | default | PASS | 2,482 | 1,130 | 380,237 |
| uc80 | size | PASS | 2,355 | 1,130 | 381,443 |
| uc80 | speed | PASS | 2,654 | 1,128 | 265,784 |
| uc80-0.10.3 | size | PASS | 2,355 | 1,130 | 381,443 |
| uc80-0.10.3 | speed | PASS | 2,654 | 1,128 | 265,784 |
| uc80-0.8.0 | default | PASS | 2,465 | 1,130 | 387,496 |
| uc80-0.9.0 | size | PASS | 2,355 | 1,130 | 381,443 |
| uc80-0.9.0 | speed | PASS | 2,736 | 1,128 | 320,447 |
| z88dk-80cc | size | PASS | 8,077 | 1,653 | 392,684 |
| z88dk-80cc | speed | PASS | 8,069 | 1,653 | 382,787 |
| z88dk-sccz80 | size | PASS | 9,681 | 1,653 | 528,636 |
| z88dk-sccz80 | speed | PASS | 9,690 | 1,653 | 475,155 |
| z88dk-zsdcc | size | PASS | 7,433 | 1,653 | 441,293 |
| z88dk-zsdcc | speed | PASS | 7,470 | 1,653 | 429,837 |

## fputs

libc · `v7/usr/src/libc/stdio/fputs.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 249 | 38 | 56,199 |
| llvm-z80 | speed | PASS | 244 | 38 | 45,963 |
| sdcc | size | PASS | 429 | 80 | 46,021 |
| sdcc | speed | PASS | 430 | 80 | 45,671 |
| uc80 | -O0 | PASS | 238 | 12 | 63,532 |
| uc80 | default | PASS | 227 | 12 | 62,242 |
| uc80 | size | PASS | 227 | 12 | 61,082 |
| uc80 | speed | PASS | 265 | 10 | 60,745 |
| uc80-0.10.3 | size | PASS | 227 | 12 | 61,082 |
| uc80-0.10.3 | speed | PASS | 265 | 10 | 60,745 |
| uc80-0.8.0 | default | PASS | 227 | 12 | 62,242 |
| uc80-0.9.0 | size | PASS | 227 | 12 | 61,082 |
| uc80-0.9.0 | speed | PASS | 227 | 12 | 61,082 |
| z88dk-80cc | size | PASS | 6,062 | 653 | 178,142 |
| z88dk-80cc | speed | PASS | 6,068 | 653 | 175,407 |
| z88dk-sccz80 | size | PASS | 6,063 | 653 | 177,815 |
| z88dk-sccz80 | speed | PASS | 6,056 | 653 | 172,955 |
| z88dk-zsdcc | size | PASS | 6,043 | 653 | 157,436 |
| z88dk-zsdcc | speed | PASS | 6,037 | 653 | 157,186 |

## getenv

libc · `v7/usr/src/libc/gen/getenv.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 321 | 14 | 7,730 |
| llvm-z80 | speed | PASS | 321 | 14 | 7,730 |
| sdcc | size | PASS | 339 | 12 | 8,158 |
| sdcc | speed | PASS | 343 | 12 | 8,132 |
| uc80 | -O0 | PASS | 391 | 12 | 9,843 |
| uc80 | default | PASS | 375 | 12 | 9,557 |
| uc80 | size | PASS | 366 | 12 | 9,755 |
| uc80 | speed | PASS | 374 | 12 | 9,047 |
| uc80-0.10.3 | size | PASS | 366 | 12 | 9,755 |
| uc80-0.10.3 | speed | PASS | 374 | 12 | 9,047 |
| uc80-0.8.0 | default | PASS | 375 | 12 | 9,557 |
| uc80-0.9.0 | size | PASS | 366 | 12 | 9,755 |
| uc80-0.9.0 | speed | PASS | 381 | 12 | 9,621 |
| z88dk-80cc | size | PASS | 6,069 | 651 | 41,667 |
| z88dk-80cc | speed | PASS | 6,071 | 651 | 41,313 |
| z88dk-sccz80 | size | PASS | 6,056 | 651 | 48,036 |
| z88dk-sccz80 | speed | PASS | 6,064 | 651 | 44,351 |
| z88dk-zsdcc | size | PASS | 6,008 | 651 | 39,050 |
| z88dk-zsdcc | speed | PASS | 6,003 | 651 | 38,107 |

## getopt

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/stdlib/getopt.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,572 | 26 | 11,778 |
| llvm-z80 | speed | PASS | 3,583 | 26 | 11,592 |
| sdcc | size | PASS | 3,594 | 26 | 10,881 |
| sdcc | speed | PASS | 3,609 | 26 | 10,796 |
| uc80 | -O0 | PASS | 2,108 | 16 | 11,012 |
| uc80 | default | PASS | 2,078 | 16 | 10,830 |
| uc80 | size | PASS | 2,065 | 16 | 10,890 |
| uc80 | speed | PASS | 2,076 | 16 | 10,738 |
| uc80-0.10.3 | size | PASS | 2,065 | 16 | 10,890 |
| uc80-0.10.3 | speed | PASS | 2,076 | 16 | 10,738 |
| uc80-0.8.0 | default | PASS | 2,078 | 16 | 10,830 |
| uc80-0.9.0 | size | PASS | 2,065 | 16 | 10,890 |
| uc80-0.9.0 | speed | PASS | 2,076 | 16 | 10,738 |
| z88dk-80cc | size | PASS | 6,799 | 655 | 42,727 |
| z88dk-80cc | speed | PASS | 6,798 | 655 | 42,335 |
| z88dk-sccz80 | size | PASS | 6,838 | 655 | 44,596 |
| z88dk-sccz80 | speed | PASS | 6,847 | 655 | 43,872 |
| z88dk-zsdcc | size | PASS | 6,830 | 657 | 42,734 |
| z88dk-zsdcc | speed | PASS | 6,829 | 657 | 41,841 |

## gets

libc · `v7/usr/src/libc/stdio/gets.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 487 | 8 | 95,478 |
| llvm-z80 | speed | PASS | 517 | 6 | 87,843 |
| sdcc | size | PASS | 502 | 4 | 133,483 |
| sdcc | speed | PASS | 509 | 4 | 119,408 |
| uc80 | -O0 | PASS | 446 | 90 | 102,605 |
| uc80 | default | PASS | 439 | 90 | 97,714 |
| uc80 | size | PASS | 418 | 90 | 95,062 |
| uc80 | speed | PASS | 428 | 90 | 88,037 |
| uc80-0.10.3 | size | PASS | 418 | 90 | 95,062 |
| uc80-0.10.3 | speed | PASS | 428 | 90 | 88,037 |
| uc80-0.8.0 | default | PASS | 439 | 90 | 97,714 |
| uc80-0.9.0 | size | PASS | 418 | 90 | 95,062 |
| uc80-0.9.0 | speed | PASS | 433 | 90 | 94,337 |
| z88dk-80cc | size | PASS | 6,193 | 651 | 262,483 |
| z88dk-80cc | speed | PASS | 6,175 | 651 | 243,947 |
| z88dk-sccz80 | size | PASS | 6,137 | 651 | 257,815 |
| z88dk-sccz80 | speed | PASS | 6,134 | 651 | 247,665 |
| z88dk-zsdcc | size | PASS | 6,127 | 651 | 240,685 |
| z88dk-zsdcc | speed | PASS | 6,134 | 651 | 233,345 |

## grep

command · `v7/usr/src/cmd/grep.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 6,887 | 1,794 | 790,178 |
| llvm-z80 | speed | PASS | 7,416 | 1,794 | 694,599 |
| sdcc | size | PASS | 7,630 | 1,797 | 1,097,455 |
| sdcc | speed | PASS | 7,296 | 1,797 | 1,066,147 |
| uc80 | -O0 | PASS | 6,295 | 1,209 | 793,976 |
| uc80 | default | PASS | 6,109 | 1,209 | 780,933 |
| uc80 | size | PASS | 5,684 | 1,209 | 774,876 |
| uc80 | speed | PASS | 6,113 | 1,207 | 726,922 |
| uc80-0.10.3 | size | PASS | 5,684 | 1,209 | 774,876 |
| uc80-0.10.3 | speed | PASS | 6,113 | 1,207 | 726,922 |
| uc80-0.8.0 | default | WRONG | 6,113 | 1,209 | — |
| uc80-0.9.0 | size | PASS | 5,684 | 1,209 | 774,876 |
| uc80-0.9.0 | speed | PASS | 6,179 | 1,207 | 754,486 |
| z88dk-80cc | size | WRONG | 11,424 | 1,740 | — |
| z88dk-80cc | speed | WRONG | 11,180 | 1,740 | — |
| z88dk-sccz80 | size | PASS | 11,624 | 1,740 | 1,536,495 |
| z88dk-sccz80 | speed | PASS | 11,967 | 1,740 | 1,400,634 |
| z88dk-zsdcc | size | PASS | 10,778 | 1,740 | 1,343,434 |
| z88dk-zsdcc | speed | BUILD | — | — | — |

## hangman

command · `v7/usr/src/games/hangman.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 6,499 | 274 | 551,352 |
| llvm-z80 | speed | PASS | 6,759 | 274 | 528,833 |
| sdcc | size | PASS | 8,240 | 270 | 551,413 |
| sdcc | speed | PASS | 8,270 | 270 | 550,608 |
| uc80 | -O0 | PASS | 6,708 | 712 | 360,412 |
| uc80 | default | PASS | 6,597 | 712 | 355,793 |
| uc80 | size | PASS | 6,146 | 700 | 358,225 |
| uc80 | speed | PASS | 9,319 | 698 | 340,444 |
| uc80-0.10.3 | size | PASS | 6,146 | 700 | 358,225 |
| uc80-0.10.3 | speed | PASS | 9,319 | 698 | 340,444 |
| uc80-0.8.0 | default | PASS | 6,580 | 712 | 356,325 |
| uc80-0.9.0 | size | PASS | 6,146 | 700 | 358,225 |
| uc80-0.9.0 | speed | PASS | 9,319 | 698 | 344,165 |
| z88dk-80cc | size | PASS | 13,646 | 741 | 804,182 |
| z88dk-80cc | speed | PASS | 13,751 | 741 | 807,541 |
| z88dk-sccz80 | size | PASS | 13,700 | 741 | 862,196 |
| z88dk-sccz80 | speed | PASS | 13,740 | 741 | 829,869 |
| z88dk-zsdcc | size | PASS | 11,391 | 741 | 744,299 |
| z88dk-zsdcc | speed | PASS | 11,448 | 741 | 742,136 |

## head

command · `bsd/.ref-BSD-4_2/usr/src/ucb/head.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,683 | 24 | 55,339 |
| llvm-z80 | speed | PASS | 3,761 | 24 | 53,498 |
| sdcc | size | PASS | 3,757 | 24 | 64,911 |
| sdcc | speed | PASS | 3,710 | 24 | 64,395 |
| uc80 | -O0 | PASS | 2,251 | 1,119 | 50,331 |
| uc80 | default | PASS | 2,205 | 1,119 | 49,729 |
| uc80 | size | PASS | 2,182 | 1,119 | 49,090 |
| uc80 | speed | PASS | 2,207 | 1,119 | 48,851 |
| uc80-0.10.3 | size | PASS | 2,182 | 1,119 | 49,090 |
| uc80-0.10.3 | speed | PASS | 2,207 | 1,119 | 48,851 |
| uc80-0.8.0 | default | PASS | 2,205 | 1,119 | 49,729 |
| uc80-0.9.0 | size | PASS | 2,182 | 1,119 | 49,090 |
| uc80-0.9.0 | speed | PASS | 2,202 | 1,119 | 49,081 |
| z88dk-80cc | size | PASS | 7,126 | 655 | 103,098 |
| z88dk-80cc | speed | PASS | 7,096 | 655 | 102,385 |
| z88dk-sccz80 | size | PASS | 7,127 | 655 | 118,305 |
| z88dk-sccz80 | speed | PASS | 7,181 | 655 | 110,582 |
| z88dk-zsdcc | size | PASS | 6,982 | 655 | 97,910 |
| z88dk-zsdcc | speed | PASS | 6,959 | 655 | 95,708 |

## hypot

libm · `v7/usr/src/libm/hypot.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 10,280 | 16 | 2,596,669 |
| llvm-z80 | speed | PASS | 10,294 | 16 | 2,593,337 |
| sdcc | size | PASS | 7,623 | 6 | 3,252,406 |
| sdcc | speed | PASS | 7,620 | 6 | 3,252,375 |
| uc80 | -O0 | PASS | 4,545 | 73 | 733,602 |
| uc80 | default | PASS | 4,501 | 73 | 731,949 |
| uc80 | size | PASS | 3,784 | 61 | 1,161,182 |
| uc80 | speed | PASS | 7,556 | 61 | 479,607 |
| uc80-0.10.3 | size | PASS | 3,784 | 61 | 1,161,182 |
| uc80-0.10.3 | speed | PASS | 7,556 | 61 | 479,607 |
| uc80-0.8.0 | default | PASS | 4,484 | 73 | 738,354 |
| uc80-0.9.0 | size | PASS | 3,784 | 61 | 1,161,182 |
| uc80-0.9.0 | speed | PASS | 7,300 | 61 | 503,678 |
| z88dk-80cc | size | PASS | 9,850 | 651 | 875,438 |
| z88dk-80cc | speed | PASS | 9,872 | 651 | 876,904 |
| z88dk-sccz80 | size | PASS | 9,794 | 651 | 889,473 |
| z88dk-sccz80 | speed | PASS | 9,788 | 651 | 888,888 |
| z88dk-zsdcc | size | PASS | 7,809 | 651 | 1,816,092 |
| z88dk-zsdcc | speed | PASS | 7,931 | 651 | 1,781,107 |

## i_dim

libF77 · `v7/usr/src/libF77/i_dim.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,369 | 12 | 759,000 |
| llvm-z80 | speed | PASS | 3,387 | 12 | 756,747 |
| sdcc | size | PASS | 3,270 | 4 | 759,432 |
| sdcc | speed | PASS | 3,269 | 4 | 759,311 |
| uc80 | -O0 | PASS | 2,230 | 20 | 291,709 |
| uc80 | default | PASS | 2,226 | 20 | 291,721 |
| uc80 | size | PASS | 2,226 | 24 | 295,485 |
| uc80 | speed | PASS | 2,226 | 20 | 291,721 |
| uc80-0.10.3 | size | PASS | 2,226 | 24 | 295,485 |
| uc80-0.10.3 | speed | PASS | 2,226 | 20 | 291,721 |
| uc80-0.8.0 | default | PASS | 2,228 | 20 | 291,731 |
| uc80-0.9.0 | size | PASS | 2,226 | 24 | 295,485 |
| uc80-0.9.0 | speed | PASS | 2,226 | 20 | 291,721 |
| z88dk-80cc | size | PASS | 6,811 | 651 | 380,449 |
| z88dk-80cc | speed | PASS | 6,833 | 651 | 380,744 |
| z88dk-sccz80 | size | PASS | 6,697 | 651 | 384,554 |
| z88dk-sccz80 | speed | PASS | 6,707 | 651 | 384,125 |
| z88dk-zsdcc | size | PASS | 6,758 | 651 | 373,271 |
| z88dk-zsdcc | speed | PASS | 6,734 | 651 | 371,527 |

## i_indx

libF77 · `v7/usr/src/libF77/i_indx.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,331 | 14 | 335,682 |
| llvm-z80 | speed | PASS | 3,370 | 16 | 336,176 |
| sdcc | size | PASS | 3,338 | 0 | 336,536 |
| sdcc | speed | PASS | 3,343 | 0 | 335,366 |
| uc80 | -O0 | PASS | 1,791 | 26 | 140,893 |
| uc80 | default | PASS | 1,786 | 26 | 139,535 |
| uc80 | size | PASS | 1,778 | 26 | 138,905 |
| uc80 | speed | PASS | 1,784 | 26 | 133,835 |
| uc80-0.10.3 | size | PASS | 1,778 | 26 | 138,905 |
| uc80-0.10.3 | speed | PASS | 1,784 | 26 | 133,835 |
| uc80-0.8.0 | default | PASS | 1,788 | 26 | 139,545 |
| uc80-0.9.0 | size | PASS | 1,778 | 26 | 138,905 |
| uc80-0.9.0 | speed | PASS | 1,787 | 26 | 138,290 |
| z88dk-80cc | size | PASS | 6,857 | 651 | 266,326 |
| z88dk-80cc | speed | PASS | 6,822 | 651 | 265,549 |
| z88dk-sccz80 | size | PASS | 6,910 | 651 | 399,721 |
| z88dk-sccz80 | speed | PASS | 6,923 | 651 | 351,478 |
| z88dk-zsdcc | size | PASS | 6,811 | 651 | 251,092 |
| z88dk-zsdcc | speed | PASS | 6,820 | 651 | 236,986 |

## i_mod

libF77 · `v7/usr/src/libF77/i_mod.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,571 | 8 | 656,932 |
| llvm-z80 | speed | PASS | 3,586 | 8 | 656,254 |
| sdcc | size | PASS | 3,492 | 4 | 744,054 |
| sdcc | speed | PASS | 3,490 | 4 | 743,955 |
| uc80 | -O0 | PASS | 2,617 | 32 | 287,245 |
| uc80 | default | PASS | 2,608 | 32 | 287,149 |
| uc80 | size | PASS | 2,326 | 36 | 497,097 |
| uc80 | speed | PASS | 2,608 | 32 | 287,149 |
| uc80-0.10.3 | size | PASS | 2,326 | 36 | 497,097 |
| uc80-0.10.3 | speed | PASS | 2,608 | 32 | 287,149 |
| uc80-0.8.0 | default | PASS | 2,610 | 32 | 287,159 |
| uc80-0.9.0 | size | PASS | 2,326 | 36 | 497,097 |
| uc80-0.9.0 | speed | PASS | 2,608 | 32 | 287,149 |
| z88dk-80cc | size | PASS | 6,753 | 651 | 374,903 |
| z88dk-80cc | speed | PASS | 6,769 | 651 | 373,801 |
| z88dk-sccz80 | size | PASS | 6,699 | 651 | 381,571 |
| z88dk-sccz80 | speed | PASS | 6,699 | 651 | 381,571 |
| z88dk-zsdcc | size | PASS | 6,797 | 651 | 382,751 |
| z88dk-zsdcc | speed | PASS | 6,775 | 651 | 378,323 |

## i_sign

libF77 · `v7/usr/src/libF77/i_sign.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,345 | 8 | 1,208,219 |
| llvm-z80 | speed | PASS | 3,385 | 8 | 1,207,733 |
| sdcc | size | PASS | 3,258 | 4 | 1,207,108 |
| sdcc | speed | PASS | 3,257 | 4 | 1,206,987 |
| uc80 | -O0 | PASS | 2,246 | 28 | 438,748 |
| uc80 | default | PASS | 2,233 | 28 | 438,201 |
| uc80 | size | PASS | 2,225 | 28 | 439,983 |
| uc80 | speed | PASS | 2,233 | 28 | 438,201 |
| uc80-0.10.3 | size | PASS | 2,225 | 28 | 439,983 |
| uc80-0.10.3 | speed | PASS | 2,233 | 28 | 438,201 |
| uc80-0.8.0 | default | PASS | 2,235 | 28 | 438,211 |
| uc80-0.9.0 | size | PASS | 2,225 | 28 | 439,983 |
| uc80-0.9.0 | speed | PASS | 2,233 | 28 | 438,201 |
| z88dk-80cc | size | PASS | 6,761 | 651 | 571,087 |
| z88dk-80cc | speed | PASS | 6,773 | 651 | 569,809 |
| z88dk-sccz80 | size | PASS | 6,689 | 651 | 581,517 |
| z88dk-sccz80 | speed | PASS | 6,689 | 651 | 581,517 |
| z88dk-zsdcc | size | PASS | 6,746 | 651 | 568,639 |
| z88dk-zsdcc | speed | PASS | 6,723 | 651 | 566,917 |

## icvt

libI77 · `v7/usr/src/libI77/fmtlib.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 966 | 27 | 375,031 |
| llvm-z80 | speed | PASS | 988 | 29 | 372,777 |
| sdcc | size | PASS | 1,119 | 13 | 2,251,085 |
| sdcc | speed | PASS | 1,113 | 13 | 2,236,393 |
| uc80 | -O0 | PASS | 1,052 | 43 | 434,844 |
| uc80 | default | PASS | 1,030 | 43 | 433,268 |
| uc80 | size | PASS | 633 | 43 | 2,979,389 |
| uc80 | speed | PASS | 1,029 | 43 | 432,768 |
| uc80-0.10.3 | size | PASS | 633 | 43 | 2,979,389 |
| uc80-0.10.3 | speed | PASS | 1,029 | 43 | 432,768 |
| uc80-0.8.0 | default | PASS | 1,030 | 43 | 433,268 |
| uc80-0.9.0 | size | PASS | 633 | 43 | 2,979,389 |
| uc80-0.9.0 | speed | PASS | 1,030 | 43 | 433,268 |
| z88dk-80cc | size | PASS | 6,549 | 664 | 844,168 |
| z88dk-80cc | speed | PASS | 6,535 | 664 | 839,651 |
| z88dk-sccz80 | size | PASS | 6,474 | 664 | 938,611 |
| z88dk-sccz80 | speed | PASS | 6,485 | 664 | 904,520 |
| z88dk-zsdcc | size | PASS | 6,485 | 664 | 869,041 |
| z88dk-zsdcc | speed | PASS | 6,457 | 664 | 838,810 |

## index

libc · `v7/usr/src/libc/gen/index.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,218 | 40 | 52,142 |
| llvm-z80 | speed | PASS | 3,170 | 40 | 47,835 |
| sdcc | size | PASS | 3,197 | 76 | 63,909 |
| sdcc | speed | PASS | 3,194 | 76 | 63,838 |
| uc80 | -O0 | PASS | 1,605 | 16 | 32,984 |
| uc80 | default | PASS | 1,591 | 16 | 33,772 |
| uc80 | size | PASS | 1,589 | 16 | 29,492 |
| uc80 | speed | PASS | 1,579 | 16 | 25,224 |
| uc80-0.10.3 | size | PASS | 1,589 | 16 | 29,492 |
| uc80-0.10.3 | speed | PASS | 1,579 | 16 | 25,224 |
| uc80-0.8.0 | default | PASS | 1,591 | 16 | 33,772 |
| uc80-0.9.0 | size | PASS | 1,589 | 16 | 29,492 |
| uc80-0.9.0 | speed | PASS | 1,589 | 16 | 29,492 |
| z88dk-80cc | size | PASS | 6,665 | 653 | 62,700 |
| z88dk-80cc | speed | PASS | 6,680 | 653 | 60,368 |
| z88dk-sccz80 | size | PASS | 6,746 | 653 | 175,418 |
| z88dk-sccz80 | speed | PASS | 6,725 | 653 | 114,011 |
| z88dk-zsdcc | size | PASS | 6,666 | 653 | 65,184 |
| z88dk-zsdcc | speed | PASS | 6,669 | 653 | 65,634 |

## inet_addr

libc · `bsd/.ref-BSD-4_2/usr/src/lib/libc/inet/inet_addr.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,074 | 8 | 315,525 |
| llvm-z80 | speed | PASS | 4,106 | 8 | 308,636 |
| sdcc | size | PASS | 4,222 | 8 | 344,630 |
| sdcc | speed | PASS | 4,232 | 8 | 341,716 |
| uc80 | -O0 | PASS | 2,764 | 47 | 76,475 |
| uc80 | default | PASS | 2,661 | 47 | 75,023 |
| uc80 | size | PASS | 2,405 | 47 | 155,413 |
| uc80 | speed | PASS | 2,730 | 45 | 74,582 |
| uc80-0.10.3 | size | PASS | 2,405 | 47 | 155,413 |
| uc80-0.10.3 | speed | PASS | 2,730 | 45 | 74,582 |
| uc80-0.8.0 | default | PASS | 2,668 | 47 | 75,021 |
| uc80-0.9.0 | size | PASS | 2,405 | 47 | 155,413 |
| uc80-0.9.0 | speed | PASS | 2,661 | 47 | 75,023 |
| z88dk-80cc | size | PASS | 7,752 | 651 | 187,584 |
| z88dk-80cc | speed | PASS | 7,844 | 651 | 187,674 |
| z88dk-sccz80 | size | PASS | 7,788 | 651 | 200,795 |
| z88dk-sccz80 | speed | PASS | 7,784 | 651 | 192,357 |
| z88dk-zsdcc | size | PASS | 7,625 | 651 | 191,340 |
| z88dk-zsdcc | speed | PASS | 7,579 | 651 | 187,304 |

## inet_lnaof

libc · `bsd/.ref-BSD-4_2/usr/src/lib/libc/inet/inet_lnaof.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,219 | 2 | 197,383 |
| llvm-z80 | speed | PASS | 3,139 | 2 | 195,521 |
| sdcc | size | PASS | 3,161 | 32 | 197,898 |
| sdcc | speed | PASS | 3,165 | 32 | 197,880 |
| uc80 | -O0 | PASS | 1,669 | 10 | 39,104 |
| uc80 | default | PASS | 1,644 | 10 | 38,914 |
| uc80 | size | PASS | 1,621 | 10 | 39,076 |
| uc80 | speed | PASS | 1,729 | 8 | 38,277 |
| uc80-0.10.3 | size | PASS | 1,621 | 10 | 39,076 |
| uc80-0.10.3 | speed | PASS | 1,729 | 8 | 38,277 |
| uc80-0.8.0 | default | PASS | 1,644 | 10 | 38,914 |
| uc80-0.9.0 | size | PASS | 1,621 | 10 | 39,076 |
| uc80-0.9.0 | speed | PASS | 1,644 | 10 | 38,914 |
| z88dk-80cc | size | PASS | 6,708 | 651 | 110,822 |
| z88dk-80cc | speed | PASS | 6,715 | 651 | 110,602 |
| z88dk-sccz80 | size | PASS | 6,779 | 651 | 113,632 |
| z88dk-sccz80 | speed | PASS | 6,755 | 651 | 113,413 |
| z88dk-zsdcc | size | PASS | 6,657 | 651 | 109,832 |
| z88dk-zsdcc | speed | PASS | 6,647 | 651 | 109,435 |

## inet_makeaddr

libc · `bsd/.ref-BSD-4_2/usr/src/lib/libc/inet/inet_makeaddr.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,518 | 7 | 282,967 |
| llvm-z80 | speed | PASS | 3,281 | 7 | 253,662 |
| sdcc | size | PASS | 3,236 | 32 | 257,143 |
| sdcc | speed | PASS | 3,221 | 32 | 256,754 |
| uc80 | -O0 | PASS | 1,803 | 14 | 50,382 |
| uc80 | default | PASS | 1,740 | 14 | 49,874 |
| uc80 | size | PASS | 1,695 | 14 | 50,360 |
| uc80 | speed | PASS | 1,865 | 12 | 49,285 |
| uc80-0.10.3 | size | PASS | 1,695 | 14 | 50,360 |
| uc80-0.10.3 | speed | PASS | 1,865 | 12 | 49,285 |
| uc80-0.8.0 | default | PASS | 1,740 | 14 | 49,874 |
| uc80-0.9.0 | size | PASS | 1,695 | 14 | 50,360 |
| uc80-0.9.0 | speed | PASS | 1,740 | 14 | 49,874 |
| z88dk-80cc | size | PASS | 6,772 | 651 | 135,746 |
| z88dk-80cc | speed | PASS | 6,795 | 651 | 135,744 |
| z88dk-sccz80 | size | PASS | 6,831 | 651 | 139,067 |
| z88dk-sccz80 | speed | PASS | 6,827 | 651 | 138,807 |
| z88dk-zsdcc | size | PASS | 6,728 | 651 | 134,955 |
| z88dk-zsdcc | speed | PASS | 6,723 | 651 | 134,429 |

## inet_netof

libc · `bsd/.ref-BSD-4_2/usr/src/lib/libc/inet/inet_netof.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,418 | 7 | 217,041 |
| llvm-z80 | speed | PASS | 3,229 | 7 | 178,455 |
| sdcc | size | PASS | 3,169 | 32 | 180,902 |
| sdcc | speed | PASS | 3,173 | 32 | 180,884 |
| uc80 | -O0 | PASS | 1,684 | 10 | 36,900 |
| uc80 | default | PASS | 1,652 | 10 | 36,669 |
| uc80 | size | PASS | 1,629 | 10 | 36,831 |
| uc80 | speed | PASS | 1,737 | 8 | 36,032 |
| uc80-0.10.3 | size | PASS | 1,629 | 10 | 36,831 |
| uc80-0.10.3 | speed | PASS | 1,737 | 8 | 36,032 |
| uc80-0.8.0 | default | PASS | 1,652 | 10 | 36,669 |
| uc80-0.9.0 | size | PASS | 1,629 | 10 | 36,831 |
| uc80-0.9.0 | speed | PASS | 1,652 | 10 | 36,669 |
| z88dk-80cc | size | PASS | 6,726 | 651 | 104,210 |
| z88dk-80cc | speed | PASS | 6,733 | 651 | 103,990 |
| z88dk-sccz80 | size | PASS | 6,792 | 651 | 106,799 |
| z88dk-sccz80 | speed | PASS | 6,767 | 651 | 106,607 |
| z88dk-zsdcc | size | PASS | 6,665 | 651 | 103,237 |
| z88dk-zsdcc | speed | PASS | 6,652 | 651 | 102,707 |

## inet_network

libc · `bsd/.ref-BSD-4_2/usr/src/lib/libc/inet/inet_network.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,016 | 8 | 327,882 |
| llvm-z80 | speed | PASS | 4,021 | 8 | 319,961 |
| sdcc | size | PASS | 4,204 | 8 | 361,686 |
| sdcc | speed | PASS | 4,219 | 8 | 358,816 |
| uc80 | -O0 | PASS | 2,526 | 49 | 82,189 |
| uc80 | default | PASS | 2,441 | 49 | 80,870 |
| uc80 | size | PASS | 2,228 | 49 | 161,566 |
| uc80 | speed | PASS | 2,507 | 47 | 80,157 |
| uc80-0.10.3 | size | PASS | 2,228 | 49 | 161,566 |
| uc80-0.10.3 | speed | PASS | 2,507 | 47 | 80,157 |
| uc80-0.8.0 | default | PASS | 2,447 | 49 | 80,870 |
| uc80-0.9.0 | size | PASS | 2,228 | 49 | 161,566 |
| uc80-0.9.0 | speed | PASS | 2,441 | 49 | 80,870 |
| z88dk-80cc | size | PASS | 7,589 | 651 | 196,818 |
| z88dk-80cc | speed | PASS | 7,609 | 651 | 196,437 |
| z88dk-sccz80 | size | PASS | 7,613 | 651 | 219,612 |
| z88dk-sccz80 | speed | PASS | 7,613 | 651 | 210,062 |
| z88dk-zsdcc | size | PASS | 7,616 | 651 | 203,561 |
| z88dk-zsdcc | speed | PASS | 7,575 | 651 | 199,952 |

## inet_ntoa

libc · `bsd/.ref-BSD-4_2/usr/src/lib/libc/inet/inet_ntoa.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,235 | 18 | 337,989 |
| llvm-z80 | speed | PASS | 3,321 | 18 | 336,394 |
| sdcc | size | PASS | 3,243 | 50 | 338,701 |
| sdcc | speed | PASS | 3,243 | 50 | 338,701 |
| uc80 | -O0 | PASS | 1,701 | 28 | 70,935 |
| uc80 | default | PASS | 1,694 | 28 | 70,888 |
| uc80 | size | PASS | 1,694 | 28 | 70,888 |
| uc80 | speed | PASS | 1,730 | 26 | 70,407 |
| uc80-0.10.3 | size | PASS | 1,694 | 28 | 70,888 |
| uc80-0.10.3 | speed | PASS | 1,730 | 26 | 70,407 |
| uc80-0.8.0 | default | PASS | 1,694 | 28 | 70,888 |
| uc80-0.9.0 | size | PASS | 1,694 | 28 | 70,888 |
| uc80-0.9.0 | speed | PASS | 1,694 | 28 | 70,888 |
| z88dk-80cc | size | PASS | 6,769 | 669 | 191,017 |
| z88dk-80cc | speed | PASS | 6,770 | 669 | 190,705 |
| z88dk-sccz80 | size | PASS | 6,810 | 669 | 193,404 |
| z88dk-sccz80 | speed | PASS | 6,804 | 669 | 193,248 |
| z88dk-zsdcc | size | PASS | 6,766 | 669 | 190,663 |
| z88dk-zsdcc | speed | PASS | 6,760 | 669 | 190,439 |

## j0

libm · `v7/usr/src/libm/j0.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 13,923 | 84 | 3,276,509 |
| llvm-z80 | speed | PASS | 15,397 | 80 | 3,206,547 |
| sdcc | size | PASS | 11,041 | 280 | 6,701,376 |
| sdcc | speed | PASS | 11,098 | 280 | 6,703,454 |
| uc80 | -O0 | PASS | 7,071 | 407 | 1,957,438 |
| uc80 | default | PASS | 7,021 | 407 | 1,949,698 |
| uc80 | size | PASS | 6,449 | 395 | 4,447,290 |
| uc80 | speed | PASS | 10,306 | 395 | 885,308 |
| uc80-0.10.3 | size | PASS | 6,449 | 395 | 4,447,290 |
| uc80-0.10.3 | speed | PASS | 10,306 | 395 | 885,308 |
| uc80-0.8.0 | default | PASS | 7,004 | 407 | 2,060,158 |
| uc80-0.9.0 | size | PASS | 6,449 | 395 | 4,447,290 |
| uc80-0.9.0 | speed | PASS | 10,306 | 395 | 976,246 |
| z88dk-80cc | size | PASS | 13,558 | 661 | 1,221,384 |
| z88dk-80cc | speed | PASS | 13,832 | 661 | 1,267,613 |
| z88dk-sccz80 | size | PASS | 13,168 | 661 | 1,268,605 |
| z88dk-sccz80 | speed | PASS | 13,157 | 661 | 1,267,525 |
| z88dk-zsdcc | size | PASS | 9,814 | 661 | 2,885,143 |
| z88dk-zsdcc | speed | PASS | 10,670 | 661 | 3,136,140 |

## j1

libm · `v7/usr/src/libm/j1.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 14,063 | 88 | 3,381,551 |
| llvm-z80 | speed | PASS | 15,642 | 82 | 3,312,504 |
| sdcc | size | PASS | 11,152 | 288 | 6,859,780 |
| sdcc | speed | PASS | 11,228 | 288 | 6,861,723 |
| uc80 | -O0 | PASS | 7,209 | 411 | 2,066,336 |
| uc80 | default | PASS | 7,144 | 411 | 2,057,276 |
| uc80 | size | PASS | 6,555 | 399 | 4,105,506 |
| uc80 | speed | PASS | 10,562 | 399 | 907,119 |
| uc80-0.10.3 | size | PASS | 6,555 | 399 | 4,105,506 |
| uc80-0.10.3 | speed | PASS | 10,562 | 399 | 907,119 |
| uc80-0.8.0 | default | PASS | 7,127 | 411 | 2,167,785 |
| uc80-0.9.0 | size | PASS | 6,555 | 399 | 4,105,506 |
| uc80-0.9.0 | speed | PASS | 10,306 | 399 | 996,943 |
| z88dk-80cc | size | PASS | 13,741 | 661 | 1,249,244 |
| z88dk-80cc | speed | PASS | 14,015 | 661 | 1,288,888 |
| z88dk-sccz80 | size | PASS | 13,329 | 661 | 1,294,035 |
| z88dk-sccz80 | speed | PASS | 13,318 | 661 | 1,292,955 |
| z88dk-zsdcc | size | PASS | 10,040 | 661 | 2,986,879 |
| z88dk-zsdcc | speed | BUILD | — | — | — |

## join

command · `v7/usr/src/cmd/join.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,414 | 1,385 | 255,236 |
| llvm-z80 | speed | PASS | 5,836 | 1,383 | 236,870 |
| sdcc | size | PASS | 6,198 | 1,371 | 303,356 |
| sdcc | speed | PASS | 6,232 | 1,371 | 302,798 |
| uc80 | -O0 | PASS | 4,328 | 1,389 | 245,513 |
| uc80 | default | PASS | 4,197 | 1,389 | 242,260 |
| uc80 | size | PASS | 3,968 | 1,389 | 250,508 |
| uc80 | speed | PASS | 4,147 | 1,387 | 235,252 |
| uc80-0.10.3 | size | PASS | 3,968 | 1,389 | 250,508 |
| uc80-0.10.3 | speed | PASS | 4,147 | 1,387 | 235,252 |
| uc80-0.8.0 | default | PASS | 4,197 | 1,389 | 242,260 |
| uc80-0.9.0 | size | PASS | 3,968 | 1,389 | 250,508 |
| uc80-0.9.0 | speed | PASS | 4,155 | 1,387 | 236,528 |
| z88dk-80cc | size | PASS | 9,654 | 1,931 | 357,067 |
| z88dk-80cc | speed | PASS | 9,553 | 1,931 | 357,288 |
| z88dk-sccz80 | size | PASS | 9,619 | 1,931 | 514,236 |
| z88dk-sccz80 | speed | PASS | 9,814 | 1,931 | 441,877 |
| z88dk-zsdcc | size | PASS | 9,428 | 1,931 | 341,495 |
| z88dk-zsdcc | speed | PASS | 9,510 | 1,931 | 336,856 |

## l3

libc · `v7/usr/src/libc/gen/l3.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 436 | 2 | 32,220 |
| llvm-z80 | speed | PASS | 426 | 4 | 30,663 |
| sdcc | size | PASS | 382 | 0 | 72,312 |
| sdcc | speed | PASS | 380 | 0 | 72,153 |
| uc80 | -O0 | PASS | 278 | 126 | 35,790 |
| uc80 | default | PASS | 264 | 126 | 33,711 |
| uc80 | size | PASS | 258 | 126 | 33,001 |
| uc80 | speed | PASS | 245 | 126 | 29,998 |
| uc80-0.10.3 | size | PASS | 258 | 126 | 33,001 |
| uc80-0.10.3 | speed | PASS | 245 | 126 | 29,998 |
| uc80-0.8.0 | default | PASS | 264 | 126 | 33,711 |
| uc80-0.9.0 | size | PASS | 258 | 126 | 33,001 |
| uc80-0.9.0 | speed | PASS | 259 | 126 | 32,910 |
| z88dk-80cc | size | WRONG | 6,007 | 651 | — |
| z88dk-80cc | speed | WRONG | 6,010 | 651 | — |
| z88dk-sccz80 | size | PASS | 6,141 | 651 | 161,038 |
| z88dk-sccz80 | speed | PASS | 6,140 | 651 | 156,208 |
| z88dk-zsdcc | size | PASS | 5,931 | 651 | 127,257 |
| z88dk-zsdcc | speed | PASS | 5,939 | 651 | 128,082 |

## log

libm · `v7/usr/src/libm/log.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 6,827 | 22 | 2,112,791 |
| llvm-z80 | speed | PASS | 6,901 | 22 | 2,108,897 |
| sdcc | size | PASS | 7,513 | 46 | 3,858,002 |
| sdcc | speed | PASS | 7,500 | 46 | 3,761,825 |
| uc80 | -O0 | PASS | 4,908 | 93 | 1,420,073 |
| uc80 | default | PASS | 4,835 | 93 | 1,413,982 |
| uc80 | size | PASS | 4,339 | 81 | 2,314,580 |
| uc80 | speed | PASS | 8,113 | 81 | 670,854 |
| uc80-0.10.3 | size | PASS | 4,339 | 81 | 2,314,580 |
| uc80-0.10.3 | speed | PASS | 8,113 | 81 | 670,854 |
| uc80-0.8.0 | default | PASS | 4,818 | 93 | 1,466,041 |
| uc80-0.9.0 | size | PASS | 4,339 | 81 | 2,314,580 |
| uc80-0.9.0 | speed | PASS | 8,113 | 81 | 770,825 |
| z88dk-80cc | size | PASS | 9,161 | 653 | 850,384 |
| z88dk-80cc | speed | PASS | 9,186 | 653 | 853,270 |
| z88dk-sccz80 | size | PASS | 9,117 | 653 | 849,368 |
| z88dk-sccz80 | speed | PASS | 9,100 | 653 | 848,288 |
| z88dk-zsdcc | size | WRONG | 8,167 | 653 | — |
| z88dk-zsdcc | speed | WRONG | 8,410 | 653 | — |

## look

command · `v7/usr/src/cmd/look.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 1,490 | 649 | 122,414 |
| llvm-z80 | speed | PASS | 1,626 | 649 | 111,116 |
| sdcc | size | PASS | 4,521 | 647 | 107,414 |
| sdcc | speed | PASS | 4,564 | 647 | 106,641 |
| uc80 | -O0 | PASS | 2,958 | 653 | 94,309 |
| uc80 | default | PASS | 2,810 | 653 | 90,508 |
| uc80 | size | PASS | 2,776 | 653 | 94,311 |
| uc80 | speed | PASS | 2,819 | 653 | 88,344 |
| uc80-0.10.3 | size | PASS | 2,776 | 653 | 94,311 |
| uc80-0.10.3 | speed | PASS | 2,819 | 653 | 88,344 |
| uc80-0.8.0 | default | PASS | 2,810 | 653 | 90,508 |
| uc80-0.9.0 | size | PASS | 2,776 | 653 | 94,311 |
| uc80-0.9.0 | speed | PASS | 2,813 | 653 | 89,560 |
| z88dk-80cc | size | TIMEOUT | 8,015 | 1,209 | — |
| z88dk-80cc | speed | WRONG | 8,013 | 1,209 | — |
| z88dk-sccz80 | size | PASS | 7,872 | 1,209 | 213,986 |
| z88dk-sccz80 | speed | PASS | 7,915 | 1,209 | 192,317 |
| z88dk-zsdcc | size | BUILD | — | — | — |
| z88dk-zsdcc | speed | PASS | 7,844 | 1,209 | 151,684 |

## ls-mode

extract · `v7/usr/src/cmd/ls.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 362 | 104 | 226,928 |
| llvm-z80 | speed | PASS | 444 | 104 | 269,545 |
| sdcc | size | PASS | 311 | 104 | 136,904 |
| sdcc | speed | PASS | 313 | 104 | 136,038 |
| uc80 | -O0 | PASS | 326 | 14 | 214,102 |
| uc80 | default | PASS | 318 | 14 | 200,546 |
| uc80 | size | PASS | 313 | 14 | 202,321 |
| uc80 | speed | PASS | 317 | 14 | 194,783 |
| uc80-0.10.3 | size | PASS | 313 | 14 | 202,321 |
| uc80-0.10.3 | speed | PASS | 317 | 14 | 194,783 |
| uc80-0.8.0 | default | PASS | 318 | 14 | 200,546 |
| uc80-0.9.0 | size | PASS | 313 | 14 | 202,321 |
| uc80-0.9.0 | speed | PASS | 318 | 14 | 200,546 |
| z88dk-80cc | size | PASS | 6,010 | 653 | 467,733 |
| z88dk-80cc | speed | PASS | 6,008 | 653 | 459,308 |
| z88dk-sccz80 | size | PASS | 6,006 | 653 | 664,612 |
| z88dk-sccz80 | speed | PASS | 6,025 | 653 | 560,407 |
| z88dk-zsdcc | size | PASS | 5,971 | 653 | 446,188 |
| z88dk-zsdcc | speed | PASS | 5,976 | 653 | 441,168 |

## make-suffix

extract · `v7/usr/src/cmd/make/misc.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 416 | 6 | 13,747 |
| llvm-z80 | speed | PASS | 610 | 7 | 15,262 |
| sdcc | size | PASS | 494 | 14 | 17,265 |
| sdcc | speed | PASS | 496 | 14 | 17,478 |
| uc80 | -O0 | PASS | 410 | 44 | 19,268 |
| uc80 | default | PASS | 405 | 44 | 18,453 |
| uc80 | size | PASS | 388 | 44 | 18,686 |
| uc80 | speed | PASS | 556 | 42 | 16,014 |
| uc80-0.10.3 | size | PASS | 388 | 44 | 18,686 |
| uc80-0.10.3 | speed | PASS | 556 | 42 | 16,014 |
| uc80-0.8.0 | default | PASS | 405 | 44 | 18,453 |
| uc80-0.9.0 | size | PASS | 388 | 44 | 18,686 |
| uc80-0.9.0 | speed | PASS | 406 | 44 | 18,112 |
| z88dk-80cc | size | PASS | 6,125 | 651 | 50,223 |
| z88dk-80cc | speed | PASS | 6,099 | 651 | 47,696 |
| z88dk-sccz80 | size | PASS | 6,207 | 651 | 65,420 |
| z88dk-sccz80 | speed | PASS | 6,204 | 651 | 58,843 |
| z88dk-zsdcc | size | PASS | 6,086 | 665 | 44,409 |
| z88dk-zsdcc | speed | PASS | 6,105 | 665 | 44,206 |

## memccpy

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/memccpy.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 423 | 108 | 63,880 |
| llvm-z80 | speed | PASS | 447 | 110 | 62,168 |
| sdcc | size | PASS | 381 | 140 | 49,364 |
| sdcc | speed | PASS | 384 | 140 | 49,348 |
| uc80 | -O0 | PASS | 351 | 12 | 60,754 |
| uc80 | default | PASS | 335 | 12 | 60,428 |
| uc80 | size | PASS | 335 | 12 | 60,302 |
| uc80 | speed | PASS | 328 | 12 | 55,262 |
| uc80-0.10.3 | size | PASS | 335 | 12 | 60,302 |
| uc80-0.10.3 | speed | PASS | 328 | 12 | 55,262 |
| uc80-0.8.0 | default | PASS | 335 | 12 | 60,428 |
| uc80-0.9.0 | size | PASS | 335 | 12 | 60,302 |
| uc80-0.9.0 | speed | PASS | 333 | 12 | 58,412 |
| z88dk-80cc | size | PASS | 6,043 | 653 | 145,757 |
| z88dk-80cc | speed | PASS | 6,056 | 653 | 141,051 |
| z88dk-sccz80 | size | PASS | 6,045 | 653 | 162,680 |
| z88dk-sccz80 | speed | PASS | 6,041 | 653 | 155,290 |
| z88dk-zsdcc | size | PASS | 6,021 | 653 | 133,344 |
| z88dk-zsdcc | speed | PASS | 6,018 | 653 | 133,100 |

## memchr

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/memchr.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,334 | 43 | 118,924 |
| llvm-z80 | speed | PASS | 3,344 | 44 | 120,210 |
| sdcc | size | PASS | 3,234 | 76 | 72,339 |
| sdcc | speed | PASS | 3,233 | 76 | 72,228 |
| uc80 | -O0 | PASS | 1,657 | 16 | 76,834 |
| uc80 | default | PASS | 1,642 | 16 | 76,952 |
| uc80 | size | PASS | 1,642 | 16 | 77,912 |
| uc80 | speed | PASS | 1,628 | 16 | 64,874 |
| uc80-0.10.3 | size | PASS | 1,642 | 16 | 77,912 |
| uc80-0.10.3 | speed | PASS | 1,628 | 16 | 64,874 |
| uc80-0.8.0 | default | PASS | 1,642 | 16 | 76,952 |
| uc80-0.9.0 | size | PASS | 1,642 | 16 | 77,912 |
| uc80-0.9.0 | speed | PASS | 1,633 | 16 | 66,782 |
| z88dk-80cc | size | PASS | 6,703 | 653 | 92,120 |
| z88dk-80cc | speed | PASS | 6,716 | 653 | 79,858 |
| z88dk-sccz80 | size | PASS | 6,758 | 653 | 151,658 |
| z88dk-sccz80 | speed | PASS | 6,753 | 653 | 128,461 |
| z88dk-zsdcc | size | PASS | 6,688 | 653 | 63,124 |
| z88dk-zsdcc | speed | PASS | 6,688 | 653 | 62,074 |

## memcmp

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/memcmp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,381 | 84 | 166,163 |
| llvm-z80 | speed | PASS | 3,379 | 86 | 178,963 |
| sdcc | size | PASS | 3,233 | 76 | 73,840 |
| sdcc | speed | PASS | 3,231 | 76 | 73,729 |
| uc80 | -O0 | PASS | 1,706 | 16 | 109,000 |
| uc80 | default | PASS | 1,690 | 16 | 107,598 |
| uc80 | size | PASS | 1,691 | 16 | 106,648 |
| uc80 | speed | PASS | 1,686 | 16 | 95,570 |
| uc80-0.10.3 | size | PASS | 1,691 | 16 | 106,648 |
| uc80-0.10.3 | speed | PASS | 1,686 | 16 | 95,570 |
| uc80-0.8.0 | default | PASS | 1,690 | 16 | 107,598 |
| uc80-0.9.0 | size | PASS | 1,691 | 16 | 106,648 |
| uc80-0.9.0 | speed | PASS | 1,691 | 16 | 106,648 |
| z88dk-80cc | size | WRONG | 6,734 | 653 | — |
| z88dk-80cc | speed | WRONG | 6,732 | 653 | — |
| z88dk-sccz80 | size | PASS | 6,792 | 653 | 224,020 |
| z88dk-sccz80 | speed | PASS | 6,785 | 653 | 175,183 |
| z88dk-zsdcc | size | PASS | 6,705 | 653 | 83,496 |
| z88dk-zsdcc | speed | PASS | 6,698 | 653 | 81,506 |

## memcpy

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/memcpy.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 374 | 106 | 51,990 |
| llvm-z80 | speed | PASS | 376 | 104 | 44,400 |
| sdcc | size | PASS | 352 | 140 | 43,886 |
| sdcc | speed | PASS | 357 | 140 | 43,730 |
| uc80 | -O0 | PASS | 322 | 14 | 56,834 |
| uc80 | default | PASS | 310 | 14 | 56,658 |
| uc80 | size | PASS | 306 | 14 | 53,722 |
| uc80 | speed | PASS | 298 | 14 | 48,038 |
| uc80-0.10.3 | size | PASS | 306 | 14 | 53,722 |
| uc80-0.10.3 | speed | PASS | 298 | 14 | 48,038 |
| uc80-0.8.0 | default | PASS | 310 | 14 | 56,658 |
| uc80-0.9.0 | size | PASS | 306 | 14 | 53,722 |
| uc80-0.9.0 | speed | PASS | 306 | 14 | 53,722 |
| z88dk-80cc | size | PASS | 6,024 | 653 | 141,803 |
| z88dk-80cc | speed | PASS | 6,031 | 653 | 131,737 |
| z88dk-sccz80 | size | PASS | 6,041 | 653 | 160,910 |
| z88dk-sccz80 | speed | PASS | 6,037 | 653 | 157,614 |
| z88dk-zsdcc | size | PASS | 6,005 | 653 | 130,126 |
| z88dk-zsdcc | speed | PASS | 6,002 | 653 | 129,922 |

## memset

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/memset.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 306 | 68 | 47,995 |
| llvm-z80 | speed | PASS | 347 | 66 | 37,414 |
| sdcc | size | PASS | 350 | 140 | 42,562 |
| sdcc | speed | PASS | 355 | 140 | 42,398 |
| uc80 | -O0 | PASS | 276 | 12 | 54,606 |
| uc80 | default | PASS | 266 | 12 | 54,442 |
| uc80 | size | PASS | 263 | 12 | 51,682 |
| uc80 | speed | PASS | 260 | 12 | 48,442 |
| uc80-0.10.3 | size | PASS | 263 | 12 | 51,682 |
| uc80-0.10.3 | speed | PASS | 260 | 12 | 48,442 |
| uc80-0.8.0 | default | PASS | 266 | 12 | 54,442 |
| uc80-0.9.0 | size | PASS | 263 | 12 | 51,682 |
| uc80-0.9.0 | speed | PASS | 263 | 12 | 51,682 |
| z88dk-80cc | size | PASS | 6,012 | 653 | 138,530 |
| z88dk-80cc | speed | PASS | 6,019 | 653 | 140,014 |
| z88dk-sccz80 | size | PASS | 6,021 | 653 | 156,046 |
| z88dk-sccz80 | speed | PASS | 6,021 | 653 | 156,046 |
| z88dk-zsdcc | size | PASS | 5,987 | 653 | 128,622 |
| z88dk-zsdcc | speed | PASS | 5,984 | 653 | 128,418 |

## mktemp

libc · `v7/usr/src/libc/gen/mktemp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 404 | 10 | 11,886 |
| llvm-z80 | speed | PASS | 411 | 6 | 11,291 |
| sdcc | size | PASS | 469 | 2 | 18,028 |
| sdcc | speed | PASS | 477 | 2 | 17,992 |
| uc80 | -O0 | PASS | 344 | 28 | 12,966 |
| uc80 | default | PASS | 331 | 28 | 12,777 |
| uc80 | size | PASS | 337 | 28 | 13,138 |
| uc80 | speed | PASS | 374 | 28 | 12,827 |
| uc80-0.10.3 | size | PASS | 337 | 28 | 13,138 |
| uc80-0.10.3 | speed | PASS | 374 | 28 | 12,827 |
| uc80-0.8.0 | default | PASS | 331 | 28 | 12,777 |
| uc80-0.9.0 | size | PASS | 337 | 28 | 13,138 |
| uc80-0.9.0 | speed | PASS | 348 | 28 | 12,998 |
| z88dk-80cc | size | PASS | 6,130 | 653 | 44,318 |
| z88dk-80cc | speed | PASS | 6,157 | 653 | 44,369 |
| z88dk-sccz80 | size | PASS | 6,029 | 653 | 47,637 |
| z88dk-sccz80 | speed | PASS | 6,029 | 653 | 46,704 |
| z88dk-zsdcc | size | PASS | 6,034 | 653 | 44,191 |
| z88dk-zsdcc | speed | PASS | 6,029 | 653 | 44,141 |

## number

command · `bsd/.ref-BSD-4_2/usr/src/games/number.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,539 | 210 | 100,305 |
| llvm-z80 | speed | PASS | 4,863 | 210 | 92,754 |
| sdcc | size | PASS | 4,495 | 247 | 99,985 |
| sdcc | speed | PASS | 4,520 | 247 | 100,248 |
| uc80 | -O0 | PASS | 5,720 | 420 | 105,979 |
| uc80 | default | PASS | 5,664 | 420 | 104,509 |
| uc80 | size | PASS | 5,653 | 420 | 104,578 |
| uc80 | speed | PASS | 5,682 | 420 | 103,644 |
| uc80-0.10.3 | size | PASS | 5,653 | 420 | 104,578 |
| uc80-0.10.3 | speed | PASS | 5,682 | 420 | 103,644 |
| uc80-0.8.0 | default | PASS | 5,664 | 420 | 104,509 |
| uc80-0.9.0 | size | PASS | 5,653 | 420 | 104,578 |
| uc80-0.9.0 | speed | PASS | 5,661 | 420 | 104,239 |
| z88dk-80cc | size | PASS | 9,044 | 753 | 240,125 |
| z88dk-80cc | speed | PASS | 8,990 | 753 | 238,756 |
| z88dk-sccz80 | size | PASS | 9,015 | 753 | 254,668 |
| z88dk-sccz80 | speed | PASS | 9,051 | 753 | 250,499 |
| z88dk-zsdcc | size | PASS | 8,994 | 753 | 221,157 |
| z88dk-zsdcc | speed | PASS | 9,027 | 753 | 218,737 |

## od

command · `v7/usr/src/cmd/od.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,716 | 180 | 775,586 |
| llvm-z80 | speed | PASS | 6,246 | 182 | 714,820 |
| sdcc | size | PASS | 5,970 | 175 | 3,400,510 |
| sdcc | speed | PASS | 6,027 | 175 | 3,394,949 |
| uc80 | -O0 | PASS | 4,491 | 155 | 683,363 |
| uc80 | default | PASS | 4,352 | 155 | 680,130 |
| uc80 | size | PASS | 3,756 | 155 | 5,195,378 |
| uc80 | speed | PASS | 4,344 | 155 | 665,535 |
| uc80-0.10.3 | size | PASS | 3,756 | 155 | 5,195,378 |
| uc80-0.10.3 | speed | PASS | 4,344 | 155 | 665,535 |
| uc80-0.8.0 | default | PASS | 4,352 | 155 | 680,130 |
| uc80-0.9.0 | size | PASS | 3,756 | 155 | 5,195,378 |
| uc80-0.9.0 | speed | PASS | 4,336 | 155 | 668,973 |
| z88dk-80cc | size | PASS | 9,332 | 691 | 1,405,399 |
| z88dk-80cc | speed | PASS | 9,326 | 691 | 1,417,823 |
| z88dk-sccz80 | size | PASS | 9,082 | 691 | 1,528,519 |
| z88dk-sccz80 | speed | PASS | 9,201 | 691 | 1,457,627 |
| z88dk-zsdcc | size | PASS | 8,928 | 691 | 1,425,306 |
| z88dk-zsdcc | speed | PASS | 9,062 | 691 | 1,405,645 |

## pow

libm · `v7/usr/src/libm/pow.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 10,440 | 14 | 5,808,613 |
| llvm-z80 | speed | PASS | 10,462 | 14 | 5,807,711 |
| sdcc | size | PASS | 9,049 | 8 | 6,161,631 |
| sdcc | speed | PASS | 9,047 | 8 | 6,161,570 |
| uc80 | -O0 | PASS | 5,102 | 336 | 3,379,887 |
| uc80 | default | PASS | 5,048 | 336 | 3,369,676 |
| uc80 | size | PASS | 4,672 | 324 | 6,103,554 |
| uc80 | speed | PASS | 7,417 | 321 | 2,378,916 |
| uc80-0.10.3 | size | PASS | 4,672 | 324 | 6,103,554 |
| uc80-0.10.3 | speed | PASS | 7,417 | 321 | 2,378,916 |
| uc80-0.8.0 | default | PASS | 5,031 | 336 | 3,510,236 |
| uc80-0.9.0 | size | PASS | 4,672 | 324 | 6,103,554 |
| uc80-0.9.0 | speed | PASS | 7,640 | 321 | 2,615,383 |
| z88dk-80cc | size | PASS | 10,733 | 653 | 1,446,285 |
| z88dk-80cc | speed | PASS | 10,696 | 653 | 1,446,749 |
| z88dk-sccz80 | size | PASS | 10,659 | 653 | 1,451,881 |
| z88dk-sccz80 | speed | PASS | 10,653 | 653 | 1,451,296 |
| z88dk-zsdcc | size | PASS | 8,289 | 653 | 3,568,513 |
| z88dk-zsdcc | speed | PASS | 8,396 | 653 | 3,538,740 |

## pow_di

libF77 · `v7/usr/src/libF77/pow_di.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,437 | 12 | 1,950,820 |
| llvm-z80 | speed | PASS | 5,611 | 12 | 1,866,885 |
| sdcc | size | PASS | 5,983 | 0 | 2,894,302 |
| sdcc | speed | PASS | 5,979 | 0 | 2,894,171 |
| uc80 | -O0 | PASS | 3,632 | 62 | 966,030 |
| uc80 | default | PASS | 3,571 | 62 | 958,601 |
| uc80 | size | PASS | 2,979 | 50 | 1,623,345 |
| uc80 | speed | PASS | 6,013 | 50 | 460,350 |
| uc80-0.10.3 | size | PASS | 2,979 | 50 | 1,623,345 |
| uc80-0.10.3 | speed | PASS | 6,013 | 50 | 460,350 |
| uc80-0.8.0 | default | PASS | 3,571 | 62 | 958,601 |
| uc80-0.9.0 | size | PASS | 2,979 | 50 | 1,623,345 |
| uc80-0.9.0 | speed | PASS | 6,013 | 50 | 475,968 |
| z88dk-80cc | size | PASS | 8,184 | 651 | 794,528 |
| z88dk-80cc | speed | PASS | 8,251 | 651 | 802,903 |
| z88dk-sccz80 | size | PASS | 8,175 | 651 | 823,141 |
| z88dk-sccz80 | speed | PASS | 8,175 | 651 | 823,141 |
| z88dk-zsdcc | size | PASS | 7,505 | 651 | 1,459,841 |
| z88dk-zsdcc | speed | PASS | 7,550 | 651 | 1,402,521 |

## pow_ii

libF77 · `v7/usr/src/libF77/pow_ii.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,539 | 12 | 1,086,298 |
| llvm-z80 | speed | PASS | 3,641 | 12 | 1,055,425 |
| sdcc | size | PASS | 3,606 | 0 | 1,195,864 |
| sdcc | speed | PASS | 3,603 | 0 | 1,195,776 |
| uc80 | -O0 | PASS | 2,583 | 40 | 397,211 |
| uc80 | default | PASS | 2,555 | 40 | 395,293 |
| uc80 | size | PASS | 2,356 | 40 | 761,665 |
| uc80 | speed | PASS | 2,555 | 40 | 395,293 |
| uc80-0.10.3 | size | PASS | 2,356 | 40 | 761,665 |
| uc80-0.10.3 | speed | PASS | 2,555 | 40 | 395,293 |
| uc80-0.8.0 | default | PASS | 2,560 | 40 | 395,313 |
| uc80-0.9.0 | size | PASS | 2,356 | 40 | 761,665 |
| uc80-0.9.0 | speed | PASS | 2,555 | 40 | 395,293 |
| z88dk-80cc | size | PASS | 6,927 | 651 | 566,513 |
| z88dk-80cc | speed | PASS | 6,951 | 651 | 571,212 |
| z88dk-sccz80 | size | PASS | 6,921 | 651 | 598,600 |
| z88dk-sccz80 | speed | PASS | 6,921 | 651 | 598,600 |
| z88dk-zsdcc | size | PASS | 6,916 | 651 | 572,075 |
| z88dk-zsdcc | speed | PASS | 6,945 | 651 | 579,299 |

## pow_zi

libF77 · `v7/usr/src/libF77/pow_zi.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 5,598 | 28 | 1,151,569 |
| llvm-z80 | speed | PASS | 6,424 | 28 | 1,148,112 |
| sdcc | size | PASS | 6,638 | 0 | 2,050,853 |
| sdcc | speed | PASS | 6,634 | 0 | 2,048,813 |
| uc80 | -O0 | PASS | 3,949 | 97 | 672,560 |
| uc80 | default | PASS | 3,890 | 97 | 666,959 |
| uc80 | size | PASS | 3,353 | 85 | 1,221,960 |
| uc80 | speed | PASS | 6,528 | 82 | 257,658 |
| uc80-0.10.3 | size | PASS | 3,353 | 85 | 1,221,960 |
| uc80-0.10.3 | speed | PASS | 6,528 | 82 | 257,658 |
| uc80-0.8.0 | default | PASS | 3,873 | 97 | 681,197 |
| uc80-0.9.0 | size | PASS | 3,353 | 85 | 1,221,960 |
| uc80-0.9.0 | speed | PASS | 6,528 | 82 | 297,194 |
| z88dk-80cc | size | PASS | 8,133 | 651 | 430,241 |
| z88dk-80cc | speed | PASS | 8,304 | 651 | 426,879 |
| z88dk-sccz80 | size | PASS | 8,139 | 651 | 426,353 |
| z88dk-sccz80 | speed | PASS | 8,145 | 651 | 425,492 |
| z88dk-zsdcc | size | PASS | 7,937 | 651 | 984,976 |
| z88dk-zsdcc | speed | PASS | 8,188 | 651 | 947,753 |

## printenv

command · `bsd/.ref-BSD-4_2/usr/src/ucb/printenv.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 386 | 32 | 5,020 |
| llvm-z80 | speed | PASS | 440 | 36 | 5,661 |
| sdcc | size | PASS | 3,351 | 34 | 10,000 |
| sdcc | speed | PASS | 3,306 | 34 | 9,229 |
| uc80 | -O0 | PASS | 442 | 83 | 5,693 |
| uc80 | default | PASS | 421 | 83 | 5,335 |
| uc80 | size | PASS | 415 | 83 | 5,485 |
| uc80 | speed | PASS | 416 | 83 | 5,315 |
| uc80-0.10.3 | size | PASS | 415 | 83 | 5,485 |
| uc80-0.10.3 | speed | PASS | 416 | 83 | 5,315 |
| uc80-0.8.0 | default | PASS | 421 | 83 | 5,335 |
| uc80-0.9.0 | size | PASS | 415 | 83 | 5,485 |
| uc80-0.9.0 | speed | PASS | 421 | 83 | 5,335 |
| z88dk-80cc | size | PASS | 6,540 | 651 | 29,684 |
| z88dk-80cc | speed | PASS | 6,571 | 651 | 29,793 |
| z88dk-sccz80 | size | PASS | 6,563 | 651 | 35,697 |
| z88dk-sccz80 | speed | PASS | 6,561 | 651 | 33,970 |
| z88dk-zsdcc | size | PASS | 6,509 | 651 | 28,856 |
| z88dk-zsdcc | speed | PASS | 6,506 | 651 | 28,336 |

## ptx

extract · `v7/usr/src/cmd/ptx.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,407 | 0 | 335,580 |
| llvm-z80 | speed | PASS | 3,523 | 0 | 328,687 |
| sdcc | size | PASS | 3,449 | 20 | 337,304 |
| sdcc | speed | PASS | 3,512 | 20 | 340,024 |
| uc80 | -O0 | PASS | 2,110 | 21 | 75,777 |
| uc80 | default | PASS | 2,051 | 21 | 75,203 |
| uc80 | size | PASS | 2,031 | 21 | 74,820 |
| uc80 | speed | PASS | 2,064 | 21 | 75,283 |
| uc80-0.10.3 | size | PASS | 2,031 | 21 | 74,820 |
| uc80-0.10.3 | speed | PASS | 2,064 | 21 | 75,283 |
| uc80-0.8.0 | default | PASS | 2,051 | 21 | 75,203 |
| uc80-0.9.0 | size | PASS | 2,031 | 21 | 74,820 |
| uc80-0.9.0 | speed | PASS | 2,064 | 21 | 75,283 |
| z88dk-80cc | size | WRONG | 7,041 | 651 | — |
| z88dk-80cc | speed | WRONG | 7,002 | 651 | — |
| z88dk-sccz80 | size | PASS | 7,093 | 651 | 213,779 |
| z88dk-sccz80 | speed | PASS | 7,139 | 651 | 207,719 |
| z88dk-zsdcc | size | PASS | 6,858 | 651 | 189,364 |
| z88dk-zsdcc | speed | PASS | 6,859 | 651 | 189,244 |

## puts

libc · `v7/usr/src/libc/stdio/puts.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 214 | 38 | 39,788 |
| llvm-z80 | speed | PASS | 207 | 38 | 39,162 |
| sdcc | size | PASS | 419 | 80 | 38,950 |
| sdcc | speed | PASS | 420 | 80 | 38,600 |
| uc80 | -O0 | PASS | 231 | 10 | 36,112 |
| uc80 | default | PASS | 221 | 10 | 35,172 |
| uc80 | size | PASS | 221 | 10 | 34,012 |
| uc80 | speed | PASS | 243 | 8 | 33,759 |
| uc80-0.10.3 | size | PASS | 221 | 10 | 34,012 |
| uc80-0.10.3 | speed | PASS | 243 | 8 | 33,759 |
| uc80-0.8.0 | default | PASS | 221 | 10 | 35,172 |
| uc80-0.9.0 | size | PASS | 221 | 10 | 34,012 |
| uc80-0.9.0 | speed | PASS | 221 | 10 | 34,012 |
| z88dk-80cc | size | PASS | 6,041 | 653 | 172,538 |
| z88dk-80cc | speed | PASS | 6,041 | 653 | 172,538 |
| z88dk-sccz80 | size | PASS | 6,052 | 653 | 173,381 |
| z88dk-sccz80 | speed | PASS | 6,045 | 653 | 168,521 |
| z88dk-zsdcc | size | PASS | 6,030 | 653 | 154,667 |
| z88dk-zsdcc | speed | PASS | 6,024 | 653 | 154,417 |

## qsort

libc · `v7/usr/src/libc/gen/qsort.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 1,119 | 61 | 194,675 |
| llvm-z80 | speed | PASS | 1,297 | 61 | 154,767 |
| sdcc | size | PASS | 1,191 | 56 | 175,938 |
| sdcc | speed | PASS | 1,144 | 56 | 151,460 |
| uc80 | -O0 | PASS | 1,432 | 26 | 194,035 |
| uc80 | default | PASS | 1,404 | 26 | 191,210 |
| uc80 | size | PASS | 1,291 | 26 | 198,274 |
| uc80 | speed | PASS | 1,363 | 26 | 176,852 |
| uc80-0.10.3 | size | PASS | 1,291 | 26 | 198,274 |
| uc80-0.10.3 | speed | PASS | 1,363 | 26 | 176,852 |
| uc80-0.8.0 | default | PASS | 1,404 | 26 | 191,210 |
| uc80-0.9.0 | size | PASS | 1,291 | 26 | 198,274 |
| uc80-0.9.0 | speed | PASS | 1,406 | 26 | 186,749 |
| z88dk-80cc | size | PASS | 6,975 | 655 | 275,615 |
| z88dk-80cc | speed | PASS | 6,840 | 655 | 258,504 |
| z88dk-sccz80 | size | PASS | 6,958 | 655 | 395,118 |
| z88dk-sccz80 | speed | PASS | 7,086 | 655 | 331,994 |
| z88dk-zsdcc | size | PASS | 6,718 | 655 | 271,015 |
| z88dk-zsdcc | speed | PASS | 6,732 | 655 | 219,256 |

## quiz

extract · `v7/usr/src/games/quiz.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,785 | 10 | 211,539 |
| llvm-z80 | speed | PASS | 4,229 | 10 | 221,527 |
| sdcc | size | PASS | 3,668 | 20 | 184,790 |
| sdcc | speed | PASS | 3,684 | 20 | 181,320 |
| uc80 | -O0 | PASS | 2,230 | 21 | 113,679 |
| uc80 | default | PASS | 2,128 | 21 | 105,979 |
| uc80 | size | PASS | 2,091 | 21 | 110,792 |
| uc80 | speed | PASS | 2,244 | 19 | 103,552 |
| uc80-0.10.3 | size | PASS | 2,091 | 21 | 110,792 |
| uc80-0.10.3 | speed | PASS | 2,244 | 19 | 103,552 |
| uc80-0.8.0 | default | PASS | 2,128 | 21 | 105,979 |
| uc80-0.9.0 | size | PASS | 2,091 | 21 | 110,792 |
| uc80-0.9.0 | speed | PASS | 2,125 | 21 | 104,509 |
| z88dk-80cc | size | PASS | 7,256 | 655 | 180,958 |
| z88dk-80cc | speed | PASS | 7,304 | 655 | 196,520 |
| z88dk-sccz80 | size | PASS | 7,373 | 655 | 247,960 |
| z88dk-sccz80 | speed | PASS | 7,365 | 655 | 205,306 |
| z88dk-zsdcc | size | PASS | 7,241 | 671 | 179,312 |
| z88dk-zsdcc | speed | PASS | 7,262 | 671 | 174,544 |

## rand

libc · `v7/usr/src/libc/gen/rand.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,298 | 6 | 46,641 |
| llvm-z80 | speed | PASS | 3,298 | 6 | 46,641 |
| sdcc | size | PASS | 3,358 | 4 | 493,489 |
| sdcc | speed | PASS | 3,358 | 4 | 493,489 |
| uc80 | -O0 | PASS | 1,828 | 14 | 281,165 |
| uc80 | default | PASS | 1,818 | 14 | 280,142 |
| uc80 | size | PASS | 1,636 | 14 | 657,508 |
| uc80 | speed | PASS | 1,816 | 14 | 279,342 |
| uc80-0.10.3 | size | PASS | 1,636 | 14 | 657,508 |
| uc80-0.10.3 | speed | PASS | 1,816 | 14 | 279,342 |
| uc80-0.8.0 | default | PASS | 1,818 | 14 | 280,142 |
| uc80-0.9.0 | size | PASS | 1,636 | 14 | 657,508 |
| uc80-0.9.0 | speed | PASS | 1,818 | 14 | 280,142 |
| z88dk-80cc | size | PASS | 6,702 | 651 | 435,406 |
| z88dk-80cc | speed | PASS | 6,710 | 651 | 434,741 |
| z88dk-sccz80 | size | PASS | 6,740 | 651 | 466,590 |
| z88dk-sccz80 | speed | PASS | 6,740 | 651 | 466,590 |
| z88dk-zsdcc | size | PASS | 6,690 | 651 | 436,919 |
| z88dk-zsdcc | speed | PASS | 6,699 | 651 | 444,519 |

## rdwr

libc · `v7/usr/src/libc/stdio/rdwr.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 627 | 12 | 154,981 |
| llvm-z80 | speed | PASS | 641 | 10 | 137,064 |
| sdcc | size | PASS | 638 | 4 | 204,012 |
| sdcc | speed | PASS | 640 | 4 | 190,284 |
| uc80 | -O0 | PASS | 576 | 28 | 153,814 |
| uc80 | default | PASS | 537 | 28 | 146,969 |
| uc80 | size | PASS | 523 | 28 | 159,581 |
| uc80 | speed | PASS | 526 | 28 | 136,115 |
| uc80-0.10.3 | size | PASS | 523 | 28 | 159,581 |
| uc80-0.10.3 | speed | PASS | 526 | 28 | 136,115 |
| uc80-0.8.0 | default | PASS | 537 | 28 | 146,969 |
| uc80-0.9.0 | size | PASS | 523 | 28 | 159,581 |
| uc80-0.9.0 | speed | PASS | 536 | 28 | 143,653 |
| z88dk-80cc | size | PASS | 6,305 | 651 | 356,669 |
| z88dk-80cc | speed | PASS | 6,255 | 651 | 330,296 |
| z88dk-sccz80 | size | PASS | 6,237 | 651 | 394,729 |
| z88dk-sccz80 | speed | PASS | 6,234 | 651 | 354,102 |
| z88dk-zsdcc | size | PASS | 6,238 | 651 | 374,560 |
| z88dk-zsdcc | speed | PASS | 6,248 | 651 | 331,725 |

## refer-shell

extract · `v7/usr/src/cmd/refer/shell.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 493 | 45 | 457,560 |
| llvm-z80 | speed | PASS | 486 | 45 | 354,422 |
| sdcc | size | PASS | 487 | 44 | 453,845 |
| sdcc | speed | PASS | 497 | 44 | 490,932 |
| uc80 | -O0 | PASS | 452 | 17 | 451,311 |
| uc80 | default | PASS | 436 | 17 | 444,641 |
| uc80 | size | PASS | 430 | 17 | 472,451 |
| uc80 | speed | PASS | 432 | 17 | 438,161 |
| uc80-0.10.3 | size | PASS | 430 | 17 | 472,451 |
| uc80-0.10.3 | speed | PASS | 432 | 17 | 438,161 |
| uc80-0.8.0 | default | PASS | 436 | 17 | 444,641 |
| uc80-0.9.0 | size | PASS | 430 | 17 | 472,451 |
| uc80-0.9.0 | speed | PASS | 436 | 17 | 444,641 |
| z88dk-80cc | size | PASS | 6,178 | 651 | 654,860 |
| z88dk-80cc | speed | PASS | 6,139 | 651 | 627,966 |
| z88dk-sccz80 | size | PASS | 6,192 | 651 | 1,124,026 |
| z88dk-sccz80 | speed | PASS | 6,200 | 651 | 885,175 |
| z88dk-zsdcc | size | PASS | 6,048 | 651 | 473,325 |
| z88dk-zsdcc | speed | PASS | 6,075 | 651 | 421,552 |

## rev

command · `v7/usr/src/cmd/rev.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 809 | 274 | 316,792 |
| llvm-z80 | speed | PASS | 815 | 274 | 301,168 |
| sdcc | size | PASS | 3,780 | 274 | 359,281 |
| sdcc | speed | PASS | 3,796 | 274 | 337,809 |
| uc80 | -O0 | PASS | 2,306 | 339 | 257,273 |
| uc80 | default | PASS | 2,271 | 339 | 237,905 |
| uc80 | size | PASS | 2,259 | 339 | 233,064 |
| uc80 | speed | PASS | 2,271 | 339 | 240,120 |
| uc80-0.10.3 | size | PASS | 2,259 | 339 | 233,064 |
| uc80-0.10.3 | speed | PASS | 2,271 | 339 | 240,120 |
| uc80-0.8.0 | default | PASS | 2,271 | 339 | 237,905 |
| uc80-0.9.0 | size | PASS | 2,259 | 339 | 233,064 |
| uc80-0.9.0 | speed | PASS | 2,271 | 339 | 240,120 |
| z88dk-80cc | size | PASS | 7,002 | 909 | 751,573 |
| z88dk-80cc | speed | PASS | 6,987 | 909 | 759,123 |
| z88dk-sccz80 | size | PASS | 6,960 | 909 | 828,916 |
| z88dk-sccz80 | speed | PASS | 6,961 | 909 | 793,120 |
| z88dk-zsdcc | size | PASS | 6,953 | 909 | 648,564 |
| z88dk-zsdcc | speed | PASS | 6,964 | 909 | 624,390 |

## rindex

libc · `v7/usr/src/libc/gen/rindex.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,241 | 42 | 110,212 |
| llvm-z80 | speed | PASS | 3,195 | 42 | 76,344 |
| sdcc | size | PASS | 3,196 | 76 | 88,689 |
| sdcc | speed | PASS | 3,193 | 76 | 88,618 |
| uc80 | -O0 | PASS | 1,608 | 18 | 57,714 |
| uc80 | default | PASS | 1,596 | 18 | 59,312 |
| uc80 | size | PASS | 1,597 | 18 | 50,842 |
| uc80 | speed | PASS | 1,587 | 18 | 42,374 |
| uc80-0.10.3 | size | PASS | 1,597 | 18 | 50,842 |
| uc80-0.10.3 | speed | PASS | 1,587 | 18 | 42,374 |
| uc80-0.8.0 | default | PASS | 1,596 | 18 | 59,312 |
| uc80-0.9.0 | size | PASS | 1,597 | 18 | 50,842 |
| uc80-0.9.0 | speed | PASS | 1,597 | 18 | 50,842 |
| z88dk-80cc | size | PASS | 6,668 | 653 | 84,300 |
| z88dk-80cc | speed | PASS | 6,674 | 653 | 83,858 |
| z88dk-sccz80 | size | PASS | 6,749 | 653 | 309,428 |
| z88dk-sccz80 | speed | PASS | 6,728 | 653 | 187,983 |
| z88dk-zsdcc | size | PASS | 6,666 | 653 | 90,714 |
| z88dk-zsdcc | speed | PASS | 6,669 | 653 | 91,164 |

## s_cat

libF77 · `v7/usr/src/libF77/s_cat.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 606 | 36 | 90,778 |
| llvm-z80 | speed | PASS | 916 | 38 | 79,538 |
| sdcc | size | PASS | 603 | 24 | 86,507 |
| sdcc | speed | PASS | 609 | 24 | 85,992 |
| uc80 | -O0 | PASS | 595 | 57 | 112,002 |
| uc80 | default | PASS | 594 | 57 | 110,515 |
| uc80 | size | PASS | 550 | 57 | 118,545 |
| uc80 | speed | PASS | 899 | 55 | 100,776 |
| uc80-0.10.3 | size | PASS | 550 | 57 | 118,545 |
| uc80-0.10.3 | speed | PASS | 899 | 55 | 100,776 |
| uc80-0.8.0 | default | PASS | 596 | 57 | 110,525 |
| uc80-0.9.0 | size | PASS | 550 | 57 | 118,545 |
| uc80-0.9.0 | speed | PASS | 589 | 57 | 107,231 |
| z88dk-80cc | size | PASS | 6,299 | 651 | 228,985 |
| z88dk-80cc | speed | PASS | 6,256 | 651 | 222,150 |
| z88dk-sccz80 | size | PASS | 6,237 | 651 | 258,576 |
| z88dk-sccz80 | speed | PASS | 6,263 | 651 | 245,085 |
| z88dk-zsdcc | size | PASS | 6,232 | 675 | 183,594 |
| z88dk-zsdcc | speed | PASS | 6,227 | 675 | 182,672 |

## s_cmp

libF77 · `v7/usr/src/libF77/s_cmp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,360 | 11 | 211,593 |
| llvm-z80 | speed | PASS | 3,786 | 15 | 203,889 |
| sdcc | size | PASS | 3,245 | 0 | 191,273 |
| sdcc | speed | PASS | 3,256 | 0 | 191,120 |
| uc80 | -O0 | PASS | 1,786 | 14 | 57,702 |
| uc80 | default | PASS | 1,779 | 14 | 57,080 |
| uc80 | size | PASS | 1,749 | 14 | 60,418 |
| uc80 | speed | PASS | 1,775 | 14 | 56,980 |
| uc80-0.10.3 | size | PASS | 1,749 | 14 | 60,418 |
| uc80-0.10.3 | speed | PASS | 1,775 | 14 | 56,980 |
| uc80-0.8.0 | default | PASS | 1,779 | 14 | 57,080 |
| uc80-0.9.0 | size | PASS | 1,749 | 14 | 60,418 |
| uc80-0.9.0 | speed | PASS | 1,779 | 14 | 57,080 |
| z88dk-80cc | size | PASS | 6,927 | 651 | 151,845 |
| z88dk-80cc | speed | PASS | 6,896 | 651 | 148,800 |
| z88dk-sccz80 | size | PASS | 6,961 | 651 | 175,176 |
| z88dk-sccz80 | speed | PASS | 7,019 | 651 | 160,679 |
| z88dk-zsdcc | size | PASS | 6,758 | 651 | 129,319 |
| z88dk-zsdcc | speed | PASS | 6,749 | 651 | 127,878 |

## s_copy

libF77 · `v7/usr/src/libF77/s_copy.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 383 | 2 | 80,509 |
| llvm-z80 | speed | PASS | 523 | 6 | 88,646 |
| sdcc | size | PASS | 347 | 0 | 82,410 |
| sdcc | speed | PASS | 373 | 0 | 83,347 |
| uc80 | -O0 | PASS | 360 | 43 | 102,309 |
| uc80 | default | PASS | 369 | 43 | 101,008 |
| uc80 | size | PASS | 341 | 43 | 98,544 |
| uc80 | speed | PASS | 367 | 43 | 86,314 |
| uc80-0.10.3 | size | PASS | 341 | 43 | 98,544 |
| uc80-0.10.3 | speed | PASS | 367 | 43 | 86,314 |
| uc80-0.8.0 | default | PASS | 369 | 43 | 101,008 |
| uc80-0.9.0 | size | PASS | 341 | 43 | 98,544 |
| uc80-0.9.0 | speed | PASS | 366 | 43 | 92,488 |
| z88dk-80cc | size | PASS | 6,108 | 651 | 273,841 |
| z88dk-80cc | speed | PASS | 6,097 | 651 | 265,358 |
| z88dk-sccz80 | size | PASS | 6,154 | 651 | 312,739 |
| z88dk-sccz80 | speed | PASS | 6,175 | 651 | 294,807 |
| z88dk-zsdcc | size | PASS | 6,001 | 651 | 221,669 |
| z88dk-zsdcc | speed | PASS | 5,987 | 651 | 219,651 |

## sh-glob

extract · `v7/usr/src/cmd/sh/expand.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,534 | 0 | 345,271 |
| llvm-z80 | speed | PASS | 3,870 | 0 | 339,474 |
| sdcc | size | PASS | 3,491 | 20 | 332,032 |
| sdcc | speed | PASS | 3,466 | 20 | 321,642 |
| uc80 | -O0 | PASS | 2,062 | 6 | 164,916 |
| uc80 | default | PASS | 2,016 | 6 | 160,919 |
| uc80 | size | PASS | 2,021 | 6 | 174,625 |
| uc80 | speed | PASS | 2,004 | 6 | 166,465 |
| uc80-0.10.3 | size | PASS | 2,021 | 6 | 174,625 |
| uc80-0.10.3 | speed | PASS | 2,004 | 6 | 166,465 |
| uc80-0.8.0 | default | PASS | 2,016 | 6 | 160,919 |
| uc80-0.9.0 | size | PASS | 2,021 | 6 | 174,625 |
| uc80-0.9.0 | speed | PASS | 2,004 | 6 | 166,465 |
| z88dk-80cc | size | PASS | 7,114 | 651 | 245,978 |
| z88dk-80cc | speed | PASS | 7,058 | 651 | 239,161 |
| z88dk-sccz80 | size | PASS | 7,172 | 651 | 336,064 |
| z88dk-sccz80 | speed | PASS | 7,172 | 651 | 304,176 |
| z88dk-zsdcc | size | PASS | 7,021 | 651 | 264,647 |
| z88dk-zsdcc | speed | PASS | 6,999 | 651 | 250,613 |

## sin

libm · `v7/usr/src/libm/sin.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 7,084 | 26 | 2,440,098 |
| llvm-z80 | speed | PASS | 7,140 | 26 | 2,435,146 |
| sdcc | size | PASS | 7,760 | 44 | 4,276,624 |
| sdcc | speed | PASS | 7,748 | 44 | 4,277,082 |
| uc80 | -O0 | PASS | 6,065 | 135 | 1,352,666 |
| uc80 | default | PASS | 6,014 | 135 | 1,346,486 |
| uc80 | size | PASS | 5,555 | 123 | 2,785,492 |
| uc80 | speed | PASS | 9,332 | 123 | 733,720 |
| uc80-0.10.3 | size | PASS | 5,555 | 123 | 2,785,492 |
| uc80-0.10.3 | speed | PASS | 9,332 | 123 | 733,720 |
| uc80-0.8.0 | default | PASS | 5,997 | 135 | 1,401,716 |
| uc80-0.9.0 | size | PASS | 5,555 | 123 | 2,785,492 |
| uc80-0.9.0 | speed | PASS | 9,236 | 123 | 817,683 |
| z88dk-80cc | size | PASS | 9,673 | 651 | 869,799 |
| z88dk-80cc | speed | PASS | 9,722 | 651 | 872,228 |
| z88dk-sccz80 | size | PASS | 9,606 | 651 | 891,469 |
| z88dk-sccz80 | speed | PASS | 9,608 | 651 | 886,549 |
| z88dk-zsdcc | size | PASS | 8,480 | 651 | 2,014,148 |
| z88dk-zsdcc | speed | PASS | 8,842 | 651 | 1,986,046 |

## sinh

libm · `v7/usr/src/libm/sinh.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 11,605 | 16 | 4,156,932 |
| llvm-z80 | speed | PASS | 11,677 | 16 | 4,152,763 |
| sdcc | size | PASS | 8,521 | 34 | 5,371,913 |
| sdcc | speed | PASS | 8,538 | 34 | 5,372,371 |
| uc80 | -O0 | PASS | 5,752 | 336 | 2,323,670 |
| uc80 | default | PASS | 5,679 | 336 | 2,316,280 |
| uc80 | size | PASS | 5,093 | 324 | 4,341,786 |
| uc80 | speed | PASS | 8,697 | 324 | 1,294,119 |
| uc80-0.10.3 | size | PASS | 5,093 | 324 | 4,341,786 |
| uc80-0.10.3 | speed | PASS | 8,697 | 324 | 1,294,119 |
| uc80-0.8.0 | default | PASS | 5,662 | 336 | 2,399,993 |
| uc80-0.9.0 | size | PASS | 5,093 | 324 | 4,341,786 |
| uc80-0.9.0 | speed | PASS | 8,953 | 324 | 1,560,328 |
| z88dk-80cc | size | PASS | 10,847 | 651 | 1,169,469 |
| z88dk-80cc | speed | PASS | 10,849 | 651 | 1,170,074 |
| z88dk-sccz80 | size | PASS | 10,746 | 651 | 1,178,032 |
| z88dk-sccz80 | speed | PASS | 10,732 | 651 | 1,176,337 |
| z88dk-zsdcc | size | PASS | 8,435 | 651 | 2,414,878 |
| z88dk-zsdcc | speed | PASS | 8,806 | 651 | 2,457,917 |

## soelim

command · `bsd/.ref-BSD-4_2/usr/src/ucb/soelim.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,773 | 19 | 160,925 |
| llvm-z80 | speed | PASS | 3,831 | 19 | 141,217 |
| sdcc | size | PASS | 3,831 | 19 | 134,091 |
| sdcc | speed | PASS | 3,838 | 19 | 133,113 |
| uc80 | -O0 | PASS | 2,661 | 77 | 145,598 |
| uc80 | default | PASS | 2,608 | 77 | 142,539 |
| uc80 | size | PASS | 2,599 | 77 | 149,436 |
| uc80 | speed | PASS | 2,605 | 77 | 143,748 |
| uc80-0.10.3 | size | PASS | 2,599 | 77 | 149,436 |
| uc80-0.10.3 | speed | PASS | 2,605 | 77 | 143,748 |
| uc80-0.8.0 | default | PASS | 2,608 | 77 | 142,539 |
| uc80-0.9.0 | size | PASS | 2,599 | 77 | 149,436 |
| uc80-0.9.0 | speed | PASS | 2,607 | 77 | 143,769 |
| z88dk-80cc | size | PASS | 7,226 | 651 | 304,133 |
| z88dk-80cc | speed | PASS | 7,228 | 651 | 314,906 |
| z88dk-sccz80 | size | PASS | 7,286 | 651 | 389,943 |
| z88dk-sccz80 | speed | PASS | 7,324 | 651 | 343,690 |
| z88dk-zsdcc | size | PASS | 7,079 | 651 | 309,058 |
| z88dk-zsdcc | speed | PASS | 7,086 | 651 | 299,562 |

## sort-lines

extract · `v7/usr/src/cmd/sort.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 1,860 | 2,255 | 500,092 |
| llvm-z80 | speed | PASS | 2,023 | 2,255 | 512,473 |
| sdcc | size | PASS | 2,225 | 2,272 | 635,635 |
| sdcc | speed | PASS | 2,100 | 2,272 | 574,544 |
| uc80 | -O0 | PASS | 2,062 | 2,274 | 453,827 |
| uc80 | default | PASS | 1,980 | 2,274 | 437,204 |
| uc80 | size | PASS | 1,866 | 2,274 | 456,175 |
| uc80 | speed | PASS | 1,965 | 2,274 | 403,488 |
| uc80-0.10.3 | size | PASS | 1,866 | 2,274 | 456,175 |
| uc80-0.10.3 | speed | PASS | 1,965 | 2,274 | 403,488 |
| uc80-0.8.0 | default | PASS | 1,980 | 2,274 | 437,204 |
| uc80-0.9.0 | size | PASS | 1,866 | 2,274 | 456,175 |
| uc80-0.9.0 | speed | PASS | 1,972 | 2,274 | 419,051 |
| z88dk-80cc | size | BUILD | — | — | — |
| z88dk-80cc | speed | BUILD | — | — | — |
| z88dk-sccz80 | size | PASS | 7,975 | 2,907 | 1,310,423 |
| z88dk-sccz80 | speed | PASS | 8,196 | 2,907 | 1,141,123 |
| z88dk-zsdcc | size | PASS | 7,629 | 2,907 | 971,676 |
| z88dk-zsdcc | speed | PASS | 7,756 | 2,907 | 892,755 |

## spell

extract · `v7/usr/src/cmd/spell/spell.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,385 | 0 | 150,190 |
| llvm-z80 | speed | PASS | 3,712 | 0 | 142,978 |
| sdcc | size | PASS | 3,295 | 20 | 144,876 |
| sdcc | speed | PASS | 3,295 | 20 | 144,876 |
| uc80 | -O0 | PASS | 1,838 | 14 | 53,215 |
| uc80 | default | PASS | 1,793 | 14 | 51,516 |
| uc80 | size | PASS | 1,782 | 14 | 51,986 |
| uc80 | speed | PASS | 1,785 | 14 | 51,164 |
| uc80-0.10.3 | size | PASS | 1,782 | 14 | 51,986 |
| uc80-0.10.3 | speed | PASS | 1,785 | 14 | 51,164 |
| uc80-0.8.0 | default | PASS | 1,793 | 14 | 51,516 |
| uc80-0.9.0 | size | PASS | 1,782 | 14 | 51,986 |
| uc80-0.9.0 | speed | PASS | 1,785 | 14 | 51,164 |
| z88dk-80cc | size | PASS | 6,896 | 651 | 125,181 |
| z88dk-80cc | speed | PASS | 6,904 | 651 | 124,885 |
| z88dk-sccz80 | size | PASS | 6,884 | 651 | 131,904 |
| z88dk-sccz80 | speed | PASS | 6,887 | 651 | 128,576 |
| z88dk-zsdcc | size | PASS | 6,839 | 651 | 108,927 |
| z88dk-zsdcc | speed | PASS | 6,847 | 651 | 109,209 |

## split

command · `v7/usr/src/cmd/split.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 801 | 131 | 48,227 |
| llvm-z80 | speed | PASS | 846 | 131 | 42,619 |
| sdcc | size | PASS | 994 | 135 | 61,548 |
| sdcc | speed | PASS | 1,008 | 135 | 61,361 |
| uc80 | -O0 | PASS | 1,163 | 197 | 43,414 |
| uc80 | default | PASS | 1,120 | 197 | 42,618 |
| uc80 | size | PASS | 1,092 | 197 | 42,866 |
| uc80 | speed | PASS | 1,128 | 197 | 42,084 |
| uc80-0.10.3 | size | PASS | 1,092 | 197 | 42,866 |
| uc80-0.10.3 | speed | PASS | 1,128 | 197 | 42,084 |
| uc80-0.8.0 | default | PASS | 1,120 | 197 | 42,618 |
| uc80-0.9.0 | size | PASS | 1,092 | 197 | 42,866 |
| uc80-0.9.0 | speed | PASS | 1,114 | 197 | 42,744 |
| z88dk-80cc | size | PASS | 6,783 | 761 | 129,959 |
| z88dk-80cc | speed | PASS | 6,741 | 761 | 128,699 |
| z88dk-sccz80 | size | PASS | 8,298 | 761 | 147,608 |
| z88dk-sccz80 | speed | PASS | 8,323 | 761 | 140,489 |
| z88dk-zsdcc | size | PASS | 6,554 | 761 | 129,230 |
| z88dk-zsdcc | speed | PASS | 6,562 | 761 | 127,852 |

## sqrt

libm · `v7/usr/src/libm/sqrt.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 6,931 | 22 | 2,501,990 |
| llvm-z80 | speed | PASS | 7,237 | 22 | 2,494,301 |
| sdcc | size | PASS | 7,538 | 6 | 4,856,125 |
| sdcc | speed | PASS | 7,495 | 6 | 4,713,837 |
| uc80 | -O0 | PASS | 4,819 | 87 | 1,504,012 |
| uc80 | default | PASS | 4,774 | 87 | 1,503,853 |
| uc80 | size | PASS | 4,275 | 75 | 2,519,631 |
| uc80 | speed | PASS | 7,821 | 73 | 725,541 |
| uc80-0.10.3 | size | PASS | 4,275 | 75 | 2,519,631 |
| uc80-0.10.3 | speed | PASS | 7,821 | 73 | 725,541 |
| uc80-0.8.0 | default | PASS | 4,757 | 87 | 1,542,283 |
| uc80-0.9.0 | size | PASS | 4,275 | 75 | 2,519,631 |
| uc80-0.9.0 | speed | PASS | 7,821 | 73 | 897,750 |
| z88dk-80cc | size | PASS | 9,232 | 653 | 1,089,811 |
| z88dk-80cc | speed | PASS | 9,273 | 653 | 1,097,726 |
| z88dk-sccz80 | size | PASS | 9,099 | 653 | 949,491 |
| z88dk-sccz80 | speed | PASS | 9,087 | 653 | 947,832 |
| z88dk-zsdcc | size | WRONG | 8,196 | 653 | — |
| z88dk-zsdcc | speed | WRONG | 8,306 | 653 | — |

## strcat

libc · `v7/usr/src/libc/gen/strcat.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 358 | 104 | 45,334 |
| llvm-z80 | speed | PASS | 339 | 104 | 45,157 |
| sdcc | size | PASS | 340 | 140 | 45,438 |
| sdcc | speed | PASS | 340 | 140 | 45,302 |
| uc80 | -O0 | PASS | 319 | 14 | 56,772 |
| uc80 | default | PASS | 313 | 14 | 54,654 |
| uc80 | size | PASS | 296 | 14 | 50,672 |
| uc80 | speed | PASS | 298 | 14 | 41,776 |
| uc80-0.10.3 | size | PASS | 296 | 14 | 50,672 |
| uc80-0.10.3 | speed | PASS | 298 | 14 | 41,776 |
| uc80-0.8.0 | default | PASS | 313 | 14 | 54,654 |
| uc80-0.9.0 | size | PASS | 296 | 14 | 50,672 |
| uc80-0.9.0 | speed | PASS | 303 | 14 | 50,508 |
| z88dk-80cc | size | PASS | 6,005 | 653 | 133,933 |
| z88dk-80cc | speed | PASS | 6,021 | 653 | 134,087 |
| z88dk-sccz80 | size | PASS | 6,056 | 653 | 166,412 |
| z88dk-sccz80 | speed | PASS | 6,050 | 653 | 161,850 |
| z88dk-zsdcc | size | PASS | 6,008 | 653 | 134,360 |
| z88dk-zsdcc | speed | PASS | 6,001 | 653 | 134,040 |

## strcmp

libc · `v7/usr/src/libc/gen/strcmp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,295 | 84 | 116,591 |
| llvm-z80 | speed | PASS | 3,280 | 84 | 115,671 |
| sdcc | size | PASS | 3,166 | 76 | 50,250 |
| sdcc | speed | PASS | 3,167 | 76 | 50,210 |
| uc80 | -O0 | PASS | 1,675 | 16 | 73,170 |
| uc80 | default | PASS | 1,671 | 16 | 69,758 |
| uc80 | size | PASS | 1,661 | 16 | 71,318 |
| uc80 | speed | PASS | 1,665 | 16 | 53,290 |
| uc80-0.10.3 | size | PASS | 1,661 | 16 | 71,318 |
| uc80-0.10.3 | speed | PASS | 1,665 | 16 | 53,290 |
| uc80-0.8.0 | default | PASS | 1,671 | 16 | 69,758 |
| uc80-0.9.0 | size | PASS | 1,661 | 16 | 71,318 |
| uc80-0.9.0 | speed | PASS | 1,675 | 16 | 67,708 |
| z88dk-80cc | size | WRONG | 6,702 | 653 | — |
| z88dk-80cc | speed | WRONG | 6,707 | 653 | — |
| z88dk-sccz80 | size | PASS | 6,752 | 653 | 223,670 |
| z88dk-sccz80 | speed | PASS | 6,756 | 653 | 180,833 |
| z88dk-zsdcc | size | PASS | 6,657 | 653 | 60,347 |
| z88dk-zsdcc | speed | PASS | 6,651 | 653 | 59,347 |

## strcpy

libc · `v7/usr/src/libc/gen/strcpy.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 339 | 104 | 40,846 |
| llvm-z80 | speed | PASS | 305 | 66 | 39,457 |
| sdcc | size | PASS | 334 | 140 | 41,430 |
| sdcc | speed | PASS | 334 | 140 | 41,294 |
| uc80 | -O0 | PASS | 303 | 14 | 52,188 |
| uc80 | default | PASS | 289 | 14 | 50,242 |
| uc80 | size | PASS | 285 | 14 | 46,556 |
| uc80 | speed | PASS | 286 | 14 | 38,104 |
| uc80-0.10.3 | size | PASS | 285 | 14 | 46,556 |
| uc80-0.10.3 | speed | PASS | 286 | 14 | 38,104 |
| uc80-0.8.0 | default | PASS | 289 | 14 | 50,242 |
| uc80-0.9.0 | size | PASS | 285 | 14 | 46,556 |
| uc80-0.9.0 | speed | PASS | 285 | 14 | 46,556 |
| z88dk-80cc | size | PASS | 5,998 | 653 | 123,017 |
| z88dk-80cc | speed | PASS | 6,014 | 653 | 123,171 |
| z88dk-sccz80 | size | PASS | 6,023 | 653 | 152,982 |
| z88dk-sccz80 | speed | PASS | 6,016 | 653 | 149,046 |
| z88dk-zsdcc | size | PASS | 5,985 | 653 | 123,056 |
| z88dk-zsdcc | speed | PASS | 5,978 | 653 | 122,736 |

## strcspn

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/strcspn.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,170 | 44 | 126,842 |
| llvm-z80 | speed | PASS | 3,266 | 47 | 142,146 |
| sdcc | size | PASS | 3,224 | 76 | 231,089 |
| sdcc | speed | PASS | 3,228 | 76 | 231,669 |
| uc80 | -O0 | PASS | 1,655 | 22 | 142,034 |
| uc80 | default | PASS | 1,638 | 22 | 121,502 |
| uc80 | size | PASS | 1,637 | 22 | 139,312 |
| uc80 | speed | PASS | 1,655 | 22 | 125,264 |
| uc80-0.10.3 | size | PASS | 1,637 | 22 | 139,312 |
| uc80-0.10.3 | speed | PASS | 1,655 | 22 | 125,264 |
| uc80-0.8.0 | default | PASS | 1,638 | 22 | 121,502 |
| uc80-0.9.0 | size | PASS | 1,637 | 22 | 139,312 |
| uc80-0.9.0 | speed | PASS | 1,642 | 22 | 127,702 |
| z88dk-80cc | size | PASS | 6,733 | 653 | 262,189 |
| z88dk-80cc | speed | PASS | 6,731 | 653 | 241,039 |
| z88dk-sccz80 | size | PASS | 6,779 | 653 | 672,928 |
| z88dk-sccz80 | speed | PASS | 6,782 | 653 | 523,051 |
| z88dk-zsdcc | size | PASS | 6,691 | 653 | 213,995 |
| z88dk-zsdcc | speed | PASS | 6,686 | 653 | 212,995 |

## strlen

libc · `v7/usr/src/libc/gen/strlen.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,131 | 40 | 63,864 |
| llvm-z80 | speed | PASS | 3,196 | 40 | 59,498 |
| sdcc | size | PASS | 3,142 | 76 | 57,181 |
| sdcc | speed | PASS | 3,144 | 76 | 56,041 |
| uc80 | -O0 | PASS | 1,593 | 16 | 44,406 |
| uc80 | default | PASS | 1,590 | 16 | 38,618 |
| uc80 | size | PASS | 1,578 | 16 | 42,264 |
| uc80 | speed | PASS | 1,577 | 16 | 29,226 |
| uc80-0.10.3 | size | PASS | 1,578 | 16 | 42,264 |
| uc80-0.10.3 | speed | PASS | 1,577 | 16 | 29,226 |
| uc80-0.8.0 | default | PASS | 1,590 | 16 | 38,618 |
| uc80-0.9.0 | size | PASS | 1,578 | 16 | 42,264 |
| uc80-0.9.0 | speed | PASS | 1,585 | 16 | 37,214 |
| z88dk-80cc | size | PASS | 6,635 | 653 | 59,275 |
| z88dk-80cc | speed | PASS | 6,635 | 653 | 59,275 |
| z88dk-sccz80 | size | PASS | 6,682 | 653 | 118,484 |
| z88dk-sccz80 | speed | PASS | 6,687 | 653 | 117,637 |
| z88dk-zsdcc | size | PASS | 6,612 | 653 | 59,121 |
| z88dk-zsdcc | speed | PASS | 6,620 | 653 | 59,621 |

## strncat

libc · `v7/usr/src/libc/gen/strncat.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 423 | 108 | 44,774 |
| llvm-z80 | speed | PASS | 431 | 108 | 44,964 |
| sdcc | size | PASS | 369 | 140 | 32,954 |
| sdcc | speed | PASS | 373 | 140 | 33,030 |
| uc80 | -O0 | PASS | 361 | 14 | 46,178 |
| uc80 | default | PASS | 352 | 14 | 44,950 |
| uc80 | size | PASS | 335 | 14 | 42,418 |
| uc80 | speed | PASS | 337 | 14 | 36,906 |
| uc80-0.10.3 | size | PASS | 335 | 14 | 42,418 |
| uc80-0.10.3 | speed | PASS | 337 | 14 | 36,906 |
| uc80-0.8.0 | default | PASS | 352 | 14 | 44,950 |
| uc80-0.9.0 | size | PASS | 335 | 14 | 42,418 |
| uc80-0.9.0 | speed | PASS | 342 | 14 | 42,254 |
| z88dk-80cc | size | WRONG | 6,098 | 653 | — |
| z88dk-80cc | speed | WRONG | 6,064 | 653 | — |
| z88dk-sccz80 | size | PASS | 6,099 | 653 | 123,666 |
| z88dk-sccz80 | speed | PASS | 6,096 | 653 | 120,506 |
| z88dk-zsdcc | size | PASS | 6,025 | 653 | 96,506 |
| z88dk-zsdcc | speed | PASS | 6,033 | 653 | 96,622 |

## strncmp

libc · `v7/usr/src/libc/gen/strncmp.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,409 | 90 | 207,843 |
| llvm-z80 | speed | PASS | 3,356 | 82 | 151,363 |
| sdcc | size | PASS | 3,279 | 76 | 158,410 |
| sdcc | speed | PASS | 3,266 | 76 | 129,649 |
| uc80 | -O0 | PASS | 1,729 | 16 | 117,490 |
| uc80 | default | PASS | 1,711 | 16 | 116,458 |
| uc80 | size | PASS | 1,712 | 16 | 114,408 |
| uc80 | speed | PASS | 1,704 | 16 | 99,990 |
| uc80-0.10.3 | size | PASS | 1,712 | 16 | 114,408 |
| uc80-0.10.3 | speed | PASS | 1,704 | 16 | 99,990 |
| uc80-0.8.0 | default | PASS | 1,711 | 16 | 116,458 |
| uc80-0.9.0 | size | PASS | 1,712 | 16 | 114,408 |
| uc80-0.9.0 | speed | PASS | 1,712 | 16 | 114,408 |
| z88dk-80cc | size | PASS | 6,756 | 653 | 146,951 |
| z88dk-80cc | speed | WRONG | 6,751 | 653 | — |
| z88dk-sccz80 | size | PASS | 6,791 | 653 | 255,390 |
| z88dk-sccz80 | speed | PASS | 6,795 | 653 | 212,553 |
| z88dk-zsdcc | size | PASS | 6,743 | 653 | 143,556 |
| z88dk-zsdcc | speed | PASS | 6,749 | 653 | 143,266 |

## strncpy

libc · `v7/usr/src/libc/gen/strncpy.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 442 | 108 | 58,670 |
| llvm-z80 | speed | PASS | 499 | 108 | 58,599 |
| sdcc | size | PASS | 444 | 140 | 75,346 |
| sdcc | speed | PASS | 452 | 140 | 71,042 |
| uc80 | -O0 | PASS | 380 | 16 | 65,006 |
| uc80 | default | PASS | 374 | 16 | 63,466 |
| uc80 | size | PASS | 357 | 16 | 67,510 |
| uc80 | speed | PASS | 381 | 16 | 56,196 |
| uc80-0.10.3 | size | PASS | 357 | 16 | 67,510 |
| uc80-0.10.3 | speed | PASS | 381 | 16 | 56,196 |
| uc80-0.8.0 | default | PASS | 374 | 16 | 63,466 |
| uc80-0.9.0 | size | PASS | 357 | 16 | 67,510 |
| uc80-0.9.0 | speed | PASS | 373 | 16 | 63,070 |
| z88dk-80cc | size | PASS | 6,111 | 653 | 170,281 |
| z88dk-80cc | speed | PASS | 6,107 | 653 | 157,847 |
| z88dk-sccz80 | size | PASS | 6,119 | 653 | 207,674 |
| z88dk-sccz80 | speed | PASS | 6,118 | 653 | 197,582 |
| z88dk-zsdcc | size | PASS | 6,074 | 653 | 159,564 |
| z88dk-zsdcc | speed | PASS | 6,075 | 653 | 159,428 |

## strpbrk

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/strpbrk.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,235 | 42 | 118,912 |
| llvm-z80 | speed | PASS | 3,331 | 43 | 122,761 |
| sdcc | size | PASS | 3,232 | 76 | 169,519 |
| sdcc | speed | PASS | 3,229 | 76 | 131,548 |
| uc80 | -O0 | PASS | 1,641 | 20 | 125,724 |
| uc80 | default | PASS | 1,635 | 20 | 102,242 |
| uc80 | size | PASS | 1,621 | 20 | 116,282 |
| uc80 | speed | PASS | 1,631 | 20 | 102,074 |
| uc80-0.10.3 | size | PASS | 1,621 | 20 | 116,282 |
| uc80-0.10.3 | speed | PASS | 1,631 | 20 | 102,074 |
| uc80-0.8.0 | default | PASS | 1,635 | 20 | 102,242 |
| uc80-0.9.0 | size | PASS | 1,621 | 20 | 116,282 |
| uc80-0.9.0 | speed | PASS | 1,635 | 20 | 102,242 |
| z88dk-80cc | size | PASS | 6,736 | 653 | 242,910 |
| z88dk-80cc | speed | PASS | 6,746 | 653 | 231,228 |
| z88dk-sccz80 | size | PASS | 6,762 | 653 | 655,438 |
| z88dk-sccz80 | speed | PASS | 6,765 | 653 | 505,561 |
| z88dk-zsdcc | size | PASS | 6,699 | 653 | 141,444 |
| z88dk-zsdcc | speed | PASS | 6,699 | 653 | 140,394 |

## strspn

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/strspn.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,177 | 44 | 154,402 |
| llvm-z80 | speed | PASS | 3,276 | 47 | 170,806 |
| sdcc | size | PASS | 3,233 | 76 | 287,089 |
| sdcc | speed | PASS | 3,237 | 76 | 287,669 |
| uc80 | -O0 | PASS | 1,664 | 22 | 181,134 |
| uc80 | default | PASS | 1,647 | 22 | 151,477 |
| uc80 | size | PASS | 1,646 | 22 | 172,312 |
| uc80 | speed | PASS | 1,664 | 22 | 155,239 |
| uc80-0.10.3 | size | PASS | 1,646 | 22 | 172,312 |
| uc80-0.10.3 | speed | PASS | 1,664 | 22 | 155,239 |
| uc80-0.8.0 | default | PASS | 1,647 | 22 | 151,477 |
| uc80-0.9.0 | size | PASS | 1,646 | 22 | 172,312 |
| uc80-0.9.0 | speed | PASS | 1,651 | 22 | 157,677 |
| z88dk-80cc | size | PASS | 6,739 | 653 | 328,764 |
| z88dk-80cc | speed | PASS | 6,737 | 653 | 308,489 |
| z88dk-sccz80 | size | PASS | 6,801 | 653 | 972,743 |
| z88dk-sccz80 | speed | PASS | 6,806 | 653 | 730,586 |
| z88dk-zsdcc | size | PASS | 6,700 | 653 | 272,745 |
| z88dk-zsdcc | speed | PASS | 6,695 | 653 | 271,745 |

## strtok

libc · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/lib/libc/string/strtok.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 327 | 42 | 20,746 |
| llvm-z80 | speed | PASS | 337 | 42 | 20,859 |
| sdcc | size | PASS | 504 | 38 | 22,236 |
| sdcc | speed | PASS | 511 | 38 | 22,186 |
| uc80 | -O0 | PASS | 375 | 14 | 25,738 |
| uc80 | default | PASS | 336 | 14 | 25,360 |
| uc80 | size | PASS | 333 | 14 | 26,242 |
| uc80 | speed | PASS | 335 | 14 | 25,270 |
| uc80-0.10.3 | size | PASS | 333 | 14 | 26,242 |
| uc80-0.10.3 | speed | PASS | 335 | 14 | 25,270 |
| uc80-0.8.0 | default | PASS | 336 | 14 | 25,360 |
| uc80-0.9.0 | size | PASS | 333 | 14 | 26,242 |
| uc80-0.9.0 | speed | PASS | 335 | 14 | 25,270 |
| z88dk-80cc | size | PASS | 6,050 | 653 | 59,491 |
| z88dk-80cc | speed | PASS | 6,054 | 653 | 59,795 |
| z88dk-sccz80 | size | PASS | 6,061 | 653 | 67,017 |
| z88dk-sccz80 | speed | PASS | 6,069 | 653 | 64,747 |
| z88dk-zsdcc | size | PASS | 6,159 | 689 | 63,571 |
| z88dk-zsdcc | speed | PASS | 6,153 | 689 | 63,171 |

## sum

command · `v7/usr/src/cmd/sum.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,330 | 16 | 636,914 |
| llvm-z80 | speed | PASS | 4,383 | 16 | 655,349 |
| sdcc | size | PASS | 4,506 | 16 | 550,115 |
| sdcc | speed | PASS | 4,523 | 16 | 487,639 |
| uc80 | -O0 | PASS | 3,415 | 99 | 379,347 |
| uc80 | default | PASS | 3,370 | 99 | 347,377 |
| uc80 | size | PASS | 3,359 | 99 | 347,431 |
| uc80 | speed | PASS | 3,382 | 99 | 343,807 |
| uc80-0.10.3 | size | PASS | 3,359 | 99 | 347,431 |
| uc80-0.10.3 | speed | PASS | 3,382 | 99 | 343,807 |
| uc80-0.8.0 | default | PASS | 3,370 | 99 | 347,377 |
| uc80-0.9.0 | size | PASS | 3,359 | 99 | 347,431 |
| uc80-0.9.0 | speed | PASS | 3,370 | 99 | 351,812 |
| z88dk-80cc | size | PASS | 8,305 | 651 | 642,475 |
| z88dk-80cc | speed | PASS | 8,288 | 651 | 620,230 |
| z88dk-sccz80 | size | PASS | 8,368 | 651 | 1,126,722 |
| z88dk-sccz80 | speed | PASS | 8,403 | 651 | 805,845 |
| z88dk-zsdcc | size | PASS | 8,359 | 651 | 586,168 |
| z88dk-zsdcc | speed | PASS | 8,381 | 651 | 537,999 |

## swab

libc · `v7/usr/src/libc/gen/swab.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 456 | 4 | 142,253 |
| llvm-z80 | speed | PASS | 436 | 4 | 118,551 |
| sdcc | size | PASS | 368 | 0 | 110,079 |
| sdcc | speed | PASS | 365 | 0 | 109,920 |
| uc80 | -O0 | PASS | 321 | 264 | 111,705 |
| uc80 | default | PASS | 313 | 264 | 111,244 |
| uc80 | size | PASS | 312 | 264 | 111,367 |
| uc80 | speed | PASS | 313 | 264 | 111,244 |
| uc80-0.10.3 | size | PASS | 312 | 264 | 111,367 |
| uc80-0.10.3 | speed | PASS | 313 | 264 | 111,244 |
| uc80-0.8.0 | default | PASS | 313 | 264 | 111,244 |
| uc80-0.9.0 | size | PASS | 312 | 264 | 111,367 |
| uc80-0.9.0 | speed | PASS | 313 | 264 | 111,244 |
| z88dk-80cc | size | PASS | 5,981 | 651 | 201,209 |
| z88dk-80cc | speed | PASS | 5,990 | 651 | 200,332 |
| z88dk-sccz80 | size | PASS | 5,974 | 651 | 272,289 |
| z88dk-sccz80 | speed | PASS | 5,991 | 651 | 237,259 |
| z88dk-zsdcc | size | PASS | 5,936 | 651 | 175,173 |
| z88dk-zsdcc | speed | PASS | 5,923 | 651 | 168,892 |

## tan

libm · `v7/usr/src/libm/tan.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 6,960 | 23 | 2,442,650 |
| llvm-z80 | speed | PASS | 6,973 | 23 | 2,441,586 |
| sdcc | size | PASS | 7,656 | 42 | 4,314,004 |
| sdcc | speed | PASS | 7,658 | 42 | 4,314,219 |
| uc80 | -O0 | PASS | 6,101 | 129 | 1,364,405 |
| uc80 | default | PASS | 6,041 | 129 | 1,357,985 |
| uc80 | size | PASS | 5,436 | 117 | 2,887,651 |
| uc80 | speed | PASS | 9,072 | 117 | 744,194 |
| uc80-0.10.3 | size | PASS | 5,436 | 117 | 2,887,651 |
| uc80-0.10.3 | speed | PASS | 9,072 | 117 | 744,194 |
| uc80-0.8.0 | default | PASS | 6,024 | 129 | 1,405,578 |
| uc80-0.9.0 | size | PASS | 5,436 | 117 | 2,887,651 |
| uc80-0.9.0 | speed | PASS | 8,816 | 117 | 798,753 |
| z88dk-80cc | size | PASS | 9,686 | 653 | 904,864 |
| z88dk-80cc | speed | PASS | 9,698 | 653 | 906,492 |
| z88dk-sccz80 | size | PASS | 9,504 | 653 | 895,198 |
| z88dk-sccz80 | speed | PASS | 9,484 | 653 | 894,118 |
| z88dk-zsdcc | size | WRONG | 8,305 | 653 | — |
| z88dk-zsdcc | speed | WRONG | 8,565 | 653 | — |

## tanh

libm · `v7/usr/src/libm/tanh.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 10,843 | 14 | 5,635,761 |
| llvm-z80 | speed | PASS | 10,853 | 14 | 5,634,454 |
| sdcc | size | PASS | 8,571 | 6 | 6,160,296 |
| sdcc | speed | PASS | 8,588 | 6 | 6,160,754 |
| uc80 | -O0 | PASS | 5,532 | 330 | 2,946,236 |
| uc80 | default | PASS | 5,492 | 330 | 2,938,381 |
| uc80 | size | PASS | 5,153 | 318 | 5,217,519 |
| uc80 | speed | PASS | 8,241 | 318 | 2,225,224 |
| uc80-0.10.3 | size | PASS | 5,153 | 318 | 5,217,519 |
| uc80-0.10.3 | speed | PASS | 8,241 | 318 | 2,225,224 |
| uc80-0.8.0 | default | PASS | 5,475 | 330 | 3,033,133 |
| uc80-0.9.0 | size | PASS | 5,153 | 318 | 5,217,519 |
| uc80-0.9.0 | speed | PASS | 8,241 | 318 | 2,272,295 |
| z88dk-80cc | size | PASS | 10,449 | 651 | 1,815,378 |
| z88dk-80cc | speed | PASS | 10,462 | 651 | 1,815,857 |
| z88dk-sccz80 | size | PASS | 10,446 | 651 | 1,821,589 |
| z88dk-sccz80 | speed | PASS | 10,426 | 651 | 1,820,509 |
| z88dk-zsdcc | size | PASS | 7,961 | 651 | 3,488,070 |
| z88dk-zsdcc | speed | PASS | 8,036 | 651 | 3,452,770 |

## timezone

libc · `v7/usr/src/libc/gen/timezone.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,509 | 10 | 157,908 |
| llvm-z80 | speed | PASS | 3,537 | 10 | 139,165 |
| sdcc | size | PASS | 3,530 | 52 | 163,989 |
| sdcc | speed | PASS | 3,539 | 52 | 163,881 |
| uc80 | -O0 | PASS | 2,104 | 28 | 72,683 |
| uc80 | default | PASS | 2,080 | 28 | 72,440 |
| uc80 | size | PASS | 2,053 | 28 | 72,917 |
| uc80 | speed | PASS | 2,110 | 28 | 69,540 |
| uc80-0.10.3 | size | PASS | 2,053 | 28 | 72,917 |
| uc80-0.10.3 | speed | PASS | 2,110 | 28 | 69,540 |
| uc80-0.8.0 | default | PASS | 2,080 | 28 | 72,440 |
| uc80-0.9.0 | size | PASS | 2,053 | 28 | 72,917 |
| uc80-0.9.0 | speed | PASS | 2,080 | 28 | 72,440 |
| z88dk-80cc | size | PASS | 7,317 | 661 | 164,286 |
| z88dk-80cc | speed | PASS | 7,292 | 661 | 161,757 |
| z88dk-sccz80 | size | PASS | 7,313 | 661 | 176,957 |
| z88dk-sccz80 | speed | PASS | 7,332 | 661 | 170,568 |
| z88dk-zsdcc | size | PASS | 7,293 | 661 | 171,166 |
| z88dk-zsdcc | speed | PASS | 7,282 | 661 | 167,510 |

## tr

command · `v7/usr/src/cmd/tr.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 1,591 | 826 | 316,661 |
| llvm-z80 | speed | PASS | 1,757 | 830 | 300,770 |
| sdcc | size | PASS | 1,808 | 816 | 630,582 |
| sdcc | speed | PASS | 1,867 | 816 | 628,261 |
| uc80 | -O0 | PASS | 1,709 | 875 | 359,766 |
| uc80 | default | PASS | 1,621 | 875 | 338,810 |
| uc80 | size | PASS | 1,565 | 875 | 368,471 |
| uc80 | speed | PASS | 1,671 | 875 | 340,043 |
| uc80-0.10.3 | size | PASS | 1,565 | 875 | 368,471 |
| uc80-0.10.3 | speed | PASS | 1,671 | 875 | 340,043 |
| uc80-0.8.0 | default | PASS | 1,621 | 875 | 338,810 |
| uc80-0.9.0 | size | PASS | 1,565 | 875 | 368,471 |
| uc80-0.9.0 | speed | PASS | 1,619 | 875 | 341,025 |
| z88dk-80cc | size | PASS | 7,519 | 1,431 | 704,665 |
| z88dk-80cc | speed | PASS | 7,480 | 1,431 | 700,379 |
| z88dk-sccz80 | size | PASS | 7,804 | 1,431 | 1,256,500 |
| z88dk-sccz80 | speed | PASS | 7,914 | 1,431 | 1,062,351 |
| z88dk-zsdcc | size | PASS | 7,375 | 1,431 | 736,052 |
| z88dk-zsdcc | speed | PASS | 7,461 | 1,431 | 703,935 |

## tsort

command · `v7/usr/src/cmd/tsort.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,570 | 32 | 104,714 |
| llvm-z80 | speed | PASS | 4,710 | 32 | 96,664 |
| sdcc | size | PASS | 4,558 | 29 | 129,903 |
| sdcc | speed | PASS | 4,696 | 29 | 120,510 |
| uc80 | -O0 | PASS | 3,039 | 203 | 99,215 |
| uc80 | default | PASS | 2,932 | 203 | 95,533 |
| uc80 | size | PASS | 2,869 | 203 | 98,791 |
| uc80 | speed | PASS | 2,920 | 203 | 89,458 |
| uc80-0.10.3 | size | PASS | 2,869 | 203 | 98,791 |
| uc80-0.10.3 | speed | PASS | 2,920 | 203 | 89,458 |
| uc80-0.8.0 | default | PASS | 2,979 | 203 | 98,783 |
| uc80-0.9.0 | size | PASS | 2,916 | 203 | 102,041 |
| uc80-0.9.0 | speed | PASS | 2,969 | 203 | 96,361 |
| z88dk-80cc | size | PASS | 8,024 | 655 | 152,454 |
| z88dk-80cc | speed | PASS | 8,079 | 655 | 158,461 |
| z88dk-sccz80 | size | PASS | 8,149 | 655 | 241,479 |
| z88dk-sccz80 | speed | PASS | 8,290 | 655 | 202,798 |
| z88dk-zsdcc | size | PASS | 7,800 | 655 | 153,590 |
| z88dk-zsdcc | speed | PASS | 7,803 | 655 | 142,455 |

## unexpand

command · `bsd/.ref-BSD-4_2/usr/src/ucb/unexpand.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,829 | 1,057 | 238,854 |
| llvm-z80 | speed | PASS | 3,966 | 1,055 | 225,539 |
| sdcc | size | PASS | 4,077 | 1,048 | 340,012 |
| sdcc | speed | PASS | 4,041 | 1,048 | 302,476 |
| uc80 | -O0 | PASS | 2,489 | 1,114 | 243,296 |
| uc80 | default | PASS | 2,440 | 1,114 | 237,287 |
| uc80 | size | PASS | 2,399 | 1,114 | 229,248 |
| uc80 | speed | PASS | 2,423 | 1,112 | 217,922 |
| uc80-0.10.3 | size | PASS | 2,399 | 1,114 | 229,248 |
| uc80-0.10.3 | speed | PASS | 2,423 | 1,112 | 217,922 |
| uc80-0.8.0 | default | PASS | 2,440 | 1,114 | 237,287 |
| uc80-0.9.0 | size | PASS | 2,399 | 1,114 | 229,248 |
| uc80-0.9.0 | speed | PASS | 2,426 | 1,112 | 220,640 |
| z88dk-80cc | size | PASS | 7,317 | 1,677 | 399,411 |
| z88dk-80cc | speed | PASS | 7,307 | 1,677 | 368,568 |
| z88dk-sccz80 | size | PASS | 7,360 | 1,677 | 560,204 |
| z88dk-sccz80 | speed | PASS | 7,391 | 1,677 | 506,930 |
| z88dk-zsdcc | size | PASS | 7,297 | 1,677 | 402,923 |
| z88dk-zsdcc | speed | PASS | 7,261 | 1,677 | 358,266 |

## uniq

command · `v7/usr/src/cmd/uniq.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,919 | 2,029 | 360,580 |
| llvm-z80 | speed | PASS | 3,929 | 2,030 | 347,212 |
| sdcc | size | PASS | 3,971 | 2,027 | 373,925 |
| sdcc | speed | PASS | 3,980 | 2,027 | 366,576 |
| uc80 | -O0 | PASS | 2,628 | 2,095 | 208,709 |
| uc80 | default | PASS | 2,560 | 2,095 | 203,863 |
| uc80 | size | PASS | 2,528 | 2,095 | 200,967 |
| uc80 | speed | PASS | 2,567 | 2,095 | 197,020 |
| uc80-0.10.3 | size | PASS | 2,528 | 2,095 | 200,967 |
| uc80-0.10.3 | speed | PASS | 2,567 | 2,095 | 197,020 |
| uc80-0.8.0 | default | PASS | 2,560 | 2,095 | 203,863 |
| uc80-0.9.0 | size | PASS | 2,528 | 2,095 | 200,967 |
| uc80-0.9.0 | speed | PASS | 2,557 | 2,095 | 200,545 |
| z88dk-80cc | size | PASS | 7,975 | 2,660 | 426,508 |
| z88dk-80cc | speed | PASS | 7,929 | 2,660 | 422,056 |
| z88dk-sccz80 | size | PASS | 7,929 | 2,660 | 437,544 |
| z88dk-sccz80 | speed | PASS | 7,953 | 2,660 | 418,432 |
| z88dk-zsdcc | size | PASS | 7,787 | 2,660 | 393,113 |
| z88dk-zsdcc | speed | PASS | 7,767 | 2,660 | 382,366 |

## units-hash

extract · `v7/usr/src/cmd/units.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,348 | 26 | 148,889 |
| llvm-z80 | speed | PASS | 3,589 | 28 | 148,291 |
| sdcc | size | PASS | 3,371 | 40 | 147,657 |
| sdcc | speed | PASS | 3,373 | 40 | 147,564 |
| uc80 | -O0 | PASS | 1,830 | 46 | 59,501 |
| uc80 | default | PASS | 1,810 | 46 | 59,009 |
| uc80 | size | PASS | 1,798 | 46 | 58,291 |
| uc80 | speed | PASS | 1,807 | 46 | 57,600 |
| uc80-0.10.3 | size | PASS | 1,798 | 46 | 58,291 |
| uc80-0.10.3 | speed | PASS | 1,807 | 46 | 57,600 |
| uc80-0.8.0 | default | PASS | 1,810 | 46 | 59,009 |
| uc80-0.9.0 | size | PASS | 1,798 | 46 | 58,291 |
| uc80-0.9.0 | speed | PASS | 1,807 | 46 | 58,201 |
| z88dk-80cc | size | PASS | 6,832 | 673 | 112,866 |
| z88dk-80cc | speed | PASS | 6,850 | 673 | 113,327 |
| z88dk-sccz80 | size | PASS | 6,899 | 673 | 148,567 |
| z88dk-sccz80 | speed | PASS | 6,909 | 673 | 144,175 |
| z88dk-zsdcc | size | PASS | 6,803 | 691 | 109,120 |
| z88dk-zsdcc | speed | PASS | 6,809 | 691 | 108,439 |

## uucp

extract · `v7/usr/src/cmd/uucp/getprm.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 701 | 8 | 36,658 |
| llvm-z80 | speed | PASS | 943 | 6 | 37,143 |
| sdcc | size | PASS | 699 | 0 | 39,950 |
| sdcc | speed | PASS | 699 | 0 | 37,354 |
| uc80 | -O0 | PASS | 767 | 204 | 50,893 |
| uc80 | default | PASS | 719 | 204 | 48,546 |
| uc80 | size | PASS | 659 | 204 | 48,550 |
| uc80 | speed | PASS | 684 | 204 | 42,947 |
| uc80-0.10.3 | size | PASS | 659 | 204 | 48,550 |
| uc80-0.10.3 | speed | PASS | 684 | 204 | 42,947 |
| uc80-0.8.0 | default | PASS | 719 | 204 | 48,546 |
| uc80-0.9.0 | size | PASS | 659 | 204 | 48,550 |
| uc80-0.9.0 | speed | PASS | 696 | 204 | 45,085 |
| z88dk-80cc | size | PASS | 6,341 | 651 | 94,812 |
| z88dk-80cc | speed | TIMEOUT | 6,305 | 651 | — |
| z88dk-sccz80 | size | PASS | 6,606 | 651 | 142,687 |
| z88dk-sccz80 | speed | PASS | 6,639 | 651 | 133,831 |
| z88dk-zsdcc | size | PASS | 6,347 | 651 | 93,544 |
| z88dk-zsdcc | speed | PASS | 6,304 | 651 | 88,390 |

## uudecode

extract · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/usr.bin/uudecode/uudecode.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 715 | 8 | 67,870 |
| llvm-z80 | speed | PASS | 738 | 8 | 64,120 |
| sdcc | size | BUILD | — | — | — |
| sdcc | speed | BUILD | — | — | — |
| uc80 | -O0 | PASS | 847 | 167 | 82,789 |
| uc80 | default | PASS | 792 | 167 | 79,902 |
| uc80 | size | PASS | 713 | 167 | 76,005 |
| uc80 | speed | PASS | 734 | 167 | 72,513 |
| uc80-0.10.3 | size | PASS | 713 | 167 | 76,005 |
| uc80-0.10.3 | speed | PASS | 734 | 167 | 72,513 |
| uc80-0.8.0 | default | PASS | 798 | 167 | 80,406 |
| uc80-0.9.0 | size | PASS | 713 | 167 | 76,005 |
| uc80-0.9.0 | speed | PASS | 735 | 167 | 73,053 |
| z88dk-80cc | size | PASS | 6,573 | 651 | 165,041 |
| z88dk-80cc | speed | PASS | 6,557 | 651 | 162,665 |
| z88dk-sccz80 | size | PASS | 8,128 | 651 | 227,046 |
| z88dk-sccz80 | speed | PASS | 8,145 | 651 | 203,064 |
| z88dk-zsdcc | size | PASS | 6,439 | 651 | 151,435 |
| z88dk-zsdcc | speed | PASS | 6,458 | 651 | 146,150 |

## uuencode

command · `bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/usr.bin/uuencode/uuencode.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,457 | 35 | 746,129 |
| llvm-z80 | speed | PASS | 4,489 | 37 | 719,539 |
| sdcc | size | PASS | 4,442 | 29 | 774,554 |
| sdcc | speed | PASS | 4,456 | 29 | 769,669 |
| uc80 | -O0 | PASS | 2,966 | 179 | 578,336 |
| uc80 | default | PASS | 2,895 | 179 | 543,346 |
| uc80 | size | PASS | 2,868 | 179 | 524,920 |
| uc80 | speed | PASS | 2,867 | 179 | 516,244 |
| uc80-0.10.3 | size | PASS | 2,868 | 179 | 524,920 |
| uc80-0.10.3 | speed | PASS | 2,867 | 179 | 516,244 |
| uc80-0.8.0 | default | PASS | 2,895 | 179 | 543,346 |
| uc80-0.9.0 | size | PASS | 2,868 | 179 | 524,920 |
| uc80-0.9.0 | speed | PASS | 2,869 | 179 | 516,252 |
| z88dk-80cc | size | PASS | 8,187 | 651 | 1,289,235 |
| z88dk-80cc | speed | PASS | 8,214 | 651 | 1,327,040 |
| z88dk-sccz80 | size | PASS | 8,288 | 651 | 2,118,099 |
| z88dk-sccz80 | speed | PASS | 8,340 | 651 | 1,902,155 |
| z88dk-zsdcc | size | PASS | 8,092 | 651 | 1,381,164 |
| z88dk-zsdcc | speed | PASS | 8,118 | 651 | 1,344,840 |

## wc

command · `v7/usr/src/cmd/wc.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 4,455 | 15 | 509,684 |
| llvm-z80 | speed | PASS | 4,505 | 15 | 452,458 |
| sdcc | size | PASS | 4,471 | 15 | 316,716 |
| sdcc | speed | PASS | 4,559 | 15 | 365,345 |
| uc80 | -O0 | PASS | 3,419 | 119 | 242,210 |
| uc80 | default | PASS | 3,342 | 119 | 226,928 |
| uc80 | size | PASS | 3,302 | 119 | 238,952 |
| uc80 | speed | PASS | 3,341 | 119 | 229,098 |
| uc80-0.10.3 | size | PASS | 3,302 | 119 | 238,952 |
| uc80-0.10.3 | speed | PASS | 3,341 | 119 | 229,098 |
| uc80-0.8.0 | default | PASS | 3,354 | 119 | 226,978 |
| uc80-0.9.0 | size | PASS | 3,302 | 119 | 238,952 |
| uc80-0.9.0 | speed | PASS | 3,341 | 119 | 229,098 |
| z88dk-80cc | size | PASS | 8,353 | 651 | 359,581 |
| z88dk-80cc | speed | PASS | 8,301 | 651 | 379,529 |
| z88dk-sccz80 | size | PASS | 8,234 | 651 | 467,974 |
| z88dk-sccz80 | speed | PASS | 8,292 | 651 | 411,747 |
| z88dk-zsdcc | size | PASS | 8,325 | 651 | 353,744 |
| z88dk-zsdcc | speed | PASS | 8,405 | 651 | 378,381 |

## what

command · `bsd/.ref-BSD-4_2/usr/src/ucb/what.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 694 | 277 | 59,028 |
| llvm-z80 | speed | PASS | 692 | 277 | 57,515 |
| sdcc | size | PASS | 3,748 | 798 | 111,759 |
| sdcc | speed | PASS | 3,756 | 798 | 111,173 |
| uc80 | -O0 | PASS | 909 | 591 | 82,128 |
| uc80 | default | PASS | 880 | 591 | 78,057 |
| uc80 | size | PASS | 868 | 591 | 78,111 |
| uc80 | speed | PASS | 845 | 591 | 79,192 |
| uc80-0.10.3 | size | PASS | 868 | 591 | 78,111 |
| uc80-0.10.3 | speed | PASS | 845 | 591 | 79,192 |
| uc80-0.8.0 | default | PASS | 880 | 591 | 78,057 |
| uc80-0.9.0 | size | PASS | 868 | 591 | 78,111 |
| uc80-0.9.0 | speed | PASS | 847 | 591 | 79,332 |
| z88dk-80cc | size | PASS | 7,151 | 1,163 | 142,562 |
| z88dk-80cc | speed | PASS | 7,123 | 1,163 | 142,969 |
| z88dk-sccz80 | size | PASS | 7,125 | 1,163 | 210,830 |
| z88dk-sccz80 | speed | PASS | 7,137 | 1,163 | 183,084 |
| z88dk-zsdcc | size | PASS | 7,038 | 1,163 | 160,389 |
| z88dk-zsdcc | speed | PASS | 7,035 | 1,163 | 152,440 |

## wump

extract · `v7/usr/src/games/wump.c`

| Compiler | Mode | Status | Image bytes | BSS bytes | Cycles |
| --- | --- | --- | ---: | ---: | ---: |
| llvm-z80 | size | PASS | 3,419 | 163 | 687,277 |
| llvm-z80 | speed | PASS | 3,641 | 162 | 622,570 |
| sdcc | size | PASS | 3,410 | 160 | 677,614 |
| sdcc | speed | PASS | 3,430 | 160 | 677,485 |
| uc80 | -O0 | PASS | 2,047 | 182 | 224,375 |
| uc80 | default | PASS | 2,026 | 182 | 223,507 |
| uc80 | size | PASS | 2,017 | 182 | 225,617 |
| uc80 | speed | PASS | 2,043 | 178 | 188,145 |
| uc80-0.10.3 | size | PASS | 2,017 | 182 | 225,617 |
| uc80-0.10.3 | speed | PASS | 2,043 | 178 | 188,145 |
| uc80-0.8.0 | default | PASS | 2,026 | 182 | 223,507 |
| uc80-0.9.0 | size | PASS | 2,017 | 182 | 225,617 |
| uc80-0.9.0 | speed | PASS | 2,023 | 178 | 200,285 |
| z88dk-80cc | size | PASS | 6,897 | 811 | 504,465 |
| z88dk-80cc | speed | PASS | 6,919 | 811 | 504,822 |
| z88dk-sccz80 | size | PASS | 6,875 | 811 | 549,402 |
| z88dk-sccz80 | speed | PASS | 6,885 | 811 | 539,034 |
| z88dk-zsdcc | size | PASS | 6,816 | 811 | 454,589 |
| z88dk-zsdcc | speed | PASS | 6,839 | 811 | 455,391 |
