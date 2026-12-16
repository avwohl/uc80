# Baseline measurements for 500 CP/M programs

[Method and source recipes](corpus.md) · [Compressed CSV](../bench/results/corpus.csv.gz)

These are complete runs with uc80 `7557374` before the new optimization trials. Each program links to its upstream source or historical build record. Cycles are Z80 T-states. Image and BSS are bytes. The V7 `exp` output differs from the reference in both presets and receives no score.

## Early Unix (139)

| Program | Speed cycles | Image | BSS | Size cycles | Image | BSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [abs](early_unix/builds.md#abs) | 14,593 | 287 | 10 | 14,601 | 289 | 10 |
| [apply](early_unix/builds.md#apply) | 40,402 | 1,177 | 609 | 42,786 | 1,153 | 609 |
| [asin](early_unix/builds.md#asin) | 1,045,392 | 7,515 | 105 | 3,421,099 | 3,738 | 328 |
| [atan](early_unix/builds.md#atan) | 688,675 | 6,513 | 57 | 2,834,184 | 2,652 | 57 |
| [atof](early_unix/builds.md#atof) | 134,321 | 7,238 | 75 | 511,026 | 3,406 | 77 |
| [atoi](early_unix/builds.md#atoi) | 7,269 | 431 | 10 | 7,981 | 410 | 12 |
| [atol](early_unix/builds.md#atol) | 43,810 | 2,422 | 28 | 44,572 | 2,332 | 30 |
| [awk-fields](early_unix/builds.md#awk-fields) | 1,461,283 | 5,961 | 1,085 | 1,485,513 | 5,935 | 1,085 |
| [b_char](early_unix/builds.md#b_char) | 81,350 | 278 | 51 | 94,937 | 253 | 51 |
| [backgammon](early_unix/builds.md#backgammon) | 323,157 | 2,606 | 14 | 326,277 | 2,401 | 14 |
| [basename](early_unix/builds.md#basename) | 6,061 | 388 | 75 | 6,365 | 369 | 75 |
| [bcd](early_unix/builds.md#bcd) | 544,953 | 937 | 145 | 549,809 | 920 | 145 |
| [bcmp](early_unix/builds.md#bcmp) | 37,562 | 424 | 14 | 98,090 | 430 | 14 |
| [bzero](early_unix/builds.md#bzero) | 19,600 | 254 | 10 | 21,128 | 237 | 10 |
| [c_cos](early_unix/builds.md#c_cos) | 1,017,130 | 11,350 | 192 | 4,400,661 | 4,938 | 371 |
| [c_div](early_unix/builds.md#c_div) | 257,558 | 7,480 | 87 | 798,651 | 3,042 | 89 |
| [c_exp](early_unix/builds.md#c_exp) | 1,420,504 | 9,506 | 161 | 4,807,928 | 4,062 | 369 |
| [c_log](early_unix/builds.md#c_log) | 880,673 | 10,350 | 165 | 3,674,943 | 4,468 | 340 |
| [c_sin](early_unix/builds.md#c_sin) | 1,016,909 | 11,350 | 192 | 4,400,575 | 4,934 | 371 |
| [c_sqrt](early_unix/builds.md#c_sqrt) | 383,860 | 6,203 | 77 | 892,801 | 3,039 | 77 |
| [cabs](early_unix/builds.md#cabs) | 465,687 | 6,456 | 55 | 1,116,391 | 2,726 | 55 |
| [cal](early_unix/builds.md#cal) | 132,376 | 3,937 | 531 | 145,087 | 3,079 | 535 |
| [cat](early_unix/builds.md#cat) | 129,223 | 1,012 | 536 | 127,970 | 989 | 536 |
| [cb](early_unix/builds.md#cb) | 135,173 | 3,208 | 1,482 | 138,021 | 2,731 | 1,482 |
| [checkeq](early_unix/builds.md#checkeq) | 179,727 | 1,721 | 699 | 181,399 | 1,681 | 699 |
| [chmod](early_unix/builds.md#chmod) | 40,478 | 1,259 | 93 | 44,883 | 1,216 | 93 |
| [cmp](early_unix/builds.md#cmp) | 140,290 | 3,742 | 115 | 138,579 | 3,514 | 115 |
| [col](early_unix/builds.md#col) | 258,089 | 2,401 | 1,937 | 290,273 | 2,354 | 1,937 |
| [colcrt](early_unix/builds.md#colcrt) | 510,385 | 1,664 | 16,458 | 3,049,214 | 1,472 | 16,458 |
| [colrm](early_unix/builds.md#colrm) | 80,181 | 703 | 20 | 85,151 | 690 | 20 |
| [comm](early_unix/builds.md#comm) | 72,496 | 1,276 | 617 | 73,575 | 1,225 | 617 |
| [cribbage](early_unix/builds.md#cribbage) | 339,768 | 1,079 | 112 | 362,204 | 1,059 | 114 |
| [d_abs](early_unix/builds.md#d_abs) | 122,036 | 3,895 | 29 | 558,775 | 1,331 | 32 |
| [d_cnjg](early_unix/builds.md#d_cnjg) | 76,238 | 4,152 | 45 | 305,060 | 1,323 | 48 |
| [d_int](early_unix/builds.md#d_int) | 160,481 | 3,895 | 27 | 648,262 | 1,166 | 32 |
| [d_lg10](early_unix/builds.md#d_lg10) | 580,610 | 5,939 | 110 | 2,684,517 | 2,892 | 314 |
| [d_mod](early_unix/builds.md#d_mod) | 282,190 | 5,431 | 53 | 1,020,554 | 2,165 | 57 |
| [d_nint](early_unix/builds.md#d_nint) | 178,997 | 4,919 | 46 | 748,067 | 1,889 | 51 |
| [d_prod](early_unix/builds.md#d_prod) | 137,353 | 3,895 | 31 | 736,694 | 1,198 | 38 |
| [dd](early_unix/builds.md#dd) | 57,582 | 2,903 | 18 | 78,633 | 2,505 | 20 |
| [echo](early_unix/builds.md#echo) | 8,249 | 356 | 79 | 8,276 | 354 | 79 |
| [ecvt](early_unix/builds.md#ecvt) | 160,963 | 7,455 | 183 | 322,540 | 4,291 | 185 |
| [exp](early_unix/builds.md#exp) | WRONG | 7,854 | 97 | WRONG | 4,020 | 97 |
| [expand](early_unix/builds.md#expand) | 145,131 | 1,253 | 799 | 164,403 | 1,191 | 799 |
| [factor](early_unix/builds.md#factor) | 114,244 | 1,153 | 80 | 128,657 | 1,055 | 80 |
| [ffs](early_unix/builds.md#ffs) | 58,078 | 455 | 10 | 136,093 | 441 | 10 |
| [fgets](early_unix/builds.md#fgets) | 112,323 | 442 | 32 | 117,908 | 447 | 32 |
| [fgrep](early_unix/builds.md#fgrep) | 521,822 | 4,907 | 5,263 | 607,805 | 4,744 | 5,263 |
| [floor](early_unix/builds.md#floor) | 107,456 | 6,437 | 90 | 332,199 | 3,255 | 93 |
| [fold](early_unix/builds.md#fold) | 131,779 | 979 | 593 | 136,958 | 938 | 593 |
| [fortune](early_unix/builds.md#fortune) | 252,941 | 2,628 | 1,128 | 364,236 | 2,321 | 1,128 |
| [fputs](early_unix/builds.md#fputs) | 60,745 | 265 | 10 | 61,082 | 227 | 12 |
| [getenv](early_unix/builds.md#getenv) | 9,047 | 374 | 12 | 9,755 | 366 | 12 |
| [getopt](early_unix/builds.md#getopt) | 9,640 | 725 | 12 | 9,974 | 703 | 12 |
| [gets](early_unix/builds.md#gets) | 79,600 | 413 | 88 | 86,625 | 408 | 88 |
| [grep](early_unix/builds.md#grep) | 696,885 | 6,075 | 1,207 | 744,839 | 5,644 | 1,209 |
| [hangman](early_unix/builds.md#hangman) | 338,532 | 9,319 | 696 | 355,464 | 6,078 | 696 |
| [head](early_unix/builds.md#head) | 30,215 | 875 | 1,117 | 30,454 | 850 | 1,117 |
| [hypot](early_unix/builds.md#hypot) | 425,596 | 6,204 | 59 | 1,107,171 | 2,535 | 59 |
| [i_dim](early_unix/builds.md#i_dim) | 291,721 | 2,226 | 20 | 295,485 | 2,226 | 24 |
| [i_indx](early_unix/builds.md#i_indx) | 98,979 | 535 | 24 | 104,049 | 529 | 24 |
| [i_mod](early_unix/builds.md#i_mod) | 287,149 | 2,608 | 32 | 497,097 | 2,326 | 36 |
| [i_sign](early_unix/builds.md#i_sign) | 438,201 | 2,233 | 28 | 439,983 | 2,225 | 28 |
| [icvt](early_unix/builds.md#icvt) | 285,030 | 978 | 43 | 1,576,060 | 631 | 43 |
| [index](early_unix/builds.md#index) | 21,599 | 330 | 14 | 25,867 | 340 | 14 |
| [inet_addr](early_unix/builds.md#inet_addr) | 43,773 | 1,464 | 43 | 124,604 | 1,139 | 45 |
| [inet_lnaof](early_unix/builds.md#inet_lnaof) | 14,287 | 463 | 6 | 15,086 | 355 | 8 |
| [inet_makeaddr](early_unix/builds.md#inet_makeaddr) | 17,778 | 599 | 10 | 18,853 | 429 | 12 |
| [inet_netof](early_unix/builds.md#inet_netof) | 13,727 | 471 | 6 | 14,526 | 363 | 8 |
| [inet_network](early_unix/builds.md#inet_network) | 48,499 | 1,241 | 45 | 129,908 | 962 | 47 |
| [inet_ntoa](early_unix/builds.md#inet_ntoa) | 70,407 | 1,730 | 26 | 70,888 | 1,694 | 28 |
| [j0](early_unix/builds.md#j0) | 828,112 | 10,223 | 190 | 4,395,617 | 5,200 | 393 |
| [j1](early_unix/builds.md#j1) | 852,124 | 10,223 | 194 | 4,056,034 | 5,306 | 397 |
| [join](early_unix/builds.md#join) | 230,831 | 4,145 | 1,389 | 243,710 | 3,924 | 1,389 |
| [l3](early_unix/builds.md#l3) | 29,267 | 206 | 126 | 31,833 | 229 | 126 |
| [log](early_unix/builds.md#log) | 613,457 | 6,761 | 79 | 2,257,183 | 3,090 | 79 |
| [look](early_unix/builds.md#look) | 88,302 | 1,506 | 651 | 94,269 | 1,463 | 651 |
| [ls-mode](early_unix/builds.md#ls-mode) | 187,762 | 310 | 14 | 202,321 | 313 | 14 |
| [make-suffix](early_unix/builds.md#make-suffix) | 16,014 | 556 | 42 | 18,686 | 388 | 44 |
| [memccpy](early_unix/builds.md#memccpy) | 55,262 | 328 | 12 | 60,302 | 335 | 12 |
| [memchr](early_unix/builds.md#memchr) | 61,249 | 379 | 14 | 74,287 | 393 | 14 |
| [memcmp](early_unix/builds.md#memcmp) | 42,082 | 451 | 14 | 104,030 | 442 | 14 |
| [memcpy](early_unix/builds.md#memcpy) | 35,190 | 314 | 14 | 53,722 | 306 | 14 |
| [memset](early_unix/builds.md#memset) | 35,218 | 278 | 12 | 51,682 | 263 | 12 |
| [mktemp](early_unix/builds.md#mktemp) | 12,827 | 374 | 28 | 13,138 | 337 | 28 |
| [number](early_unix/builds.md#number) | 102,998 | 5,665 | 420 | 103,932 | 5,636 | 420 |
| [od](early_unix/builds.md#od) | 654,061 | 2,998 | 153 | 5,177,856 | 2,382 | 153 |
| [pow](early_unix/builds.md#pow) | 1,516,913 | 7,505 | 120 | 6,052,996 | 3,423 | 322 |
| [pow_di](early_unix/builds.md#pow_di) | 359,053 | 4,917 | 48 | 1,522,048 | 1,730 | 48 |
| [pow_ii](early_unix/builds.md#pow_ii) | 395,293 | 2,555 | 40 | 761,665 | 2,356 | 40 |
| [pow_zi](early_unix/builds.md#pow_zi) | 217,094 | 5,432 | 80 | 1,181,396 | 2,104 | 83 |
| [printenv](early_unix/builds.md#printenv) | 5,315 | 416 | 83 | 5,485 | 415 | 83 |
| [ptx](early_unix/builds.md#ptx) | 38,856 | 815 | 19 | 38,393 | 782 | 19 |
| [puts](early_unix/builds.md#puts) | 33,759 | 243 | 8 | 34,012 | 221 | 10 |
| [qsort](early_unix/builds.md#qsort) | 119,642 | 857 | 22 | 143,461 | 844 | 22 |
| [quiz](early_unix/builds.md#quiz) | 88,398 | 995 | 17 | 95,638 | 842 | 19 |
| [rand](early_unix/builds.md#rand) | 2,665 | 245 | 4 | 651,747 | 370 | 10 |
| [rdwr](early_unix/builds.md#rdwr) | 125,829 | 490 | 26 | 138,859 | 491 | 26 |
| [refer-shell](early_unix/builds.md#refer-shell) | 240,335 | 343 | 19 | 272,987 | 345 | 19 |
| [rev](early_unix/builds.md#rev) | 240,078 | 958 | 337 | 233,022 | 946 | 337 |
| [rindex](early_unix/builds.md#rindex) | 38,749 | 338 | 16 | 47,217 | 348 | 16 |
| [s_cat](early_unix/builds.md#s_cat) | 90,365 | 899 | 55 | 118,545 | 550 | 57 |
| [s_cmp](early_unix/builds.md#s_cmp) | 32,655 | 526 | 12 | 36,093 | 500 | 12 |
| [s_copy](early_unix/builds.md#s_copy) | 86,314 | 367 | 43 | 98,544 | 341 | 43 |
| [sh-glob](early_unix/builds.md#sh-glob) | 129,773 | 755 | 4 | 137,933 | 772 | 4 |
| [sin](early_unix/builds.md#sin) | 681,895 | 7,980 | 121 | 2,733,667 | 4,306 | 121 |
| [sinh](early_unix/builds.md#sinh) | 882,835 | 7,727 | 107 | 4,289,469 | 3,844 | 322 |
| [soelim](early_unix/builds.md#soelim) | 143,706 | 1,292 | 75 | 149,394 | 1,286 | 75 |
| [sort-lines](early_unix/builds.md#sort-lines) | 403,488 | 1,965 | 2,274 | 456,175 | 1,866 | 2,274 |
| [spell](early_unix/builds.md#spell) | 32,232 | 536 | 12 | 33,054 | 533 | 12 |
| [split](early_unix/builds.md#split) | 41,958 | 1,109 | 195 | 42,708 | 1,070 | 195 |
| [sqrt](early_unix/builds.md#sqrt) | 672,491 | 6,469 | 71 | 2,466,581 | 3,026 | 73 |
| [strcat](early_unix/builds.md#strcat) | 41,776 | 298 | 14 | 50,672 | 296 | 14 |
| [strcmp](early_unix/builds.md#strcmp) | 50,672 | 416 | 14 | 68,700 | 412 | 14 |
| [strcpy](early_unix/builds.md#strcpy) | 38,104 | 286 | 14 | 46,556 | 285 | 14 |
| [strcspn](early_unix/builds.md#strcspn) | 121,639 | 406 | 20 | 135,687 | 388 | 20 |
| [strlen](early_unix/builds.md#strlen) | 25,616 | 328 | 14 | 38,654 | 329 | 14 |
| [strncat](early_unix/builds.md#strncat) | 36,906 | 337 | 14 | 42,418 | 335 | 14 |
| [strncmp](early_unix/builds.md#strncmp) | 49,602 | 469 | 14 | 111,790 | 463 | 14 |
| [strncpy](early_unix/builds.md#strncpy) | 52,552 | 339 | 16 | 62,328 | 328 | 16 |
| [strpbrk](early_unix/builds.md#strpbrk) | 98,449 | 382 | 18 | 112,657 | 372 | 18 |
| [strspn](early_unix/builds.md#strspn) | 151,614 | 415 | 20 | 168,687 | 397 | 20 |
| [strtok](early_unix/builds.md#strtok) | 25,270 | 335 | 14 | 26,242 | 333 | 14 |
| [sum](early_unix/builds.md#sum) | 343,667 | 3,342 | 95 | 347,237 | 3,322 | 95 |
| [swab](early_unix/builds.md#swab) | 111,244 | 313 | 264 | 111,367 | 312 | 264 |
| [tan](early_unix/builds.md#tan) | 689,970 | 7,720 | 115 | 2,833,427 | 4,187 | 115 |
| [tanh](early_unix/builds.md#tanh) | 1,512,900 | 8,700 | 129 | 5,165,423 | 3,904 | 316 |
| [timezone](early_unix/builds.md#timezone) | 69,540 | 2,110 | 28 | 72,917 | 2,053 | 28 |
| [tr](early_unix/builds.md#tr) | 329,341 | 1,663 | 875 | 357,769 | 1,557 | 875 |
| [tsort](early_unix/builds.md#tsort) | 73,678 | 1,578 | 197 | 83,011 | 1,528 | 197 |
| [unexpand](early_unix/builds.md#unexpand) | 177,629 | 1,077 | 1,110 | 185,693 | 1,045 | 1,110 |
| [uniq](early_unix/builds.md#uniq) | 190,638 | 2,547 | 2,095 | 195,761 | 2,514 | 2,095 |
| [units-hash](early_unix/builds.md#units-hash) | 39,792 | 558 | 44 | 40,483 | 549 | 44 |
| [uucp](early_unix/builds.md#uucp) | 42,947 | 684 | 204 | 48,550 | 659 | 204 |
| [uudecode](early_unix/builds.md#uudecode) | 72,461 | 726 | 165 | 75,953 | 705 | 165 |
| [uuencode](early_unix/builds.md#uuencode) | 476,648 | 2,835 | 179 | 485,324 | 2,836 | 179 |
| [wc](early_unix/builds.md#wc) | 229,098 | 3,341 | 119 | 238,952 | 3,302 | 119 |
| [what](early_unix/builds.md#what) | 72,480 | 829 | 589 | 71,377 | 822 | 589 |
| [wump](early_unix/builds.md#wump) | 114,803 | 794 | 176 | 152,275 | 768 | 180 |

## TheAlgorithms/C (136)

| Program | Speed cycles | Image | BSS | Size cycles | Image | BSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [algo-1 twoSum](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1.c) | 26,831 | 749 | 54 | 26,831 | 749 | 54 |
| [algo-2 addTwoNumbers](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2.c) | 19,065 | 947 | 36 | 19,817 | 920 | 36 |
| [algo-3 lengthOfLongestSubstring](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/3.c) | 21,488 | 574 | 526 | 24,839 | 531 | 526 |
| [algo-4 findMedianSortedArrays](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/4.c) | 28,491 | 6,262 | 83 | 54,306 | 2,996 | 83 |
| [algo-7 reverse](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/7.c) | 9,776 | 656 | 10 | 11,813 | 599 | 10 |
| [algo-8 myAtoi](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/8.c) | 1,064,595 | 12,530 | 332 | 4,597,682 | 4,704 | 339 |
| [algo-9 isPalindrome](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/9.c) | 9,271 | 639 | 8 | 10,102 | 585 | 8 |
| [algo-10 isMatch](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/10.c) | 7,070 | 464 | 4 | 5,673 | 437 | 4 |
| [algo-11 maxArea](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/11.c) | 14,265 | 700 | 44 | 15,545 | 673 | 48 |
| [algo-12 intToRoman](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/12.c) | 20,089 | 2,318 | 20 | 20,089 | 2,316 | 20 |
| [algo-13 romanToInt](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/13.c) | 9,103 | 650 | 8 | 9,538 | 606 | 8 |
| [algo-16 threeSumClosest](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/16.c) | 64,233 | 1,079 | 68 | 66,140 | 1,080 | 68 |
| [algo-17 letterCombinations](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/17.c) | 53,867 | 1,191 | 43 | 58,822 | 1,158 | 43 |
| [algo-20 isValid](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/20.c) | 8,801 | 923 | 16 | 9,808 | 897 | 16 |
| [algo-21 mergeTwoLists](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/21.c) | 14,749 | 722 | 20 | 15,303 | 713 | 20 |
| [algo-24 swapPairs](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/24.c) | 9,275 | 523 | 16 | 9,449 | 523 | 16 |
| [algo-26 removeDuplicates](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/26.c) | 10,098 | 452 | 42 | 10,123 | 448 | 42 |
| [algo-27 removeElement](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/27.c) | 14,302 | 467 | 46 | 14,743 | 452 | 46 |
| [algo-28 strStr](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/28.c) | 10,948 | 624 | 12 | 12,433 | 616 | 12 |
| [algo-29 divide](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/29.c) | 26,454 | 894 | 24 | 33,481 | 688 | 24 |
| [algo-32 longestValidParentheses](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/32.c) | 39,350 | 1,244 | 18 | 41,649 | 1,210 | 18 |
| [algo-35 searchInsert](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/35.c) | 3,876 | 499 | 38 | 4,077 | 473 | 38 |
| [algo-38 countAndSay](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/38.c) | 46,506 | 4,327 | 25 | 105,174 | 1,407 | 28 |
| [algo-42 trap](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/42.c) | 16,880 | 988 | 52 | 19,352 | 981 | 52 |
| [algo-45 jump](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/45.c) | 19,925 | 1,123 | 58 | 21,214 | 1,116 | 58 |
| [algo-50 myPow](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/50.c) | 12,462 | 4,982 | 34 | 56,307 | 1,640 | 34 |
| [algo-53 maxSubArray](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/53.c) | 6,467 | 502 | 36 | 6,889 | 462 | 38 |
| [algo-62 uniquePaths](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/62.c) | 89,788 | 933 | 4 | 87,144 | 913 | 4 |
| [algo-63 uniquePathsWithObstacles](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/63.c) | 19,804 | 1,051 | 34 | 19,542 | 1,031 | 34 |
| [algo-66 plusOne](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/66.c) | 7,149 | 639 | 38 | 7,176 | 634 | 38 |
| [algo-69 mySqrt](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/69.c) | 95,612 | 1,366 | 56 | 195,619 | 1,027 | 46 |
| [algo-75 sortColors](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/75.c) | 16,203 | 548 | 46 | 16,287 | 551 | 46 |
| [algo-79 exist](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/79.c) | 28,519 | 1,360 | 32 | 32,103 | 1,368 | 36 |
| [algo-82 deleteDuplicates](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/82.c) | 7,445 | 576 | 16 | 7,708 | 560 | 16 |
| [algo-83 deleteDuplicates](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/83.c) | 8,227 | 539 | 16 | 8,652 | 524 | 16 |
| [algo-94 inorderTraversal](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/94.c) | 14,895 | 756 | 66 | 15,679 | 759 | 66 |
| [algo-98 isValidBST](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/98.c) | 12,643 | 724 | 52 | 13,544 | 702 | 52 |
| [algo-101 isSymmetric](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/101.c) | 4,449 | 649 | 52 | 4,746 | 648 | 52 |
| [algo-104 maxDepth](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/104.c) | 6,322 | 534 | 54 | 6,590 | 528 | 54 |
| [algo-108 sortedArrayToBST](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/108.c) | 30,069 | 666 | 36 | 30,069 | 666 | 36 |
| [algo-109 sortedListToBST](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/109.c) | 19,846 | 691 | 16 | 19,901 | 680 | 16 |
| [algo-110 isBalanced](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/110.c) | 14,212 | 688 | 54 | 16,154 | 662 | 54 |
| [algo-112 hasPathSum](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/112.c) | 10,044 | 622 | 52 | 9,304 | 583 | 52 |
| [algo-119 getRow](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/119.c) | 23,223 | 547 | 26 | 23,970 | 534 | 26 |
| [algo-121 maxProfit](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/121.c) | 9,001 | 523 | 44 | 9,447 | 484 | 46 |
| [algo-124 maxPathSum](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/124.c) | 34,311 | 745 | 56 | 36,067 | 738 | 56 |
| [algo-125 isPalindrome](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/125.c) | 15,069 | 683 | 10 | 19,119 | 628 | 10 |
| [algo-136 singleNumber](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/136.c) | 4,775 | 421 | 34 | 4,829 | 416 | 34 |
| [algo-141 hasCycle](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/141.c) | 6,232 | 544 | 16 | 6,349 | 539 | 16 |
| [algo-142 detectCycle](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/142.c) | 6,279 | 572 | 18 | 6,563 | 565 | 18 |
| [algo-153 findMin](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/153.c) | 3,706 | 454 | 30 | 3,772 | 450 | 30 |
| [algo-160 getIntersectionNode](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/160.c) | 7,202 | 598 | 18 | 7,382 | 593 | 18 |
| [algo-169 majorityElement](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/169.c) | 4,471 | 454 | 32 | 4,981 | 432 | 32 |
| [algo-189 rotate](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/189.c) | 24,204 | 468 | 48 | 25,939 | 467 | 48 |
| [algo-190 reverseBits](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/190.c) | 24,165 | 505 | 10 | 24,747 | 503 | 10 |
| [algo-191 hammingWeight](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/191.c) | 18,238 | 447 | 8 | 18,292 | 442 | 8 |
| [algo-201 rangeBitwiseAnd](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/201.c) | 2,405 | 318 | 4 | 2,506 | 304 | 4 |
| [algo-203 removeElements](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/203.c) | 8,105 | 516 | 16 | 8,137 | 511 | 16 |
| [algo-206 reverseList](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/206.c) | 9,070 | 500 | 16 | 9,129 | 494 | 16 |
| [algo-215 findKthLargest](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/215.c) | 34,736 | 753 | 54 | 35,851 | 752 | 54 |
| [algo-217 containsDuplicate](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/217.c) | 33,215 | 820 | 56 | 34,318 | 805 | 56 |
| [algo-223 computeArea](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/223.c) | 3,953 | 727 | 16 | 4,203 | 688 | 16 |
| [algo-226 invertTree](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/226.c) | 11,954 | 540 | 52 | 12,924 | 537 | 52 |
| [algo-230 kthSmallest](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/230.c) | 5,957 | 568 | 54 | 6,257 | 564 | 54 |
| [algo-231 isPowerOfTwo](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/231.c) | 2,076 | 305 | 4 | 2,125 | 296 | 4 |
| [algo-234 isPalindrome](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/234.c) | 7,465 | 654 | 24 | 7,627 | 638 | 24 |
| [algo-236 lowestCommonAncestor](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/236.c) | 22,516 | 1,213 | 68 | 23,557 | 1,202 | 68 |
| [algo-242 isAnagram](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/242.c) | 19,109 | 575 | 4,018 | 20,121 | 547 | 4,018 |
| [algo-268 missingNumber](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/268.c) | 4,663 | 426 | 32 | 4,717 | 421 | 32 |
| [algo-274 hIndex](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/274.c) | 31,861 | 1,372 | 70 | 32,515 | 1,356 | 70 |
| [algo-278 firstBadVersion](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/278.c) | 6,156 | 384 | 8 | 6,673 | 365 | 10 |
| [algo-283 moveZeroes](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/283.c) | 12,001 | 457 | 38 | 12,031 | 458 | 38 |
| [algo-287 findDuplicate](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/287.c) | 21,217 | 793 | 46 | 21,936 | 779 | 46 |
| [algo-344 reverseString](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/344.c) | 7,596 | 269 | 31 | 7,890 | 237 | 31 |
| [algo-367 isPerfectSquare](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/367.c) | 183,398 | 654 | 10 | 1,198,184 | 442 | 10 |
| [algo-387 firstUniqChar](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/387.c) | 40,618 | 657 | 12 | 41,854 | 636 | 12 |
| [algo-389 findTheDifference](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/389.c) | 9,902 | 454 | 12 | 10,594 | 427 | 12 |
| [algo-404 sumOfLeftLeaves](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/404.c) | 6,026 | 597 | 52 | 6,381 | 578 | 52 |
| [algo-434 countSegments](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/434.c) | 13,927 | 436 | 13 | 13,981 | 431 | 13 |
| [algo-442 findDuplicates](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/442.c) | 22,314 | 990 | 56 | 23,200 | 993 | 56 |
| [algo-461 hammingDistance](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/461.c) | 10,639 | 455 | 10 | 10,965 | 453 | 10 |
| [algo-476 findComplement](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/476.c) | 6,686 | 465 | 12 | 7,155 | 460 | 12 |
| [algo-485 findMaxConsecutiveOnes](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/485.c) | 5,926 | 445 | 44 | 5,980 | 440 | 44 |
| [algo-509 fib](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/509.c) | 55,773 | 319 | 4 | 57,262 | 314 | 4 |
| [algo-520 detectCapitalUse](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/520.c) | 4,636 | 447 | 10 | 4,700 | 440 | 10 |
| [algo-540 singleNonDuplicate](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/540.c) | 3,367 | 512 | 36 | 3,483 | 507 | 36 |
| [algo-561 arrayPairSum](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/561.c) | 34,447 | 799 | 58 | 35,550 | 798 | 58 |
| [algo-567 checkInclusion](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/567.c) | 20,453 | 1,150 | 36 | 21,995 | 1,129 | 36 |
| [algo-617 mergeTrees](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/617.c) | 21,451 | 874 | 60 | 22,446 | 861 | 60 |
| [algo-647 countSubstrings](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/647.c) | 34,257 | 540 | 10 | 34,415 | 537 | 10 |
| [algo-669 trimBST](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/669.c) | 9,423 | 643 | 52 | 9,599 | 642 | 52 |
| [algo-674 findLengthOfLCIS](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/674.c) | 6,972 | 510 | 42 | 7,458 | 495 | 42 |
| [algo-700 searchBST](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/700.c) | 4,644 | 542 | 52 | 4,912 | 536 | 52 |
| [algo-701 insertIntoBST](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/701.c) | 11,179 | 704 | 56 | 11,393 | 703 | 56 |
| [algo-704 search](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/704.c) | 3,469 | 500 | 38 | 3,631 | 474 | 38 |
| [algo-709 toLowerCase](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/709.c) | 21,425 | 274 | 26 | 22,136 | 253 | 26 |
| [algo-771 numJewelsInStones](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/771.c) | 24,857 | 520 | 1,016 | 29,125 | 473 | 1,016 |
| [algo-807 maxIncreaseKeepingSkyline](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/807.c) | 20,765 | 1,188 | 64 | 22,403 | 1,136 | 64 |
| [algo-852 peakIndexInMountainArray](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/852.c) | 2,873 | 540 | 38 | 2,948 | 539 | 38 |
| [algo-876 middleNode](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/876.c) | 6,027 | 532 | 16 | 6,113 | 524 | 16 |
| [algo-905 sortArrayByParity](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/905.c) | 17,949 | 693 | 54 | 18,357 | 682 | 54 |
| [algo-917 reverseOnlyLetters](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/917.c) | 11,088 | 360 | 29 | 11,838 | 331 | 29 |
| [algo-931 minFallingPathSum](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/931.c) | 18,770 | 1,155 | 56 | 20,791 | 1,107 | 56 |
| [algo-938 rangeSumBST](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/938.c) | 9,884 | 647 | 52 | 10,152 | 641 | 52 |
| [algo-953 isAlienSorted](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/953.c) | 12,409 | 674 | 84 | 13,098 | 657 | 84 |
| [algo-965 isUnivalTree](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/965.c) | 4,205 | 597 | 52 | 4,505 | 587 | 52 |
| [algo-977 sortedSquares](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/977.c) | 14,652 | 843 | 42 | 15,996 | 805 | 42 |
| [algo-979 distributeCoins](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/979.c) | 33,435 | 1,105 | 58 | 34,227 | 1,104 | 58 |
| [algo-997 findJudge](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/997.c) | 8,413 | 946 | 50 | 8,648 | 936 | 50 |
| [algo-1008 bstFromPreorder](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1008.c) | 16,984 | 722 | 24 | 17,313 | 718 | 24 |
| [algo-1019 nextLargerNodes](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1019.c) | 13,884 | 775 | 28 | 14,039 | 760 | 28 |
| [algo-1026 maxAncestorDiff](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1026.c) | 18,266 | 991 | 58 | 19,625 | 866 | 58 |
| [algo-1089 duplicateZeros](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1089.c) | 11,821 | 648 | 40 | 12,538 | 635 | 40 |
| [algo-1137 tribonacci](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1137.c) | 4,125 | 364 | 12 | 4,075 | 354 | 12 |
| [algo-1147 longestDecomposition](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1147.c) | 28,185 | 1,251 | 20 | 29,447 | 1,215 | 20 |
| [algo-1184 distanceBetweenBusStops](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1184.c) | 7,449 | 580 | 44 | 7,873 | 568 | 44 |
| [algo-1189 maxNumberOfBalloons](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1189.c) | 6,090 | 533 | 18 | 6,939 | 498 | 20 |
| [algo-1207 uniqueOccurrences](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1207.c) | 8,255,231 | 1,136 | 62 | 8,528,034 | 1,108 | 62 |
| [algo-1283 smallestDivisor](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1283.c) | 32,966 | 1,123 | 64 | 43,236 | 1,058 | 64 |
| [algo-1524 numOfSubarrays](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1524.c) | 12,034 | 721 | 50 | 21,625 | 700 | 50 |
| [algo-1653 minimumDeletions](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1653.c) | 10,177 | 486 | 16 | 11,397 | 474 | 16 |
| [algo-1657 closeStrings](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1657.c) | 136,620 | 1,941 | 58 | 141,518 | 1,921 | 58 |
| [algo-1695 maximumUniqueSubarray](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1695.c) | 993,071 | 813 | 54 | 994,282 | 794 | 54 |
| [algo-1704 halvesAreAlike](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1704.c) | 6,819 | 455 | 13 | 6,873 | 450 | 13 |
| [algo-1752 check](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1752.c) | 4,547 | 512 | 27 | 4,899 | 497 | 27 |
| [algo-1769 minOperations](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1769.c) | 15,348 | 645 | 32 | 15,644 | 634 | 32 |
| [algo-1833 maxIceCream](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1833.c) | 36,575 | 844 | 60 | 38,191 | 836 | 60 |
| [algo-1838 maxFrequency](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/1838.c) | 63,220 | 2,145 | 92 | 171,400 | 2,017 | 96 |
| [algo-2024 maxConsecutiveAnswers](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2024.c) | 37,118 | 571 | 17 | 42,244 | 569 | 19 |
| [algo-2095 deleteMiddle](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2095.c) | 9,188 | 627 | 20 | 9,505 | 612 | 20 |
| [algo-2125 numberOfBeams](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2125.c) | 8,039 | 646 | 28 | 8,571 | 616 | 28 |
| [algo-2130 pairSum](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2130.c) | 9,265 | 691 | 22 | 9,877 | 677 | 22 |
| [algo-2222 numberOfWays](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2222.c) | 15,277 | 522 | 30 | 15,363 | 524 | 32 |
| [algo-2256 minimumAverageDifference](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2256.c) | 54,439 | 1,262 | 88 | 331,258 | 947 | 88 |
| [algo-2270 waysToSplitArray](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2270.c) | 13,954 | 621 | 50 | 14,572 | 591 | 50 |
| [algo-2279 maximumBags](https://github.com/TheAlgorithms/C/blob/e5dad3fa8def3726ec850ca66a7f51521f8ad393/leetcode/src/2279.c) | 11,007 | 1,303 | 65 | 11,339 | 1,297 | 65 |

## CMSIS-DSP (82)

| Program | Speed cycles | Image | BSS | Size cycles | Image | BSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [dsp-abs](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_abs_f32.c) | 35,077 | 590 | 158 | 37,264 | 576 | 158 |
| [dsp-absmax](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_absmax_f32.c) | 19,987 | 932 | 174 | 21,840 | 840 | 174 |
| [dsp-absmin](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_absmin_f32.c) | 20,565 | 932 | 174 | 21,189 | 840 | 174 |
| [dsp-accumulate](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_accumulate_f32.c) | 23,501 | 1,502 | 181 | 45,404 | 1,153 | 181 |
| [dsp-add](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_add_f32.c) | 46,965 | 1,572 | 181 | 70,572 | 1,226 | 181 |
| [dsp-bartlett](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/WindowFunctions/arm_bartlett_f32.c) | 90,194 | 5,494 | 203 | 480,755 | 2,276 | 203 |
| [dsp-barycenter](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_barycenter_f32.c) | 68,996 | 5,622 | 215 | 236,169 | 2,290 | 215 |
| [dsp-biquad_cascade_df1](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_biquad_cascade_df1_f32.c) | 344,671 | 5,622 | 511 | 1,733,964 | 2,327 | 514 |
| [dsp-biquad_cascade_df2T](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_biquad_cascade_df2T_f32.c) | 329,754 | 5,366 | 503 | 1,958,240 | 2,112 | 506 |
| [dsp-biquad_cascade_stereo_df2T](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_biquad_cascade_stereo_df2T_f32.c) | 322,460 | 5,878 | 519 | 1,856,269 | 2,482 | 522 |
| [dsp-bitonic_sort](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_bitonic_sort_f32.c) | 153,321 | 1,521 | 187 | 187,154 | 1,333 | 187 |
| [dsp-blackman_harris_92db](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/WindowFunctions/arm_blackman_harris_92db_f32.c) | 2,590,017 | 7,976 | 296 | 11,661,589 | 4,224 | 503 |
| [dsp-braycurtis_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_braycurtis_distance_f32.c) | 87,485 | 2,221 | 203 | 186,406 | 1,800 | 203 |
| [dsp-bubble_sort](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_bubble_sort_f32.c) | 127,565 | 1,020 | 172 | 144,553 | 908 | 172 |
| [dsp-canberra_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_canberra_distance_f32.c) | 152,057 | 2,309 | 207 | 275,344 | 1,993 | 207 |
| [dsp-chebyshev_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_chebyshev_distance_f32.c) | 40,989 | 1,950 | 189 | 68,948 | 1,497 | 189 |
| [dsp-cityblock_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_cityblock_distance_f32.c) | 50,632 | 1,640 | 185 | 98,764 | 1,274 | 185 |
| [dsp-clip](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_clip_f32.c) | 48,227 | 904 | 162 | 55,662 | 792 | 162 |
| [dsp-cmplx_conj](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/ComplexMathFunctions/arm_cmplx_conj_f32.c) | 30,370 | 603 | 158 | 32,125 | 576 | 158 |
| [dsp-cmplx_dot_prod](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/ComplexMathFunctions/arm_cmplx_dot_prod_f32.c) | 67,261 | 5,110 | 218 | 349,214 | 1,913 | 221 |
| [dsp-cmplx_mag](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/ComplexMathFunctions/arm_cmplx_mag_f32.c) | 148,091 | 4,537 | 208 | 276,687 | 1,901 | 211 |
| [dsp-cmplx_mag_squared](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/ComplexMathFunctions/arm_cmplx_mag_squared_f32.c) | 51,237 | 4,278 | 202 | 179,514 | 1,630 | 205 |
| [dsp-cmplx_mult_cmplx](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/ComplexMathFunctions/arm_cmplx_mult_cmplx_f32.c) | 76,311 | 5,110 | 210 | 337,342 | 1,878 | 213 |
| [dsp-cmplx_mult_real](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/ComplexMathFunctions/arm_cmplx_mult_real_f32.c) | 46,255 | 4,086 | 179 | 173,757 | 1,189 | 182 |
| [dsp-conv](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_conv_f32.c) | 438,633 | 5,110 | 208 | 1,620,667 | 1,871 | 211 |
| [dsp-conv_partial](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_conv_partial_f32.c) | 259,605 | 5,110 | 210 | 1,053,891 | 1,975 | 213 |
| [dsp-copy](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_copy_f32.c) | 31,133 | 566 | 158 | 32,605 | 542 | 158 |
| [dsp-correlate](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_correlate_f32.c) | 456,888 | 5,366 | 212 | 1,651,511 | 2,117 | 215 |
| [dsp-correlation_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_correlation_distance_f32.c) | 260,828 | 6,905 | 235 | 879,006 | 3,165 | 235 |
| [dsp-cosine_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_cosine_distance_f32.c) | 142,622 | 6,393 | 227 | 578,505 | 2,627 | 227 |
| [dsp-dot_prod](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_dot_prod_f32.c) | 37,444 | 4,854 | 198 | 177,309 | 1,667 | 201 |
| [dsp-entropy](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_entropy_f32.c) | 993,254 | 6,543 | 264 | 4,120,078 | 3,129 | 466 |
| [dsp-euclidean_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_euclidean_distance_f32.c) | 83,278 | 4,601 | 202 | 258,319 | 1,959 | 205 |
| [dsp-fir](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_fir_f32.c) | 165,134 | 5,110 | 482 | 707,940 | 1,976 | 485 |
| [dsp-fir_decimate](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_fir_decimate_f32.c) | 99,628 | 5,622 | 503 | 356,865 | 2,299 | 506 |
| [dsp-fir_interpolate](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_fir_interpolate_f32.c) | 328,318 | 5,366 | 487 | 1,410,497 | 2,093 | 490 |
| [dsp-fir_lattice](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_fir_lattice_f32.c) | 349,352 | 5,366 | 488 | 1,543,660 | 2,023 | 491 |
| [dsp-hamming](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/WindowFunctions/arm_hamming_f32.c) | 849,291 | 7,976 | 296 | 3,941,055 | 4,043 | 503 |
| [dsp-hanning](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/WindowFunctions/arm_hanning_f32.c) | 822,225 | 7,976 | 296 | 3,919,575 | 4,048 | 503 |
| [dsp-heap_sort](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_heap_sort_f32.c) | 240,313 | 1,559 | 170 | 288,718 | 1,359 | 170 |
| [dsp-hft90d](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/WindowFunctions/arm_hft90d_f32.c) | 3,456,147 | 8,232 | 296 | 15,556,938 | 4,285 | 503 |
| [dsp-iir_lattice](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FilteringFunctions/arm_iir_lattice_f32.c) | 565,762 | 5,366 | 498 | 2,524,420 | 2,211 | 501 |
| [dsp-insertion_sort](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_insertion_sort_f32.c) | 85,315 | 976 | 175 | 94,758 | 878 | 175 |
| [dsp-jensenshannon_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_jensenshannon_distance_f32.c) | 1,962,586 | 7,601 | 289 | 7,664,825 | 4,082 | 488 |
| [dsp-kullback_leibler](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_kullback_leibler_f32.c) | 876,660 | 7,086 | 275 | 3,745,620 | 3,642 | 474 |
| [dsp-logsumexp](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_logsumexp_f32.c) | 1,004,901 | 5,448 | 291 | 1,755,737 | 3,770 | 490 |
| [dsp-mat_add](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_add_f32.c) | 15,014 | 1,777 | 209 | 25,779 | 1,372 | 209 |
| [dsp-mat_cmplx_mult](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_cmplx_mult_f32.c) | 75,977 | 5,622 | 270 | 356,172 | 2,248 | 273 |
| [dsp-mat_cmplx_trans](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_cmplx_trans_f32.c) | 17,477 | 750 | 188 | 18,293 | 725 | 188 |
| [dsp-mat_mult](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_mult_f32.c) | 26,581 | 5,110 | 248 | 87,025 | 1,991 | 251 |
| [dsp-mat_scale](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_scale_f32.c) | 14,251 | 4,086 | 201 | 45,105 | 1,259 | 204 |
| [dsp-mat_sub](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_sub_f32.c) | 15,191 | 1,790 | 209 | 26,198 | 1,391 | 209 |
| [dsp-mat_trans](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_trans_f32.c) | 11,929 | 787 | 194 | 12,249 | 768 | 194 |
| [dsp-mat_vec_mult](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/MatrixFunctions/arm_mat_vec_mult_f32.c) | 15,644 | 5,878 | 282 | 46,508 | 2,570 | 285 |
| [dsp-max](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_max_f32.c) | 16,699 | 893 | 174 | 18,616 | 794 | 174 |
| [dsp-mean](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_mean_f32.c) | 28,421 | 2,113 | 195 | 56,958 | 1,790 | 195 |
| [dsp-merge_sort](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_merge_sort_f32.c) | 155,571 | 1,484 | 240 | 177,159 | 1,323 | 240 |
| [dsp-min](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_min_f32.c) | 15,523 | 893 | 174 | 17,602 | 794 | 174 |
| [dsp-minkowski_distance](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/DistanceFunctions/arm_minkowski_distance_f32.c) | 4,493,340 | 9,776 | 459 | 11,226,570 | 4,850 | 474 |
| [dsp-mse](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_mse_f32.c) | 73,125 | 4,854 | 209 | 256,067 | 2,298 | 209 |
| [dsp-mult](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_mult_f32.c) | 46,679 | 3,830 | 177 | 165,043 | 1,127 | 180 |
| [dsp-negate](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_negate_f32.c) | 31,373 | 570 | 158 | 32,845 | 546 | 158 |
| [dsp-nuttall3](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/WindowFunctions/arm_nuttall3_f32.c) | 1,639,607 | 7,976 | 296 | 7,735,801 | 4,135 | 503 |
| [dsp-offset](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_offset_f32.c) | 46,372 | 1,504 | 181 | 68,649 | 1,155 | 181 |
| [dsp-power](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_power_f32.c) | 47,785 | 4,022 | 200 | 186,935 | 1,584 | 203 |
| [dsp-quaternion2rotation](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/QuaternionMathFunctions/arm_quaternion2rotation_f32.c) | 178,961 | 6,070 | 274 | 771,469 | 2,529 | 277 |
| [dsp-quaternion_conjugate](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/QuaternionMathFunctions/arm_quaternion_conjugate_f32.c) | 29,841 | 683 | 160 | 31,245 | 674 | 160 |
| [dsp-quaternion_inverse](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/QuaternionMathFunctions/arm_quaternion_inverse_f32.c) | 128,774 | 5,814 | 205 | 323,336 | 2,290 | 205 |
| [dsp-quaternion_norm](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/QuaternionMathFunctions/arm_quaternion_norm_f32.c) | 88,273 | 5,305 | 206 | 233,022 | 2,032 | 209 |
| [dsp-quaternion_normalize](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/QuaternionMathFunctions/arm_quaternion_normalize_f32.c) | 177,930 | 6,073 | 211 | 372,086 | 2,551 | 211 |
| [dsp-quaternion_product](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/QuaternionMathFunctions/arm_quaternion_product_f32.c) | 137,313 | 6,134 | 198 | 682,648 | 2,404 | 201 |
| [dsp-quick_sort](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_quick_sort_f32.c) | 135,872 | 1,543 | 182 | 165,341 | 1,280 | 182 |
| [dsp-rms](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_rms_f32.c) | 65,219 | 5,049 | 209 | 213,276 | 2,429 | 209 |
| [dsp-scale](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_scale_f32.c) | 44,674 | 3,766 | 177 | 172,890 | 1,056 | 180 |
| [dsp-selection_sort](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_selection_sort_f32.c) | 142,773 | 1,072 | 181 | 162,094 | 967 | 181 |
| [dsp-std](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_std_f32.c) | 107,486 | 5,305 | 225 | 326,594 | 2,725 | 225 |
| [dsp-sub](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/BasicMathFunctions/arm_sub_f32.c) | 48,192 | 1,580 | 181 | 73,431 | 1,245 | 181 |
| [dsp-var](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/StatisticsFunctions/arm_var_f32.c) | 94,753 | 5,046 | 213 | 313,807 | 2,398 | 213 |
| [dsp-vexp](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FastMathFunctions/arm_vexp_f32.c) | 1,013,996 | 3,560 | 267 | 1,407,060 | 3,420 | 482 |
| [dsp-vlog](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/FastMathFunctions/arm_vlog_f32.c) | 1,596,684 | 3,485 | 283 | 2,063,473 | 3,315 | 482 |
| [dsp-weighted_average](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/SupportFunctions/arm_weighted_average_f32.c) | 57,347 | 5,366 | 207 | 225,520 | 2,064 | 207 |
| [dsp-welch](https://github.com/ARM-software/CMSIS-DSP/blob/6c27d38bd524ad829e20b2f95d6e792bea6b9b52/Source/WindowFunctions/arm_welch_f32.c) | 112,847 | 5,750 | 203 | 469,629 | 2,154 | 203 |

## raymath (63)

| Program | Speed cycles | Image | BSS | Size cycles | Image | BSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [ray-Clamp](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 3,038 | 702 | 20 | 3,423 | 608 | 20 |
| [ray-FloatEquals](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 9,247 | 5,338 | 60 | 19,421 | 2,218 | 63 |
| [ray-Lerp](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 5,262 | 4,738 | 54 | 16,987 | 1,467 | 57 |
| [ray-MatrixAdd](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 36,861 | 2,890 | 217 | 56,195 | 2,524 | 217 |
| [ray-MatrixCompose](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 138,319 | 12,958 | 280 | 528,713 | 6,615 | 283 |
| [ray-MatrixDeterminant](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 31,057 | 6,838 | 112 | 95,547 | 3,241 | 115 |
| [ray-MatrixFrustum](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 60,744 | 6,286 | 247 | 126,575 | 2,784 | 247 |
| [ray-MatrixInvert](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 98,425 | 10,422 | 351 | 325,143 | 5,834 | 351 |
| [ray-MatrixLookAt](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 133,006 | 7,837 | 297 | 483,986 | 4,294 | 297 |
| [ray-MatrixMultiply](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 83,611 | 9,718 | 232 | 262,448 | 5,146 | 235 |
| [ray-MatrixMultiplyValue](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 35,826 | 4,794 | 213 | 95,007 | 1,789 | 216 |
| [ray-MatrixOrtho](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 58,985 | 2,798 | 243 | 88,071 | 2,316 | 243 |
| [ray-MatrixPerspective](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 88,547 | 8,726 | 368 | 311,912 | 4,810 | 563 |
| [ray-MatrixRotate](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 220,892 | 10,510 | 370 | 877,805 | 5,577 | 573 |
| [ray-MatrixRotateXYZ](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 253,904 | 9,000 | 353 | 1,140,940 | 4,592 | 559 |
| [ray-MatrixRotateZYX](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 250,350 | 9,000 | 353 | 1,133,828 | 4,690 | 559 |
| [ray-MatrixScale](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 23,147 | 822 | 194 | 24,246 | 798 | 194 |
| [ray-MatrixSubtract](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 37,609 | 2,898 | 217 | 58,523 | 2,543 | 217 |
| [ray-MatrixTrace](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 6,723 | 1,711 | 39 | 10,933 | 1,351 | 39 |
| [ray-MatrixTranslate](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 23,207 | 840 | 194 | 24,306 | 816 | 194 |
| [ray-MatrixTranspose](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 26,014 | 1,314 | 194 | 27,113 | 1,290 | 194 |
| [ray-Normalize](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 9,193 | 1,938 | 53 | 15,571 | 1,525 | 53 |
| [ray-QuaternionCubicHermiteSpline](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 84,383 | 8,893 | 337 | 310,882 | 4,626 | 337 |
| [ray-QuaternionFromAxisAngle](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 131,469 | 9,742 | 226 | 502,317 | 5,109 | 429 |
| [ray-QuaternionFromEuler](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 201,117 | 8,744 | 209 | 957,497 | 4,270 | 415 |
| [ray-QuaternionFromMatrix](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 39,184 | 7,353 | 127 | 68,822 | 3,437 | 127 |
| [ray-QuaternionFromVector3ToVector3](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 73,473 | 7,595 | 141 | 281,426 | 3,533 | 141 |
| [ray-QuaternionLerp](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 17,677 | 5,274 | 88 | 61,429 | 1,901 | 91 |
| [ray-QuaternionMultiply](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 20,567 | 5,782 | 120 | 69,302 | 2,454 | 123 |
| [ray-QuaternionNlerp](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 52,091 | 6,813 | 121 | 182,134 | 3,330 | 121 |
| [ray-QuaternionNormalize](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 33,377 | 6,025 | 105 | 108,646 | 2,659 | 105 |
| [ray-QuaternionSlerp](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 129,750 | 12,773 | 270 | 505,356 | 6,812 | 473 |
| [ray-QuaternionToEuler](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 56,897 | 10,984 | 201 | 239,363 | 5,035 | 376 |
| [ray-QuaternionToMatrix](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 47,529 | 6,022 | 268 | 187,906 | 2,452 | 271 |
| [ray-Remap](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 13,323 | 5,258 | 57 | 33,619 | 2,003 | 57 |
| [ray-Vector2Angle](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 24,266 | 9,003 | 151 | 85,867 | 4,053 | 326 |
| [ray-Vector2CrossProduct](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 5,219 | 4,742 | 54 | 23,533 | 1,550 | 57 |
| [ray-Vector2LineAngle](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 85,160 | 6,059 | 161 | 155,756 | 4,110 | 344 |
| [ray-Vector2Rotate](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 107,401 | 8,232 | 169 | 497,458 | 3,887 | 375 |
| [ray-Vector3Angle](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 106,877 | 9,526 | 169 | 359,335 | 4,663 | 344 |
| [ray-Vector3Barycenter](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 57,703 | 7,334 | 139 | 250,883 | 3,284 | 139 |
| [ray-Vector3Clamp](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 14,162 | 1,648 | 58 | 14,379 | 1,619 | 58 |
| [ray-Vector3ClampValue](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 26,520 | 6,285 | 93 | 80,980 | 2,682 | 93 |
| [ray-Vector3CrossProduct](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 14,257 | 5,006 | 76 | 69,795 | 1,808 | 79 |
| [ray-Vector3CubicHermite](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 66,134 | 6,826 | 84 | 378,748 | 3,091 | 87 |
| [ray-Vector3Distance](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 24,785 | 4,497 | 66 | 55,892 | 1,991 | 69 |
| [ray-Vector3DotProduct](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 6,452 | 4,750 | 54 | 33,419 | 1,634 | 57 |
| [ray-Vector3Length](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 19,306 | 4,997 | 60 | 47,529 | 1,822 | 63 |
| [ray-Vector3Lerp](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 14,955 | 5,010 | 76 | 49,565 | 1,781 | 79 |
| [ray-Vector3Max](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 10,420 | 1,198 | 50 | 10,637 | 1,169 | 50 |
| [ray-Vector3Min](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 9,913 | 1,198 | 50 | 10,130 | 1,169 | 50 |
| [ray-Vector3MoveTowards](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 52,076 | 6,549 | 105 | 137,535 | 2,908 | 105 |
| [ray-Vector3Normalize](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 29,841 | 5,765 | 93 | 95,087 | 2,540 | 93 |
| [ray-Vector3Perpendicular](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 12,655 | 5,532 | 116 | 34,268 | 2,128 | 119 |
| [ray-Vector3Project](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 21,758 | 5,774 | 91 | 105,581 | 2,326 | 91 |
| [ray-Vector3Reflect](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 15,363 | 5,262 | 80 | 99,736 | 1,876 | 83 |
| [ray-Vector3Refract](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 43,309 | 6,293 | 90 | 188,384 | 2,607 | 93 |
| [ray-Vector3Reject](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 25,111 | 5,774 | 91 | 114,049 | 2,396 | 91 |
| [ray-Vector3RotateByAxisAngle](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 138,460 | 10,522 | 242 | 612,361 | 5,676 | 445 |
| [ray-Vector3RotateByQuaternion](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 42,791 | 7,314 | 76 | 180,693 | 3,370 | 79 |
| [ray-Vector3Transform](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 20,320 | 5,826 | 88 | 74,817 | 2,369 | 91 |
| [ray-Vector3Unproject](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 182,794 | 15,618 | 355 | 826,104 | 9,548 | 355 |
| [ray-Wrap](https://github.com/raysan5/raylib/blob/6c9da9b97a6788b92af094d6f527fa9c6e802e91/src/raymath.h) | 12,598 | 6,392 | 85 | 21,981 | 3,101 | 85 |

## Exercism C (52)

| Program | Speed cycles | Image | BSS | Size cycles | Image | BSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [ex-all-your-base](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/all-your-base/.meta/example.c) | 3,146,166 | 14,090 | 472 | 14,299,013 | 6,332 | 479 |
| [ex-allergies](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/allergies/.meta/example.c) | 62,498 | 4,080 | 103 | 71,199 | 3,177 | 107 |
| [ex-atbash-cipher](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/atbash-cipher/.meta/example.c) | 641,386 | 2,190 | 94 | 625,960 | 1,993 | 94 |
| [ex-binary](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/binary/.meta/example.c) | 23,662 | 936 | 79 | 24,130 | 927 | 79 |
| [ex-binary-search](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/binary-search/.meta/example.c) | 20,888 | 1,571 | 109 | 22,660 | 1,318 | 109 |
| [ex-binary-search-tree](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/binary-search-tree/.meta/example.c) | 104,282 | 5,412 | 122 | 112,113 | 5,000 | 122 |
| [ex-bob](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/bob/.meta/example.c) | 190,277 | 2,207 | 80 | 208,487 | 2,201 | 80 |
| [ex-crypto-square](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/crypto-square/.meta/example.c) | 269,065 | 4,552 | 122 | 338,211 | 4,676 | 122 |
| [ex-diamond](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/diamond/.meta/example.c) | 323,744 | 5,253 | 205 | 336,051 | 5,218 | 205 |
| [ex-dnd-character](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/dnd-character/.meta/example.c) | 261,299 | 4,000 | 177 | 406,127 | 3,357 | 177 |
| [ex-etl](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/etl/.meta/example.c) | 172,479 | 4,623 | 245 | 179,456 | 4,566 | 245 |
| [ex-grains](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/grains/.meta/example.c) | 556,980 | 1,427 | 97 | 557,453 | 1,382 | 97 |
| [ex-hamming](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/hamming/.meta/example.c) | 19,751 | 791 | 81 | 19,751 | 791 | 81 |
| [ex-intergalactic-transmission](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/intergalactic-transmission/.meta/example.c) | 686,713 | 3,851 | 230 | 728,131 | 3,626 | 230 |
| [ex-isogram](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/isogram/.meta/example.c) | 113,917 | 1,340 | 86 | 116,029 | 1,343 | 86 |
| [ex-kindergarten-garden](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/kindergarten-garden/.meta/example.c) | 121,523 | 2,857 | 123 | 124,096 | 2,259 | 123 |
| [ex-knapsack](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/knapsack/.meta/example.c) | 33,613,508 | 3,791 | 139 | 34,149,500 | 3,482 | 139 |
| [ex-largest-series-product](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/largest-series-product/.meta/example.c) | 568,928 | 2,922 | 143 | 8,024,733 | 2,234 | 126 |
| [ex-leap](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/leap/.meta/example.c) | 16,462 | 924 | 75 | 17,219 | 904 | 75 |
| [ex-linked-list](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/linked-list/.meta/example.c) | 141,169 | 3,266 | 87 | 147,166 | 3,170 | 87 |
| [ex-list-ops](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/list-ops/.meta/example.c) | 489,764 | 5,316 | 131 | 496,592 | 5,136 | 131 |
| [ex-luhn](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/luhn/.meta/example.c) | 115,135 | 1,885 | 84 | 130,766 | 1,868 | 84 |
| [ex-matching-brackets](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/matching-brackets/.meta/example.c) | 92,148 | 1,549 | 80 | 90,805 | 1,536 | 80 |
| [ex-meetup](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/meetup/.meta/example.c) | 15,339,423 | 8,402 | 187 | 15,661,178 | 8,165 | 187 |
| [ex-minesweeper](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/minesweeper/.meta/example.c) | 311,959 | 4,999 | 148 | 338,304 | 4,755 | 148 |
| [ex-nucleotide-count](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/nucleotide-count/.meta/example.c) | 244,686 | 2,662 | 106 | 250,273 | 2,650 | 106 |
| [ex-pangram](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/pangram/.meta/example.c) | 214,233 | 1,674 | 166 | 223,005 | 1,440 | 166 |
| [ex-pascals-triangle](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/pascals-triangle/.meta/example.c) | 304,228 | 4,167 | 195 | 307,901 | 4,052 | 195 |
| [ex-phone-number](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/phone-number/.meta/example.c) | 292,538 | 3,326 | 118 | 312,418 | 2,522 | 118 |
| [ex-prime-factors](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/prime-factors/.meta/example.c) | 114,725,112 | 3,711 | 170 | 549,829,685 | 3,133 | 162 |
| [ex-protein-translation](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/protein-translation/.meta/example.c) | 475,757 | 11,099 | 175 | 496,079 | 7,782 | 175 |
| [ex-queen-attack](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/queen-attack/.meta/example.c) | 17,517 | 1,427 | 77 | 18,959 | 1,225 | 77 |
| [ex-rail-fence-cipher](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/rail-fence-cipher/.meta/example.c) | 92,369 | 1,971 | 97 | 106,827 | 1,883 | 97 |
| [ex-raindrops](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/raindrops/.meta/example.c) | 86,293 | 2,650 | 115 | 94,850 | 2,584 | 115 |
| [ex-react](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/react/.meta/example.c) | 347,993 | 4,172 | 113 | 358,371 | 4,042 | 113 |
| [ex-reverse-string](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/reverse-string/.meta/example.c) | 20,195 | 915 | 89 | 20,526 | 912 | 89 |
| [ex-rna-transcription](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/rna-transcription/.meta/example.c) | 22,055 | 1,032 | 89 | 22,055 | 1,032 | 89 |
| [ex-robot-simulator](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/robot-simulator/.meta/example.c) | 71,963 | 2,866 | 95 | 75,006 | 2,503 | 95 |
| [ex-roman-numerals](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/roman-numerals/.meta/example.c) | 304,858 | 1,844 | 87 | 320,059 | 1,838 | 87 |
| [ex-rotational-cipher](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/rotational-cipher/.meta/example.c) | 82,236 | 1,481 | 94 | 100,834 | 1,465 | 94 |
| [ex-run-length-encoding](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/run-length-encoding/.meta/example.c) | 3,075,838 | 7,925 | 407 | 4,424,888 | 7,791 | 407 |
| [ex-say](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/say/.meta/example.c) | 4,979,084 | 19,515 | 519 | 17,192,731 | 12,438 | 516 |
| [ex-series](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/series/.meta/example.c) | 180,818 | 3,380 | 117 | 183,117 | 3,302 | 117 |
| [ex-sieve](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/sieve/.meta/example.c) | 1,311,465 | 3,508 | 4,779 | 1,431,406 | 3,360 | 4,779 |
| [ex-space-age](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/space-age/.meta/example.c) | 79,723 | 3,452 | 128 | 122,317 | 2,711 | 130 |
| [ex-spiral-matrix](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/spiral-matrix/.meta/example.c) | 147,478 | 3,362 | 151 | 155,089 | 3,316 | 151 |
| [ex-square-root](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/square-root/.meta/example.c) | 13,797 | 593 | 77 | 16,348 | 581 | 77 |
| [ex-sublist](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/sublist/.meta/example.c) | 53,859 | 2,063 | 105 | 61,467 | 1,808 | 109 |
| [ex-variable-length-quantity](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/variable-length-quantity/.meta/example.c) | 98,366 | 3,664 | 531 | 104,105 | 3,316 | 531 |
| [ex-wordy](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/wordy/.meta/example.c) | 590,429 | 4,706 | 130 | 593,386 | 4,435 | 130 |
| [ex-yacht](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/yacht/.meta/example.c) | 133,705 | 5,320 | 233 | 145,676 | 4,638 | 233 |
| [ex-zebra-puzzle](https://github.com/exercism/c/blob/ce9c4f741f67e15d05b49df2a53df83587028e18/exercises/practice/zebra-puzzle/.meta/example.c) | 365,152,725 | 2,017 | 207 | 411,564,169 | 2,002 | 207 |

## Embedded Artistry libc (29)

| Program | Speed cycles | Image | BSS | Size cycles | Image | BSS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [lib-atof](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/stdlib/atof.c) | 169,235 | 9,796 | 300 | 177,323 | 6,977 | 305 |
| [lib-atoi](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/stdlib/atoi.c) | 18,992 | 2,207 | 17 | 19,042 | 2,199 | 17 |
| [lib-atol](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/stdlib/atol.c) | 30,431 | 2,321 | 23 | 30,508 | 2,312 | 23 |
| [lib-bsearch](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/stdlib/bsearch.c) | 4,649 | 658 | 48 | 5,096 | 653 | 52 |
| [lib-heapsort](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/stdlib/heapsort.c) | 110,910 | 1,651 | 65 | 148,079 | 1,524 | 69 |
| [lib-memchr](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/memchr.c) | 11,234 | 425 | 168 | 12,139 | 322 | 168 |
| [lib-memcmp](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/memcmp.c) | 9,633 | 641 | 168 | 10,919 | 539 | 168 |
| [lib-memmem](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/memmem.c) | 12,389 | 602 | 174 | 12,979 | 506 | 174 |
| [lib-memrchr](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/memrchr.c) | 9,019 | 416 | 168 | 9,609 | 320 | 168 |
| [lib-memset](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/memset.c) | 14,770 | 738 | 178 | 15,531 | 629 | 178 |
| [lib-strcat](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strcat.c) | 22,910 | 430 | 170 | 23,500 | 334 | 170 |
| [lib-strchr](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strchr.c) | 50,957 | 1,015 | 180 | 62,824 | 698 | 180 |
| [lib-strchrnul](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strchrnul.c) | 71,210 | 1,001 | 174 | 79,977 | 682 | 174 |
| [lib-strcmp](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strcmp.c) | 6,712 | 596 | 168 | 7,550 | 495 | 168 |
| [lib-strcpy](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strcpy.c) | 14,504 | 416 | 168 | 15,094 | 320 | 168 |
| [lib-strcspn](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strcspn.c) | 22,895 | 1,410 | 212 | 27,987 | 1,039 | 212 |
| [lib-strdup](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strdup.c) | 15,003 | 557 | 172 | 15,593 | 461 | 172 |
| [lib-strncat](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strncat.c) | 16,951 | 511 | 178 | 17,670 | 408 | 178 |
| [lib-strncmp](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strncmp.c) | 9,500 | 651 | 168 | 10,338 | 548 | 168 |
| [lib-strncpy](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strncpy.c) | 13,494 | 536 | 174 | 14,296 | 437 | 174 |
| [lib-strndup](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strndup.c) | 13,748 | 593 | 174 | 14,604 | 492 | 174 |
| [lib-strnlen](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strnlen.c) | 6,940 | 504 | 168 | 7,917 | 405 | 168 |
| [lib-strnstr](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strnstr.c) | 13,276 | 566 | 170 | 14,160 | 473 | 170 |
| [lib-strrchr](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strrchr.c) | 6,059 | 437 | 168 | 6,719 | 350 | 172 |
| [lib-strspn](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strspn.c) | 30,031 | 740 | 200 | 35,732 | 625 | 200 |
| [lib-strstr](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strstr.c) | 11,008 | 449 | 170 | 12,518 | 347 | 170 |
| [lib-strtok](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/string/strtok.c) | 32,808 | 589 | 182 | 40,081 | 482 | 182 |
| [lib-strtol](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/stdlib/strtol.c) | 41,345 | 3,593 | 46 | 98,981 | 3,070 | 46 |
| [lib-strtoul](https://github.com/embeddedartistry/libc/blob/6f23cc0848d10d93b35c4ecafeff4d10f0b81795/src/stdlib/strtoul.c) | 40,863 | 3,496 | 46 | 87,108 | 2,997 | 46 |
