# Combined optimization results

[Decisions](cumulative.md) · [Measurements](../bench/results/cumulative.csv.gz)

Each combination is compared with unchanged uc80. The threshold is shown for context only. No bundle qualifies an individual pass. Apart from `index` and `index-plus`, all size runs include at least one pass that failed the separate correctness probes. Positive savings are improvements. Wins and the 1% rule use speed cycles or size image bytes. The sensitivity column replaces the two biggest wins with ties. Only the full result determines whether the threshold is met.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | Without top two gains | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| strict | speed | 500 | 5 | 0 | 0.91403% | 0.26642% | 0.34685% | No |
| strict | size | 500 | 12 | 0 | 0.02188% | 0.07377% | 0.04911% | No |
| strict-div | speed | 500 | 6 | 0 | 0.98183% | 0.26944% | 0.41504% | No |
| target | speed | 500 | 10 | 0 | 0.96238% | 0.24861% | 0.38286% | No |
| target | size | 500 | 401 | 0 | 0.31726% | 0.64449% | 0.61939% | No |
| target-div | speed | 500 | 11 | 0 | 1.03014% | 0.25163% | 0.45102% | Yes |
| full | speed | 500 | 11 | 0 | 0.97805% | 0.28680% | 0.41124% | No |
| full | size | 500 | 28 | 0 | 0.06645% | 0.20792% | 0.13952% | No |
| full-plus | speed | 500 | 13 | 0 | 1.10822% | 0.29918% | 0.54215% | Yes |
| full-plus | size | 500 | 43 | 0 | 0.48391% | 0.25131% | 0.17848% | No |
| full-target | speed | 500 | 17 | 0 | 1.15660% | 0.28138% | 0.57821% | Yes |
| full-target | size | 500 | 406 | 0 | 0.77923% | 0.82187% | 0.74896% | No |
| index | size | 500 | 5 | 0 | 0.04075% | 0.01680% | 0.00514% | No |
| index-plus | size | 500 | 40 | 0 | 0.45537% | 0.05879% | 0.04714% | No |

## Results by source family

| Trial | Preset | Family | Programs | Family saving | Rest of suite |
| --- | --- | --- | ---: | ---: | ---: |
| strict | speed | unix | 138 | 0.00000% | 1.26027% |
| strict | speed | ray | 63 | 0.00000% | 1.04511% |
| strict | speed | dsp | 82 | 0.00000% | 1.09236% |
| strict | speed | algo | 136 | 0.71989% | 0.98647% |
| strict | speed | ex | 52 | 1.44086% | 0.85270% |
| strict | speed | lib | 29 | 9.37226% | 0.36817% |
| strict | size | unix | 138 | 0.25769% | 0.00356% |
| strict | size | ray | 63 | 0.00000% | 0.08440% |
| strict | size | dsp | 82 | 0.00000% | 0.08823% |
| strict | size | algo | 136 | 0.00948% | 0.09777% |
| strict | size | ex | 52 | 0.00000% | 0.08233% |
| strict | size | lib | 29 | 0.00000% | 0.07831% |
| strict-div | speed | unix | 138 | 0.24769% | 1.26027% |
| strict-div | speed | ray | 63 | 0.00000% | 1.12258% |
| strict-div | speed | dsp | 82 | 0.00000% | 1.17330% |
| strict-div | speed | algo | 136 | 0.71989% | 1.07952% |
| strict-div | speed | ex | 52 | 1.44086% | 0.92841% |
| strict-div | speed | lib | 29 | 9.37226% | 0.44054% |
| target | speed | unix | 138 | 0.00020% | 1.32674% |
| target | speed | ray | 63 | 0.00000% | 1.10036% |
| target | speed | dsp | 82 | 0.00000% | 1.15008% |
| target | speed | algo | 136 | 0.84107% | 1.00767% |
| target | speed | ex | 52 | 1.46563% | 0.90380% |
| target | speed | lib | 29 | 9.57387% | 0.40612% |
| target | size | unix | 138 | 0.63036% | 0.64988% |
| target | size | ray | 63 | 0.32171% | 0.69094% |
| target | size | dsp | 82 | 0.58428% | 0.65630% |
| target | size | algo | 136 | 0.96569% | 0.52421% |
| target | size | ex | 52 | 0.45291% | 0.66670% |
| target | size | lib | 29 | 0.41618% | 0.65853% |
| target-div | speed | unix | 138 | 0.24788% | 1.32674% |
| target-div | speed | ray | 63 | 0.00000% | 1.17778% |
| target-div | speed | dsp | 82 | 0.00000% | 1.23098% |
| target-div | speed | algo | 136 | 0.84107% | 1.10070% |
| target-div | speed | ex | 52 | 1.46563% | 0.97947% |
| target-div | speed | lib | 29 | 9.57387% | 0.47846% |
| full | speed | unix | 138 | 0.13923% | 1.29597% |
| full | speed | ray | 63 | 0.00000% | 1.11826% |
| full | speed | dsp | 82 | 0.00000% | 1.16879% |
| full | speed | algo | 136 | 0.71989% | 1.07434% |
| full | speed | ex | 52 | 1.68864% | 0.89524% |
| full | speed | lib | 29 | 9.37226% | 0.43651% |
| full | size | unix | 138 | 0.70257% | 0.01870% |
| full | size | ray | 63 | 0.00000% | 0.23786% |
| full | size | dsp | 82 | 0.00000% | 0.24865% |
| full | size | algo | 136 | 0.00948% | 0.28196% |
| full | size | ex | 52 | 0.10535% | 0.21982% |
| full | size | lib | 29 | 0.00000% | 0.22071% |
| full-plus | speed | unix | 138 | 0.61403% | 1.29597% |
| full-plus | speed | ray | 63 | 0.00000% | 1.26697% |
| full-plus | speed | dsp | 82 | 0.00000% | 1.32418% |
| full-plus | speed | algo | 136 | 0.71989% | 1.25292% |
| full-plus | speed | ex | 52 | 1.68864% | 1.04063% |
| full-plus | speed | lib | 29 | 9.37226% | 0.57544% |
| full-plus | size | unix | 138 | 0.85892% | 0.01870% |
| full-plus | size | ray | 63 | 0.00000% | 0.28749% |
| full-plus | size | dsp | 82 | 0.00000% | 0.30054% |
| full-plus | size | algo | 136 | 0.00948% | 0.34151% |
| full-plus | size | ex | 52 | 0.10535% | 0.26824% |
| full-plus | size | lib | 29 | 0.00000% | 0.26676% |
| full-target | speed | unix | 138 | 0.61422% | 1.36259% |
| full-target | speed | ray | 63 | 0.00000% | 1.32224% |
| full-target | speed | dsp | 82 | 0.00000% | 1.38192% |
| full-target | speed | algo | 136 | 0.84107% | 1.27424% |
| full-target | speed | ex | 52 | 1.71458% | 1.09163% |
| full-target | speed | lib | 29 | 9.57387% | 0.61345% |
| full-target | size | unix | 138 | 1.23040% | 0.66568% |
| full-target | size | ray | 63 | 0.32171% | 0.89376% |
| full-target | size | dsp | 82 | 0.58428% | 0.86841% |
| full-target | size | algo | 136 | 0.96569% | 0.76808% |
| full-target | size | ex | 52 | 0.56310% | 0.85186% |
| full-target | size | lib | 29 | 0.41618% | 0.84679% |
| index | size | unix | 138 | 0.02114% | 0.01514% |
| index | size | ray | 63 | 0.00000% | 0.01922% |
| index | size | dsp | 82 | 0.00000% | 0.02009% |
| index | size | algo | 136 | 0.00000% | 0.02307% |
| index | size | ex | 52 | 0.10535% | 0.00651% |
| index | size | lib | 29 | 0.00000% | 0.01783% |
| index-plus | size | unix | 138 | 0.17320% | 0.01514% |
| index-plus | size | ray | 63 | 0.00000% | 0.06726% |
| index-plus | size | dsp | 82 | 0.00000% | 0.07032% |
| index-plus | size | algo | 136 | 0.00000% | 0.08074% |
| index-plus | size | ex | 52 | 0.10535% | 0.05338% |
| index-plus | size | lib | 29 | 0.00000% | 0.06241% |

## All changed executables

