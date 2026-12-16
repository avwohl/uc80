# CP/M comparison with five Z80 compilers

[Method and interpretation](corpus_peers.md) · [Source inventory](corpus_results.md) · [All builds and failures](../bench/results/corpus_peers.csv.gz)

All wins and losses are from uc80’s perspective. Speed compares whole-program Z80 cycles. Size compares linked image bytes. The first table counts each program once per preset. A valid score requires a correct uc80 run and a correct peer run.

## Best peer on each program

| Preset | Comparison | Inputs | Wins | Ties | Losses | No peer | uc80 failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| speed | Best passing peer | 501 | 383 | 0 | 105 | 12 | 1 |
| speed | Early Unix | 139 | 112 | 0 | 26 | 0 | 1 |
| speed | Modern C | 362 | 271 | 0 | 79 | 12 | 0 |
| speed | All six pass this preset | 232 | 175 | 0 | 57 | 0 | 0 |
| speed | All six pass both presets | 228 | 171 | 0 | 57 | 0 | 0 |
| size | Best passing peer | 501 | 375 | 0 | 113 | 12 | 1 |
| size | Early Unix | 139 | 124 | 0 | 14 | 0 | 1 |
| size | Modern C | 362 | 251 | 0 | 99 | 12 | 0 |
| size | All six pass this preset | 239 | 153 | 0 | 86 | 0 | 0 |
| size | All six pass both presets | 228 | 145 | 0 | 83 | 0 | 0 |

## Head to head

Each row uses all inputs on which both compilers returned the expected output. A program can contribute up to five comparisons to the aggregate.

| Preset | Peer | Pairs | Wins | Ties | Losses | Unscored |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| speed | LLVM-Z80 | 478 | 389 | 0 | 89 | 23 |
| speed | 80cc | 268 | 263 | 0 | 5 | 233 |
| speed | zsdcc | 326 | 322 | 0 | 4 | 175 |
| speed | SDCC | 426 | 389 | 0 | 37 | 75 |
| speed | sccz80 | 313 | 307 | 0 | 6 | 188 |
| speed | **All pairings** | 1811 | 1670 | 0 | 141 | 694 |
| size | LLVM-Z80 | 478 | 368 | 0 | 110 | 23 |
| size | 80cc | 270 | 270 | 0 | 0 | 231 |
| size | zsdcc | 325 | 325 | 0 | 0 | 176 |
| size | SDCC | 425 | 387 | 0 | 38 | 76 |
| size | sccz80 | 313 | 313 | 0 | 0 | 188 |
| size | **All pairings** | 1811 | 1663 | 0 | 148 | 694 |

## Coverage

Build includes compile and link failures. Wrong means the program produced different output. A failure here can reflect the dialect, target data types, runtime library or driver. The measurements alone do not identify the cause.

| Preset | Compiler | Pass | Build | Build timeout | No map | Too big | Run timeout | Wrong |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| speed | uc80 | 500 | 0 | 0 | 0 | 0 | 0 | 1 |
| speed | LLVM-Z80 | 478 | 13 | 0 | 0 | 0 | 0 | 10 |
| speed | 80cc | 269 | 184 | 0 | 0 | 0 | 6 | 42 |
| speed | zsdcc | 326 | 159 | 1 | 0 | 0 | 0 | 15 |
| speed | SDCC | 426 | 64 | 1 | 0 | 0 | 0 | 10 |
| speed | sccz80 | 314 | 156 | 0 | 0 | 0 | 0 | 31 |
| size | uc80 | 500 | 0 | 0 | 0 | 0 | 0 | 1 |
| size | LLVM-Z80 | 478 | 13 | 0 | 0 | 0 | 0 | 10 |
| size | 80cc | 271 | 185 | 0 | 0 | 0 | 7 | 38 |
| size | zsdcc | 325 | 160 | 1 | 0 | 0 | 0 | 15 |
| size | SDCC | 425 | 64 | 1 | 0 | 0 | 0 | 11 |
| size | sccz80 | 314 | 156 | 0 | 0 | 0 | 0 | 31 |

## Individual programs

