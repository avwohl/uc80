# Individual optimization results

[Decisions](optimization_next.md) · [Measurements](../bench/results/runtime_trials.csv.gz)

Each trial changes one decision. The three speed experiments keep call evaluation enabled. Positive savings are improvements. Wins and the 1% rule use speed cycles or size image bytes. The sensitivity column replaces the two biggest wins with ties. Only the full result determines whether the threshold is met.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | Without top two gains | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| call-eval | speed | 500 | 20 | 0 | 3.89964% | 1.74182% | 3.05020% | Yes |
| call-eval | size | 500 | 20 | 0 | 4.03630% | 1.61634% | 1.27782% | Yes |
| reload | speed | 500 | 104 | 3 | 0.10550% | 0.09645% | 0.08590% | No |
| split | speed | 500 | 24 | 1 | 0.01524% | 0.01675% | 0.00541% | No |
| bounds | speed | 500 | 0 | 0 | 0.00000% | 0.00000% | 0.00000% | No |

## Results by source family

| Trial | Preset | Family | Programs | Family saving | Rest of suite |
| --- | --- | --- | ---: | ---: | ---: |
| call-eval | speed | unix | 138 | 0.00000% | 5.34588% |
| call-eval | speed | ray | 63 | 0.00000% | 4.44915% |
| call-eval | speed | dsp | 82 | 0.00000% | 4.64661% |
| call-eval | speed | algo | 136 | 13.60493% | 0.00000% |
| call-eval | speed | ex | 52 | 0.00000% | 4.34231% |
| call-eval | speed | lib | 29 | 0.00000% | 4.13472% |
| call-eval | size | unix | 138 | 0.00000% | 2.22561% |
| call-eval | size | ray | 63 | 0.00000% | 1.84719% |
| call-eval | size | dsp | 82 | 0.00000% | 1.93034% |
| call-eval | size | algo | 136 | 5.81503% | 0.00000% |
| call-eval | size | ex | 52 | 0.00000% | 1.80225% |
| call-eval | size | lib | 29 | 0.00000% | 1.71500% |
| reload | speed | unix | 138 | 0.11195% | 0.10305% |
| reload | speed | ray | 63 | 0.00000% | 0.12070% |
| reload | speed | dsp | 82 | 0.01724% | 0.12281% |
| reload | speed | algo | 136 | 0.14167% | 0.09199% |
| reload | speed | ex | 52 | 0.24753% | 0.08901% |
| reload | speed | lib | 29 | 0.12887% | 0.10406% |
| split | speed | unix | 138 | 0.00608% | 0.01873% |
| split | speed | ray | 63 | 0.00000% | 0.01744% |
| split | speed | dsp | 82 | 0.00653% | 0.01695% |
| split | speed | algo | 136 | 0.04239% | 0.00509% |
| split | speed | ex | 52 | 0.00922% | 0.01594% |
| split | speed | lib | 29 | 0.00000% | 0.01618% |
| bounds | speed | unix | 138 | 0.00000% | 0.00000% |
| bounds | speed | ray | 63 | 0.00000% | 0.00000% |
| bounds | speed | dsp | 82 | 0.00000% | 0.00000% |
| bounds | speed | algo | 136 | 0.00000% | 0.00000% |
| bounds | speed | ex | 52 | 0.00000% | 0.00000% |
| bounds | speed | lib | 29 | 0.00000% | 0.00000% |

## All changed executables