V7 `exp` produced the known mismatch throughout and has no score. Every other omitted pair had identical executable hashes.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `strict` | speed | algo-62 | 89572 | 43918 | 854 | 854 | 50.96905% |
| `strict` | speed | algo-63 | 19588 | 14955 | 972 | 951 | 23.65224% |
| `strict` | speed | ex-knapsack | 33613508 | 15803518 | 3791 | 3680 | 52.98462% |
| `strict` | speed | lib-strchr | 50821 | 14074 | 1011 | 629 | 72.30672% |
| `strict` | speed | lib-strchrnul | 71074 | 14788 | 997 | 615 | 79.19352% |
| `strict` | speed | lib-strcspn | 22759 | 22759 | 1378 | 996 | 0.00000% |
| `strict` | size | algo-50 | 56091 | 56061 | 1561 | 1541 | 1.28123% |
| `strict` | size | cat | 127970 | 116040 | 989 | 948 | 4.14560% |
| `strict` | size | comm | 73575 | 73536 | 1225 | 1180 | 3.67347% |
| `strict` | size | expand | 164403 | 164349 | 1191 | 1176 | 1.25945% |
| `strict` | size | fold | 136958 | 136958 | 938 | 920 | 1.91898% |
| `strict` | size | fortune | 364236 | 362824 | 2321 | 2161 | 6.89358% |
| `strict` | size | head | 30454 | 30454 | 850 | 807 | 5.05882% |
| `strict` | size | rdwr | 138859 | 138034 | 491 | 477 | 2.85132% |
| `strict` | size | sum | 347237 | 347237 | 3322 | 3273 | 1.47502% |
| `strict` | size | tsort | 83011 | 83011 | 1528 | 1505 | 1.50524% |
| `strict` | size | unexpand | 185693 | 185639 | 1045 | 1002 | 4.11483% |
| `strict` | size | uuencode | 485324 | 485312 | 2836 | 2780 | 1.97461% |
| `strict-div` | speed | algo-62 | 89572 | 43918 | 854 | 854 | 50.96905% |
| `strict-div` | speed | algo-63 | 19588 | 14955 | 972 | 951 | 23.65224% |
| `strict-div` | speed | ex-knapsack | 33613508 | 15803518 | 3791 | 3680 | 52.98462% |
| `strict-div` | speed | lib-strchr | 50821 | 14074 | 1011 | 629 | 72.30672% |
| `strict-div` | speed | lib-strchrnul | 71074 | 14788 | 997 | 615 | 79.19352% |
| `strict-div` | speed | lib-strcspn | 22759 | 22759 | 1378 | 996 | 0.00000% |
| `strict-div` | speed | od | 654061 | 464504 | 2998 | 2953 | 28.98155% |
| `target` | speed | algo-119 | 23007 | 22895 | 468 | 470 | 0.48681% |
| `target` | speed | algo-62 | 89572 | 40185 | 854 | 899 | 55.13665% |
| `target` | speed | algo-63 | 19588 | 13911 | 972 | 1002 | 28.98203% |
| `target` | speed | algo-8 | 1064379 | 1064351 | 12454 | 12454 | 0.00263% |
| `target` | speed | ex-diamond | 323744 | 308173 | 5253 | 5260 | 4.80966% |
| `target` | speed | ex-knapsack | 33613508 | 16386383 | 3791 | 3701 | 51.25060% |
| `target` | speed | fold | 131779 | 131743 | 979 | 979 | 0.02732% |
| `target` | speed | lib-strchr | 50821 | 13722 | 1011 | 623 | 72.99935% |
| `target` | speed | lib-strchrnul | 71074 | 14236 | 997 | 609 | 79.97017% |
| `target` | speed | lib-strcspn | 22759 | 22759 | 1378 | 990 | 0.00000% |
| `target` | speed | lib-strtol | 41209 | 41159 | 3561 | 3564 | 0.12133% |
| `target` | speed | sort-lines | 403488 | 403488 | 1965 | 1963 | 0.00000% |
| `target` | size | algo-1 | 26615 | 26547 | 670 | 664 | 0.89552% |
| `target` | size | algo-10 | 5457 | 5333 | 358 | 352 | 1.67598% |
| `target` | size | algo-1008 | 17097 | 16945 | 639 | 630 | 1.40845% |
| `target` | size | algo-101 | 4530 | 4482 | 569 | 554 | 2.63620% |
| `target` | size | algo-1019 | 13823 | 13821 | 681 | 680 | 0.14684% |
| `target` | size | algo-1026 | 19409 | 19060 | 787 | 756 | 3.93901% |
| `target` | size | algo-104 | 6374 | 6298 | 449 | 433 | 3.56347% |
| `target` | size | algo-108 | 29853 | 29653 | 587 | 581 | 1.02215% |
| `target` | size | algo-1089 | 12322 | 12308 | 556 | 551 | 0.89928% |
| `target` | size | algo-109 | 19685 | 19619 | 601 | 596 | 0.83195% |
| `target` | size | algo-11 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `target` | size | algo-110 | 15938 | 15890 | 583 | 568 | 2.57290% |
| `target` | size | algo-112 | 9088 | 9040 | 504 | 489 | 2.97619% |
| `target` | size | algo-1147 | 29231 | 29131 | 1136 | 1131 | 0.44014% |
| `target` | size | algo-1184 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `target` | size | algo-1189 | 6723 | 6523 | 419 | 415 | 0.95465% |
| `target` | size | algo-1207 | 8527818 | 8527806 | 1029 | 1025 | 0.38873% |
| `target` | size | algo-121 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `target` | size | algo-124 | 35851 | 35547 | 659 | 640 | 2.88316% |
| `target` | size | algo-125 | 18903 | 18899 | 549 | 548 | 0.18215% |
| `target` | size | algo-1283 | 43020 | 42862 | 979 | 968 | 1.12360% |
| `target` | size | algo-13 | 9322 | 9316 | 527 | 525 | 0.37951% |
| `target` | size | algo-136 | 2102 | 2100 | 259 | 258 | 0.38610% |
| `target` | size | algo-141 | 6137 | 6135 | 462 | 461 | 0.21645% |
| `target` | size | algo-142 | 6347 | 6345 | 486 | 485 | 0.20576% |
| `target` | size | algo-1524 | 21409 | 21377 | 621 | 611 | 1.61031% |
| `target` | size | algo-16 | 65924 | 65868 | 1001 | 994 | 0.69930% |
| `target` | size | algo-160 | 7170 | 7160 | 516 | 513 | 0.58140% |
| `target` | size | algo-1653 | 11181 | 11011 | 395 | 391 | 1.01266% |
| `target` | size | algo-1657 | 141302 | 139958 | 1842 | 1838 | 0.21716% |
| `target` | size | algo-169 | 2020 | 2002 | 238 | 232 | 2.52101% |
| `target` | size | algo-1695 | 994066 | 993840 | 715 | 706 | 1.25874% |
| `target` | size | algo-17 | 58686 | 58682 | 1155 | 1154 | 0.08658% |
| `target` | size | algo-1704 | 6657 | 6655 | 371 | 370 | 0.26954% |
| `target` | size | algo-1752 | 4683 | 4677 | 418 | 416 | 0.47847% |
| `target` | size | algo-1769 | 15428 | 15424 | 555 | 554 | 0.18018% |
| `target` | size | algo-1833 | 37975 | 37949 | 757 | 749 | 1.05680% |
| `target` | size | algo-1838 | 171184 | 170648 | 1938 | 1927 | 0.56760% |
| `target` | size | algo-189 | 25723 | 25711 | 388 | 384 | 1.03093% |
| `target` | size | algo-190 | 24531 | 24427 | 424 | 418 | 1.41509% |
| `target` | size | algo-191 | 18076 | 18006 | 363 | 360 | 0.82645% |
| `target` | size | algo-2 | 19603 | 19523 | 842 | 836 | 0.71259% |
| `target` | size | algo-2024 | 42028 | 42010 | 490 | 488 | 0.40816% |
| `target` | size | algo-203 | 7921 | 7887 | 432 | 429 | 0.69444% |
| `target` | size | algo-206 | 8913 | 8863 | 415 | 412 | 0.72289% |
| `target` | size | algo-2095 | 9289 | 9247 | 533 | 530 | 0.56285% |
| `target` | size | algo-21 | 15087 | 15067 | 634 | 630 | 0.63091% |
| `target` | size | algo-2125 | 8355 | 8341 | 537 | 535 | 0.37244% |
| `target` | size | algo-2130 | 9665 | 9591 | 600 | 596 | 0.66667% |
| `target` | size | algo-215 | 35635 | 35599 | 673 | 663 | 1.48588% |
| `target` | size | algo-217 | 34102 | 34082 | 726 | 720 | 0.82645% |
| `target` | size | algo-2222 | 15147 | 15123 | 445 | 442 | 0.67416% |
| `target` | size | algo-223 | 3987 | 3979 | 609 | 607 | 0.32841% |
| `target` | size | algo-2256 | 331042 | 330672 | 868 | 843 | 2.88018% |
| `target` | size | algo-226 | 12708 | 12576 | 458 | 440 | 3.93013% |
| `target` | size | algo-2270 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `target` | size | algo-2279 | 11123 | 11079 | 1218 | 1215 | 0.24631% |
| `target` | size | algo-230 | 6041 | 5989 | 485 | 469 | 3.29897% |
| `target` | size | algo-234 | 7415 | 7401 | 561 | 559 | 0.35651% |
| `target` | size | algo-236 | 23341 | 23299 | 1123 | 1110 | 1.15761% |
| `target` | size | algo-24 | 9233 | 9183 | 444 | 441 | 0.67568% |
| `target` | size | algo-242 | 19905 | 19797 | 468 | 466 | 0.42735% |
| `target` | size | algo-268 | 2050 | 2044 | 247 | 245 | 0.80972% |
| `target` | size | algo-27 | 14527 | 14403 | 373 | 367 | 1.60858% |
| `target` | size | algo-274 | 32299 | 31867 | 1277 | 1266 | 0.86139% |
| `target` | size | algo-278 | 6457 | 6253 | 286 | 281 | 1.74825% |
| `target` | size | algo-283 | 11815 | 11797 | 379 | 373 | 1.58311% |
| `target` | size | algo-287 | 21720 | 21706 | 700 | 696 | 0.57143% |
| `target` | size | algo-32 | 41433 | 41267 | 1131 | 1125 | 0.53050% |
| `target` | size | algo-387 | 41638 | 41458 | 557 | 552 | 0.89767% |
| `target` | size | algo-389 | 10378 | 10236 | 348 | 342 | 1.72414% |
| `target` | size | algo-4 | 54090 | 54082 | 2917 | 2915 | 0.06856% |
| `target` | size | algo-404 | 6165 | 6117 | 499 | 484 | 3.00601% |
| `target` | size | algo-42 | 19136 | 19090 | 902 | 887 | 1.66297% |
| `target` | size | algo-434 | 13765 | 13763 | 352 | 351 | 0.28409% |
| `target` | size | algo-442 | 22984 | 22958 | 914 | 907 | 0.76586% |
| `target` | size | algo-45 | 20998 | 20990 | 1037 | 1035 | 0.19286% |
| `target` | size | algo-461 | 10749 | 10653 | 374 | 372 | 0.53476% |
| `target` | size | algo-485 | 2094 | 2054 | 253 | 240 | 5.13834% |
| `target` | size | algo-50 | 56091 | 56061 | 1561 | 1541 | 1.28123% |
| `target` | size | algo-520 | 4484 | 4478 | 361 | 359 | 0.55402% |
| `target` | size | algo-561 | 35334 | 35314 | 719 | 713 | 0.83449% |
| `target` | size | algo-567 | 21779 | 21761 | 1050 | 1044 | 0.57143% |
| `target` | size | algo-617 | 22230 | 22182 | 782 | 767 | 1.91816% |
| `target` | size | algo-647 | 34199 | 33897 | 458 | 452 | 1.31004% |
| `target` | size | algo-669 | 9383 | 9243 | 563 | 543 | 3.55240% |
| `target` | size | algo-674 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `target` | size | algo-69 | 195403 | 194923 | 948 | 940 | 0.84388% |
| `target` | size | algo-700 | 4696 | 4632 | 457 | 440 | 3.71991% |
| `target` | size | algo-701 | 11177 | 11125 | 624 | 608 | 2.56410% |
| `target` | size | algo-75 | 16071 | 15970 | 472 | 462 | 2.11864% |
| `target` | size | algo-771 | 28909 | 28905 | 394 | 393 | 0.25381% |
| `target` | size | algo-79 | 31887 | 31823 | 1289 | 1287 | 0.15516% |
| `target` | size | algo-8 | 4597466 | 4597454 | 4625 | 4621 | 0.08649% |
| `target` | size | algo-82 | 7492 | 7474 | 481 | 478 | 0.62370% |
| `target` | size | algo-83 | 8436 | 8434 | 445 | 444 | 0.22472% |
| `target` | size | algo-876 | 5901 | 5899 | 447 | 446 | 0.22371% |
| `target` | size | algo-905 | 18141 | 18129 | 603 | 599 | 0.66335% |
| `target` | size | algo-938 | 9936 | 9784 | 562 | 543 | 3.38078% |
| `target` | size | algo-94 | 15463 | 15403 | 680 | 662 | 2.64706% |
| `target` | size | algo-953 | 12882 | 12880 | 578 | 577 | 0.17301% |
| `target` | size | algo-965 | 4289 | 4241 | 508 | 493 | 2.95276% |
| `target` | size | algo-979 | 34011 | 33907 | 1025 | 1008 | 1.65854% |
| `target` | size | algo-98 | 13328 | 13134 | 623 | 600 | 3.69181% |
| `target` | size | algo-997 | 8432 | 8400 | 857 | 851 | 0.70012% |
| `target` | size | apply | 42786 | 42698 | 1153 | 1151 | 0.17346% |
| `target` | size | asin | 3421099 | 3421069 | 3738 | 3734 | 0.10701% |
| `target` | size | atoi | 7981 | 7939 | 410 | 407 | 0.73171% |
| `target` | size | atol | 44572 | 44476 | 2332 | 2325 | 0.30017% |
| `target` | size | awk-fields | 1485513 | 1484796 | 5935 | 5927 | 0.13479% |
| `target` | size | b_char | 94937 | 94829 | 253 | 250 | 1.18577% |
| `target` | size | basename | 6365 | 6345 | 369 | 366 | 0.81301% |
| `target` | size | c_cos | 4400661 | 4400435 | 4938 | 4930 | 0.16201% |
| `target` | size | c_div | 798651 | 798451 | 3042 | 3033 | 0.29586% |
| `target` | size | c_exp | 4807928 | 4807832 | 4062 | 4059 | 0.07386% |
| `target` | size | c_log | 3674943 | 3674781 | 4468 | 4462 | 0.13429% |
| `target` | size | c_sin | 4400575 | 4400349 | 4934 | 4926 | 0.16214% |
| `target` | size | c_sqrt | 892801 | 892527 | 3039 | 3022 | 0.55939% |
| `target` | size | cabs | 1116391 | 1116387 | 2726 | 2725 | 0.03668% |
| `target` | size | cal | 145087 | 140203 | 3079 | 3055 | 0.77947% |
| `target` | size | cat | 127970 | 116025 | 989 | 945 | 4.44894% |
| `target` | size | cb | 138021 | 137981 | 2731 | 2730 | 0.03662% |
| `target` | size | checkeq | 181399 | 181371 | 1681 | 1676 | 0.29744% |
| `target` | size | chmod | 44883 | 44877 | 1216 | 1214 | 0.16447% |
| `target` | size | cmp | 138579 | 138575 | 3514 | 3507 | 0.19920% |
| `target` | size | col | 290273 | 290073 | 2354 | 2349 | 0.21240% |
| `target` | size | colcrt | 3049214 | 3048996 | 1472 | 1465 | 0.47554% |
| `target` | size | comm | 73575 | 73356 | 1225 | 1176 | 4.00000% |
| `target` | size | cribbage | 362204 | 360412 | 1059 | 1046 | 1.22757% |
| `target` | size | d_cnjg | 305060 | 304962 | 1323 | 1319 | 0.30234% |
| `target` | size | d_nint | 748067 | 748025 | 1889 | 1887 | 0.10588% |
| `target` | size | dd | 78633 | 78613 | 2505 | 2504 | 0.03992% |
| `target` | size | dsp-abs | 37048 | 36916 | 497 | 494 | 0.60362% |
| `target` | size | dsp-absmax | 21624 | 21602 | 761 | 757 | 0.52562% |
| `target` | size | dsp-absmin | 20973 | 20959 | 761 | 757 | 0.52562% |
| `target` | size | dsp-accumulate | 45188 | 45118 | 1074 | 1071 | 0.27933% |
| `target` | size | dsp-add | 70356 | 70224 | 1147 | 1144 | 0.26155% |
| `target` | size | dsp-bartlett | 480539 | 480397 | 2197 | 2191 | 0.27310% |
| `target` | size | dsp-barycenter | 235953 | 235867 | 2211 | 2205 | 0.27137% |
| `target` | size | dsp-biquad_cascade_df1 | 1733748 | 1732264 | 2248 | 2226 | 0.97865% |
| `target` | size | dsp-biquad_cascade_df2T | 1958024 | 1957744 | 2033 | 2027 | 0.29513% |
| `target` | size | dsp-biquad_cascade_stereo_df2T | 1856053 | 1855225 | 2403 | 2382 | 0.87391% |
| `target` | size | dsp-bitonic_sort | 186938 | 184604 | 1254 | 1236 | 1.43541% |
| `target` | size | dsp-blackman_harris_92db | 11661373 | 11660941 | 4145 | 4133 | 0.28951% |
| `target` | size | dsp-braycurtis_distance | 186190 | 186144 | 1721 | 1716 | 0.29053% |
| `target` | size | dsp-bubble_sort | 144337 | 143965 | 829 | 821 | 0.96502% |
| `target` | size | dsp-canberra_distance | 275128 | 274912 | 1914 | 1903 | 0.57471% |
| `target` | size | dsp-chebyshev_distance | 68732 | 68728 | 1418 | 1417 | 0.07052% |
| `target` | size | dsp-cityblock_distance | 98548 | 98506 | 1195 | 1191 | 0.33473% |
| `target` | size | dsp-clip | 55446 | 55424 | 713 | 707 | 0.84151% |
| `target` | size | dsp-cmplx_conj | 31909 | 31521 | 497 | 484 | 2.61569% |
| `target` | size | dsp-cmplx_dot_prod | 348998 | 348980 | 1834 | 1829 | 0.27263% |
| `target` | size | dsp-cmplx_mag | 276471 | 276339 | 1822 | 1817 | 0.27442% |
| `target` | size | dsp-cmplx_mag_squared | 179298 | 179166 | 1551 | 1546 | 0.32237% |
| `target` | size | dsp-cmplx_mult_cmplx | 337126 | 336866 | 1799 | 1790 | 0.50028% |
| `target` | size | dsp-cmplx_mult_real | 173541 | 173409 | 1110 | 1105 | 0.45045% |
| `target` | size | dsp-conv | 1620451 | 1614715 | 1792 | 1772 | 1.11607% |
| `target` | size | dsp-conv_partial | 1053675 | 1049919 | 1896 | 1880 | 0.84388% |
| `target` | size | dsp-copy | 32389 | 31937 | 463 | 455 | 1.72786% |
| `target` | size | dsp-correlate | 1651295 | 1645559 | 2038 | 2018 | 0.98135% |
| `target` | size | dsp-correlation_distance | 878790 | 878516 | 3086 | 3079 | 0.22683% |
| `target` | size | dsp-cosine_distance | 578289 | 578259 | 2548 | 2541 | 0.27473% |
| `target` | size | dsp-dot_prod | 177093 | 177083 | 1588 | 1585 | 0.18892% |
| `target` | size | dsp-entropy | 4119862 | 4119848 | 3050 | 3046 | 0.13115% |
| `target` | size | dsp-euclidean_distance | 258103 | 257989 | 1880 | 1873 | 0.37234% |
| `target` | size | dsp-fir | 707724 | 707216 | 1897 | 1886 | 0.57986% |
| `target` | size | dsp-fir_decimate | 356649 | 356169 | 2220 | 2204 | 0.72072% |
| `target` | size | dsp-fir_interpolate | 1410281 | 1408761 | 2014 | 1995 | 0.94340% |
| `target` | size | dsp-fir_lattice | 1543444 | 1542794 | 1944 | 1935 | 0.46296% |
| `target` | size | dsp-hamming | 3940839 | 3940695 | 3964 | 3957 | 0.17659% |
| `target` | size | dsp-hanning | 3919359 | 3919217 | 3969 | 3963 | 0.15117% |
| `target` | size | dsp-heap_sort | 288502 | 288490 | 1280 | 1277 | 0.23437% |
| `target` | size | dsp-hft90d | 15556722 | 15556164 | 4206 | 4193 | 0.30908% |
| `target` | size | dsp-iir_lattice | 2524204 | 2523228 | 2132 | 2113 | 0.89118% |
| `target` | size | dsp-insertion_sort | 94542 | 94213 | 799 | 789 | 1.25156% |
| `target` | size | dsp-jensenshannon_distance | 7664609 | 7664575 | 4003 | 3994 | 0.22483% |
| `target` | size | dsp-kullback_leibler | 3745404 | 3745386 | 3563 | 3558 | 0.14033% |
| `target` | size | dsp-mat_add | 25563 | 25519 | 1293 | 1287 | 0.46404% |
| `target` | size | dsp-mat_cmplx_mult | 355956 | 355686 | 2169 | 2143 | 1.19871% |
| `target` | size | dsp-mat_cmplx_trans | 18077 | 18033 | 646 | 640 | 0.92879% |
| `target` | size | dsp-mat_mult | 86809 | 86591 | 1912 | 1891 | 1.09833% |
| `target` | size | dsp-mat_scale | 44889 | 44845 | 1180 | 1174 | 0.50847% |
| `target` | size | dsp-mat_sub | 25982 | 25938 | 1312 | 1306 | 0.45732% |
| `target` | size | dsp-mat_trans | 12033 | 11959 | 689 | 678 | 1.59652% |
| `target` | size | dsp-mat_vec_mult | 46292 | 46125 | 2491 | 2429 | 2.48896% |
| `target` | size | dsp-max | 18400 | 18374 | 715 | 711 | 0.55944% |
| `target` | size | dsp-mean | 56742 | 56736 | 1711 | 1709 | 0.11689% |
| `target` | size | dsp-merge_sort | 176943 | 176931 | 1244 | 1241 | 0.24116% |
| `target` | size | dsp-min | 17386 | 17376 | 715 | 711 | 0.55944% |
| `target` | size | dsp-minkowski_distance | 11226354 | 11226332 | 4771 | 4765 | 0.12576% |
| `target` | size | dsp-mse | 255851 | 255777 | 2219 | 2215 | 0.18026% |
| `target` | size | dsp-mult | 164827 | 164695 | 1048 | 1045 | 0.28626% |
| `target` | size | dsp-negate | 32629 | 32241 | 467 | 460 | 1.49893% |
| `target` | size | dsp-nuttall3 | 7735585 | 7735315 | 4056 | 4048 | 0.19724% |
| `target` | size | dsp-offset | 68433 | 68301 | 1076 | 1073 | 0.27881% |
| `target` | size | dsp-power | 186719 | 186713 | 1505 | 1503 | 0.13289% |
| `target` | size | dsp-quaternion2rotation | 771253 | 770819 | 2450 | 2421 | 1.18367% |
| `target` | size | dsp-quaternion_conjugate | 31029 | 30835 | 595 | 580 | 2.52101% |
| `target` | size | dsp-quaternion_inverse | 323120 | 322910 | 2211 | 2194 | 0.76888% |
| `target` | size | dsp-quaternion_norm | 232806 | 232676 | 1953 | 1942 | 0.56324% |
| `target` | size | dsp-quaternion_normalize | 371870 | 371660 | 2472 | 2455 | 0.68770% |
| `target` | size | dsp-quaternion_product | 682432 | 682150 | 2325 | 2303 | 0.94624% |
| `target` | size | dsp-quick_sort | 165125 | 165113 | 1201 | 1198 | 0.24979% |
| `target` | size | dsp-rms | 213060 | 213054 | 2350 | 2348 | 0.08511% |
| `target` | size | dsp-scale | 172674 | 172542 | 977 | 974 | 0.30706% |
| `target` | size | dsp-selection_sort | 161878 | 161868 | 888 | 885 | 0.33784% |
| `target` | size | dsp-std | 326378 | 326370 | 2646 | 2644 | 0.07559% |
| `target` | size | dsp-sub | 73215 | 73083 | 1166 | 1163 | 0.25729% |
| `target` | size | dsp-var | 313591 | 313583 | 2319 | 2317 | 0.08624% |
| `target` | size | dsp-vexp | 1406844 | 1406712 | 3341 | 3338 | 0.08979% |
| `target` | size | dsp-vlog | 2063257 | 2063125 | 3236 | 3233 | 0.09271% |
| `target` | size | dsp-weighted_average | 225304 | 225286 | 1985 | 1980 | 0.25189% |
| `target` | size | dsp-welch | 469413 | 469271 | 2075 | 2069 | 0.28916% |
| `target` | size | echo | 8276 | 8272 | 354 | 353 | 0.28249% |
| `target` | size | ex-all-your-base | 14299013 | 14298787 | 6332 | 6311 | 0.33165% |
| `target` | size | ex-allergies | 71199 | 71007 | 3177 | 3163 | 0.44067% |
| `target` | size | ex-atbash-cipher | 625960 | 624640 | 1993 | 1977 | 0.80281% |
| `target` | size | ex-binary | 24130 | 24040 | 927 | 925 | 0.21575% |
| `target` | size | ex-binary-search | 22660 | 22332 | 1318 | 1288 | 2.27618% |
| `target` | size | ex-bob | 208487 | 202015 | 2201 | 2197 | 0.18174% |
| `target` | size | ex-crypto-square | 338211 | 338187 | 4676 | 4675 | 0.02139% |
| `target` | size | ex-diamond | 336051 | 336016 | 5218 | 5208 | 0.19164% |
| `target` | size | ex-dnd-character | 406127 | 406099 | 3357 | 3356 | 0.02979% |
| `target` | size | ex-etl | 179456 | 177592 | 4566 | 4556 | 0.21901% |
| `target` | size | ex-grains | 557453 | 556429 | 1382 | 1379 | 0.21708% |
| `target` | size | ex-hamming | 19751 | 19709 | 791 | 779 | 1.51707% |
| `target` | size | ex-intergalactic-transmission | 728131 | 728119 | 3626 | 3623 | 0.08274% |
| `target` | size | ex-isogram | 116029 | 115703 | 1343 | 1340 | 0.22338% |
| `target` | size | ex-kindergarten-garden | 124096 | 123212 | 2259 | 2236 | 1.01815% |
| `target` | size | ex-knapsack | 34149500 | 34149448 | 3482 | 3468 | 0.40207% |
| `target` | size | ex-largest-series-product | 8024733 | 8023393 | 2234 | 2230 | 0.17905% |
| `target` | size | ex-leap | 17219 | 17075 | 904 | 898 | 0.66372% |
| `target` | size | ex-linked-list | 147166 | 146124 | 3094 | 3080 | 0.45249% |
| `target` | size | ex-list-ops | 496592 | 495574 | 5136 | 5098 | 0.73988% |
| `target` | size | ex-meetup | 15661178 | 15659398 | 8165 | 8154 | 0.13472% |
| `target` | size | ex-minesweeper | 338304 | 337378 | 4755 | 4701 | 1.13565% |
| `target` | size | ex-nucleotide-count | 250273 | 249579 | 2650 | 2646 | 0.15094% |
| `target` | size | ex-pangram | 223005 | 219741 | 1440 | 1436 | 0.27778% |
| `target` | size | ex-pascals-triangle | 307901 | 307901 | 4052 | 4051 | 0.02468% |
| `target` | size | ex-phone-number | 312418 | 309854 | 2522 | 2516 | 0.23791% |
| `target` | size | ex-prime-factors | 549829685 | 549752279 | 3133 | 3111 | 0.70220% |
| `target` | size | ex-protein-translation | 496079 | 492793 | 7782 | 7778 | 0.05140% |
| `target` | size | ex-queen-attack | 18959 | 18849 | 1225 | 1219 | 0.48980% |
| `target` | size | ex-rail-fence-cipher | 106827 | 106809 | 1883 | 1881 | 0.10621% |
| `target` | size | ex-raindrops | 94850 | 94562 | 2584 | 2563 | 0.81269% |
| `target` | size | ex-react | 358371 | 357907 | 4042 | 4020 | 0.54429% |
| `target` | size | ex-reverse-string | 20526 | 20498 | 912 | 904 | 0.87719% |
| `target` | size | ex-rna-transcription | 22055 | 22029 | 1032 | 1025 | 0.67829% |
| `target` | size | ex-robot-simulator | 75006 | 74906 | 2503 | 2500 | 0.11986% |
| `target` | size | ex-roman-numerals | 320059 | 319951 | 1838 | 1811 | 1.46899% |
| `target` | size | ex-rotational-cipher | 100834 | 100118 | 1465 | 1449 | 1.09215% |
| `target` | size | ex-say | 17192731 | 17190231 | 12438 | 12416 | 0.17688% |
| `target` | size | ex-series | 183117 | 182939 | 3302 | 3286 | 0.48455% |
| `target` | size | ex-sieve | 1431406 | 1409528 | 3360 | 3341 | 0.56548% |
| `target` | size | ex-spiral-matrix | 155089 | 154369 | 3316 | 3304 | 0.36188% |
| `target` | size | ex-square-root | 16348 | 16336 | 581 | 580 | 0.17212% |
| `target` | size | ex-sublist | 61467 | 61377 | 1808 | 1791 | 0.94027% |
| `target` | size | ex-variable-length-quantity | 104105 | 103827 | 3316 | 3289 | 0.81423% |
| `target` | size | ex-wordy | 593386 | 593354 | 4435 | 4427 | 0.18038% |
| `target` | size | ex-yacht | 145676 | 145614 | 4568 | 4565 | 0.06567% |
| `target` | size | ex-zebra-puzzle | 411564169 | 409465241 | 1925 | 1913 | 0.62338% |
| `target` | size | expand | 164403 | 164345 | 1191 | 1175 | 1.34341% |
| `target` | size | factor | 128657 | 128174 | 1055 | 1054 | 0.09479% |
| `target` | size | fgrep | 607805 | 605797 | 4744 | 4723 | 0.44266% |
| `target` | size | fold | 136958 | 136954 | 938 | 919 | 2.02559% |
| `target` | size | fortune | 364236 | 362790 | 2321 | 2160 | 6.93667% |
| `target` | size | fputs | 61082 | 61062 | 227 | 226 | 0.44053% |
| `target` | size | getenv | 9755 | 9599 | 366 | 361 | 1.36612% |
| `target` | size | grep | 744839 | 742617 | 5644 | 5620 | 0.42523% |
| `target` | size | hangman | 355464 | 355398 | 6078 | 6068 | 0.16453% |
| `target` | size | head | 30454 | 30426 | 850 | 805 | 5.29412% |
| `target` | size | hypot | 1107171 | 1107171 | 2535 | 2534 | 0.03945% |
| `target` | size | i_dim | 295485 | 295463 | 2226 | 2225 | 0.04492% |
| `target` | size | i_indx | 104049 | 100031 | 529 | 515 | 2.64650% |
| `target` | size | inet_addr | 124604 | 124186 | 1139 | 1109 | 2.63389% |
| `target` | size | inet_lnaof | 15086 | 15048 | 355 | 351 | 1.12676% |
| `target` | size | inet_netof | 14526 | 14476 | 363 | 356 | 1.92837% |
| `target` | size | inet_network | 129908 | 129770 | 962 | 954 | 0.83160% |
| `target` | size | j0 | 4395617 | 4395527 | 5200 | 5196 | 0.07692% |
| `target` | size | j1 | 4056034 | 4055884 | 5306 | 5301 | 0.09423% |
| `target` | size | join | 243710 | 243294 | 3924 | 3916 | 0.20387% |
| `target` | size | l3 | 31833 | 31829 | 229 | 228 | 0.43668% |
| `target` | size | lib-atof | 177187 | 177179 | 6945 | 6943 | 0.02880% |
| `target` | size | lib-atoi | 18906 | 18900 | 2167 | 2165 | 0.09229% |
| `target` | size | lib-atol | 30372 | 30320 | 2280 | 2273 | 0.30702% |
| `target` | size | lib-bsearch | 4960 | 4928 | 621 | 617 | 0.64412% |
| `target` | size | lib-heapsort | 147943 | 147741 | 1492 | 1488 | 0.26810% |
| `target` | size | lib-memcmp | 10783 | 10779 | 507 | 506 | 0.19724% |
| `target` | size | lib-memmem | 12843 | 12835 | 502 | 500 | 0.39841% |
| `target` | size | lib-memset | 15395 | 15644 | 625 | 615 | 1.60000% |
| `target` | size | lib-strcat | 23364 | 23360 | 330 | 329 | 0.30303% |
| `target` | size | lib-strcmp | 7414 | 7394 | 463 | 458 | 1.07991% |
| `target` | size | lib-strcpy | 14958 | 14954 | 316 | 315 | 0.31646% |
| `target` | size | lib-strcspn | 27851 | 27839 | 1007 | 1004 | 0.29791% |
| `target` | size | lib-strncat | 17534 | 17530 | 404 | 403 | 0.24752% |
| `target` | size | lib-strncmp | 10202 | 10198 | 516 | 511 | 0.96899% |
| `target` | size | lib-strncpy | 14160 | 14156 | 433 | 432 | 0.23095% |
| `target` | size | lib-strndup | 14468 | 14452 | 488 | 484 | 0.81967% |
| `target` | size | lib-strnstr | 14024 | 14020 | 469 | 468 | 0.21322% |
| `target` | size | lib-strspn | 35596 | 35584 | 593 | 588 | 0.84317% |
| `target` | size | lib-strstr | 12382 | 12334 | 343 | 340 | 0.87464% |
| `target` | size | lib-strtok | 40025 | 39905 | 482 | 476 | 1.24481% |
| `target` | size | lib-strtol | 98845 | 98823 | 3038 | 3023 | 0.49375% |
| `target` | size | lib-strtoul | 86972 | 86932 | 2965 | 2948 | 0.57336% |
| `target` | size | log | 2257183 | 2256943 | 3090 | 3085 | 0.16181% |
| `target` | size | look | 94269 | 94209 | 1463 | 1460 | 0.20506% |
| `target` | size | ls-mode | 202321 | 196561 | 313 | 308 | 1.59744% |
| `target` | size | make-suffix | 18686 | 18630 | 388 | 386 | 0.51546% |
| `target` | size | memcmp | 104030 | 103870 | 442 | 440 | 0.45249% |
| `target` | size | mktemp | 13138 | 12994 | 337 | 331 | 1.78042% |
| `target` | size | number | 103932 | 103868 | 5636 | 5632 | 0.07097% |
| `target` | size | od | 5177856 | 5177366 | 2382 | 2366 | 0.67170% |
| `target` | size | pow | 6052996 | 6052996 | 3423 | 3418 | 0.14607% |
| `target` | size | pow_di | 1522048 | 1521941 | 1730 | 1727 | 0.17341% |
| `target` | size | pow_ii | 761665 | 761027 | 2356 | 2349 | 0.29711% |
| `target` | size | pow_zi | 1181396 | 1181114 | 2104 | 2095 | 0.42776% |
| `target` | size | printenv | 5485 | 5469 | 415 | 411 | 0.96386% |
| `target` | size | qsort | 143461 | 141845 | 844 | 840 | 0.47393% |
| `target` | size | quiz | 95638 | 95508 | 842 | 837 | 0.59382% |
| `target` | size | ray-MatrixAdd | 55979 | 55975 | 2445 | 2444 | 0.04090% |
| `target` | size | ray-MatrixCompose | 528497 | 528411 | 6536 | 6512 | 0.36720% |
| `target` | size | ray-MatrixDeterminant | 95331 | 95243 | 3162 | 3140 | 0.69576% |
| `target` | size | ray-MatrixFrustum | 126359 | 126299 | 2705 | 2687 | 0.66543% |
| `target` | size | ray-MatrixInvert | 324927 | 324651 | 5755 | 5686 | 1.19896% |
| `target` | size | ray-MatrixLookAt | 483770 | 483684 | 4215 | 4192 | 0.54567% |
| `target` | size | ray-MatrixMultiply | 262232 | 262162 | 5067 | 5049 | 0.35524% |
| `target` | size | ray-MatrixOrtho | 87855 | 87783 | 2237 | 2217 | 0.89405% |
| `target` | size | ray-MatrixPerspective | 311696 | 311664 | 4731 | 4722 | 0.19023% |
| `target` | size | ray-MatrixRotate | 877589 | 877537 | 5498 | 5483 | 0.27283% |
| `target` | size | ray-MatrixRotateXYZ | 1140724 | 1140592 | 4513 | 4477 | 0.79770% |
| `target` | size | ray-MatrixRotateZYX | 1133612 | 1133590 | 4611 | 4605 | 0.13012% |
| `target` | size | ray-MatrixScale | 24030 | 23972 | 719 | 704 | 2.08623% |
| `target` | size | ray-MatrixSubtract | 58307 | 58303 | 2464 | 2463 | 0.04058% |
| `target` | size | ray-MatrixTrace | 10717 | 10701 | 1272 | 1268 | 0.31447% |
| `target` | size | ray-MatrixTranslate | 24090 | 24024 | 737 | 719 | 2.44233% |
| `target` | size | ray-MatrixTranspose | 26897 | 26893 | 1211 | 1210 | 0.08258% |
| `target` | size | ray-QuaternionCubicHermiteSpline | 310666 | 310648 | 4547 | 4542 | 0.10996% |
| `target` | size | ray-QuaternionFromAxisAngle | 502101 | 502031 | 5030 | 5012 | 0.35785% |
| `target` | size | ray-QuaternionFromEuler | 957281 | 957251 | 4191 | 4183 | 0.19089% |
| `target` | size | ray-QuaternionFromVector3ToVector3 | 281210 | 281140 | 3454 | 3425 | 0.83961% |
| `target` | size | ray-QuaternionLerp | 61213 | 61207 | 1822 | 1820 | 0.10977% |
| `target` | size | ray-QuaternionMultiply | 69086 | 69058 | 2375 | 2368 | 0.29474% |
| `target` | size | ray-QuaternionNlerp | 181918 | 181862 | 3251 | 3228 | 0.70747% |
| `target` | size | ray-QuaternionNormalize | 108430 | 108410 | 2580 | 2574 | 0.23256% |
| `target` | size | ray-QuaternionSlerp | 505140 | 505126 | 6733 | 6698 | 0.51983% |
| `target` | size | ray-QuaternionToEuler | 239147 | 239141 | 4956 | 4953 | 0.06053% |
| `target` | size | ray-QuaternionToMatrix | 187690 | 187582 | 2373 | 2343 | 1.26422% |
| `target` | size | ray-Vector2CrossProduct | 23317 | 23309 | 1471 | 1469 | 0.13596% |
| `target` | size | ray-Vector2Rotate | 497242 | 497236 | 3808 | 3806 | 0.05252% |
| `target` | size | ray-Vector3Angle | 359119 | 359095 | 4584 | 4578 | 0.13089% |
| `target` | size | ray-Vector3Barycenter | 250667 | 250621 | 3205 | 3193 | 0.37441% |
| `target` | size | ray-Vector3Clamp | 14163 | 14159 | 1540 | 1539 | 0.06494% |
| `target` | size | ray-Vector3ClampValue | 80764 | 80762 | 2603 | 2602 | 0.03842% |
| `target` | size | ray-Vector3CubicHermite | 378532 | 378526 | 3012 | 3010 | 0.06640% |
| `target` | size | ray-Vector3Distance | 55676 | 55660 | 1912 | 1908 | 0.20921% |
| `target` | size | ray-Vector3DotProduct | 33203 | 33187 | 1555 | 1551 | 0.25723% |
| `target` | size | ray-Vector3Lerp | 49349 | 49343 | 1702 | 1700 | 0.11751% |
| `target` | size | ray-Vector3Max | 10421 | 10417 | 1090 | 1089 | 0.09174% |
| `target` | size | ray-Vector3Min | 9914 | 9910 | 1090 | 1089 | 0.09174% |
| `target` | size | ray-Vector3MoveTowards | 137319 | 137297 | 2829 | 2823 | 0.21209% |
| `target` | size | ray-Vector3Normalize | 94871 | 94857 | 2461 | 2457 | 0.16254% |
| `target` | size | ray-Vector3Perpendicular | 34052 | 34036 | 2049 | 2039 | 0.48804% |
| `target` | size | ray-Vector3Project | 105365 | 105359 | 2247 | 2245 | 0.08901% |
| `target` | size | ray-Vector3Reflect | 99520 | 99514 | 1797 | 1795 | 0.11130% |
| `target` | size | ray-Vector3Refract | 188168 | 188128 | 2528 | 2517 | 0.43513% |
| `target` | size | ray-Vector3Reject | 113833 | 113827 | 2317 | 2315 | 0.08632% |
| `target` | size | ray-Vector3RotateByAxisAngle | 612145 | 612083 | 5597 | 5581 | 0.28587% |
| `target` | size | ray-Vector3RotateByQuaternion | 180477 | 180471 | 3291 | 3289 | 0.06077% |
| `target` | size | ray-Vector3Transform | 74601 | 74525 | 2290 | 2271 | 0.82969% |
| `target` | size | rdwr | 138859 | 138034 | 491 | 477 | 2.85132% |
| `target` | size | refer-shell | 272987 | 269573 | 345 | 334 | 3.18841% |
| `target` | size | rev | 233022 | 233018 | 946 | 945 | 0.10571% |
| `target` | size | rindex | 47217 | 46937 | 348 | 347 | 0.28736% |
| `target` | size | s_cat | 118545 | 117957 | 550 | 543 | 1.27273% |
| `target` | size | s_cmp | 36093 | 36017 | 500 | 495 | 1.00000% |
| `target` | size | s_copy | 98544 | 98488 | 341 | 340 | 0.29326% |
| `target` | size | sh-glob | 137933 | 136509 | 772 | 766 | 0.77720% |
| `target` | size | sinh | 4289469 | 4289379 | 3844 | 3842 | 0.05203% |
| `target` | size | soelim | 149394 | 149390 | 1286 | 1285 | 0.07776% |
| `target` | size | sort-lines | 456175 | 456012 | 1866 | 1858 | 0.42872% |
| `target` | size | sqrt | 2466581 | 2466491 | 3026 | 3018 | 0.26438% |
| `target` | size | strcmp | 68700 | 68540 | 412 | 410 | 0.48544% |
| `target` | size | strcspn | 135687 | 123087 | 388 | 385 | 0.77320% |
| `target` | size | strncmp | 111790 | 111250 | 463 | 458 | 1.07991% |
| `target` | size | strpbrk | 112657 | 100057 | 372 | 369 | 0.80645% |
| `target` | size | strspn | 168687 | 152287 | 397 | 394 | 0.75567% |
| `target` | size | strtok | 26242 | 26182 | 333 | 330 | 0.90090% |
| `target` | size | sum | 347237 | 347221 | 3322 | 3268 | 1.62553% |
| `target` | size | swab | 111367 | 109443 | 312 | 305 | 2.24359% |
| `target` | size | tanh | 5165423 | 5165333 | 3904 | 3902 | 0.05123% |
| `target` | size | timezone | 72917 | 72541 | 2053 | 2049 | 0.19484% |
| `target` | size | tr | 357769 | 357765 | 1557 | 1556 | 0.06423% |
| `target` | size | tsort | 83011 | 82767 | 1528 | 1491 | 2.42147% |
| `target` | size | unexpand | 185693 | 185623 | 1045 | 1000 | 4.30622% |
| `target` | size | uniq | 195761 | 195757 | 2514 | 2507 | 0.27844% |
| `target` | size | uucp | 48550 | 48418 | 659 | 655 | 0.60698% |
| `target` | size | uudecode | 75953 | 75929 | 705 | 703 | 0.28369% |
| `target` | size | uuencode | 485324 | 483456 | 2836 | 2773 | 2.22144% |
| `target` | size | wc | 238952 | 238922 | 3302 | 3294 | 0.24228% |
| `target` | size | what | 71377 | 71293 | 822 | 814 | 0.97324% |
| `target` | size | wump | 152275 | 150867 | 768 | 763 | 0.65104% |
| `target-div` | speed | algo-119 | 23007 | 22895 | 468 | 470 | 0.48681% |
| `target-div` | speed | algo-62 | 89572 | 40185 | 854 | 899 | 55.13665% |
| `target-div` | speed | algo-63 | 19588 | 13911 | 972 | 1002 | 28.98203% |
| `target-div` | speed | algo-8 | 1064379 | 1064351 | 12454 | 12454 | 0.00263% |
| `target-div` | speed | ex-diamond | 323744 | 308173 | 5253 | 5260 | 4.80966% |
| `target-div` | speed | ex-knapsack | 33613508 | 16386383 | 3791 | 3701 | 51.25060% |
| `target-div` | speed | fold | 131779 | 131743 | 979 | 979 | 0.02732% |
| `target-div` | speed | lib-strchr | 50821 | 13722 | 1011 | 623 | 72.99935% |
| `target-div` | speed | lib-strchrnul | 71074 | 14236 | 997 | 609 | 79.97017% |
| `target-div` | speed | lib-strcspn | 22759 | 22759 | 1378 | 990 | 0.00000% |
| `target-div` | speed | lib-strtol | 41209 | 41159 | 3561 | 3564 | 0.12133% |
| `target-div` | speed | od | 654061 | 464504 | 2998 | 2953 | 28.98155% |
| `target-div` | speed | sort-lines | 403488 | 403488 | 1965 | 1963 | 0.00000% |
| `full` | speed | algo-62 | 89572 | 43918 | 854 | 854 | 50.96905% |
| `full` | speed | algo-63 | 19588 | 14955 | 972 | 951 | 23.65224% |
| `full` | speed | ex-diamond | 323744 | 319650 | 5253 | 5184 | 1.26458% |
| `full` | speed | ex-intergalactic-transmission | 686713 | 686013 | 3851 | 3771 | 0.10193% |
| `full` | speed | ex-kindergarten-garden | 121523 | 118800 | 2857 | 2850 | 2.24073% |
| `full` | speed | ex-knapsack | 33613508 | 15803518 | 3791 | 3680 | 52.98462% |
| `full` | speed | ex-roman-numerals | 304858 | 277372 | 1844 | 1827 | 9.01600% |
| `full` | speed | fputs | 60745 | 54585 | 265 | 258 | 10.14075% |
| `full` | speed | lib-strchr | 50821 | 14074 | 1011 | 629 | 72.30672% |
| `full` | speed | lib-strchrnul | 71074 | 14788 | 997 | 615 | 79.19352% |
| `full` | speed | lib-strcspn | 22759 | 22759 | 1378 | 996 | 0.00000% |
| `full` | speed | ls-mode | 187762 | 172402 | 310 | 301 | 8.18057% |
| `full` | size | algo-50 | 56091 | 56061 | 1561 | 1541 | 1.28123% |
| `full` | size | cat | 127970 | 115721 | 989 | 900 | 8.99899% |
| `full` | size | checkeq | 181399 | 179992 | 1681 | 1597 | 4.99703% |
| `full` | size | cmp | 138579 | 138539 | 3514 | 3500 | 0.39841% |
| `full` | size | colcrt | 3049214 | 3049214 | 1472 | 1425 | 3.19293% |
| `full` | size | comm | 73575 | 73536 | 1225 | 1180 | 3.67347% |
| `full` | size | ex-diamond | 336051 | 331957 | 5218 | 5149 | 1.32235% |
| `full` | size | ex-intergalactic-transmission | 728131 | 727701 | 3626 | 3522 | 2.86817% |
| `full` | size | ex-kindergarten-garden | 124096 | 121373 | 2259 | 2252 | 0.30987% |
| `full` | size | ex-roman-numerals | 320059 | 292573 | 1838 | 1821 | 0.92492% |
| `full` | size | expand | 164403 | 164349 | 1191 | 1176 | 1.25945% |
| `full` | size | fold | 136958 | 136958 | 938 | 920 | 1.91898% |
| `full` | size | fortune | 364236 | 362824 | 2321 | 2161 | 6.89358% |
| `full` | size | grep | 744839 | 744839 | 5644 | 5606 | 0.67328% |
| `full` | size | hangman | 355464 | 355444 | 6078 | 6054 | 0.39487% |
| `full` | size | head | 30454 | 30454 | 850 | 807 | 5.05882% |
| `full` | size | ls-mode | 202321 | 186961 | 313 | 304 | 2.87540% |
| `full` | size | od | 5177856 | 5176100 | 2382 | 2275 | 4.49202% |
| `full` | size | rdwr | 138859 | 138034 | 491 | 477 | 2.85132% |
| `full` | size | rev | 233022 | 231615 | 946 | 738 | 21.98732% |
| `full` | size | sort-lines | 456175 | 456175 | 1866 | 1842 | 1.28617% |
| `full` | size | split | 42708 | 42628 | 1070 | 987 | 7.75701% |
| `full` | size | sum | 347237 | 347237 | 3322 | 3273 | 1.47502% |
| `full` | size | tsort | 83011 | 83011 | 1528 | 1505 | 1.50524% |
| `full` | size | unexpand | 185693 | 185639 | 1045 | 1002 | 4.11483% |
| `full` | size | uniq | 195761 | 195760 | 2514 | 2471 | 1.71042% |
| `full` | size | uuencode | 485324 | 485312 | 2836 | 2780 | 1.97461% |
| `full` | size | what | 71377 | 71377 | 822 | 796 | 3.16302% |
| `full-plus` | speed | algo-62 | 89572 | 43918 | 854 | 854 | 50.96905% |
| `full-plus` | speed | algo-63 | 19588 | 14955 | 972 | 951 | 23.65224% |
| `full-plus` | speed | bcd | 544953 | 397516 | 937 | 894 | 27.05499% |
| `full-plus` | speed | ex-diamond | 323744 | 319650 | 5253 | 5184 | 1.26458% |
| `full-plus` | speed | ex-intergalactic-transmission | 686713 | 686013 | 3851 | 3771 | 0.10193% |
| `full-plus` | speed | ex-kindergarten-garden | 121523 | 118800 | 2857 | 2850 | 2.24073% |
| `full-plus` | speed | ex-knapsack | 33613508 | 15803518 | 3791 | 3680 | 52.98462% |
| `full-plus` | speed | ex-roman-numerals | 304858 | 277372 | 1844 | 1827 | 9.01600% |
| `full-plus` | speed | fputs | 60745 | 54585 | 265 | 258 | 10.14075% |
| `full-plus` | speed | lib-strchr | 50821 | 14074 | 1011 | 629 | 72.30672% |
| `full-plus` | speed | lib-strchrnul | 71074 | 14788 | 997 | 615 | 79.19352% |
| `full-plus` | speed | lib-strcspn | 22759 | 22759 | 1378 | 996 | 0.00000% |
| `full-plus` | speed | ls-mode | 187762 | 172402 | 310 | 301 | 8.18057% |
| `full-plus` | speed | od | 654061 | 464504 | 2998 | 2953 | 28.98155% |
| `full-plus` | size | algo-50 | 56091 | 56061 | 1561 | 1541 | 1.28123% |
| `full-plus` | size | awk-fields | 1485513 | 1475954 | 5935 | 5926 | 0.15164% |
| `full-plus` | size | bcd | 549809 | 549809 | 920 | 914 | 0.65217% |
| `full-plus` | size | cat | 127970 | 101748 | 989 | 891 | 9.90900% |
| `full-plus` | size | cb | 138021 | 135989 | 2731 | 2726 | 0.18308% |
| `full-plus` | size | checkeq | 181399 | 174402 | 1681 | 1588 | 5.53242% |
| `full-plus` | size | cmp | 138579 | 119919 | 3514 | 3491 | 0.65452% |
| `full-plus` | size | col | 290273 | 287647 | 2354 | 2348 | 0.25489% |
| `full-plus` | size | colcrt | 3049214 | 3047974 | 1472 | 1419 | 3.60054% |
| `full-plus` | size | colrm | 85151 | 77839 | 690 | 684 | 0.86957% |
| `full-plus` | size | comm | 73575 | 69069 | 1225 | 1171 | 4.40816% |
| `full-plus` | size | ex-diamond | 336051 | 331957 | 5218 | 5149 | 1.32235% |
| `full-plus` | size | ex-intergalactic-transmission | 728131 | 727701 | 3626 | 3522 | 2.86817% |
| `full-plus` | size | ex-kindergarten-garden | 124096 | 121373 | 2259 | 2252 | 0.30987% |
| `full-plus` | size | ex-roman-numerals | 320059 | 292573 | 1838 | 1821 | 0.92492% |
| `full-plus` | size | expand | 164403 | 159083 | 1191 | 1170 | 1.76322% |
| `full-plus` | size | fgets | 117908 | 108790 | 447 | 438 | 2.01342% |
| `full-plus` | size | fgrep | 607805 | 595817 | 4744 | 4737 | 0.14755% |
| `full-plus` | size | fold | 136958 | 123598 | 938 | 917 | 2.23881% |
| `full-plus` | size | fortune | 364236 | 348855 | 2321 | 2152 | 7.28134% |
| `full-plus` | size | gets | 86625 | 80501 | 408 | 402 | 1.47059% |
| `full-plus` | size | grep | 744839 | 722875 | 5644 | 5600 | 0.77959% |
| `full-plus` | size | hangman | 355464 | 353631 | 6078 | 6045 | 0.54294% |
| `full-plus` | size | head | 30454 | 28690 | 850 | 798 | 6.11765% |
| `full-plus` | size | join | 243710 | 237973 | 3924 | 3915 | 0.22936% |
| `full-plus` | size | look | 94269 | 90153 | 1463 | 1454 | 0.61517% |
| `full-plus` | size | ls-mode | 202321 | 186961 | 313 | 304 | 2.87540% |
| `full-plus` | size | number | 103932 | 103121 | 5636 | 5630 | 0.10646% |
| `full-plus` | size | od | 5177856 | 5176100 | 2382 | 2275 | 4.49202% |
| `full-plus` | size | rdwr | 138859 | 128912 | 491 | 468 | 4.68432% |
| `full-plus` | size | rev | 233022 | 209855 | 946 | 729 | 22.93869% |
| `full-plus` | size | soelim | 149394 | 137087 | 1286 | 1277 | 0.69984% |
| `full-plus` | size | sort-lines | 456175 | 431328 | 1866 | 1833 | 1.76849% |
| `full-plus` | size | split | 42708 | 39537 | 1070 | 978 | 8.59813% |
| `full-plus` | size | sum | 347237 | 303721 | 3322 | 3264 | 1.74594% |
| `full-plus` | size | tr | 357769 | 331143 | 1557 | 1556 | 0.06423% |
| `full-plus` | size | tsort | 83011 | 83011 | 1528 | 1505 | 1.50524% |
| `full-plus` | size | unexpand | 185693 | 174757 | 1045 | 993 | 4.97608% |
| `full-plus` | size | uniq | 195761 | 192078 | 2514 | 2465 | 1.94909% |
| `full-plus` | size | uudecode | 75953 | 71543 | 705 | 696 | 1.27660% |
| `full-plus` | size | uuencode | 485324 | 452670 | 2836 | 2771 | 2.29196% |
| `full-plus` | size | wc | 238952 | 205204 | 3302 | 3293 | 0.27256% |
| `full-plus` | size | what | 71377 | 62712 | 822 | 790 | 3.89294% |
| `full-target` | speed | algo-119 | 23007 | 22895 | 468 | 470 | 0.48681% |
| `full-target` | speed | algo-62 | 89572 | 40185 | 854 | 899 | 55.13665% |
| `full-target` | speed | algo-63 | 19588 | 13911 | 972 | 1002 | 28.98203% |
| `full-target` | speed | algo-8 | 1064379 | 1064351 | 12454 | 12454 | 0.00263% |
| `full-target` | speed | bcd | 544953 | 397516 | 937 | 894 | 27.05499% |
| `full-target` | speed | ex-diamond | 323744 | 304079 | 5253 | 5191 | 6.07424% |
| `full-target` | speed | ex-intergalactic-transmission | 686713 | 686013 | 3851 | 3771 | 0.10193% |
| `full-target` | speed | ex-kindergarten-garden | 121523 | 118800 | 2857 | 2850 | 2.24073% |
| `full-target` | speed | ex-knapsack | 33613508 | 16386383 | 3791 | 3701 | 51.25060% |
| `full-target` | speed | ex-roman-numerals | 304858 | 277372 | 1844 | 1827 | 9.01600% |
| `full-target` | speed | fold | 131779 | 131743 | 979 | 979 | 0.02732% |
| `full-target` | speed | fputs | 60745 | 54585 | 265 | 258 | 10.14075% |
| `full-target` | speed | lib-strchr | 50821 | 13722 | 1011 | 623 | 72.99935% |
| `full-target` | speed | lib-strchrnul | 71074 | 14236 | 997 | 609 | 79.97017% |
| `full-target` | speed | lib-strcspn | 22759 | 22759 | 1378 | 990 | 0.00000% |
| `full-target` | speed | lib-strtol | 41209 | 41159 | 3561 | 3564 | 0.12133% |
| `full-target` | speed | ls-mode | 187762 | 172402 | 310 | 301 | 8.18057% |
| `full-target` | speed | od | 654061 | 464504 | 2998 | 2953 | 28.98155% |
| `full-target` | speed | sort-lines | 403488 | 403488 | 1965 | 1963 | 0.00000% |
| `full-target` | size | algo-1 | 26615 | 26547 | 670 | 664 | 0.89552% |
| `full-target` | size | algo-10 | 5457 | 5333 | 358 | 352 | 1.67598% |
| `full-target` | size | algo-1008 | 17097 | 16945 | 639 | 630 | 1.40845% |
| `full-target` | size | algo-101 | 4530 | 4482 | 569 | 554 | 2.63620% |
| `full-target` | size | algo-1019 | 13823 | 13821 | 681 | 680 | 0.14684% |
| `full-target` | size | algo-1026 | 19409 | 19060 | 787 | 756 | 3.93901% |
| `full-target` | size | algo-104 | 6374 | 6298 | 449 | 433 | 3.56347% |
| `full-target` | size | algo-108 | 29853 | 29653 | 587 | 581 | 1.02215% |
| `full-target` | size | algo-1089 | 12322 | 12308 | 556 | 551 | 0.89928% |
| `full-target` | size | algo-109 | 19685 | 19619 | 601 | 596 | 0.83195% |
| `full-target` | size | algo-11 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `full-target` | size | algo-110 | 15938 | 15890 | 583 | 568 | 2.57290% |
| `full-target` | size | algo-112 | 9088 | 9040 | 504 | 489 | 2.97619% |
| `full-target` | size | algo-1147 | 29231 | 29131 | 1136 | 1131 | 0.44014% |
| `full-target` | size | algo-1184 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `full-target` | size | algo-1189 | 6723 | 6523 | 419 | 415 | 0.95465% |
| `full-target` | size | algo-1207 | 8527818 | 8527806 | 1029 | 1025 | 0.38873% |
| `full-target` | size | algo-121 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `full-target` | size | algo-124 | 35851 | 35547 | 659 | 640 | 2.88316% |
| `full-target` | size | algo-125 | 18903 | 18899 | 549 | 548 | 0.18215% |
| `full-target` | size | algo-1283 | 43020 | 42862 | 979 | 968 | 1.12360% |
| `full-target` | size | algo-13 | 9322 | 9316 | 527 | 525 | 0.37951% |
| `full-target` | size | algo-136 | 2102 | 2100 | 259 | 258 | 0.38610% |
| `full-target` | size | algo-141 | 6137 | 6135 | 462 | 461 | 0.21645% |
| `full-target` | size | algo-142 | 6347 | 6345 | 486 | 485 | 0.20576% |
| `full-target` | size | algo-1524 | 21409 | 21377 | 621 | 611 | 1.61031% |
| `full-target` | size | algo-16 | 65924 | 65868 | 1001 | 994 | 0.69930% |
| `full-target` | size | algo-160 | 7170 | 7160 | 516 | 513 | 0.58140% |
| `full-target` | size | algo-1653 | 11181 | 11011 | 395 | 391 | 1.01266% |
| `full-target` | size | algo-1657 | 141302 | 139958 | 1842 | 1838 | 0.21716% |
| `full-target` | size | algo-169 | 2020 | 2002 | 238 | 232 | 2.52101% |
| `full-target` | size | algo-1695 | 994066 | 993840 | 715 | 706 | 1.25874% |
| `full-target` | size | algo-17 | 58686 | 58682 | 1155 | 1154 | 0.08658% |
| `full-target` | size | algo-1704 | 6657 | 6655 | 371 | 370 | 0.26954% |
| `full-target` | size | algo-1752 | 4683 | 4677 | 418 | 416 | 0.47847% |
| `full-target` | size | algo-1769 | 15428 | 15424 | 555 | 554 | 0.18018% |
| `full-target` | size | algo-1833 | 37975 | 37949 | 757 | 749 | 1.05680% |
| `full-target` | size | algo-1838 | 171184 | 170648 | 1938 | 1927 | 0.56760% |
| `full-target` | size | algo-189 | 25723 | 25711 | 388 | 384 | 1.03093% |
| `full-target` | size | algo-190 | 24531 | 24427 | 424 | 418 | 1.41509% |
| `full-target` | size | algo-191 | 18076 | 18006 | 363 | 360 | 0.82645% |
| `full-target` | size | algo-2 | 19603 | 19523 | 842 | 836 | 0.71259% |
| `full-target` | size | algo-2024 | 42028 | 42010 | 490 | 488 | 0.40816% |
| `full-target` | size | algo-203 | 7921 | 7887 | 432 | 429 | 0.69444% |
| `full-target` | size | algo-206 | 8913 | 8863 | 415 | 412 | 0.72289% |
| `full-target` | size | algo-2095 | 9289 | 9247 | 533 | 530 | 0.56285% |
| `full-target` | size | algo-21 | 15087 | 15067 | 634 | 630 | 0.63091% |
| `full-target` | size | algo-2125 | 8355 | 8341 | 537 | 535 | 0.37244% |
| `full-target` | size | algo-2130 | 9665 | 9591 | 600 | 596 | 0.66667% |
| `full-target` | size | algo-215 | 35635 | 35599 | 673 | 663 | 1.48588% |
| `full-target` | size | algo-217 | 34102 | 34082 | 726 | 720 | 0.82645% |
| `full-target` | size | algo-2222 | 15147 | 15123 | 445 | 442 | 0.67416% |
| `full-target` | size | algo-223 | 3987 | 3979 | 609 | 607 | 0.32841% |
| `full-target` | size | algo-2256 | 331042 | 330672 | 868 | 843 | 2.88018% |
| `full-target` | size | algo-226 | 12708 | 12576 | 458 | 440 | 3.93013% |
| `full-target` | size | algo-2270 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `full-target` | size | algo-2279 | 11123 | 11079 | 1218 | 1215 | 0.24631% |
| `full-target` | size | algo-230 | 6041 | 5989 | 485 | 469 | 3.29897% |
| `full-target` | size | algo-234 | 7415 | 7401 | 561 | 559 | 0.35651% |
| `full-target` | size | algo-236 | 23341 | 23299 | 1123 | 1110 | 1.15761% |
| `full-target` | size | algo-24 | 9233 | 9183 | 444 | 441 | 0.67568% |
| `full-target` | size | algo-242 | 19905 | 19797 | 468 | 466 | 0.42735% |
| `full-target` | size | algo-268 | 2050 | 2044 | 247 | 245 | 0.80972% |
| `full-target` | size | algo-27 | 14527 | 14403 | 373 | 367 | 1.60858% |
| `full-target` | size | algo-274 | 32299 | 31867 | 1277 | 1266 | 0.86139% |
| `full-target` | size | algo-278 | 6457 | 6253 | 286 | 281 | 1.74825% |
| `full-target` | size | algo-283 | 11815 | 11797 | 379 | 373 | 1.58311% |
| `full-target` | size | algo-287 | 21720 | 21706 | 700 | 696 | 0.57143% |
| `full-target` | size | algo-32 | 41433 | 41267 | 1131 | 1125 | 0.53050% |
| `full-target` | size | algo-387 | 41638 | 41458 | 557 | 552 | 0.89767% |
| `full-target` | size | algo-389 | 10378 | 10236 | 348 | 342 | 1.72414% |
| `full-target` | size | algo-4 | 54090 | 54082 | 2917 | 2915 | 0.06856% |
| `full-target` | size | algo-404 | 6165 | 6117 | 499 | 484 | 3.00601% |
| `full-target` | size | algo-42 | 19136 | 19090 | 902 | 887 | 1.66297% |
| `full-target` | size | algo-434 | 13765 | 13763 | 352 | 351 | 0.28409% |
| `full-target` | size | algo-442 | 22984 | 22958 | 914 | 907 | 0.76586% |
| `full-target` | size | algo-45 | 20998 | 20990 | 1037 | 1035 | 0.19286% |
| `full-target` | size | algo-461 | 10749 | 10653 | 374 | 372 | 0.53476% |
| `full-target` | size | algo-485 | 2094 | 2054 | 253 | 240 | 5.13834% |
| `full-target` | size | algo-50 | 56091 | 56061 | 1561 | 1541 | 1.28123% |
| `full-target` | size | algo-520 | 4484 | 4478 | 361 | 359 | 0.55402% |
| `full-target` | size | algo-561 | 35334 | 35314 | 719 | 713 | 0.83449% |
| `full-target` | size | algo-567 | 21779 | 21761 | 1050 | 1044 | 0.57143% |
| `full-target` | size | algo-617 | 22230 | 22182 | 782 | 767 | 1.91816% |
| `full-target` | size | algo-647 | 34199 | 33897 | 458 | 452 | 1.31004% |
| `full-target` | size | algo-669 | 9383 | 9243 | 563 | 543 | 3.55240% |
| `full-target` | size | algo-674 | 2180 | 2168 | 277 | 273 | 1.44404% |
| `full-target` | size | algo-69 | 195403 | 194923 | 948 | 940 | 0.84388% |
| `full-target` | size | algo-700 | 4696 | 4632 | 457 | 440 | 3.71991% |
| `full-target` | size | algo-701 | 11177 | 11125 | 624 | 608 | 2.56410% |
| `full-target` | size | algo-75 | 16071 | 15970 | 472 | 462 | 2.11864% |
| `full-target` | size | algo-771 | 28909 | 28905 | 394 | 393 | 0.25381% |
| `full-target` | size | algo-79 | 31887 | 31823 | 1289 | 1287 | 0.15516% |
| `full-target` | size | algo-8 | 4597466 | 4597454 | 4625 | 4621 | 0.08649% |
| `full-target` | size | algo-82 | 7492 | 7474 | 481 | 478 | 0.62370% |
| `full-target` | size | algo-83 | 8436 | 8434 | 445 | 444 | 0.22472% |
| `full-target` | size | algo-876 | 5901 | 5899 | 447 | 446 | 0.22371% |
| `full-target` | size | algo-905 | 18141 | 18129 | 603 | 599 | 0.66335% |
| `full-target` | size | algo-938 | 9936 | 9784 | 562 | 543 | 3.38078% |
| `full-target` | size | algo-94 | 15463 | 15403 | 680 | 662 | 2.64706% |
| `full-target` | size | algo-953 | 12882 | 12880 | 578 | 577 | 0.17301% |
| `full-target` | size | algo-965 | 4289 | 4241 | 508 | 493 | 2.95276% |
| `full-target` | size | algo-979 | 34011 | 33907 | 1025 | 1008 | 1.65854% |
| `full-target` | size | algo-98 | 13328 | 13134 | 623 | 600 | 3.69181% |
| `full-target` | size | algo-997 | 8432 | 8400 | 857 | 851 | 0.70012% |
| `full-target` | size | apply | 42786 | 42698 | 1153 | 1151 | 0.17346% |
| `full-target` | size | asin | 3421099 | 3421069 | 3738 | 3734 | 0.10701% |
| `full-target` | size | atoi | 7981 | 7939 | 410 | 407 | 0.73171% |
| `full-target` | size | atol | 44572 | 44476 | 2332 | 2325 | 0.30017% |
| `full-target` | size | awk-fields | 1485513 | 1475237 | 5935 | 5918 | 0.28644% |
| `full-target` | size | b_char | 94937 | 94829 | 253 | 250 | 1.18577% |
| `full-target` | size | basename | 6365 | 6345 | 369 | 366 | 0.81301% |
| `full-target` | size | bcd | 549809 | 549809 | 920 | 914 | 0.65217% |
| `full-target` | size | c_cos | 4400661 | 4400435 | 4938 | 4930 | 0.16201% |
| `full-target` | size | c_div | 798651 | 798451 | 3042 | 3033 | 0.29586% |
| `full-target` | size | c_exp | 4807928 | 4807832 | 4062 | 4059 | 0.07386% |
| `full-target` | size | c_log | 3674943 | 3674781 | 4468 | 4462 | 0.13429% |
| `full-target` | size | c_sin | 4400575 | 4400349 | 4934 | 4926 | 0.16214% |
| `full-target` | size | c_sqrt | 892801 | 892527 | 3039 | 3022 | 0.55939% |
| `full-target` | size | cabs | 1116391 | 1116387 | 2726 | 2725 | 0.03668% |
| `full-target` | size | cal | 145087 | 140203 | 3079 | 3055 | 0.77947% |
| `full-target` | size | cat | 127970 | 101744 | 989 | 890 | 10.01011% |
| `full-target` | size | cb | 138021 | 135949 | 2731 | 2725 | 0.21970% |
| `full-target` | size | checkeq | 181399 | 174374 | 1681 | 1583 | 5.82986% |
| `full-target` | size | chmod | 44883 | 44877 | 1216 | 1214 | 0.16447% |
| `full-target` | size | cmp | 138579 | 119915 | 3514 | 3484 | 0.85373% |
| `full-target` | size | col | 290273 | 287447 | 2354 | 2343 | 0.46729% |
| `full-target` | size | colcrt | 3049214 | 3047756 | 1472 | 1412 | 4.07609% |
| `full-target` | size | colrm | 85151 | 77839 | 690 | 684 | 0.86957% |
| `full-target` | size | comm | 73575 | 68889 | 1225 | 1167 | 4.73469% |
| `full-target` | size | cribbage | 362204 | 360412 | 1059 | 1046 | 1.22757% |
| `full-target` | size | d_cnjg | 305060 | 304962 | 1323 | 1319 | 0.30234% |
| `full-target` | size | d_nint | 748067 | 748025 | 1889 | 1887 | 0.10588% |
| `full-target` | size | dd | 78633 | 78613 | 2505 | 2504 | 0.03992% |
| `full-target` | size | dsp-abs | 37048 | 36916 | 497 | 494 | 0.60362% |
| `full-target` | size | dsp-absmax | 21624 | 21602 | 761 | 757 | 0.52562% |
| `full-target` | size | dsp-absmin | 20973 | 20959 | 761 | 757 | 0.52562% |
| `full-target` | size | dsp-accumulate | 45188 | 45118 | 1074 | 1071 | 0.27933% |
| `full-target` | size | dsp-add | 70356 | 70224 | 1147 | 1144 | 0.26155% |
| `full-target` | size | dsp-bartlett | 480539 | 480397 | 2197 | 2191 | 0.27310% |
| `full-target` | size | dsp-barycenter | 235953 | 235867 | 2211 | 2205 | 0.27137% |
| `full-target` | size | dsp-biquad_cascade_df1 | 1733748 | 1732264 | 2248 | 2226 | 0.97865% |
| `full-target` | size | dsp-biquad_cascade_df2T | 1958024 | 1957744 | 2033 | 2027 | 0.29513% |
| `full-target` | size | dsp-biquad_cascade_stereo_df2T | 1856053 | 1855225 | 2403 | 2382 | 0.87391% |
| `full-target` | size | dsp-bitonic_sort | 186938 | 184604 | 1254 | 1236 | 1.43541% |
| `full-target` | size | dsp-blackman_harris_92db | 11661373 | 11660941 | 4145 | 4133 | 0.28951% |
| `full-target` | size | dsp-braycurtis_distance | 186190 | 186144 | 1721 | 1716 | 0.29053% |
| `full-target` | size | dsp-bubble_sort | 144337 | 143965 | 829 | 821 | 0.96502% |
| `full-target` | size | dsp-canberra_distance | 275128 | 274912 | 1914 | 1903 | 0.57471% |
| `full-target` | size | dsp-chebyshev_distance | 68732 | 68728 | 1418 | 1417 | 0.07052% |
| `full-target` | size | dsp-cityblock_distance | 98548 | 98506 | 1195 | 1191 | 0.33473% |
| `full-target` | size | dsp-clip | 55446 | 55424 | 713 | 707 | 0.84151% |
| `full-target` | size | dsp-cmplx_conj | 31909 | 31521 | 497 | 484 | 2.61569% |
| `full-target` | size | dsp-cmplx_dot_prod | 348998 | 348980 | 1834 | 1829 | 0.27263% |
| `full-target` | size | dsp-cmplx_mag | 276471 | 276339 | 1822 | 1817 | 0.27442% |
| `full-target` | size | dsp-cmplx_mag_squared | 179298 | 179166 | 1551 | 1546 | 0.32237% |
| `full-target` | size | dsp-cmplx_mult_cmplx | 337126 | 336866 | 1799 | 1790 | 0.50028% |
| `full-target` | size | dsp-cmplx_mult_real | 173541 | 173409 | 1110 | 1105 | 0.45045% |
| `full-target` | size | dsp-conv | 1620451 | 1614715 | 1792 | 1772 | 1.11607% |
| `full-target` | size | dsp-conv_partial | 1053675 | 1049919 | 1896 | 1880 | 0.84388% |
| `full-target` | size | dsp-copy | 32389 | 31937 | 463 | 455 | 1.72786% |
| `full-target` | size | dsp-correlate | 1651295 | 1645559 | 2038 | 2018 | 0.98135% |
| `full-target` | size | dsp-correlation_distance | 878790 | 878516 | 3086 | 3079 | 0.22683% |
| `full-target` | size | dsp-cosine_distance | 578289 | 578259 | 2548 | 2541 | 0.27473% |
| `full-target` | size | dsp-dot_prod | 177093 | 177083 | 1588 | 1585 | 0.18892% |
| `full-target` | size | dsp-entropy | 4119862 | 4119848 | 3050 | 3046 | 0.13115% |
| `full-target` | size | dsp-euclidean_distance | 258103 | 257989 | 1880 | 1873 | 0.37234% |
| `full-target` | size | dsp-fir | 707724 | 707216 | 1897 | 1886 | 0.57986% |
| `full-target` | size | dsp-fir_decimate | 356649 | 356169 | 2220 | 2204 | 0.72072% |
| `full-target` | size | dsp-fir_interpolate | 1410281 | 1408761 | 2014 | 1995 | 0.94340% |
| `full-target` | size | dsp-fir_lattice | 1543444 | 1542794 | 1944 | 1935 | 0.46296% |
| `full-target` | size | dsp-hamming | 3940839 | 3940695 | 3964 | 3957 | 0.17659% |
| `full-target` | size | dsp-hanning | 3919359 | 3919217 | 3969 | 3963 | 0.15117% |
| `full-target` | size | dsp-heap_sort | 288502 | 288490 | 1280 | 1277 | 0.23437% |
| `full-target` | size | dsp-hft90d | 15556722 | 15556164 | 4206 | 4193 | 0.30908% |
| `full-target` | size | dsp-iir_lattice | 2524204 | 2523228 | 2132 | 2113 | 0.89118% |
| `full-target` | size | dsp-insertion_sort | 94542 | 94213 | 799 | 789 | 1.25156% |
| `full-target` | size | dsp-jensenshannon_distance | 7664609 | 7664575 | 4003 | 3994 | 0.22483% |
| `full-target` | size | dsp-kullback_leibler | 3745404 | 3745386 | 3563 | 3558 | 0.14033% |
| `full-target` | size | dsp-mat_add | 25563 | 25519 | 1293 | 1287 | 0.46404% |
| `full-target` | size | dsp-mat_cmplx_mult | 355956 | 355686 | 2169 | 2143 | 1.19871% |
| `full-target` | size | dsp-mat_cmplx_trans | 18077 | 18033 | 646 | 640 | 0.92879% |
| `full-target` | size | dsp-mat_mult | 86809 | 86591 | 1912 | 1891 | 1.09833% |
| `full-target` | size | dsp-mat_scale | 44889 | 44845 | 1180 | 1174 | 0.50847% |
| `full-target` | size | dsp-mat_sub | 25982 | 25938 | 1312 | 1306 | 0.45732% |
| `full-target` | size | dsp-mat_trans | 12033 | 11959 | 689 | 678 | 1.59652% |
| `full-target` | size | dsp-mat_vec_mult | 46292 | 46125 | 2491 | 2429 | 2.48896% |
| `full-target` | size | dsp-max | 18400 | 18374 | 715 | 711 | 0.55944% |
| `full-target` | size | dsp-mean | 56742 | 56736 | 1711 | 1709 | 0.11689% |
| `full-target` | size | dsp-merge_sort | 176943 | 176931 | 1244 | 1241 | 0.24116% |
| `full-target` | size | dsp-min | 17386 | 17376 | 715 | 711 | 0.55944% |
| `full-target` | size | dsp-minkowski_distance | 11226354 | 11226332 | 4771 | 4765 | 0.12576% |
| `full-target` | size | dsp-mse | 255851 | 255777 | 2219 | 2215 | 0.18026% |
| `full-target` | size | dsp-mult | 164827 | 164695 | 1048 | 1045 | 0.28626% |
| `full-target` | size | dsp-negate | 32629 | 32241 | 467 | 460 | 1.49893% |
| `full-target` | size | dsp-nuttall3 | 7735585 | 7735315 | 4056 | 4048 | 0.19724% |
| `full-target` | size | dsp-offset | 68433 | 68301 | 1076 | 1073 | 0.27881% |
| `full-target` | size | dsp-power | 186719 | 186713 | 1505 | 1503 | 0.13289% |
| `full-target` | size | dsp-quaternion2rotation | 771253 | 770819 | 2450 | 2421 | 1.18367% |
| `full-target` | size | dsp-quaternion_conjugate | 31029 | 30835 | 595 | 580 | 2.52101% |
| `full-target` | size | dsp-quaternion_inverse | 323120 | 322910 | 2211 | 2194 | 0.76888% |
| `full-target` | size | dsp-quaternion_norm | 232806 | 232676 | 1953 | 1942 | 0.56324% |
| `full-target` | size | dsp-quaternion_normalize | 371870 | 371660 | 2472 | 2455 | 0.68770% |
| `full-target` | size | dsp-quaternion_product | 682432 | 682150 | 2325 | 2303 | 0.94624% |
| `full-target` | size | dsp-quick_sort | 165125 | 165113 | 1201 | 1198 | 0.24979% |
| `full-target` | size | dsp-rms | 213060 | 213054 | 2350 | 2348 | 0.08511% |
| `full-target` | size | dsp-scale | 172674 | 172542 | 977 | 974 | 0.30706% |
| `full-target` | size | dsp-selection_sort | 161878 | 161868 | 888 | 885 | 0.33784% |
| `full-target` | size | dsp-std | 326378 | 326370 | 2646 | 2644 | 0.07559% |
| `full-target` | size | dsp-sub | 73215 | 73083 | 1166 | 1163 | 0.25729% |
| `full-target` | size | dsp-var | 313591 | 313583 | 2319 | 2317 | 0.08624% |
| `full-target` | size | dsp-vexp | 1406844 | 1406712 | 3341 | 3338 | 0.08979% |
| `full-target` | size | dsp-vlog | 2063257 | 2063125 | 3236 | 3233 | 0.09271% |
| `full-target` | size | dsp-weighted_average | 225304 | 225286 | 1985 | 1980 | 0.25189% |
| `full-target` | size | dsp-welch | 469413 | 469271 | 2075 | 2069 | 0.28916% |
| `full-target` | size | echo | 8276 | 8272 | 354 | 353 | 0.28249% |
| `full-target` | size | ex-all-your-base | 14299013 | 14298787 | 6332 | 6311 | 0.33165% |
| `full-target` | size | ex-allergies | 71199 | 71007 | 3177 | 3163 | 0.44067% |
| `full-target` | size | ex-atbash-cipher | 625960 | 624640 | 1993 | 1977 | 0.80281% |
| `full-target` | size | ex-binary | 24130 | 24040 | 927 | 925 | 0.21575% |
| `full-target` | size | ex-binary-search | 22660 | 22332 | 1318 | 1288 | 2.27618% |
| `full-target` | size | ex-bob | 208487 | 202015 | 2201 | 2197 | 0.18174% |
| `full-target` | size | ex-crypto-square | 338211 | 338187 | 4676 | 4675 | 0.02139% |
| `full-target` | size | ex-diamond | 336051 | 331922 | 5218 | 5139 | 1.51399% |
| `full-target` | size | ex-dnd-character | 406127 | 406099 | 3357 | 3356 | 0.02979% |
| `full-target` | size | ex-etl | 179456 | 177592 | 4566 | 4556 | 0.21901% |
| `full-target` | size | ex-grains | 557453 | 556429 | 1382 | 1379 | 0.21708% |
| `full-target` | size | ex-hamming | 19751 | 19709 | 791 | 779 | 1.51707% |
| `full-target` | size | ex-intergalactic-transmission | 728131 | 727653 | 3626 | 3510 | 3.19912% |
| `full-target` | size | ex-isogram | 116029 | 115703 | 1343 | 1340 | 0.22338% |
| `full-target` | size | ex-kindergarten-garden | 124096 | 120489 | 2259 | 2229 | 1.32802% |
| `full-target` | size | ex-knapsack | 34149500 | 34149448 | 3482 | 3468 | 0.40207% |
| `full-target` | size | ex-largest-series-product | 8024733 | 8023393 | 2234 | 2230 | 0.17905% |
| `full-target` | size | ex-leap | 17219 | 17075 | 904 | 898 | 0.66372% |
| `full-target` | size | ex-linked-list | 147166 | 146124 | 3094 | 3080 | 0.45249% |
| `full-target` | size | ex-list-ops | 496592 | 495574 | 5136 | 5098 | 0.73988% |
| `full-target` | size | ex-meetup | 15661178 | 15659398 | 8165 | 8154 | 0.13472% |
| `full-target` | size | ex-minesweeper | 338304 | 337378 | 4755 | 4701 | 1.13565% |
| `full-target` | size | ex-nucleotide-count | 250273 | 249579 | 2650 | 2646 | 0.15094% |
| `full-target` | size | ex-pangram | 223005 | 219741 | 1440 | 1436 | 0.27778% |
| `full-target` | size | ex-pascals-triangle | 307901 | 307901 | 4052 | 4051 | 0.02468% |
| `full-target` | size | ex-phone-number | 312418 | 309854 | 2522 | 2516 | 0.23791% |
| `full-target` | size | ex-prime-factors | 549829685 | 549752279 | 3133 | 3111 | 0.70220% |
| `full-target` | size | ex-protein-translation | 496079 | 492793 | 7782 | 7778 | 0.05140% |
| `full-target` | size | ex-queen-attack | 18959 | 18849 | 1225 | 1219 | 0.48980% |
| `full-target` | size | ex-rail-fence-cipher | 106827 | 106809 | 1883 | 1881 | 0.10621% |
| `full-target` | size | ex-raindrops | 94850 | 94562 | 2584 | 2563 | 0.81269% |
| `full-target` | size | ex-react | 358371 | 357907 | 4042 | 4020 | 0.54429% |
| `full-target` | size | ex-reverse-string | 20526 | 20498 | 912 | 904 | 0.87719% |
| `full-target` | size | ex-rna-transcription | 22055 | 22029 | 1032 | 1025 | 0.67829% |
| `full-target` | size | ex-robot-simulator | 75006 | 74906 | 2503 | 2500 | 0.11986% |
| `full-target` | size | ex-roman-numerals | 320059 | 292465 | 1838 | 1794 | 2.39391% |
| `full-target` | size | ex-rotational-cipher | 100834 | 100118 | 1465 | 1449 | 1.09215% |
| `full-target` | size | ex-say | 17192731 | 17190231 | 12438 | 12416 | 0.17688% |
| `full-target` | size | ex-series | 183117 | 182939 | 3302 | 3286 | 0.48455% |
| `full-target` | size | ex-sieve | 1431406 | 1409528 | 3360 | 3341 | 0.56548% |
| `full-target` | size | ex-spiral-matrix | 155089 | 154369 | 3316 | 3304 | 0.36188% |
| `full-target` | size | ex-square-root | 16348 | 16336 | 581 | 580 | 0.17212% |
| `full-target` | size | ex-sublist | 61467 | 61377 | 1808 | 1791 | 0.94027% |
| `full-target` | size | ex-variable-length-quantity | 104105 | 103827 | 3316 | 3289 | 0.81423% |
| `full-target` | size | ex-wordy | 593386 | 593354 | 4435 | 4427 | 0.18038% |
| `full-target` | size | ex-yacht | 145676 | 145614 | 4568 | 4565 | 0.06567% |
| `full-target` | size | ex-zebra-puzzle | 411564169 | 409465241 | 1925 | 1913 | 0.62338% |
| `full-target` | size | expand | 164403 | 159079 | 1191 | 1169 | 1.84719% |
| `full-target` | size | factor | 128657 | 128174 | 1055 | 1054 | 0.09479% |
| `full-target` | size | fgets | 117908 | 108790 | 447 | 438 | 2.01342% |
| `full-target` | size | fgrep | 607805 | 592033 | 4744 | 4715 | 0.61130% |
| `full-target` | size | fold | 136958 | 123586 | 938 | 915 | 2.45203% |
| `full-target` | size | fortune | 364236 | 348821 | 2321 | 2151 | 7.32443% |
| `full-target` | size | fputs | 61082 | 61062 | 227 | 226 | 0.44053% |
| `full-target` | size | getenv | 9755 | 9599 | 366 | 361 | 1.36612% |
| `full-target` | size | gets | 86625 | 80501 | 408 | 402 | 1.47059% |
| `full-target` | size | grep | 744839 | 720653 | 5644 | 5576 | 1.20482% |
| `full-target` | size | hangman | 355464 | 353565 | 6078 | 6035 | 0.70747% |
| `full-target` | size | head | 30454 | 28662 | 850 | 796 | 6.35294% |
| `full-target` | size | hypot | 1107171 | 1107171 | 2535 | 2534 | 0.03945% |
| `full-target` | size | i_dim | 295485 | 295463 | 2226 | 2225 | 0.04492% |
| `full-target` | size | i_indx | 104049 | 100031 | 529 | 515 | 2.64650% |
| `full-target` | size | inet_addr | 124604 | 124186 | 1139 | 1109 | 2.63389% |
| `full-target` | size | inet_lnaof | 15086 | 15048 | 355 | 351 | 1.12676% |
| `full-target` | size | inet_netof | 14526 | 14476 | 363 | 356 | 1.92837% |
| `full-target` | size | inet_network | 129908 | 129770 | 962 | 954 | 0.83160% |
| `full-target` | size | j0 | 4395617 | 4395527 | 5200 | 5196 | 0.07692% |
| `full-target` | size | j1 | 4056034 | 4055884 | 5306 | 5301 | 0.09423% |
| `full-target` | size | join | 243710 | 237557 | 3924 | 3907 | 0.43323% |
| `full-target` | size | l3 | 31833 | 31829 | 229 | 228 | 0.43668% |
| `full-target` | size | lib-atof | 177187 | 177179 | 6945 | 6943 | 0.02880% |
| `full-target` | size | lib-atoi | 18906 | 18900 | 2167 | 2165 | 0.09229% |
| `full-target` | size | lib-atol | 30372 | 30320 | 2280 | 2273 | 0.30702% |
| `full-target` | size | lib-bsearch | 4960 | 4928 | 621 | 617 | 0.64412% |
| `full-target` | size | lib-heapsort | 147943 | 147741 | 1492 | 1488 | 0.26810% |
| `full-target` | size | lib-memcmp | 10783 | 10779 | 507 | 506 | 0.19724% |
| `full-target` | size | lib-memmem | 12843 | 12835 | 502 | 500 | 0.39841% |
| `full-target` | size | lib-memset | 15395 | 15644 | 625 | 615 | 1.60000% |
| `full-target` | size | lib-strcat | 23364 | 23360 | 330 | 329 | 0.30303% |
| `full-target` | size | lib-strcmp | 7414 | 7394 | 463 | 458 | 1.07991% |
| `full-target` | size | lib-strcpy | 14958 | 14954 | 316 | 315 | 0.31646% |
| `full-target` | size | lib-strcspn | 27851 | 27839 | 1007 | 1004 | 0.29791% |
| `full-target` | size | lib-strncat | 17534 | 17530 | 404 | 403 | 0.24752% |
| `full-target` | size | lib-strncmp | 10202 | 10198 | 516 | 511 | 0.96899% |
| `full-target` | size | lib-strncpy | 14160 | 14156 | 433 | 432 | 0.23095% |
| `full-target` | size | lib-strndup | 14468 | 14452 | 488 | 484 | 0.81967% |
| `full-target` | size | lib-strnstr | 14024 | 14020 | 469 | 468 | 0.21322% |
| `full-target` | size | lib-strspn | 35596 | 35584 | 593 | 588 | 0.84317% |
| `full-target` | size | lib-strstr | 12382 | 12334 | 343 | 340 | 0.87464% |
| `full-target` | size | lib-strtok | 40025 | 39905 | 482 | 476 | 1.24481% |
| `full-target` | size | lib-strtol | 98845 | 98823 | 3038 | 3023 | 0.49375% |
| `full-target` | size | lib-strtoul | 86972 | 86932 | 2965 | 2948 | 0.57336% |
| `full-target` | size | log | 2257183 | 2256943 | 3090 | 3085 | 0.16181% |
| `full-target` | size | look | 94269 | 90093 | 1463 | 1451 | 0.82023% |
| `full-target` | size | ls-mode | 202321 | 181201 | 313 | 299 | 4.47284% |
| `full-target` | size | make-suffix | 18686 | 18630 | 388 | 386 | 0.51546% |
| `full-target` | size | memcmp | 104030 | 103870 | 442 | 440 | 0.45249% |
| `full-target` | size | mktemp | 13138 | 12994 | 337 | 331 | 1.78042% |
| `full-target` | size | number | 103932 | 103057 | 5636 | 5626 | 0.17743% |
| `full-target` | size | od | 5177856 | 5175610 | 2382 | 2259 | 5.16373% |
| `full-target` | size | pow | 6052996 | 6052996 | 3423 | 3418 | 0.14607% |
| `full-target` | size | pow_di | 1522048 | 1521941 | 1730 | 1727 | 0.17341% |
| `full-target` | size | pow_ii | 761665 | 761027 | 2356 | 2349 | 0.29711% |
| `full-target` | size | pow_zi | 1181396 | 1181114 | 2104 | 2095 | 0.42776% |
| `full-target` | size | printenv | 5485 | 5469 | 415 | 411 | 0.96386% |
| `full-target` | size | qsort | 143461 | 141845 | 844 | 840 | 0.47393% |
| `full-target` | size | quiz | 95638 | 95508 | 842 | 837 | 0.59382% |
| `full-target` | size | ray-MatrixAdd | 55979 | 55975 | 2445 | 2444 | 0.04090% |
| `full-target` | size | ray-MatrixCompose | 528497 | 528411 | 6536 | 6512 | 0.36720% |
| `full-target` | size | ray-MatrixDeterminant | 95331 | 95243 | 3162 | 3140 | 0.69576% |
| `full-target` | size | ray-MatrixFrustum | 126359 | 126299 | 2705 | 2687 | 0.66543% |
| `full-target` | size | ray-MatrixInvert | 324927 | 324651 | 5755 | 5686 | 1.19896% |
| `full-target` | size | ray-MatrixLookAt | 483770 | 483684 | 4215 | 4192 | 0.54567% |
| `full-target` | size | ray-MatrixMultiply | 262232 | 262162 | 5067 | 5049 | 0.35524% |
| `full-target` | size | ray-MatrixOrtho | 87855 | 87783 | 2237 | 2217 | 0.89405% |
| `full-target` | size | ray-MatrixPerspective | 311696 | 311664 | 4731 | 4722 | 0.19023% |
| `full-target` | size | ray-MatrixRotate | 877589 | 877537 | 5498 | 5483 | 0.27283% |
| `full-target` | size | ray-MatrixRotateXYZ | 1140724 | 1140592 | 4513 | 4477 | 0.79770% |
| `full-target` | size | ray-MatrixRotateZYX | 1133612 | 1133590 | 4611 | 4605 | 0.13012% |
| `full-target` | size | ray-MatrixScale | 24030 | 23972 | 719 | 704 | 2.08623% |
| `full-target` | size | ray-MatrixSubtract | 58307 | 58303 | 2464 | 2463 | 0.04058% |
| `full-target` | size | ray-MatrixTrace | 10717 | 10701 | 1272 | 1268 | 0.31447% |
| `full-target` | size | ray-MatrixTranslate | 24090 | 24024 | 737 | 719 | 2.44233% |
| `full-target` | size | ray-MatrixTranspose | 26897 | 26893 | 1211 | 1210 | 0.08258% |
| `full-target` | size | ray-QuaternionCubicHermiteSpline | 310666 | 310648 | 4547 | 4542 | 0.10996% |
| `full-target` | size | ray-QuaternionFromAxisAngle | 502101 | 502031 | 5030 | 5012 | 0.35785% |
| `full-target` | size | ray-QuaternionFromEuler | 957281 | 957251 | 4191 | 4183 | 0.19089% |
| `full-target` | size | ray-QuaternionFromVector3ToVector3 | 281210 | 281140 | 3454 | 3425 | 0.83961% |
| `full-target` | size | ray-QuaternionLerp | 61213 | 61207 | 1822 | 1820 | 0.10977% |
| `full-target` | size | ray-QuaternionMultiply | 69086 | 69058 | 2375 | 2368 | 0.29474% |
| `full-target` | size | ray-QuaternionNlerp | 181918 | 181862 | 3251 | 3228 | 0.70747% |
| `full-target` | size | ray-QuaternionNormalize | 108430 | 108410 | 2580 | 2574 | 0.23256% |
| `full-target` | size | ray-QuaternionSlerp | 505140 | 505126 | 6733 | 6698 | 0.51983% |
| `full-target` | size | ray-QuaternionToEuler | 239147 | 239141 | 4956 | 4953 | 0.06053% |
| `full-target` | size | ray-QuaternionToMatrix | 187690 | 187582 | 2373 | 2343 | 1.26422% |
| `full-target` | size | ray-Vector2CrossProduct | 23317 | 23309 | 1471 | 1469 | 0.13596% |
| `full-target` | size | ray-Vector2Rotate | 497242 | 497236 | 3808 | 3806 | 0.05252% |
| `full-target` | size | ray-Vector3Angle | 359119 | 359095 | 4584 | 4578 | 0.13089% |
| `full-target` | size | ray-Vector3Barycenter | 250667 | 250621 | 3205 | 3193 | 0.37441% |
| `full-target` | size | ray-Vector3Clamp | 14163 | 14159 | 1540 | 1539 | 0.06494% |
| `full-target` | size | ray-Vector3ClampValue | 80764 | 80762 | 2603 | 2602 | 0.03842% |
| `full-target` | size | ray-Vector3CubicHermite | 378532 | 378526 | 3012 | 3010 | 0.06640% |
| `full-target` | size | ray-Vector3Distance | 55676 | 55660 | 1912 | 1908 | 0.20921% |
| `full-target` | size | ray-Vector3DotProduct | 33203 | 33187 | 1555 | 1551 | 0.25723% |
| `full-target` | size | ray-Vector3Lerp | 49349 | 49343 | 1702 | 1700 | 0.11751% |
| `full-target` | size | ray-Vector3Max | 10421 | 10417 | 1090 | 1089 | 0.09174% |
| `full-target` | size | ray-Vector3Min | 9914 | 9910 | 1090 | 1089 | 0.09174% |
| `full-target` | size | ray-Vector3MoveTowards | 137319 | 137297 | 2829 | 2823 | 0.21209% |
| `full-target` | size | ray-Vector3Normalize | 94871 | 94857 | 2461 | 2457 | 0.16254% |
| `full-target` | size | ray-Vector3Perpendicular | 34052 | 34036 | 2049 | 2039 | 0.48804% |
| `full-target` | size | ray-Vector3Project | 105365 | 105359 | 2247 | 2245 | 0.08901% |
| `full-target` | size | ray-Vector3Reflect | 99520 | 99514 | 1797 | 1795 | 0.11130% |
| `full-target` | size | ray-Vector3Refract | 188168 | 188128 | 2528 | 2517 | 0.43513% |
| `full-target` | size | ray-Vector3Reject | 113833 | 113827 | 2317 | 2315 | 0.08632% |
| `full-target` | size | ray-Vector3RotateByAxisAngle | 612145 | 612083 | 5597 | 5581 | 0.28587% |
| `full-target` | size | ray-Vector3RotateByQuaternion | 180477 | 180471 | 3291 | 3289 | 0.06077% |
| `full-target` | size | ray-Vector3Transform | 74601 | 74525 | 2290 | 2271 | 0.82969% |
| `full-target` | size | rdwr | 138859 | 128912 | 491 | 468 | 4.68432% |
| `full-target` | size | refer-shell | 272987 | 269573 | 345 | 334 | 3.18841% |
| `full-target` | size | rev | 233022 | 209851 | 946 | 728 | 23.04440% |
| `full-target` | size | rindex | 47217 | 46937 | 348 | 347 | 0.28736% |
| `full-target` | size | s_cat | 118545 | 117957 | 550 | 543 | 1.27273% |
| `full-target` | size | s_cmp | 36093 | 36017 | 500 | 495 | 1.00000% |
| `full-target` | size | s_copy | 98544 | 98488 | 341 | 340 | 0.29326% |
| `full-target` | size | sh-glob | 137933 | 136509 | 772 | 766 | 0.77720% |
| `full-target` | size | sinh | 4289469 | 4289379 | 3844 | 3842 | 0.05203% |
| `full-target` | size | soelim | 149394 | 137083 | 1286 | 1276 | 0.77760% |
| `full-target` | size | sort-lines | 456175 | 431165 | 1866 | 1825 | 2.19721% |
| `full-target` | size | split | 42708 | 39537 | 1070 | 978 | 8.59813% |
| `full-target` | size | sqrt | 2466581 | 2466491 | 3026 | 3018 | 0.26438% |
| `full-target` | size | strcmp | 68700 | 68540 | 412 | 410 | 0.48544% |
| `full-target` | size | strcspn | 135687 | 123087 | 388 | 385 | 0.77320% |
| `full-target` | size | strncmp | 111790 | 111250 | 463 | 458 | 1.07991% |
| `full-target` | size | strpbrk | 112657 | 100057 | 372 | 369 | 0.80645% |
| `full-target` | size | strspn | 168687 | 152287 | 397 | 394 | 0.75567% |
| `full-target` | size | strtok | 26242 | 26182 | 333 | 330 | 0.90090% |
| `full-target` | size | sum | 347237 | 303705 | 3322 | 3259 | 1.89645% |
| `full-target` | size | swab | 111367 | 109443 | 312 | 305 | 2.24359% |
| `full-target` | size | tanh | 5165423 | 5165333 | 3904 | 3902 | 0.05123% |
| `full-target` | size | timezone | 72917 | 72541 | 2053 | 2049 | 0.19484% |
| `full-target` | size | tr | 357769 | 331139 | 1557 | 1555 | 0.12845% |
| `full-target` | size | tsort | 83011 | 82767 | 1528 | 1491 | 2.42147% |
| `full-target` | size | unexpand | 185693 | 174741 | 1045 | 991 | 5.16746% |
| `full-target` | size | uniq | 195761 | 192074 | 2514 | 2458 | 2.22753% |
| `full-target` | size | uucp | 48550 | 48418 | 659 | 655 | 0.60698% |
| `full-target` | size | uudecode | 75953 | 71519 | 705 | 694 | 1.56028% |
| `full-target` | size | uuencode | 485324 | 450814 | 2836 | 2764 | 2.53879% |
| `full-target` | size | wc | 238952 | 205174 | 3302 | 3285 | 0.51484% |
| `full-target` | size | what | 71377 | 62628 | 822 | 782 | 4.86618% |
| `full-target` | size | wump | 152275 | 150867 | 768 | 763 | 0.65104% |
| `index` | size | ex-diamond | 336051 | 331957 | 5218 | 5149 | 1.32235% |
| `index` | size | ex-intergalactic-transmission | 728131 | 727701 | 3626 | 3522 | 2.86817% |
| `index` | size | ex-kindergarten-garden | 124096 | 121373 | 2259 | 2252 | 0.30987% |
| `index` | size | ex-roman-numerals | 320059 | 292573 | 1838 | 1821 | 0.92492% |
| `index` | size | ls-mode | 202321 | 186961 | 313 | 304 | 2.87540% |
| `index-plus` | size | awk-fields | 1485513 | 1475954 | 5935 | 5926 | 0.15164% |
| `index-plus` | size | bcd | 549809 | 549809 | 920 | 914 | 0.65217% |
| `index-plus` | size | cat | 127970 | 113997 | 989 | 980 | 0.91001% |
| `index-plus` | size | cb | 138021 | 135989 | 2731 | 2726 | 0.18308% |
| `index-plus` | size | checkeq | 181399 | 175809 | 1681 | 1672 | 0.53540% |
| `index-plus` | size | cmp | 138579 | 119959 | 3514 | 3505 | 0.25612% |
| `index-plus` | size | col | 290273 | 287647 | 2354 | 2348 | 0.25489% |
| `index-plus` | size | colcrt | 3049214 | 3047974 | 1472 | 1466 | 0.40761% |
| `index-plus` | size | colrm | 85151 | 77839 | 690 | 684 | 0.86957% |
| `index-plus` | size | comm | 73575 | 69108 | 1225 | 1216 | 0.73469% |
| `index-plus` | size | ex-diamond | 336051 | 331957 | 5218 | 5149 | 1.32235% |
| `index-plus` | size | ex-intergalactic-transmission | 728131 | 727701 | 3626 | 3522 | 2.86817% |
| `index-plus` | size | ex-kindergarten-garden | 124096 | 121373 | 2259 | 2252 | 0.30987% |
| `index-plus` | size | ex-roman-numerals | 320059 | 292573 | 1838 | 1821 | 0.92492% |
| `index-plus` | size | expand | 164403 | 159137 | 1191 | 1185 | 0.50378% |
| `index-plus` | size | fgets | 117908 | 108790 | 447 | 438 | 2.01342% |
| `index-plus` | size | fgrep | 607805 | 595817 | 4744 | 4737 | 0.14755% |
| `index-plus` | size | fold | 136958 | 123598 | 938 | 935 | 0.31983% |
| `index-plus` | size | fortune | 364236 | 350267 | 2321 | 2312 | 0.38776% |
| `index-plus` | size | gets | 86625 | 80501 | 408 | 402 | 1.47059% |
| `index-plus` | size | grep | 744839 | 722875 | 5644 | 5638 | 0.10631% |
| `index-plus` | size | hangman | 355464 | 353651 | 6078 | 6069 | 0.14808% |
| `index-plus` | size | head | 30454 | 28690 | 850 | 841 | 1.05882% |
| `index-plus` | size | join | 243710 | 237973 | 3924 | 3915 | 0.22936% |
| `index-plus` | size | look | 94269 | 90153 | 1463 | 1454 | 0.61517% |
| `index-plus` | size | ls-mode | 202321 | 186961 | 313 | 304 | 2.87540% |
| `index-plus` | size | number | 103932 | 103121 | 5636 | 5630 | 0.10646% |
| `index-plus` | size | rdwr | 138859 | 129737 | 491 | 482 | 1.83299% |
| `index-plus` | size | rev | 233022 | 211262 | 946 | 937 | 0.95137% |
| `index-plus` | size | soelim | 149394 | 137087 | 1286 | 1277 | 0.69984% |
| `index-plus` | size | sort-lines | 456175 | 431328 | 1866 | 1857 | 0.48232% |
| `index-plus` | size | split | 42708 | 39617 | 1070 | 1061 | 0.84112% |
| `index-plus` | size | sum | 347237 | 303721 | 3322 | 3313 | 0.27092% |
| `index-plus` | size | tr | 357769 | 331143 | 1557 | 1556 | 0.06423% |
| `index-plus` | size | unexpand | 185693 | 174811 | 1045 | 1036 | 0.86124% |
| `index-plus` | size | uniq | 195761 | 192079 | 2514 | 2508 | 0.23866% |
| `index-plus` | size | uudecode | 75953 | 71543 | 705 | 696 | 1.27660% |
| `index-plus` | size | uuencode | 485324 | 452682 | 2836 | 2827 | 0.31735% |
| `index-plus` | size | wc | 238952 | 205204 | 3302 | 3293 | 0.27256% |
| `index-plus` | size | what | 71377 | 62712 | 822 | 816 | 0.72993% |