| Program | uc80 cycles | Best cycles | Fastest peer | Speed | uc80 bytes | Best bytes | Smallest peer | Size |
| --- | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| abs | 14,593 | 53,645 | 80cc | Win | 289 | 3,083 | SDCC | Win |
| algo-1 | 26,831 | 29,600 | SDCC | Win | 749 | 976 | LLVM-Z80 | Win |
| algo-10 | 7,070 | 5,764 | SDCC | Loss | 437 | 358 | LLVM-Z80 | Loss |
| algo-1008 | 16,984 | 25,892 | SDCC | Win | 718 | 951 | LLVM-Z80 | Win |
| algo-101 | 4,449 | 3,642 | LLVM-Z80 | Loss | 648 | 514 | LLVM-Z80 | Loss |
| algo-1019 | 13,884 | 21,544 | SDCC | Win | 760 | 922 | LLVM-Z80 | Win |
| algo-1026 | 18,266 | 15,954 | LLVM-Z80 | Loss | 866 | 697 | LLVM-Z80 | Loss |
| algo-104 | 6,322 | 6,883 | SDCC | Win | 528 | 483 | LLVM-Z80 | Loss |
| algo-108 | 30,069 | 46,573 | SDCC | Win | 666 | 795 | LLVM-Z80 | Win |
| algo-1089 | 11,821 | 15,209 | LLVM-Z80 | Win | 635 | 833 | LLVM-Z80 | Win |
| algo-109 | 19,846 | 31,512 | LLVM-Z80 | Win | 680 | 815 | LLVM-Z80 | Win |
| algo-11 | 14,265 | 19,334 | SDCC | Win | 673 | 555 | LLVM-Z80 | Loss |
| algo-110 | 14,212 | 14,309 | SDCC | Win | 662 | 553 | LLVM-Z80 | Loss |
| algo-112 | 10,044 | 8,018 | LLVM-Z80 | Loss | 583 | 462 | LLVM-Z80 | Loss |
| algo-1137 | 4,125 | 4,358 | LLVM-Z80 | Win | 354 | 318 | LLVM-Z80 | Loss |
| algo-1147 | 28,185 | 27,125 | SDCC | Loss | 1,215 | 1,419 | SDCC | Win |
| algo-1184 | 7,449 | 7,854 | LLVM-Z80 | Win | 568 | 485 | LLVM-Z80 | Loss |
| algo-1189 | 6,090 | 7,384 | LLVM-Z80 | Win | 498 | 446 | LLVM-Z80 | Loss |
| algo-119 | 23,223 | 32,032 | LLVM-Z80 | Win | 534 | 797 | SDCC | Win |
| algo-12 | 20,089 | 57,024 | SDCC | Win | 2,316 | 3,970 | LLVM-Z80 | Win |
| algo-1207 | 8,255,231 | 1,540,128 | SDCC | Loss | 1,108 | 1,086 | LLVM-Z80 | Loss |
| algo-121 | 9,001 | 7,815 | LLVM-Z80 | Loss | 484 | 375 | LLVM-Z80 | Loss |
| algo-124 | 34,311 | 36,901 | LLVM-Z80 | Win | 738 | 619 | LLVM-Z80 | Loss |
| algo-125 | 15,069 | 19,578 | SDCC | Win | 628 | 544 | LLVM-Z80 | Loss |
| algo-1283 | 32,966 | 62,100 | LLVM-Z80 | Win | 1,058 | 799 | LLVM-Z80 | Loss |
| algo-13 | 9,103 | 5,221 | LLVM-Z80 | Loss | 606 | 463 | LLVM-Z80 | Loss |
| algo-136 | 4,775 | 3,422 | LLVM-Z80 | Loss | 416 | 276 | LLVM-Z80 | Loss |
| algo-141 | 6,232 | 10,845 | LLVM-Z80 | Win | 539 | 587 | LLVM-Z80 | Win |
| algo-142 | 6,279 | 11,523 | LLVM-Z80 | Win | 565 | 672 | LLVM-Z80 | Win |
| algo-1524 | 12,034 | 31,081 | LLVM-Z80 | Win | 700 | 450 | LLVM-Z80 | Loss |
| algo-153 | 3,706 | 3,922 | LLVM-Z80 | Win | 450 | 345 | LLVM-Z80 | Loss |
| algo-16 | 64,233 | 54,157 | SDCC | Loss | 1,080 | 1,093 | LLVM-Z80 | Win |
| algo-160 | 7,202 | 12,410 | SDCC | Win | 593 | 656 | LLVM-Z80 | Win |
| algo-1653 | 10,177 | 9,194 | SDCC | Loss | 474 | 379 | LLVM-Z80 | Loss |
| algo-1657 | 136,620 | 288,799 | SDCC | Win | 1,921 | 1,528 | LLVM-Z80 | Loss |
| algo-169 | 4,471 | 3,869 | LLVM-Z80 | Loss | 432 | 329 | LLVM-Z80 | Loss |
| algo-1695 | 993,071 | 438,434 | SDCC | Loss | 794 | 938 | LLVM-Z80 | Win |
| algo-17 | 53,867 | 85,342 | SDCC | Win | 1,158 | 1,288 | LLVM-Z80 | Win |
| algo-1704 | 6,819 | 7,704 | LLVM-Z80 | Win | 450 | 401 | LLVM-Z80 | Loss |
| algo-1752 | 4,547 | 3,521 | LLVM-Z80 | Loss | 497 | 373 | LLVM-Z80 | Loss |
| algo-1769 | 15,348 | 21,901 | SDCC | Win | 634 | 888 | LLVM-Z80 | Win |
| algo-1833 | 36,575 | 41,794 | SDCC | Win | 836 | 786 | SDCC | Loss |
| algo-1838 | 63,220 | 103,260 | SDCC | Win | 2,017 | 1,816 | SDCC | Loss |
| algo-189 | 24,204 | 22,355 | LLVM-Z80 | Loss | 467 | 463 | LLVM-Z80 | Loss |
| algo-190 | 24,165 | 42,236 | SDCC | Win | 503 | 457 | SDCC | Loss |
| algo-191 | 18,238 | 30,459 | SDCC | Win | 442 | 316 | LLVM-Z80 | Loss |
| algo-2 | 19,065 | 36,800 | LLVM-Z80 | Win | 920 | 929 | LLVM-Z80 | Win |
| algo-20 | 8,801 | 12,633 | LLVM-Z80 | Win | 897 | 1,097 | LLVM-Z80 | Win |
| algo-201 | 2,405 | 2,226 | LLVM-Z80 | Loss | 304 | 244 | LLVM-Z80 | Loss |
| algo-2024 | 37,118 | 34,043 | LLVM-Z80 | Loss | 569 | 527 | LLVM-Z80 | Loss |
| algo-203 | 8,105 | 15,003 | LLVM-Z80 | Win | 511 | 638 | LLVM-Z80 | Win |
| algo-206 | 9,070 | 15,849 | SDCC | Win | 494 | 605 | LLVM-Z80 | Win |
| algo-2095 | 9,188 | 15,122 | LLVM-Z80 | Win | 612 | 676 | LLVM-Z80 | Win |
| algo-21 | 14,749 | 25,115 | LLVM-Z80 | Win | 713 | 785 | LLVM-Z80 | Win |
| algo-2125 | 8,039 | 10,006 | LLVM-Z80 | Win | 616 | 509 | LLVM-Z80 | Loss |
| algo-2130 | 9,265 | 15,919 | SDCC | Win | 677 | 833 | LLVM-Z80 | Win |
| algo-215 | 34,736 | 66,973 | 80cc | Win | 752 | 633 | LLVM-Z80 | Loss |
| algo-217 | 33,215 | 39,548 | SDCC | Win | 805 | 728 | LLVM-Z80 | Loss |
| algo-2222 | 15,277 | 18,350 | LLVM-Z80 | Win | 524 | 568 | LLVM-Z80 | Win |
| algo-223 | 3,953 | 6,192 | SDCC | Win | 688 | 586 | LLVM-Z80 | Loss |
| algo-2256 | 54,439 | 1,470 | LLVM-Z80 | Loss | 947 | 152 | LLVM-Z80 | Loss |
| algo-226 | 11,954 | 14,378 | LLVM-Z80 | Win | 537 | 484 | LLVM-Z80 | Loss |
| algo-2270 | 13,954 | 13,851 | LLVM-Z80 | Loss | 591 | 480 | LLVM-Z80 | Loss |
| algo-2279 | 11,007 | 13,902 | SDCC | Win | 1,297 | 1,362 | LLVM-Z80 | Win |
| algo-230 | 5,957 | 6,053 | LLVM-Z80 | Win | 564 | 480 | LLVM-Z80 | Loss |
| algo-231 | 2,076 | 1,532 | LLVM-Z80 | Loss | 296 | 261 | LLVM-Z80 | Loss |
| algo-234 | 7,465 | 11,991 | LLVM-Z80 | Win | 638 | 674 | LLVM-Z80 | Win |
| algo-236 | 22,516 | 33,786 | SDCC | Win | 1,202 | 1,332 | LLVM-Z80 | Win |
| algo-24 | 9,275 | 16,087 | SDCC | Win | 523 | 672 | LLVM-Z80 | Win |
| algo-242 | 19,109 | 18,734 | LLVM-Z80 | Loss | 547 | 494 | LLVM-Z80 | Loss |
| algo-26 | 10,098 | 12,976 | SDCC | Win | 448 | 460 | LLVM-Z80 | Win |
| algo-268 | 4,663 | 4,749 | LLVM-Z80 | Win | 421 | 350 | LLVM-Z80 | Loss |
| algo-27 | 14,302 | 19,095 | SDCC | Win | 452 | 434 | LLVM-Z80 | Loss |
| algo-274 | 31,861 | 40,533 | SDCC | Win | 1,356 | 749 | LLVM-Z80 | Loss |
| algo-278 | 6,156 | 6,237 | LLVM-Z80 | Win | 365 | 289 | LLVM-Z80 | Loss |
| algo-28 | 10,948 | 7,371 | LLVM-Z80 | Loss | 616 | 461 | LLVM-Z80 | Loss |
| algo-283 | 12,001 | 14,360 | SDCC | Win | 458 | 474 | LLVM-Z80 | Win |
| algo-287 | 21,217 | 20,468 | SDCC | Loss | 779 | 719 | LLVM-Z80 | Loss |
| algo-29 | 26,454 | 26,231 | LLVM-Z80 | Loss | 688 | 604 | LLVM-Z80 | Loss |
| algo-3 | 21,488 | 24,602 | LLVM-Z80 | Win | 531 | 564 | SDCC | Win |
| algo-32 | 39,350 | 39,418 | SDCC | Win | 1,210 | 1,383 | SDCC | Win |
| algo-344 | 7,596 | 8,719 | LLVM-Z80 | Win | 237 | 302 | LLVM-Z80 | Win |
| algo-35 | 3,876 | 4,377 | LLVM-Z80 | Win | 473 | 371 | LLVM-Z80 | Loss |
| algo-367 | 183,398 | 1,532 | LLVM-Z80 | Loss | 442 | 532 | LLVM-Z80 | Win |
| algo-38 | 46,506 | 72,229 | LLVM-Z80 | Win | 1,407 | 1,744 | LLVM-Z80 | Win |
| algo-387 | 40,618 | 20,495 | LLVM-Z80 | Loss | 636 | 769 | LLVM-Z80 | Win |
| algo-389 | 9,902 | 3,961 | LLVM-Z80 | Loss | 427 | 317 | LLVM-Z80 | Loss |
| algo-4 | 28,491 | 36,347 | LLVM-Z80 | Win | 2,996 | 2,878 | LLVM-Z80 | Loss |
| algo-404 | 6,026 | 6,356 | LLVM-Z80 | Win | 578 | 525 | LLVM-Z80 | Loss |
| algo-42 | 16,880 | 23,096 | SDCC | Win | 981 | 1,225 | LLVM-Z80 | Win |
| algo-434 | 13,927 | 11,586 | SDCC | Loss | 431 | 337 | LLVM-Z80 | Loss |
| algo-442 | 22,314 | 33,080 | SDCC | Win | 993 | 1,139 | SDCC | Win |
| algo-45 | 19,925 | 28,329 | SDCC | Win | 1,116 | 1,303 | LLVM-Z80 | Win |
| algo-461 | 10,639 | 3,111 | LLVM-Z80 | Loss | 453 | 322 | LLVM-Z80 | Loss |
| algo-476 | 6,686 | 5,384 | SDCC | Loss | 460 | 306 | LLVM-Z80 | Loss |
| algo-485 | 5,926 | 5,683 | LLVM-Z80 | Loss | 440 | 358 | LLVM-Z80 | Loss |
| algo-50 | 12,462 | 37,126 | sccz80 | Win | 1,640 | 2,127 | LLVM-Z80 | Win |
| algo-509 | 55,773 | 55,349 | SDCC | Loss | 314 | 239 | LLVM-Z80 | Loss |
| algo-520 | 4,636 | 2,977 | LLVM-Z80 | Loss | 440 | 308 | LLVM-Z80 | Loss |
| algo-53 | 6,467 | 5,527 | LLVM-Z80 | Loss | 462 | 376 | LLVM-Z80 | Loss |
| algo-540 | 3,367 | 3,454 | LLVM-Z80 | Win | 507 | 411 | LLVM-Z80 | Loss |
| algo-561 | 34,447 | 40,477 | SDCC | Win | 798 | 693 | LLVM-Z80 | Loss |
| algo-567 | 20,453 | 21,495 | SDCC | Win | 1,129 | 1,341 | LLVM-Z80 | Win |
| algo-617 | 21,451 | 30,079 | LLVM-Z80 | Win | 861 | 962 | LLVM-Z80 | Win |
| algo-62 | 89,788 | 33,472 | LLVM-Z80 | Loss | 913 | 610 | LLVM-Z80 | Loss |
| algo-63 | 19,804 | 14,372 | LLVM-Z80 | Loss | 1,031 | 823 | LLVM-Z80 | Loss |
| algo-647 | 34,257 | 26,569 | LLVM-Z80 | Loss | 537 | 516 | SDCC | Loss |
| algo-66 | 7,149 | 9,473 | SDCC | Win | 634 | 863 | LLVM-Z80 | Win |
| algo-669 | 9,423 | 10,277 | LLVM-Z80 | Win | 642 | 584 | LLVM-Z80 | Loss |
| algo-674 | 6,972 | 6,381 | LLVM-Z80 | Loss | 495 | 389 | LLVM-Z80 | Loss |
| algo-69 | 95,612 | 120,137 | zsdcc | Win | 1,027 | 1,161 | SDCC | Win |
| algo-7 | 9,776 | 9,323 | LLVM-Z80 | Loss | 599 | 428 | LLVM-Z80 | Loss |
| algo-700 | 4,644 | 4,636 | LLVM-Z80 | Loss | 536 | 442 | LLVM-Z80 | Loss |
| algo-701 | 11,179 | 15,562 | LLVM-Z80 | Win | 703 | 818 | LLVM-Z80 | Win |
| algo-704 | 3,469 | 3,757 | LLVM-Z80 | Win | 474 | 372 | LLVM-Z80 | Loss |
| algo-709 | 21,425 | 20,407 | SDCC | Loss | 253 | 314 | LLVM-Z80 | Win |
| algo-75 | 16,203 | 20,172 | LLVM-Z80 | Win | 551 | 531 | LLVM-Z80 | Loss |
| algo-771 | 24,857 | 28,347 | LLVM-Z80 | Win | 473 | 465 | LLVM-Z80 | Loss |
| algo-79 | 28,519 | 35,021 | LLVM-Z80 | Win | 1,368 | 1,432 | SDCC | Win |
| algo-8 | 1,064,595 | — | — | No peer | 4,704 | — | — | No peer |
| algo-807 | 20,765 | 25,332 | LLVM-Z80 | Win | 1,136 | 1,463 | LLVM-Z80 | Win |
| algo-82 | 7,445 | 12,962 | LLVM-Z80 | Win | 560 | 656 | LLVM-Z80 | Win |
| algo-83 | 8,227 | 14,618 | SDCC | Win | 524 | 675 | LLVM-Z80 | Win |
| algo-852 | 2,873 | 2,923 | LLVM-Z80 | Win | 539 | 419 | LLVM-Z80 | Loss |
| algo-876 | 6,027 | 11,240 | SDCC | Win | 524 | 588 | LLVM-Z80 | Win |
| algo-9 | 9,271 | 7,071 | LLVM-Z80 | Loss | 585 | 367 | LLVM-Z80 | Loss |
| algo-905 | 17,949 | 24,644 | LLVM-Z80 | Win | 682 | 826 | LLVM-Z80 | Win |
| algo-917 | 11,088 | 13,252 | SDCC | Win | 331 | 421 | LLVM-Z80 | Win |
| algo-931 | 18,770 | 29,815 | LLVM-Z80 | Win | 1,107 | 1,534 | LLVM-Z80 | Win |
| algo-938 | 9,884 | 11,340 | SDCC | Win | 641 | 626 | LLVM-Z80 | Loss |
| algo-94 | 14,895 | 15,975 | LLVM-Z80 | Win | 759 | 885 | LLVM-Z80 | Win |
| algo-953 | 12,409 | 13,729 | LLVM-Z80 | Win | 657 | 761 | LLVM-Z80 | Win |
| algo-965 | 4,205 | 3,674 | LLVM-Z80 | Loss | 587 | 481 | LLVM-Z80 | Loss |
| algo-977 | 14,652 | 23,010 | SDCC | Win | 805 | 831 | LLVM-Z80 | Win |
| algo-979 | 33,435 | 51,564 | LLVM-Z80 | Win | 1,104 | 1,232 | LLVM-Z80 | Win |
| algo-98 | 12,643 | 9,229 | LLVM-Z80 | Loss | 702 | 527 | LLVM-Z80 | Loss |
| algo-997 | 8,413 | 14,453 | SDCC | Win | 936 | 1,311 | SDCC | Win |
| apply | 40,402 | 46,060 | LLVM-Z80 | Win | 1,153 | 4,028 | SDCC | Win |
| asin | 1,045,392 | 1,209,971 | 80cc | Win | 3,738 | 8,293 | zsdcc, SDCC | Win |
| atan | 688,675 | 905,573 | 80cc | Win | 2,652 | 7,159 | LLVM-Z80 | Win |
| atof | 134,321 | 244,278 | 80cc | Win | 3,406 | 7,072 | LLVM-Z80 | Win |
| atoi | 7,269 | 40,896 | zsdcc | Win | 410 | 3,171 | SDCC | Win |
| atol | 43,810 | 86,267 | sccz80 | Win | 2,332 | 3,534 | LLVM-Z80 | Win |
| awk-fields | 1,461,283 | 2,063,095 | LLVM-Z80 | Win | 5,935 | 7,437 | LLVM-Z80 | Win |
| b_char | 81,350 | 77,030 | SDCC | Loss | 253 | 291 | SDCC | Win |
| backgammon | 323,157 | 766,260 | SDCC | Win | 2,401 | 3,881 | SDCC | Win |
| basename | 6,061 | 4,709 | SDCC | Loss | 369 | 364 | SDCC | Loss |
| bcd | 544,953 | 337,876 | LLVM-Z80 | Loss | 920 | 864 | LLVM-Z80 | Loss |
| bcmp | 37,562 | 65,550 | SDCC | Win | 430 | 3,232 | SDCC | Win |
| bzero | 19,600 | 21,651 | LLVM-Z80 | Win | 237 | 330 | LLVM-Z80 | Win |
| c_cos | 1,017,130 | 1,305,220 | sccz80 | Win | 4,938 | 8,453 | zsdcc | Win |
| c_div | 257,558 | 485,875 | 80cc | Win | 3,042 | 6,866 | LLVM-Z80 | Win |
| c_exp | 1,420,504 | 1,043,548 | sccz80 | Loss | 4,062 | 8,266 | zsdcc | Win |
| c_log | 880,673 | 1,024,670 | sccz80 | Win | 4,468 | 8,571 | zsdcc | Win |
| c_sin | 1,016,909 | 1,303,257 | sccz80 | Win | 4,934 | 11,770 | 80cc | Win |
| c_sqrt | 383,860 | 740,943 | sccz80 | Win | 3,039 | 8,031 | SDCC | Win |
| cabs | 465,687 | 942,095 | 80cc | Win | 2,726 | 7,631 | SDCC | Win |
| cal | 132,376 | 142,531 | LLVM-Z80 | Win | 3,079 | 4,574 | LLVM-Z80 | Win |
| cat | 129,223 | 111,500 | LLVM-Z80 | Loss | 989 | 696 | LLVM-Z80 | Loss |
| cb | 135,173 | 163,952 | LLVM-Z80 | Win | 2,731 | 5,681 | LLVM-Z80 | Win |
| checkeq | 179,727 | 616,783 | SDCC | Win | 1,681 | 4,764 | LLVM-Z80 | Win |
| chmod | 40,478 | 120,962 | zsdcc | Win | 1,216 | 3,988 | LLVM-Z80 | Win |
| cmp | 140,290 | 175,905 | LLVM-Z80 | Win | 3,514 | 4,758 | LLVM-Z80 | Win |
| col | 258,089 | 271,149 | LLVM-Z80 | Win | 2,354 | 5,354 | LLVM-Z80 | Win |
| colcrt | 510,385 | 1,175,762 | LLVM-Z80 | Win | 1,472 | 4,391 | SDCC | Win |
| colrm | 80,181 | 87,165 | LLVM-Z80 | Win | 690 | 815 | SDCC | Win |
| comm | 72,496 | 168,677 | LLVM-Z80 | Win | 1,225 | 4,096 | LLVM-Z80 | Win |
| cribbage | 339,768 | 460,002 | zsdcc | Win | 1,059 | 3,865 | LLVM-Z80 | Win |
| d_abs | 122,036 | 431,595 | sccz80 | Win | 1,331 | 4,643 | LLVM-Z80 | Win |
| d_cnjg | 76,238 | 247,590 | sccz80 | Win | 1,323 | 4,293 | LLVM-Z80 | Win |
| d_int | 160,481 | 467,282 | sccz80 | Win | 1,166 | 4,289 | LLVM-Z80 | Win |
| d_lg10 | 580,610 | 616,175 | sccz80 | Win | 2,892 | 7,638 | SDCC | Win |
| d_mod | 282,190 | 596,158 | sccz80 | Win | 2,165 | 5,947 | LLVM-Z80 | Win |
| d_nint | 178,997 | 516,551 | sccz80 | Win | 1,889 | 5,487 | LLVM-Z80 | Win |
| d_prod | 137,353 | 488,616 | sccz80 | Win | 1,198 | 4,298 | LLVM-Z80 | Win |
| dd | 57,582 | 146,351 | zsdcc | Win | 2,505 | 3,725 | SDCC | Win |
| dsp-abs | 35,077 | 34,487 | LLVM-Z80 | Loss | 576 | 484 | LLVM-Z80 | Loss |
| dsp-absmax | 19,987 | 20,949 | LLVM-Z80 | Win | 840 | 909 | LLVM-Z80 | Win |
| dsp-absmin | 20,565 | 22,058 | LLVM-Z80 | Win | 840 | 917 | LLVM-Z80 | Win |
| dsp-accumulate | 23,501 | 39,058 | LLVM-Z80 | Win | 1,153 | 1,252 | LLVM-Z80 | Win |
| dsp-add | 46,965 | 67,458 | LLVM-Z80 | Win | 1,226 | 1,421 | LLVM-Z80 | Win |
| dsp-bartlett | 90,194 | 158,550 | 80cc | Win | 2,276 | 3,263 | LLVM-Z80 | Win |
| dsp-barycenter | 68,996 | 125,321 | 80cc | Win | 2,290 | 3,232 | LLVM-Z80 | Win |
| dsp-biquad_cascade_df1 | 344,671 | 1,425,967 | LLVM-Z80 | Win | 2,327 | 2,730 | LLVM-Z80 | Win |
| dsp-biquad_cascade_df2T | 329,754 | 1,515,833 | LLVM-Z80 | Win | 2,112 | 2,575 | LLVM-Z80 | Win |
| dsp-biquad_cascade_stereo_df2T | 322,460 | 1,412,652 | LLVM-Z80 | Win | 2,482 | 2,870 | LLVM-Z80 | Win |
| dsp-bitonic_sort | 153,321 | 179,173 | LLVM-Z80 | Win | 1,333 | 1,633 | LLVM-Z80 | Win |
| dsp-blackman_harris_92db | 2,590,017 | 9,658,272 | LLVM-Z80 | Win | 4,224 | 5,394 | SDCC | Win |
| dsp-braycurtis_distance | 87,485 | 138,567 | LLVM-Z80 | Win | 1,800 | 2,173 | LLVM-Z80 | Win |
| dsp-bubble_sort | 127,565 | 189,058 | LLVM-Z80 | Win | 908 | 1,093 | SDCC | Win |
| dsp-canberra_distance | 152,057 | 266,730 | LLVM-Z80 | Win | 1,993 | 2,523 | LLVM-Z80 | Win |
| dsp-chebyshev_distance | 40,989 | 52,441 | LLVM-Z80 | Win | 1,497 | 1,713 | LLVM-Z80 | Win |
| dsp-cityblock_distance | 50,632 | 71,278 | LLVM-Z80 | Win | 1,274 | 1,354 | LLVM-Z80 | Win |
| dsp-clip | 48,227 | 67,519 | LLVM-Z80 | Win | 792 | 977 | SDCC | Win |
| dsp-cmplx_conj | 30,370 | 33,407 | LLVM-Z80 | Win | 576 | 518 | LLVM-Z80 | Loss |
| dsp-cmplx_dot_prod | 67,261 | 110,924 | 80cc | Win | 1,913 | 2,381 | LLVM-Z80 | Win |
| dsp-cmplx_mag | 148,091 | 874,001 | LLVM-Z80 | Win | 1,901 | 4,480 | SDCC | Win |
| dsp-cmplx_mag_squared | 51,237 | 96,372 | 80cc | Win | 1,630 | 2,100 | LLVM-Z80 | Win |
| dsp-cmplx_mult_cmplx | 76,311 | 167,884 | 80cc | Win | 1,878 | 2,316 | LLVM-Z80 | Win |
| dsp-cmplx_mult_real | 46,255 | 135,752 | LLVM-Z80 | Win | 1,189 | 1,381 | LLVM-Z80 | Win |
| dsp-conv | 438,633 | 705,848 | 80cc | Win | 1,871 | 2,361 | LLVM-Z80 | Win |
| dsp-conv_partial | 259,605 | 422,923 | 80cc | Win | 1,975 | 2,468 | LLVM-Z80 | Win |
| dsp-copy | 31,133 | 35,008 | LLVM-Z80 | Win | 542 | 482 | LLVM-Z80 | Loss |
| dsp-correlate | 456,888 | 735,937 | 80cc | Win | 2,117 | 2,668 | LLVM-Z80 | Win |
| dsp-correlation_distance | 260,828 | 743,766 | LLVM-Z80 | Win | 3,165 | 5,573 | SDCC | Win |
| dsp-cosine_distance | 142,622 | 502,906 | LLVM-Z80 | Win | 2,627 | 4,791 | SDCC | Win |
| dsp-dot_prod | 37,444 | 73,223 | 80cc | Win | 1,667 | 2,117 | LLVM-Z80 | Win |
| dsp-entropy | 993,254 | 2,986,986 | LLVM-Z80 | Win | 3,129 | 4,791 | SDCC | Win |
| dsp-euclidean_distance | 83,278 | 259,632 | LLVM-Z80 | Win | 1,959 | 4,476 | SDCC | Win |
| dsp-fir | 165,134 | 548,394 | LLVM-Z80 | Win | 1,976 | 2,467 | LLVM-Z80 | Win |
| dsp-fir_decimate | 99,628 | 281,720 | LLVM-Z80 | Win | 2,299 | 2,905 | LLVM-Z80 | Win |
| dsp-fir_interpolate | 328,318 | 1,072,353 | LLVM-Z80 | Win | 2,093 | 2,527 | LLVM-Z80 | Win |
| dsp-fir_lattice | 349,352 | 1,133,758 | LLVM-Z80 | Win | 2,023 | 2,470 | LLVM-Z80 | Win |
| dsp-hamming | 849,291 | 3,418,441 | LLVM-Z80 | Win | 4,043 | 5,236 | SDCC | Win |
| dsp-hanning | 822,225 | 3,376,752 | LLVM-Z80 | Win | 4,048 | 5,236 | SDCC | Win |
| dsp-heap_sort | 240,313 | 222,475 | LLVM-Z80 | Loss | 1,359 | 1,587 | SDCC | Win |
| dsp-hft90d | 3,456,147 | 12,297,569 | LLVM-Z80 | Win | 4,285 | 5,460 | SDCC | Win |
| dsp-iir_lattice | 565,762 | 1,945,463 | LLVM-Z80 | Win | 2,211 | 2,751 | LLVM-Z80 | Win |
| dsp-insertion_sort | 85,315 | 108,576 | LLVM-Z80 | Win | 878 | 1,095 | LLVM-Z80 | Win |
| dsp-jensenshannon_distance | 1,962,586 | 5,534,535 | LLVM-Z80 | Win | 4,082 | 5,648 | SDCC | Win |
| dsp-kullback_leibler | 876,660 | 2,802,563 | LLVM-Z80 | Win | 3,642 | 4,847 | SDCC | Win |
| dsp-logsumexp | 1,004,901 | 3,054,708 | LLVM-Z80 | Win | 3,770 | 6,351 | SDCC | Win |
| dsp-mat_add | 15,014 | 23,287 | LLVM-Z80 | Win | 1,372 | 1,643 | LLVM-Z80 | Win |
| dsp-mat_cmplx_mult | 75,977 | 147,683 | 80cc | Win | 2,248 | 2,631 | LLVM-Z80 | Win |
| dsp-mat_cmplx_trans | 17,477 | 18,896 | LLVM-Z80 | Win | 725 | 542 | LLVM-Z80 | Loss |
| dsp-mat_mult | 26,581 | 71,138 | 80cc | Win | 1,991 | 2,398 | LLVM-Z80 | Win |
| dsp-mat_scale | 14,251 | 35,379 | LLVM-Z80 | Win | 1,259 | 1,479 | LLVM-Z80 | Win |
| dsp-mat_sub | 15,191 | 23,398 | LLVM-Z80 | Win | 1,391 | 1,643 | LLVM-Z80 | Win |
| dsp-mat_trans | 11,929 | 13,486 | LLVM-Z80 | Win | 768 | 568 | LLVM-Z80 | Loss |
| dsp-mat_vec_mult | 15,644 | 38,929 | LLVM-Z80 | Win | 2,570 | 3,043 | LLVM-Z80 | Win |
| dsp-max | 16,699 | 20,796 | LLVM-Z80 | Win | 794 | 905 | LLVM-Z80 | Win |
| dsp-mean | 28,421 | 48,952 | LLVM-Z80 | Win | 1,790 | 2,194 | LLVM-Z80 | Win |
| dsp-merge_sort | 155,571 | 180,852 | LLVM-Z80 | Win | 1,323 | 1,570 | SDCC | Win |
| dsp-min | 15,523 | 19,630 | LLVM-Z80 | Win | 794 | 913 | LLVM-Z80 | Win |
| dsp-minkowski_distance | 4,493,340 | 5,997,235 | LLVM-Z80 | Win | 4,850 | 6,598 | SDCC | Win |
| dsp-mse | 73,125 | 94,279 | 80cc | Win | 2,298 | 3,059 | LLVM-Z80 | Win |
| dsp-mult | 46,679 | 133,833 | LLVM-Z80 | Win | 1,127 | 1,353 | LLVM-Z80 | Win |
| dsp-negate | 31,373 | 34,535 | LLVM-Z80 | Win | 546 | 475 | LLVM-Z80 | Loss |
| dsp-nuttall3 | 1,639,607 | 6,374,814 | LLVM-Z80 | Win | 4,135 | 5,304 | SDCC | Win |
| dsp-offset | 46,372 | 63,187 | LLVM-Z80 | Win | 1,155 | 1,330 | LLVM-Z80 | Win |
| dsp-power | 47,785 | 69,558 | 80cc | Win | 1,584 | 1,998 | LLVM-Z80 | Win |
| dsp-quaternion2rotation | 178,961 | 361,488 | 80cc | Win | 2,529 | 2,850 | LLVM-Z80 | Win |
| dsp-quaternion_conjugate | 29,841 | 31,535 | LLVM-Z80 | Win | 674 | 533 | LLVM-Z80 | Loss |
| dsp-quaternion_inverse | 128,774 | 234,433 | 80cc | Win | 2,290 | 3,127 | LLVM-Z80 | Win |
| dsp-quaternion_norm | 88,273 | 489,107 | LLVM-Z80 | Win | 2,032 | 4,572 | SDCC | Win |
| dsp-quaternion_normalize | 177,930 | 667,118 | LLVM-Z80 | Win | 2,551 | 4,890 | SDCC | Win |
| dsp-quaternion_product | 137,313 | 224,690 | 80cc | Win | 2,404 | 3,228 | LLVM-Z80 | Win |
| dsp-quick_sort | 135,872 | 175,640 | LLVM-Z80 | Win | 1,280 | 1,779 | LLVM-Z80 | Win |
| dsp-rms | 65,219 | 245,527 | LLVM-Z80 | Win | 2,429 | 4,621 | SDCC | Win |
| dsp-scale | 44,674 | 135,558 | 80cc | Win | 1,056 | 1,262 | LLVM-Z80 | Win |
| dsp-selection_sort | 142,773 | 229,985 | LLVM-Z80 | Win | 967 | 1,241 | SDCC | Win |
| dsp-std | 107,486 | 326,770 | LLVM-Z80 | Win | 2,725 | 5,055 | SDCC | Win |
| dsp-sub | 48,192 | 69,699 | LLVM-Z80 | Win | 1,245 | 1,421 | LLVM-Z80 | Win |
| dsp-var | 94,753 | 116,754 | 80cc | Win | 2,398 | 3,146 | LLVM-Z80 | Win |
| dsp-vexp | 1,013,996 | 2,404,516 | LLVM-Z80 | Win | 3,420 | 5,218 | LLVM-Z80 | Win |
| dsp-vlog | 1,596,684 | 2,849,218 | LLVM-Z80 | Win | 3,315 | 4,674 | LLVM-Z80 | Win |
| dsp-weighted_average | 57,347 | 95,739 | sccz80 | Win | 2,064 | 2,885 | LLVM-Z80 | Win |
| dsp-welch | 112,847 | 311,733 | LLVM-Z80 | Win | 2,154 | 2,920 | LLVM-Z80 | Win |
| echo | 8,249 | 9,402 | SDCC | Win | 354 | 368 | SDCC | Win |
| ecvt | 160,963 | 159,047 | 80cc | Loss | 4,291 | 7,154 | LLVM-Z80 | Win |
| ex-all-your-base | 3,146,166 | 552,224 | sccz80 | Loss | 6,332 | 15,231 | sccz80 | Win |
| ex-allergies | 62,498 | 42,186 | LLVM-Z80 | Loss | 3,177 | 3,978 | LLVM-Z80 | Win |
| ex-atbash-cipher | 641,386 | 510,172 | LLVM-Z80 | Loss | 1,993 | 4,874 | LLVM-Z80 | Win |
| ex-binary | 23,662 | 36,921 | LLVM-Z80 | Win | 927 | 3,435 | LLVM-Z80 | Win |
| ex-binary-search | 20,888 | 44,706 | LLVM-Z80 | Win | 1,318 | 3,772 | LLVM-Z80 | Win |
| ex-binary-search-tree | 104,282 | — | — | No peer | 5,000 | — | — | No peer |
| ex-bob | 190,277 | 166,220 | LLVM-Z80 | Loss | 2,201 | 4,405 | LLVM-Z80 | Win |
| ex-crypto-square | 269,065 | — | — | No peer | 4,676 | — | — | No peer |
| ex-diamond | 323,744 | — | — | No peer | 5,218 | — | — | No peer |
| ex-dnd-character | 261,299 | 108,948 | LLVM-Z80 | Loss | 3,357 | 5,999 | LLVM-Z80 | Win |
| ex-etl | 172,479 | — | — | No peer | 4,566 | — | — | No peer |
| ex-grains | 556,980 | 269,444 | sccz80 | Loss | 1,382 | 4,434 | LLVM-Z80 | Win |
| ex-hamming | 19,751 | 31,329 | LLVM-Z80 | Win | 791 | 3,434 | LLVM-Z80 | Win |
| ex-intergalactic-transmission | 686,713 | 315,203 | LLVM-Z80 | Loss | 3,626 | 5,579 | LLVM-Z80 | Win |
| ex-isogram | 113,917 | 246,102 | 80cc | Win | 1,343 | 3,749 | LLVM-Z80 | Win |
| ex-kindergarten-garden | 121,523 | 105,231 | LLVM-Z80 | Loss | 2,259 | 4,384 | LLVM-Z80 | Win |
| ex-knapsack | 33,613,508 | 10,424,496 | LLVM-Z80 | Loss | 3,482 | 3,898 | LLVM-Z80 | Win |
| ex-largest-series-product | 568,928 | 1,290,591 | zsdcc | Win | 2,234 | 5,986 | LLVM-Z80 | Win |
| ex-leap | 16,462 | 36,858 | LLVM-Z80 | Win | 904 | 3,324 | LLVM-Z80 | Win |
| ex-linked-list | 141,169 | 225,796 | LLVM-Z80 | Win | 3,094 | 5,962 | LLVM-Z80 | Win |
| ex-list-ops | 489,764 | — | — | No peer | 5,136 | — | — | No peer |
| ex-luhn | 115,135 | 148,345 | LLVM-Z80 | Win | 1,868 | 3,857 | LLVM-Z80 | Win |
| ex-matching-brackets | 92,148 | 81,545 | LLVM-Z80 | Loss | 1,536 | 3,664 | LLVM-Z80 | Win |
| ex-meetup | 15,339,423 | 18,190,558 | LLVM-Z80 | Win | 8,165 | 8,447 | LLVM-Z80 | Win |
| ex-minesweeper | 311,959 | — | — | No peer | 4,755 | — | — | No peer |
| ex-nucleotide-count | 244,686 | — | — | No peer | 2,650 | — | — | No peer |
| ex-pangram | 214,233 | 275,726 | LLVM-Z80 | Win | 1,440 | 4,024 | LLVM-Z80 | Win |
| ex-pascals-triangle | 304,228 | 254,974 | LLVM-Z80 | Loss | 4,052 | 4,945 | LLVM-Z80 | Win |
| ex-phone-number | 292,538 | 259,384 | LLVM-Z80 | Loss | 2,522 | 4,773 | LLVM-Z80 | Win |
| ex-prime-factors | 114,725,112 | 495,166,635 | zsdcc | Win | 3,133 | 9,854 | zsdcc | Win |
| ex-protein-translation | 475,757 | 316,779 | LLVM-Z80 | Loss | 7,782 | 8,646 | LLVM-Z80 | Win |
| ex-queen-attack | 17,517 | 37,456 | LLVM-Z80 | Win | 1,225 | 4,019 | LLVM-Z80 | Win |
| ex-rail-fence-cipher | 92,369 | 131,664 | LLVM-Z80 | Win | 1,883 | 5,019 | LLVM-Z80 | Win |
| ex-raindrops | 86,293 | 160,722 | sccz80 | Win | 2,584 | 7,517 | sccz80 | Win |
| ex-react | 347,993 | 563,642 | LLVM-Z80 | Win | 4,042 | 6,882 | LLVM-Z80 | Win |
| ex-reverse-string | 20,195 | 42,125 | LLVM-Z80 | Win | 912 | 3,840 | LLVM-Z80 | Win |
| ex-rna-transcription | 22,055 | 49,600 | LLVM-Z80 | Win | 1,032 | 3,950 | LLVM-Z80 | Win |
| ex-robot-simulator | 71,963 | 86,747 | LLVM-Z80 | Win | 2,503 | 4,648 | LLVM-Z80 | Win |
| ex-roman-numerals | 304,858 | 377,301 | LLVM-Z80 | Win | 1,838 | 4,565 | LLVM-Z80 | Win |
| ex-rotational-cipher | 82,236 | 194,287 | LLVM-Z80 | Win | 1,465 | 4,280 | LLVM-Z80 | Win |
| ex-run-length-encoding | 3,075,838 | — | — | No peer | 7,791 | — | — | No peer |
| ex-say | 4,979,084 | — | — | No peer | 12,438 | — | — | No peer |
| ex-series | 180,818 | — | — | No peer | 3,302 | — | — | No peer |
| ex-sieve | 1,311,465 | 1,296,913 | LLVM-Z80 | Loss | 3,360 | 5,095 | LLVM-Z80 | Win |
| ex-space-age | 79,723 | 17,197 | LLVM-Z80 | Loss | 2,711 | 4,299 | LLVM-Z80 | Win |
| ex-spiral-matrix | 147,478 | 232,280 | LLVM-Z80 | Win | 3,316 | 4,819 | LLVM-Z80 | Win |
| ex-square-root | 13,797 | 26,001 | LLVM-Z80 | Win | 581 | 3,253 | LLVM-Z80 | Win |
| ex-sublist | 53,859 | 68,556 | LLVM-Z80 | Win | 1,808 | 4,093 | LLVM-Z80 | Win |
| ex-variable-length-quantity | 98,366 | 119,704 | LLVM-Z80 | Win | 3,316 | 5,849 | LLVM-Z80 | Win |
| ex-wordy | 590,429 | 680,125 | zsdcc | Win | 4,435 | 10,198 | zsdcc | Win |
| ex-yacht | 133,705 | 107,102 | LLVM-Z80 | Loss | 4,568 | 5,702 | LLVM-Z80 | Win |
| ex-zebra-puzzle | 365,152,725 | 307,410,068 | LLVM-Z80 | Loss | 1,925 | 4,727 | LLVM-Z80 | Win |
| exp | — | 862,497 | sccz80 | uc80 failed | — | 9,205 | sccz80 | uc80 failed |
| expand | 145,131 | 162,976 | LLVM-Z80 | Win | 1,191 | 1,216 | SDCC | Win |
| factor | 114,244 | 225,700 | LLVM-Z80 | Win | 1,055 | 3,720 | LLVM-Z80 | Win |
| ffs | 58,078 | 82,279 | SDCC | Win | 441 | 3,130 | SDCC | Win |
| fgets | 112,323 | 121,362 | LLVM-Z80 | Win | 447 | 521 | LLVM-Z80 | Win |
| fgrep | 521,822 | 759,646 | SDCC | Win | 4,744 | 6,550 | LLVM-Z80 | Win |
| floor | 107,456 | 310,170 | 80cc | Win | 3,255 | 5,753 | LLVM-Z80 | Win |
| fold | 131,779 | 144,484 | LLVM-Z80 | Win | 938 | 857 | LLVM-Z80 | Loss |
| fortune | 252,941 | 341,368 | LLVM-Z80 | Win | 2,321 | 2,828 | LLVM-Z80 | Win |
| fputs | 60,745 | 45,671 | SDCC | Loss | 227 | 249 | LLVM-Z80 | Win |
| getenv | 9,047 | 7,730 | LLVM-Z80 | Loss | 366 | 321 | LLVM-Z80 | Loss |
| getopt | 9,640 | 10,796 | SDCC | Win | 703 | 3,572 | LLVM-Z80 | Win |
| gets | 79,600 | 87,843 | LLVM-Z80 | Win | 408 | 487 | LLVM-Z80 | Win |
| grep | 696,885 | 694,599 | LLVM-Z80 | Loss | 5,644 | 6,887 | LLVM-Z80 | Win |
| hangman | 338,532 | 528,833 | LLVM-Z80 | Win | 6,078 | 6,499 | LLVM-Z80 | Win |
| head | 30,215 | 53,498 | LLVM-Z80 | Win | 850 | 3,683 | LLVM-Z80 | Win |
| hypot | 425,596 | 876,904 | 80cc | Win | 2,535 | 7,623 | SDCC | Win |
| i_dim | 291,721 | 371,527 | zsdcc | Win | 2,226 | 3,270 | SDCC | Win |
| i_indx | 98,979 | 236,986 | zsdcc | Win | 529 | 3,331 | LLVM-Z80 | Win |
| i_mod | 287,149 | 373,801 | 80cc | Win | 2,326 | 3,492 | SDCC | Win |
| i_sign | 438,201 | 566,917 | zsdcc | Win | 2,225 | 3,258 | SDCC | Win |
| icvt | 285,030 | 372,777 | LLVM-Z80 | Win | 631 | 966 | LLVM-Z80 | Win |
| index | 19,099 | 47,835 | LLVM-Z80 | Win | 340 | 3,197 | SDCC | Win |
| inet_addr | 43,773 | 187,304 | zsdcc | Win | 1,139 | 4,074 | LLVM-Z80 | Win |
| inet_lnaof | 14,287 | 109,435 | zsdcc | Win | 355 | 3,161 | SDCC | Win |
| inet_makeaddr | 17,778 | 134,429 | zsdcc | Win | 429 | 3,236 | SDCC | Win |
| inet_netof | 13,727 | 102,707 | zsdcc | Win | 363 | 3,169 | SDCC | Win |
| inet_network | 48,499 | 196,437 | 80cc | Win | 962 | 4,016 | LLVM-Z80 | Win |
| inet_ntoa | 70,407 | 190,439 | zsdcc | Win | 1,694 | 3,235 | LLVM-Z80 | Win |
| j0 | 828,112 | 1,267,525 | sccz80 | Win | 5,200 | 9,814 | zsdcc | Win |
| j1 | 852,124 | 1,288,888 | 80cc | Win | 5,306 | 10,040 | zsdcc | Win |
| join | 230,831 | 236,870 | LLVM-Z80 | Win | 3,924 | 5,414 | LLVM-Z80 | Win |
| l3 | 29,267 | 30,663 | LLVM-Z80 | Win | 229 | 382 | SDCC | Win |
| lib-atof | 169,235 | 54,737 | sccz80 | Loss | 6,977 | 10,858 | 80cc | Win |
| lib-atoi | 18,992 | 42,031 | zsdcc | Win | 2,199 | 3,146 | SDCC | Win |
| lib-atol | 30,431 | 61,346 | sccz80 | Win | 2,312 | 3,486 | LLVM-Z80 | Win |
| lib-bsearch | 4,649 | 26,461 | SDCC | Win | 653 | 3,369 | LLVM-Z80 | Win |
| lib-heapsort | 110,910 | 395,499 | LLVM-Z80 | Win | 1,524 | 4,530 | LLVM-Z80 | Win |
| lib-memchr | 11,234 | 9,202 | SDCC | Loss | 322 | 563 | LLVM-Z80 | Win |
| lib-memcmp | 9,633 | 20,419 | SDCC | Win | 539 | 3,420 | LLVM-Z80 | Win |
| lib-memmem | 12,389 | 11,341 | LLVM-Z80 | Loss | 506 | 562 | LLVM-Z80 | Win |
| lib-memrchr | 7,240 | 6,226 | LLVM-Z80 | Loss | 320 | 308 | LLVM-Z80 | Loss |
| lib-memset | 14,770 | 15,738 | SDCC | Win | 629 | 703 | LLVM-Z80 | Win |
| lib-strcat | 22,910 | 24,513 | SDCC | Win | 334 | 497 | LLVM-Z80 | Win |
| lib-strchr | 50,957 | 11,173 | LLVM-Z80 | Loss | 698 | 473 | LLVM-Z80 | Loss |
| lib-strchrnul | 71,210 | 10,647 | LLVM-Z80 | Loss | 682 | 456 | LLVM-Z80 | Loss |
| lib-strcmp | 6,712 | 22,363 | LLVM-Z80 | Win | 495 | 3,348 | LLVM-Z80 | Win |
| lib-strcpy | 14,504 | 15,459 | SDCC | Win | 320 | 497 | LLVM-Z80 | Win |
| lib-strcspn | 22,895 | 42,003 | LLVM-Z80 | Win | 1,039 | 3,561 | LLVM-Z80 | Win |
| lib-strdup | 15,003 | 16,116 | LLVM-Z80 | Win | 461 | 674 | LLVM-Z80 | Win |
| lib-strncat | 16,951 | 18,184 | SDCC | Win | 408 | 604 | LLVM-Z80 | Win |
| lib-strncmp | 9,500 | 23,264 | LLVM-Z80 | Win | 548 | 3,419 | LLVM-Z80 | Win |
| lib-strncpy | 13,494 | 14,434 | SDCC | Win | 437 | 656 | LLVM-Z80 | Win |
| lib-strndup | 13,748 | 15,246 | LLVM-Z80 | Win | 492 | 719 | LLVM-Z80 | Win |
| lib-strnlen | 6,940 | 25,352 | LLVM-Z80 | Win | 405 | 3,165 | LLVM-Z80 | Win |
| lib-strnstr | 13,276 | 11,513 | LLVM-Z80 | Loss | 473 | 471 | LLVM-Z80 | Loss |
| lib-strrchr | 5,784 | 3,042 | LLVM-Z80 | Loss | 350 | 328 | LLVM-Z80 | Loss |
| lib-strspn | 30,031 | 46,255 | LLVM-Z80 | Win | 625 | 3,400 | LLVM-Z80 | Win |
| lib-strstr | 11,008 | 8,353 | LLVM-Z80 | Loss | 347 | 316 | LLVM-Z80 | Loss |
| lib-strtok | 32,808 | 21,322 | LLVM-Z80 | Loss | 482 | 425 | LLVM-Z80 | Loss |
| lib-strtol | 41,345 | 88,175 | zsdcc | Win | 3,070 | 4,543 | LLVM-Z80 | Win |
| lib-strtoul | 40,863 | 78,811 | zsdcc | Win | 2,997 | 4,407 | LLVM-Z80 | Win |
| log | 613,457 | 848,288 | sccz80 | Win | 3,090 | 6,827 | LLVM-Z80 | Win |
| look | 88,302 | 106,641 | SDCC | Win | 1,463 | 1,490 | LLVM-Z80 | Win |
| ls-mode | 187,762 | 136,038 | SDCC | Loss | 313 | 311 | SDCC | Loss |
| make-suffix | 16,014 | 15,262 | LLVM-Z80 | Loss | 388 | 416 | LLVM-Z80 | Win |
| memccpy | 55,262 | 49,348 | SDCC | Loss | 335 | 381 | SDCC | Win |
| memchr | 20,289 | 62,074 | zsdcc | Win | 393 | 3,234 | SDCC | Win |
| memcmp | 42,082 | 73,729 | SDCC | Win | 442 | 3,233 | SDCC | Win |
| memcpy | 35,190 | 43,730 | SDCC | Win | 306 | 352 | SDCC | Win |
| memset | 35,218 | 37,414 | LLVM-Z80 | Win | 263 | 306 | LLVM-Z80 | Win |
| mktemp | 12,827 | 11,291 | LLVM-Z80 | Loss | 337 | 404 | LLVM-Z80 | Win |
| number | 102,998 | 92,754 | LLVM-Z80 | Loss | 5,636 | 4,495 | SDCC | Loss |
| od | 654,061 | 714,820 | LLVM-Z80 | Win | 2,382 | 5,716 | LLVM-Z80 | Win |
| pow | 1,516,913 | 1,446,749 | 80cc | Loss | 3,423 | 8,289 | zsdcc | Win |
| pow_di | 359,053 | 802,903 | 80cc | Win | 1,730 | 5,437 | LLVM-Z80 | Win |
| pow_ii | 395,293 | 571,212 | 80cc | Win | 2,356 | 3,539 | LLVM-Z80 | Win |
| pow_zi | 217,094 | 425,492 | sccz80 | Win | 2,104 | 5,598 | LLVM-Z80 | Win |
| printenv | 5,315 | 5,661 | LLVM-Z80 | Win | 415 | 386 | LLVM-Z80 | Loss |
| ptx | 38,856 | 189,244 | zsdcc | Win | 782 | 3,407 | LLVM-Z80 | Win |
| puts | 33,759 | 38,600 | SDCC | Win | 221 | 214 | LLVM-Z80 | Loss |
| qsort | 119,642 | 151,460 | SDCC | Win | 844 | 1,119 | LLVM-Z80 | Win |
| quiz | 88,398 | 174,544 | zsdcc | Win | 842 | 3,668 | SDCC | Win |
| rand | 2,665 | 46,641 | LLVM-Z80 | Win | 370 | 3,298 | LLVM-Z80 | Win |
| ray-Clamp | 3,038 | 3,573 | LLVM-Z80 | Win | 608 | 671 | SDCC | Win |
| ray-FloatEquals | 9,247 | 15,709 | LLVM-Z80 | Win | 2,218 | 2,547 | LLVM-Z80 | Win |
| ray-Lerp | 5,262 | 12,955 | LLVM-Z80 | Win | 1,467 | 1,980 | LLVM-Z80 | Win |
| ray-MatrixAdd | 36,861 | 54,025 | LLVM-Z80 | Win | 2,524 | 2,923 | LLVM-Z80 | Win |
| ray-MatrixCompose | 138,319 | — | — | No peer | 6,615 | — | — | No peer |
| ray-MatrixDeterminant | 31,057 | 60,272 | sccz80 | Win | 3,241 | 3,240 | LLVM-Z80 | Loss |
| ray-MatrixFrustum | 60,744 | 117,649 | LLVM-Z80 | Win | 2,784 | 3,727 | LLVM-Z80 | Win |
| ray-MatrixInvert | 98,425 | 376,139 | zsdcc | Win | 5,834 | 9,073 | SDCC | Win |
| ray-MatrixLookAt | 133,006 | 529,606 | LLVM-Z80 | Win | 4,294 | 7,187 | SDCC | Win |
| ray-MatrixMultiply | 83,611 | 212,711 | LLVM-Z80 | Win | 5,146 | 5,516 | LLVM-Z80 | Win |
| ray-MatrixMultiplyValue | 35,826 | 81,766 | LLVM-Z80 | Win | 1,789 | 2,454 | LLVM-Z80 | Win |
| ray-MatrixOrtho | 58,985 | 97,868 | LLVM-Z80 | Win | 2,316 | 2,931 | LLVM-Z80 | Win |
| ray-MatrixPerspective | 88,547 | 276,677 | LLVM-Z80 | Win | 4,810 | 5,915 | SDCC | Win |
| ray-MatrixRotate | 220,892 | 698,653 | LLVM-Z80 | Win | 5,577 | 7,336 | SDCC | Win |
| ray-MatrixRotateXYZ | 253,904 | 1,229,097 | LLVM-Z80 | Win | 4,592 | 5,407 | SDCC | Win |
| ray-MatrixRotateZYX | 250,350 | 1,228,043 | LLVM-Z80 | Win | 4,690 | 5,464 | SDCC | Win |
| ray-MatrixScale | 23,147 | 18,751 | LLVM-Z80 | Loss | 798 | 586 | LLVM-Z80 | Loss |
| ray-MatrixSubtract | 37,609 | 123,007 | zsdcc | Win | 2,543 | 8,283 | zsdcc | Win |
| ray-MatrixTrace | 6,723 | 9,497 | LLVM-Z80 | Win | 1,351 | 1,365 | LLVM-Z80 | Win |
| ray-MatrixTranslate | 23,207 | 24,813 | LLVM-Z80 | Win | 816 | 881 | SDCC | Win |
| ray-MatrixTranspose | 26,014 | 28,712 | LLVM-Z80 | Win | 1,290 | 1,436 | SDCC | Win |
| ray-Normalize | 9,193 | 17,201 | LLVM-Z80 | Win | 1,525 | 1,970 | LLVM-Z80 | Win |
| ray-QuaternionCubicHermiteSpline | 84,383 | 305,200 | LLVM-Z80 | Win | 4,626 | 6,620 | SDCC | Win |
| ray-QuaternionFromAxisAngle | 131,469 | 709,959 | LLVM-Z80 | Win | 5,109 | 6,598 | SDCC | Win |
| ray-QuaternionFromEuler | 201,117 | 1,206,532 | LLVM-Z80 | Win | 4,270 | 4,935 | SDCC | Win |
| ray-QuaternionFromMatrix | 39,184 | 209,693 | SDCC | Win | 3,437 | 6,157 | SDCC | Win |
| ray-QuaternionFromVector3ToVector3 | 73,473 | 352,580 | LLVM-Z80 | Win | 3,533 | 5,928 | SDCC | Win |
| ray-QuaternionLerp | 17,677 | 48,563 | LLVM-Z80 | Win | 1,901 | 2,490 | LLVM-Z80 | Win |
| ray-QuaternionMultiply | 20,567 | 56,737 | LLVM-Z80 | Win | 2,454 | 2,822 | LLVM-Z80 | Win |
| ray-QuaternionNlerp | 52,091 | 218,506 | LLVM-Z80 | Win | 3,330 | 5,568 | SDCC | Win |
| ray-QuaternionNormalize | 33,377 | 75,812 | LLVM-Z80 | Win | 2,659 | 4,654 | SDCC | Win |
| ray-QuaternionSlerp | 129,750 | 642,563 | LLVM-Z80 | Win | 6,812 | 9,247 | SDCC | Win |
| ray-QuaternionToEuler | 56,897 | 145,960 | LLVM-Z80 | Win | 5,035 | 8,591 | LLVM-Z80 | Win |
| ray-QuaternionToMatrix | 47,529 | 143,267 | LLVM-Z80 | Win | 2,452 | 3,080 | LLVM-Z80 | Win |
| ray-Remap | 13,323 | 28,850 | LLVM-Z80 | Win | 2,003 | 2,877 | LLVM-Z80 | Win |
| ray-Vector2Angle | 24,266 | 51,799 | LLVM-Z80 | Win | 4,053 | 4,773 | SDCC | Win |
| ray-Vector2CrossProduct | 5,219 | 1,428 | LLVM-Z80 | Loss | 1,550 | 1,891 | LLVM-Z80 | Win |
| ray-Vector2LineAngle | 85,160 | 144,039 | LLVM-Z80 | Win | 4,110 | 4,642 | SDCC | Win |
| ray-Vector2Rotate | 107,401 | 410,330 | LLVM-Z80 | Win | 3,887 | 4,458 | SDCC | Win |
| ray-Vector3Angle | 106,877 | 328,548 | LLVM-Z80 | Win | 4,663 | 5,971 | SDCC | Win |
| ray-Vector3Barycenter | 57,703 | 191,208 | LLVM-Z80 | Win | 3,284 | 4,032 | LLVM-Z80 | Win |
| ray-Vector3Clamp | 14,162 | 13,085 | LLVM-Z80 | Loss | 1,619 | 1,369 | LLVM-Z80 | Loss |
| ray-Vector3ClampValue | 26,520 | 147,318 | LLVM-Z80 | Win | 2,682 | 4,674 | SDCC | Win |
| ray-Vector3CrossProduct | 14,257 | 51,759 | LLVM-Z80 | Win | 1,808 | 2,352 | LLVM-Z80 | Win |
| ray-Vector3CubicHermite | 66,134 | 155,791 | LLVM-Z80 | Win | 3,091 | 2,968 | LLVM-Z80 | Loss |
| ray-Vector3Distance | 24,785 | 128,739 | LLVM-Z80 | Win | 1,991 | 4,550 | SDCC | Win |
| ray-Vector3DotProduct | 6,452 | 25,294 | LLVM-Z80 | Win | 1,634 | 2,072 | LLVM-Z80 | Win |
| ray-Vector3Length | 19,306 | 1,494 | LLVM-Z80 | Loss | 1,822 | 4,260 | SDCC | Win |
| ray-Vector3Lerp | 14,955 | 38,624 | LLVM-Z80 | Win | 1,781 | 2,334 | LLVM-Z80 | Win |
| ray-Vector3Max | 10,420 | 9,438 | LLVM-Z80 | Loss | 1,169 | 1,086 | LLVM-Z80 | Loss |
| ray-Vector3Min | 9,913 | 9,395 | LLVM-Z80 | Loss | 1,169 | 1,082 | LLVM-Z80 | Loss |
| ray-Vector3MoveTowards | 52,076 | 199,095 | LLVM-Z80 | Win | 2,908 | 5,125 | SDCC | Win |
| ray-Vector3Normalize | 29,841 | 155,655 | LLVM-Z80 | Win | 2,540 | 4,500 | SDCC | Win |
| ray-Vector3Perpendicular | 12,655 | 53,454 | SDCC | Win | 2,128 | 3,588 | SDCC | Win |
| ray-Vector3Project | 21,758 | 85,990 | LLVM-Z80 | Win | 2,326 | 3,175 | LLVM-Z80 | Win |
| ray-Vector3Reflect | 15,363 | 73,675 | LLVM-Z80 | Win | 1,876 | 2,407 | LLVM-Z80 | Win |
| ray-Vector3Refract | 43,309 | 190,092 | LLVM-Z80 | Win | 2,607 | 5,085 | SDCC | Win |
| ray-Vector3Reject | 25,111 | 92,452 | LLVM-Z80 | Win | 2,396 | 3,248 | LLVM-Z80 | Win |
| ray-Vector3RotateByAxisAngle | 138,460 | 717,361 | LLVM-Z80 | Win | 5,676 | 7,673 | SDCC | Win |
| ray-Vector3RotateByQuaternion | 42,791 | 83,413 | LLVM-Z80 | Win | 3,370 | 3,146 | LLVM-Z80 | Loss |
| ray-Vector3Transform | 20,320 | 58,727 | LLVM-Z80 | Win | 2,369 | 2,824 | LLVM-Z80 | Win |
| ray-Vector3Unproject | 182,794 | 617,096 | LLVM-Z80 | Win | 9,548 | 9,311 | LLVM-Z80 | Loss |
| ray-Wrap | 12,598 | 18,048 | LLVM-Z80 | Win | 3,101 | 2,909 | LLVM-Z80 | Loss |
| rdwr | 125,829 | 137,064 | LLVM-Z80 | Win | 491 | 627 | LLVM-Z80 | Win |
| refer-shell | 240,335 | 354,422 | LLVM-Z80 | Win | 345 | 487 | SDCC | Win |
| rev | 240,078 | 301,168 | LLVM-Z80 | Win | 946 | 809 | LLVM-Z80 | Loss |
| rindex | 38,749 | 76,344 | LLVM-Z80 | Win | 348 | 3,196 | SDCC | Win |
| s_cat | 90,365 | 79,538 | LLVM-Z80 | Loss | 550 | 603 | SDCC | Win |
| s_cmp | 32,655 | 127,878 | zsdcc | Win | 500 | 3,245 | SDCC | Win |
| s_copy | 86,314 | 83,347 | SDCC | Loss | 341 | 347 | SDCC | Win |
| sh-glob | 129,773 | 239,161 | 80cc | Win | 772 | 3,491 | SDCC | Win |
| sin | 681,895 | 872,228 | 80cc | Win | 4,306 | 7,084 | LLVM-Z80 | Win |
| sinh | 882,835 | 1,170,074 | 80cc | Win | 3,844 | 8,435 | zsdcc | Win |
| soelim | 143,706 | 133,113 | SDCC | Loss | 1,286 | 3,773 | LLVM-Z80 | Win |
| sort-lines | 403,488 | 512,473 | LLVM-Z80 | Win | 1,866 | 1,860 | LLVM-Z80 | Loss |
| spell | 32,232 | 109,209 | zsdcc | Win | 533 | 3,295 | SDCC | Win |
| split | 41,958 | 42,619 | LLVM-Z80 | Win | 1,070 | 801 | LLVM-Z80 | Loss |
| sqrt | 672,491 | 947,832 | sccz80 | Win | 3,026 | 6,931 | LLVM-Z80 | Win |
| strcat | 41,776 | 45,157 | LLVM-Z80 | Win | 296 | 340 | SDCC | Win |
| strcmp | 50,672 | 50,210 | SDCC | Loss | 412 | 3,166 | SDCC | Win |
| strcpy | 38,104 | 39,457 | LLVM-Z80 | Win | 285 | 334 | SDCC | Win |
| strcspn | 121,639 | 142,146 | LLVM-Z80 | Win | 388 | 3,170 | LLVM-Z80 | Win |
| strlen | 25,616 | 56,041 | SDCC | Win | 329 | 3,131 | LLVM-Z80 | Win |
| strncat | 36,906 | 33,030 | SDCC | Loss | 335 | 369 | SDCC | Win |
| strncmp | 49,602 | 129,649 | SDCC | Win | 463 | 3,279 | SDCC | Win |
| strncpy | 52,552 | 58,599 | LLVM-Z80 | Win | 328 | 442 | LLVM-Z80 | Win |
| strpbrk | 98,449 | 122,761 | LLVM-Z80 | Win | 372 | 3,232 | SDCC | Win |
| strspn | 151,614 | 170,806 | LLVM-Z80 | Win | 397 | 3,177 | LLVM-Z80 | Win |
| strtok | 25,270 | 20,859 | LLVM-Z80 | Loss | 333 | 327 | LLVM-Z80 | Loss |
| sum | 343,667 | 487,639 | SDCC | Win | 3,322 | 4,330 | LLVM-Z80 | Win |
| swab | 111,244 | 109,920 | SDCC | Loss | 312 | 368 | SDCC | Win |
| tan | 689,970 | 894,118 | sccz80 | Win | 4,187 | 6,960 | LLVM-Z80 | Win |
| tanh | 1,512,900 | 1,815,857 | 80cc | Win | 3,904 | 7,961 | zsdcc | Win |
| timezone | 69,540 | 139,165 | LLVM-Z80 | Win | 2,053 | 3,509 | LLVM-Z80 | Win |
| tr | 329,341 | 300,770 | LLVM-Z80 | Loss | 1,557 | 1,591 | LLVM-Z80 | Win |
| tsort | 73,678 | 96,664 | LLVM-Z80 | Win | 1,528 | 4,558 | SDCC | Win |
| unexpand | 177,629 | 225,539 | LLVM-Z80 | Win | 1,045 | 3,829 | LLVM-Z80 | Win |
| uniq | 190,638 | 347,212 | LLVM-Z80 | Win | 2,514 | 3,919 | LLVM-Z80 | Win |
| units-hash | 39,792 | 108,439 | zsdcc | Win | 549 | 3,348 | LLVM-Z80 | Win |
| uucp | 42,947 | 37,143 | LLVM-Z80 | Loss | 659 | 699 | SDCC | Win |
| uudecode | 72,461 | 64,120 | LLVM-Z80 | Loss | 705 | 715 | LLVM-Z80 | Win |
| uuencode | 476,648 | 719,539 | LLVM-Z80 | Win | 2,836 | 4,442 | SDCC | Win |
| wc | 229,098 | 365,345 | SDCC | Win | 3,302 | 4,455 | LLVM-Z80 | Win |
| what | 72,480 | 57,515 | LLVM-Z80 | Loss | 822 | 694 | LLVM-Z80 | Loss |
| wump | 114,803 | 455,391 | zsdcc | Win | 768 | 3,410 | SDCC | Win |