V7 `exp` produced the known mismatch throughout and has no score. Every other omitted pair had identical executable hashes.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `call-eval` | speed | algo-11 | 14265 | 2342 | 700 | 361 | 83.58219% |
| `call-eval` | speed | algo-1137 | 4125 | 1978 | 364 | 277 | 52.04848% |
| `call-eval` | speed | algo-1184 | 7449 | 2342 | 580 | 361 | 68.55954% |
| `call-eval` | speed | algo-121 | 9001 | 2342 | 523 | 361 | 73.98067% |
| `call-eval` | speed | algo-136 | 4775 | 2264 | 421 | 343 | 52.58639% |
| `call-eval` | speed | algo-153 | 3706 | 2186 | 454 | 325 | 41.01457% |
| `call-eval` | speed | algo-169 | 4471 | 2182 | 454 | 322 | 51.19660% |
| `call-eval` | speed | algo-201 | 2405 | 1978 | 318 | 277 | 17.75468% |
| `call-eval` | speed | algo-2270 | 13954 | 2342 | 621 | 361 | 83.21628% |
| `call-eval` | speed | algo-268 | 4663 | 2212 | 426 | 331 | 52.56273% |
| `call-eval` | speed | algo-29 | 26454 | 1978 | 894 | 277 | 92.52287% |
| `call-eval` | speed | algo-35 | 3876 | 2290 | 499 | 349 | 40.91847% |
| `call-eval` | speed | algo-476 | 6686 | 1978 | 465 | 277 | 70.41579% |
| `call-eval` | speed | algo-485 | 5926 | 2256 | 445 | 337 | 61.93048% |
| `call-eval` | speed | algo-53 | 6467 | 2238 | 502 | 337 | 65.39354% |
| `call-eval` | speed | algo-540 | 3367 | 2214 | 512 | 328 | 34.24413% |
| `call-eval` | speed | algo-674 | 6972 | 2342 | 510 | 361 | 66.40849% |
| `call-eval` | speed | algo-7 | 9776 | 1978 | 656 | 277 | 79.76678% |
| `call-eval` | speed | algo-704 | 3469 | 2290 | 500 | 349 | 33.98674% |
| `call-eval` | speed | algo-852 | 2873 | 2264 | 540 | 343 | 21.19735% |
| `call-eval` | size | algo-11 | 15545 | 2396 | 673 | 356 | 47.10253% |
| `call-eval` | size | algo-1137 | 4075 | 2032 | 354 | 272 | 23.16384% |
| `call-eval` | size | algo-1184 | 7873 | 2396 | 568 | 356 | 37.32394% |
| `call-eval` | size | algo-121 | 9447 | 2396 | 484 | 356 | 26.44628% |
| `call-eval` | size | algo-136 | 4829 | 2318 | 416 | 338 | 18.75000% |
| `call-eval` | size | algo-153 | 3772 | 2240 | 450 | 320 | 28.88889% |
| `call-eval` | size | algo-169 | 4981 | 2236 | 432 | 317 | 26.62037% |
| `call-eval` | size | algo-201 | 2506 | 2032 | 304 | 272 | 10.52632% |
| `call-eval` | size | algo-2270 | 14572 | 2396 | 591 | 356 | 39.76311% |
| `call-eval` | size | algo-268 | 4717 | 2266 | 421 | 326 | 22.56532% |
| `call-eval` | size | algo-29 | 33481 | 2032 | 688 | 272 | 60.46512% |
| `call-eval` | size | algo-35 | 4077 | 2344 | 473 | 344 | 27.27273% |
| `call-eval` | size | algo-476 | 7155 | 2032 | 460 | 272 | 40.86957% |
| `call-eval` | size | algo-485 | 5980 | 2310 | 440 | 332 | 24.54545% |
| `call-eval` | size | algo-53 | 6889 | 2292 | 462 | 332 | 28.13853% |
| `call-eval` | size | algo-540 | 3483 | 2268 | 507 | 323 | 36.29191% |
| `call-eval` | size | algo-674 | 7458 | 2396 | 495 | 356 | 28.08081% |
| `call-eval` | size | algo-7 | 11813 | 2032 | 599 | 272 | 54.59098% |
| `call-eval` | size | algo-704 | 3631 | 2344 | 474 | 344 | 27.42616% |
| `call-eval` | size | algo-852 | 2948 | 2318 | 539 | 338 | 37.29128% |
| `reload` | speed | algo-1 | 26831 | 26423 | 749 | 760 | 1.52063% |
| `reload` | speed | algo-1019 | 13884 | 13868 | 775 | 772 | 0.11524% |
| `reload` | speed | algo-1207 | 8255231 | 8255215 | 1136 | 1133 | 0.00019% |
| `reload` | speed | algo-1283 | 32966 | 32874 | 1123 | 1118 | 0.27908% |
| `reload` | speed | algo-16 | 64233 | 63985 | 1079 | 1074 | 0.38609% |
| `reload` | speed | algo-1695 | 993071 | 992989 | 813 | 806 | 0.00826% |
| `reload` | speed | algo-17 | 53867 | 53571 | 1191 | 1183 | 0.54950% |
| `reload` | speed | algo-1769 | 15348 | 15340 | 645 | 644 | 0.05212% |
| `reload` | speed | algo-1838 | 63220 | 62988 | 2145 | 2142 | 0.36697% |
| `reload` | speed | algo-2 | 19065 | 18889 | 947 | 929 | 0.92316% |
| `reload` | speed | algo-20 | 8801 | 8681 | 923 | 919 | 1.36348% |
| `reload` | speed | algo-2024 | 37118 | 37006 | 571 | 570 | 0.30174% |
| `reload` | speed | algo-2095 | 9188 | 9172 | 627 | 624 | 0.17414% |
| `reload` | speed | algo-21 | 14749 | 14685 | 722 | 710 | 0.43393% |
| `reload` | speed | algo-2130 | 9265 | 9241 | 691 | 690 | 0.25904% |
| `reload` | speed | algo-223 | 3953 | 3921 | 727 | 724 | 0.80951% |
| `reload` | speed | algo-236 | 22516 | 22468 | 1213 | 1210 | 0.21318% |
| `reload` | speed | algo-26 | 10098 | 10090 | 452 | 451 | 0.07922% |
| `reload` | speed | algo-274 | 31861 | 31813 | 1372 | 1370 | 0.15065% |
| `reload` | speed | algo-278 | 6156 | 5876 | 384 | 380 | 4.54841% |
| `reload` | speed | algo-283 | 12001 | 11705 | 457 | 468 | 2.46646% |
| `reload` | speed | algo-32 | 39350 | 39086 | 1244 | 1239 | 0.67090% |
| `reload` | speed | algo-42 | 16880 | 16820 | 988 | 984 | 0.35545% |
| `reload` | speed | algo-442 | 22314 | 22274 | 990 | 989 | 0.17926% |
| `reload` | speed | algo-45 | 19925 | 19877 | 1123 | 1120 | 0.24090% |
| `reload` | speed | algo-520 | 4636 | 4620 | 447 | 442 | 0.34513% |
| `reload` | speed | algo-567 | 20453 | 20437 | 1150 | 1149 | 0.07823% |
| `reload` | speed | algo-647 | 34257 | 34049 | 540 | 537 | 0.60718% |
| `reload` | speed | algo-66 | 7149 | 7149 | 639 | 638 | 0.00000% |
| `reload` | speed | algo-69 | 95612 | 95492 | 1366 | 1365 | 0.12551% |
| `reload` | speed | algo-709 | 21425 | 21297 | 274 | 273 | 0.59743% |
| `reload` | speed | algo-79 | 28519 | 28511 | 1360 | 1359 | 0.02805% |
| `reload` | speed | algo-8 | 1064595 | 1064479 | 12530 | 12530 | 0.01090% |
| `reload` | speed | algo-9 | 9271 | 9263 | 639 | 638 | 0.08629% |
| `reload` | speed | algo-931 | 18770 | 18746 | 1155 | 1149 | 0.12786% |
| `reload` | speed | algo-953 | 12409 | 12329 | 674 | 670 | 0.64469% |
| `reload` | speed | apply | 40402 | 40178 | 1177 | 1161 | 0.55443% |
| `reload` | speed | atoi | 7269 | 7253 | 431 | 428 | 0.22011% |
| `reload` | speed | atol | 43810 | 43794 | 2422 | 2419 | 0.03652% |
| `reload` | speed | awk-fields | 1461283 | 1461187 | 5961 | 5960 | 0.00657% |
| `reload` | speed | bcd | 544953 | 544889 | 937 | 925 | 0.01174% |
| `reload` | speed | cal | 132376 | 132360 | 3937 | 3934 | 0.01209% |
| `reload` | speed | cb | 135173 | 135013 | 3208 | 3205 | 0.11837% |
| `reload` | speed | checkeq | 179727 | 179695 | 1721 | 1715 | 0.01780% |
| `reload` | speed | cmp | 140290 | 140258 | 3742 | 3736 | 0.02281% |
| `reload` | speed | colcrt | 510385 | 510237 | 1664 | 1651 | 0.02900% |
| `reload` | speed | colrm | 80181 | 80165 | 703 | 700 | 0.01995% |
| `reload` | speed | dsp-bitonic_sort | 153321 | 153321 | 1521 | 1520 | 0.00000% |
| `reload` | speed | dsp-chebyshev_distance | 40989 | 40973 | 1950 | 1947 | 0.03903% |
| `reload` | speed | dsp-iir_lattice | 565762 | 565506 | 5366 | 5366 | 0.04525% |
| `reload` | speed | dsp-mat_cmplx_mult | 75977 | 75929 | 5622 | 5366 | 0.06318% |
| `reload` | speed | dsp-mat_cmplx_trans | 17477 | 17397 | 750 | 741 | 0.45774% |
| `reload` | speed | dsp-mat_mult | 26581 | 26549 | 5110 | 5110 | 0.12039% |
| `reload` | speed | dsp-mat_sub | 15191 | 15175 | 1790 | 1787 | 0.10533% |
| `reload` | speed | dsp-mat_trans | 11929 | 11913 | 787 | 784 | 0.13413% |
| `reload` | speed | dsp-mat_vec_mult | 15644 | 15548 | 5878 | 5878 | 0.61365% |
| `reload` | speed | dsp-selection_sort | 142773 | 143013 | 1072 | 1070 | -0.16810% |
| `reload` | speed | ecvt | 160963 | 160891 | 7455 | 7455 | 0.04473% |
| `reload` | speed | ex-all-your-base | 3146166 | 3145430 | 14090 | 14090 | 0.02339% |
| `reload` | speed | ex-binary-search | 20888 | 20528 | 1571 | 1564 | 1.72348% |
| `reload` | speed | ex-crypto-square | 269065 | 265331 | 4552 | 4535 | 1.38777% |
| `reload` | speed | ex-intergalactic-transmission | 686713 | 681513 | 3851 | 3848 | 0.75723% |
| `reload` | speed | ex-largest-series-product | 568928 | 568768 | 2922 | 2916 | 0.02812% |
| `reload` | speed | ex-linked-list | 141169 | 140609 | 3189 | 3183 | 0.39669% |
| `reload` | speed | ex-list-ops | 489764 | 489556 | 5316 | 5304 | 0.04247% |
| `reload` | speed | ex-luhn | 115135 | 114063 | 1885 | 1878 | 0.93108% |
| `reload` | speed | ex-meetup | 15339423 | 15337903 | 8402 | 8399 | 0.00991% |
| `reload` | speed | ex-minesweeper | 311959 | 311083 | 4999 | 4992 | 0.28081% |
| `reload` | speed | ex-pangram | 214233 | 203685 | 1674 | 1676 | 4.92361% |
| `reload` | speed | ex-pascals-triangle | 304228 | 304036 | 4167 | 4165 | 0.06311% |
| `reload` | speed | ex-phone-number | 292538 | 292314 | 3326 | 3323 | 0.07657% |
| `reload` | speed | ex-spiral-matrix | 147478 | 147238 | 3362 | 3357 | 0.16274% |
| `reload` | speed | ex-wordy | 590429 | 589949 | 4706 | 4700 | 0.08130% |
| `reload` | speed | ex-zebra-puzzle | 365152725 | 358493093 | 1939 | 1934 | 1.82379% |
| `reload` | speed | expand | 145131 | 145063 | 1253 | 1243 | 0.04685% |
| `reload` | speed | factor | 114244 | 114004 | 1153 | 1147 | 0.21008% |
| `reload` | speed | fgrep | 521822 | 522177 | 4907 | 4897 | -0.06803% |
| `reload` | speed | fold | 131779 | 131743 | 979 | 972 | 0.02732% |
| `reload` | speed | grep | 696885 | 696843 | 6075 | 6050 | 0.00603% |
| `reload` | speed | hangman | 338532 | 338442 | 9319 | 9319 | 0.02659% |
| `reload` | speed | head | 30215 | 30179 | 875 | 868 | 0.11915% |
| `reload` | speed | join | 230831 | 230607 | 4145 | 4135 | 0.09704% |
| `reload` | speed | lib-memcmp | 9633 | 9185 | 641 | 635 | 4.65068% |
| `reload` | speed | lib-memmem | 12389 | 12353 | 602 | 592 | 0.29058% |
| `reload` | speed | lib-memset | 14770 | 15058 | 738 | 735 | -1.94990% |
| `reload` | speed | lib-strchr | 50957 | 50937 | 1015 | 1011 | 0.03925% |
| `reload` | speed | lib-strchrnul | 71210 | 71190 | 1001 | 997 | 0.02809% |
| `reload` | speed | lib-strcspn | 22895 | 22895 | 1410 | 1406 | 0.00000% |
| `reload` | speed | lib-strncat | 16951 | 16935 | 511 | 508 | 0.09439% |
| `reload` | speed | lib-strnstr | 13276 | 13240 | 566 | 559 | 0.27117% |
| `reload` | speed | lib-strstr | 11008 | 10992 | 449 | 446 | 0.14535% |
| `reload` | speed | lib-strtol | 41345 | 41329 | 3593 | 3587 | 0.03870% |
| `reload` | speed | mktemp | 12827 | 12811 | 374 | 371 | 0.12474% |
| `reload` | speed | number | 102998 | 102934 | 5665 | 5662 | 0.06214% |
| `reload` | speed | printenv | 5315 | 5295 | 416 | 412 | 0.37629% |
| `reload` | speed | ptx | 38856 | 38136 | 815 | 802 | 1.85300% |
| `reload` | speed | rev | 240078 | 232958 | 958 | 955 | 2.96570% |
| `reload` | speed | sh-glob | 129773 | 124729 | 755 | 743 | 3.88679% |
| `reload` | speed | split | 41958 | 41938 | 1109 | 1101 | 0.04767% |
| `reload` | speed | strcmp | 50672 | 50352 | 416 | 413 | 0.63151% |
| `reload` | speed | sum | 343667 | 343651 | 3342 | 3339 | 0.00466% |
| `reload` | speed | timezone | 69540 | 69428 | 2110 | 2104 | 0.16106% |
| `reload` | speed | tr | 329341 | 321805 | 1663 | 1651 | 2.28821% |
| `reload` | speed | tsort | 73678 | 73534 | 1578 | 1575 | 0.19545% |
| `reload` | speed | unexpand | 177629 | 177593 | 1077 | 1070 | 0.02027% |
| `reload` | speed | uniq | 190638 | 190206 | 2547 | 2544 | 0.22661% |
| `reload` | speed | units-hash | 39792 | 39648 | 558 | 555 | 0.36188% |
| `reload` | speed | uucp | 42947 | 42739 | 684 | 673 | 0.48432% |
| `reload` | speed | wc | 229098 | 229082 | 3341 | 3338 | 0.00698% |
| `reload` | speed | what | 72480 | 72460 | 829 | 825 | 0.02759% |
| `split` | speed | algo-1 | 26831 | 26811 | 749 | 746 | 0.07454% |
| `split` | speed | algo-1653 | 10177 | 9729 | 486 | 480 | 4.40208% |
| `split` | speed | algo-1769 | 15348 | 15340 | 645 | 645 | 0.05212% |
| `split` | speed | algo-20 | 8801 | 8785 | 923 | 921 | 0.18180% |
| `split` | speed | algo-26 | 10098 | 10078 | 452 | 449 | 0.19806% |
| `split` | speed | algo-27 | 14302 | 14282 | 467 | 464 | 0.13984% |
| `split` | speed | algo-442 | 22314 | 22294 | 990 | 987 | 0.08963% |
| `split` | speed | algo-66 | 7149 | 7129 | 639 | 636 | 0.27976% |
| `split` | speed | algo-905 | 17949 | 17929 | 693 | 690 | 0.11143% |
| `split` | speed | algo-977 | 14652 | 14632 | 843 | 840 | 0.13650% |
| `split` | speed | awk-fields | 1461283 | 1461292 | 5961 | 5960 | -0.00062% |
| `split` | speed | dsp-absmax | 19987 | 19971 | 932 | 930 | 0.08005% |
| `split` | speed | dsp-absmin | 20565 | 20549 | 932 | 930 | 0.07780% |
| `split` | speed | dsp-bitonic_sort | 153321 | 153261 | 1521 | 1522 | 0.03913% |
| `split` | speed | dsp-mat_cmplx_trans | 17477 | 17453 | 750 | 747 | 0.13732% |
| `split` | speed | dsp-mat_trans | 11929 | 11905 | 787 | 784 | 0.20119% |
| `split` | speed | dsp-mat_vec_mult | 15644 | 15644 | 5878 | 5878 | 0.00000% |
| `split` | speed | ex-react | 347993 | 347889 | 4172 | 4156 | 0.02989% |
| `split` | speed | ex-series | 180818 | 180742 | 3380 | 3380 | 0.04203% |
| `split` | speed | ex-spiral-matrix | 147478 | 146878 | 3362 | 3358 | 0.40684% |
| `split` | speed | expand | 145131 | 145115 | 1253 | 1251 | 0.01102% |
| `split` | speed | fold | 131779 | 131763 | 979 | 977 | 0.01214% |
| `split` | speed | head | 30215 | 30187 | 875 | 870 | 0.09267% |
| `split` | speed | printenv | 5315 | 5299 | 416 | 414 | 0.30103% |
| `split` | speed | ptx | 38856 | 38696 | 815 | 812 | 0.41178% |
| `split` | speed | unexpand | 177629 | 177613 | 1077 | 1075 | 0.00901% |

## Best correct peer per program

Replace only uc80 in the [archived comparison](../bench/results/corpus_peers.csv.gz).
A win here has no bearing on the retention rule.

| Preset | Call evaluation | Wins | Ties | Losses | No peer | uc80 failed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| speed | Off | 383 | 0 | 105 | 12 | 1 |
| speed | On | 394 | 0 | 94 | 12 | 1 |
| size | Off | 375 | 0 | 113 | 12 | 1 |
| size | On | 393 | 0 | 95 | 12 | 1 |
