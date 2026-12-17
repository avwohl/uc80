# Individual optimization results

[Decisions](bank_saves.md) · [Measurements](../bench/results/bdos-caller.csv.gz)

Only the control adds `--no-bdos-caller` at the final stage. BDOS preserves alternate registers. Positive savings are improvements. Wins and the 1% rule use speed cycles or size image bytes. The sensitivity column replaces the two biggest wins with ties. Only the full result determines whether the threshold is met.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | Without top two gains | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| bdos-caller | speed | 500 | 288 | 0 | 0.60188% | 0.00085% | 0.57738% | No |
| bdos-caller | size | 500 | 2 | 0 | 0.01575% | 0.00088% | 0.00000% | No |

## Results by source family

| Trial | Preset | Family | Programs | Family saving | Rest of suite |
| --- | --- | --- | ---: | ---: | ---: |
| bdos-caller | speed | unix | 138 | 0.13728% | 0.77842% |
| bdos-caller | speed | ray | 63 | 0.64707% | 0.59537% |
| bdos-caller | speed | dsp | 82 | 0.51045% | 0.61981% |
| bdos-caller | speed | algo | 136 | 1.46005% | 0.27933% |
| bdos-caller | speed | ex | 52 | 0.00000% | 0.67151% |
| bdos-caller | speed | lib | 29 | 0.00000% | 0.63882% |
| bdos-caller | size | unix | 138 | 0.00317% | 0.00000% |
| bdos-caller | size | ray | 63 | 0.00000% | 0.00100% |
| bdos-caller | size | dsp | 82 | 0.00000% | 0.00105% |
| bdos-caller | size | algo | 136 | 0.00000% | 0.00120% |
| bdos-caller | size | ex | 52 | 0.00000% | 0.00098% |
| bdos-caller | size | lib | 29 | 0.00000% | 0.00093% |

## All changed executables

V7 `exp` produced the known mismatch throughout and has no score. Every other omitted pair had identical executable hashes.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `bdos-caller` | speed | algo-1 | 26615 | 26537 | 670 | 670 | 0.29307% |
| `bdos-caller` | speed | algo-10 | 6854 | 6776 | 385 | 385 | 1.13802% |
| `bdos-caller` | speed | algo-1008 | 16768 | 16495 | 643 | 643 | 1.62810% |
| `bdos-caller` | speed | algo-101 | 4233 | 4155 | 570 | 570 | 1.84266% |
| `bdos-caller` | speed | algo-1019 | 13668 | 13434 | 696 | 696 | 1.71203% |
| `bdos-caller` | speed | algo-1026 | 18050 | 17972 | 912 | 912 | 0.43213% |
| `bdos-caller` | speed | algo-104 | 6106 | 6028 | 455 | 455 | 1.27743% |
| `bdos-caller` | speed | algo-108 | 29853 | 29385 | 587 | 587 | 1.56768% |
| `bdos-caller` | speed | algo-1089 | 11605 | 11293 | 569 | 569 | 2.68850% |
| `bdos-caller` | speed | algo-109 | 19630 | 19396 | 612 | 612 | 1.19205% |
| `bdos-caller` | speed | algo-11 | 2126 | 2048 | 282 | 282 | 3.66886% |
| `bdos-caller` | speed | algo-110 | 13996 | 13918 | 609 | 609 | 0.55730% |
| `bdos-caller` | speed | algo-112 | 9828 | 9750 | 543 | 543 | 0.79365% |
| `bdos-caller` | speed | algo-1137 | 1762 | 1684 | 198 | 198 | 4.42679% |
| `bdos-caller` | speed | algo-1147 | 27969 | 27891 | 1172 | 1172 | 0.27888% |
| `bdos-caller` | speed | algo-1184 | 2126 | 2048 | 282 | 282 | 3.66886% |
| `bdos-caller` | speed | algo-1189 | 5874 | 5796 | 454 | 454 | 1.32789% |
| `bdos-caller` | speed | algo-119 | 23007 | 22578 | 468 | 468 | 1.86465% |
| `bdos-caller` | speed | algo-1207 | 8255015 | 8254937 | 1057 | 1057 | 0.00094% |
| `bdos-caller` | speed | algo-121 | 2126 | 2048 | 282 | 282 | 3.66886% |
| `bdos-caller` | speed | algo-124 | 34095 | 34017 | 666 | 666 | 0.22877% |
| `bdos-caller` | speed | algo-125 | 14853 | 14775 | 604 | 604 | 0.52515% |
| `bdos-caller` | speed | algo-1283 | 32750 | 32672 | 1044 | 1044 | 0.23817% |
| `bdos-caller` | speed | algo-13 | 8887 | 8809 | 571 | 571 | 0.87769% |
| `bdos-caller` | speed | algo-136 | 2048 | 1970 | 264 | 264 | 3.80859% |
| `bdos-caller` | speed | algo-141 | 6020 | 5942 | 467 | 467 | 1.29568% |
| `bdos-caller` | speed | algo-142 | 6063 | 6024 | 493 | 493 | 0.64325% |
| `bdos-caller` | speed | algo-1524 | 11818 | 11740 | 642 | 642 | 0.66001% |
| `bdos-caller` | speed | algo-153 | 1970 | 1892 | 246 | 246 | 3.95939% |
| `bdos-caller` | speed | algo-16 | 64017 | 63939 | 1000 | 1000 | 0.12184% |
| `bdos-caller` | speed | algo-160 | 6990 | 6912 | 521 | 521 | 1.11588% |
| `bdos-caller` | speed | algo-1653 | 9961 | 9883 | 407 | 407 | 0.78305% |
| `bdos-caller` | speed | algo-1657 | 136404 | 136326 | 1862 | 1862 | 0.05718% |
| `bdos-caller` | speed | algo-169 | 1966 | 1888 | 243 | 243 | 3.96745% |
| `bdos-caller` | speed | algo-1695 | 992855 | 992777 | 734 | 734 | 0.00786% |
| `bdos-caller` | speed | algo-1704 | 6603 | 6525 | 376 | 376 | 1.18128% |
| `bdos-caller` | speed | algo-1752 | 4331 | 4253 | 433 | 433 | 1.80097% |
| `bdos-caller` | speed | algo-1769 | 15132 | 14742 | 566 | 566 | 2.57732% |
| `bdos-caller` | speed | algo-1833 | 36359 | 36281 | 765 | 765 | 0.21453% |
| `bdos-caller` | speed | algo-1838 | 63004 | 62926 | 2066 | 2066 | 0.12380% |
| `bdos-caller` | speed | algo-189 | 23988 | 23442 | 389 | 389 | 2.27614% |
| `bdos-caller` | speed | algo-190 | 23949 | 23871 | 426 | 426 | 0.32569% |
| `bdos-caller` | speed | algo-191 | 18022 | 17944 | 368 | 368 | 0.43280% |
| `bdos-caller` | speed | algo-2 | 18851 | 18617 | 869 | 869 | 1.24131% |
| `bdos-caller` | speed | algo-20 | 8585 | 8507 | 844 | 844 | 0.90856% |
| `bdos-caller` | speed | algo-201 | 1762 | 1684 | 198 | 198 | 4.42679% |
| `bdos-caller` | speed | algo-2024 | 36902 | 36824 | 492 | 492 | 0.21137% |
| `bdos-caller` | speed | algo-203 | 7889 | 7733 | 437 | 437 | 1.97744% |
| `bdos-caller` | speed | algo-206 | 8854 | 8620 | 421 | 421 | 2.64287% |
| `bdos-caller` | speed | algo-2095 | 8972 | 8777 | 548 | 548 | 2.17343% |
| `bdos-caller` | speed | algo-21 | 14533 | 14182 | 643 | 643 | 2.41519% |
| `bdos-caller` | speed | algo-2125 | 7823 | 7745 | 567 | 567 | 0.99706% |
| `bdos-caller` | speed | algo-2130 | 9053 | 8975 | 614 | 614 | 0.86159% |
| `bdos-caller` | speed | algo-215 | 34520 | 34442 | 674 | 674 | 0.22596% |
| `bdos-caller` | speed | algo-217 | 32999 | 32921 | 741 | 741 | 0.23637% |
| `bdos-caller` | speed | algo-2222 | 15061 | 14983 | 443 | 443 | 0.51789% |
| `bdos-caller` | speed | algo-223 | 3737 | 3659 | 648 | 648 | 2.08724% |
| `bdos-caller` | speed | algo-2256 | 54223 | 54145 | 1183 | 1183 | 0.14385% |
| `bdos-caller` | speed | algo-226 | 11738 | 11465 | 461 | 461 | 2.32578% |
| `bdos-caller` | speed | algo-2270 | 2126 | 2048 | 282 | 282 | 3.66886% |
| `bdos-caller` | speed | algo-2279 | 10791 | 10713 | 1224 | 1224 | 0.72282% |
| `bdos-caller` | speed | algo-230 | 5741 | 5663 | 489 | 489 | 1.35865% |
| `bdos-caller` | speed | algo-231 | 1860 | 1782 | 226 | 226 | 4.19355% |
| `bdos-caller` | speed | algo-234 | 7253 | 7175 | 577 | 577 | 1.07542% |
| `bdos-caller` | speed | algo-236 | 22300 | 22222 | 1134 | 1134 | 0.34978% |
| `bdos-caller` | speed | algo-24 | 9059 | 8825 | 444 | 444 | 2.58307% |
| `bdos-caller` | speed | algo-242 | 18893 | 18815 | 496 | 496 | 0.41285% |
| `bdos-caller` | speed | algo-26 | 9882 | 9609 | 373 | 373 | 2.76260% |
| `bdos-caller` | speed | algo-268 | 1996 | 1918 | 252 | 252 | 3.90782% |
| `bdos-caller` | speed | algo-27 | 14086 | 13618 | 388 | 388 | 3.32245% |
| `bdos-caller` | speed | algo-274 | 31645 | 31567 | 1293 | 1293 | 0.24648% |
| `bdos-caller` | speed | algo-278 | 5940 | 5862 | 305 | 305 | 1.31313% |
| `bdos-caller` | speed | algo-28 | 10732 | 10654 | 545 | 545 | 0.72680% |
| `bdos-caller` | speed | algo-283 | 11785 | 11395 | 378 | 378 | 3.30929% |
| `bdos-caller` | speed | algo-287 | 21001 | 20923 | 714 | 714 | 0.37141% |
| `bdos-caller` | speed | algo-29 | 1762 | 1684 | 198 | 198 | 4.42679% |
| `bdos-caller` | speed | algo-3 | 21272 | 21194 | 495 | 495 | 0.36668% |
| `bdos-caller` | speed | algo-32 | 39134 | 39056 | 1165 | 1165 | 0.19932% |
| `bdos-caller` | speed | algo-35 | 2074 | 1996 | 270 | 270 | 3.76085% |
| `bdos-caller` | speed | algo-367 | 183182 | 183104 | 575 | 575 | 0.04258% |
| `bdos-caller` | speed | algo-387 | 40402 | 40324 | 578 | 578 | 0.19306% |
| `bdos-caller` | speed | algo-389 | 9686 | 9608 | 375 | 375 | 0.80529% |
| `bdos-caller` | speed | algo-4 | 28275 | 28197 | 6186 | 6186 | 0.27586% |
| `bdos-caller` | speed | algo-404 | 5810 | 5732 | 518 | 518 | 1.34251% |
| `bdos-caller` | speed | algo-42 | 16664 | 16586 | 909 | 909 | 0.46807% |
| `bdos-caller` | speed | algo-434 | 13711 | 13633 | 357 | 357 | 0.56889% |
| `bdos-caller` | speed | algo-442 | 22098 | 22020 | 911 | 911 | 0.35297% |
| `bdos-caller` | speed | algo-45 | 19709 | 19631 | 1044 | 1044 | 0.39576% |
| `bdos-caller` | speed | algo-461 | 10423 | 10345 | 376 | 376 | 0.74835% |
| `bdos-caller` | speed | algo-476 | 1762 | 1684 | 198 | 198 | 4.42679% |
| `bdos-caller` | speed | algo-485 | 2040 | 1962 | 258 | 258 | 3.82353% |
| `bdos-caller` | speed | algo-50 | 12246 | 12168 | 4906 | 4906 | 0.63694% |
| `bdos-caller` | speed | algo-509 | 55557 | 55479 | 240 | 240 | 0.14040% |
| `bdos-caller` | speed | algo-520 | 4420 | 4342 | 368 | 368 | 1.76471% |
| `bdos-caller` | speed | algo-53 | 2022 | 1944 | 258 | 258 | 3.85757% |
| `bdos-caller` | speed | algo-540 | 1998 | 1920 | 249 | 249 | 3.90390% |
| `bdos-caller` | speed | algo-561 | 34231 | 34153 | 720 | 720 | 0.22786% |
| `bdos-caller` | speed | algo-567 | 20237 | 20159 | 1071 | 1071 | 0.38543% |
| `bdos-caller` | speed | algo-617 | 21235 | 20962 | 795 | 795 | 1.28561% |
| `bdos-caller` | speed | algo-62 | 89572 | 89494 | 854 | 854 | 0.08708% |
| `bdos-caller` | speed | algo-63 | 19588 | 19510 | 972 | 972 | 0.39820% |
| `bdos-caller` | speed | algo-647 | 34041 | 33963 | 461 | 461 | 0.22914% |
| `bdos-caller` | speed | algo-66 | 6933 | 6660 | 560 | 560 | 3.93769% |
| `bdos-caller` | speed | algo-669 | 9207 | 9090 | 564 | 564 | 1.27077% |
| `bdos-caller` | speed | algo-674 | 2126 | 2048 | 282 | 282 | 3.66886% |
| `bdos-caller` | speed | algo-69 | 95396 | 95318 | 1287 | 1287 | 0.08176% |
| `bdos-caller` | speed | algo-7 | 1762 | 1684 | 198 | 198 | 4.42679% |
| `bdos-caller` | speed | algo-700 | 4428 | 4350 | 463 | 463 | 1.76152% |
| `bdos-caller` | speed | algo-701 | 10963 | 10651 | 625 | 625 | 2.84594% |
| `bdos-caller` | speed | algo-704 | 2074 | 1996 | 270 | 270 | 3.76085% |
| `bdos-caller` | speed | algo-75 | 15987 | 15558 | 469 | 469 | 2.68343% |
| `bdos-caller` | speed | algo-771 | 24641 | 24563 | 441 | 441 | 0.31655% |
| `bdos-caller` | speed | algo-79 | 28303 | 28225 | 1281 | 1281 | 0.27559% |
| `bdos-caller` | speed | algo-8 | 1064379 | 1064301 | 12454 | 12454 | 0.00733% |
| `bdos-caller` | speed | algo-807 | 20549 | 20471 | 1109 | 1109 | 0.37958% |
| `bdos-caller` | speed | algo-82 | 7229 | 7151 | 497 | 497 | 1.07899% |
| `bdos-caller` | speed | algo-83 | 8011 | 7855 | 460 | 460 | 1.94732% |
| `bdos-caller` | speed | algo-852 | 2048 | 1970 | 264 | 264 | 3.80859% |
| `bdos-caller` | speed | algo-876 | 5815 | 5737 | 455 | 455 | 1.34136% |
| `bdos-caller` | speed | algo-9 | 9055 | 8977 | 560 | 560 | 0.86140% |
| `bdos-caller` | speed | algo-905 | 17733 | 17187 | 614 | 614 | 3.07901% |
| `bdos-caller` | speed | algo-931 | 18554 | 18476 | 1076 | 1076 | 0.42039% |
| `bdos-caller` | speed | algo-938 | 9668 | 9590 | 568 | 568 | 0.80679% |
| `bdos-caller` | speed | algo-94 | 14679 | 14406 | 677 | 677 | 1.85980% |
| `bdos-caller` | speed | algo-953 | 12193 | 12115 | 595 | 595 | 0.63971% |
| `bdos-caller` | speed | algo-965 | 3989 | 3911 | 518 | 518 | 1.95538% |
| `bdos-caller` | speed | algo-977 | 14436 | 14124 | 764 | 764 | 2.16126% |
| `bdos-caller` | speed | algo-979 | 33219 | 33141 | 1026 | 1026 | 0.23481% |
| `bdos-caller` | speed | algo-98 | 12427 | 12349 | 645 | 645 | 0.62767% |
| `bdos-caller` | speed | algo-997 | 8197 | 8119 | 867 | 867 | 0.95157% |
| `bdos-caller` | speed | backgammon | 323157 | 321753 | 2606 | 2606 | 0.43446% |
| `bdos-caller` | speed | cat | 129223 | 119533 | 1012 | 1010 | 7.49867% |
| `bdos-caller` | speed | col | 258089 | 257829 | 2401 | 2401 | 0.10074% |
| `bdos-caller` | speed | dsp-abs | 34861 | 34237 | 511 | 511 | 1.78997% |
| `bdos-caller` | speed | dsp-absmax | 19771 | 19693 | 853 | 853 | 0.39452% |
| `bdos-caller` | speed | dsp-absmin | 20349 | 20271 | 853 | 853 | 0.38331% |
| `bdos-caller` | speed | dsp-accumulate | 23285 | 23246 | 1423 | 1423 | 0.16749% |
| `bdos-caller` | speed | dsp-add | 46749 | 46125 | 1493 | 1493 | 1.33479% |
| `bdos-caller` | speed | dsp-bartlett | 89978 | 89354 | 5418 | 5418 | 0.69350% |
| `bdos-caller` | speed | dsp-barycenter | 68780 | 68624 | 5546 | 5546 | 0.22681% |
| `bdos-caller` | speed | dsp-biquad_cascade_df1 | 344455 | 343831 | 5546 | 5546 | 0.18116% |
| `bdos-caller` | speed | dsp-biquad_cascade_df2T | 329538 | 328914 | 5290 | 5290 | 0.18936% |
| `bdos-caller` | speed | dsp-biquad_cascade_stereo_df2T | 322244 | 321620 | 5802 | 5802 | 0.19364% |
| `bdos-caller` | speed | dsp-bitonic_sort | 153105 | 152481 | 1442 | 1442 | 0.40756% |
| `bdos-caller` | speed | dsp-blackman_harris_92db | 2589801 | 2589177 | 7900 | 7900 | 0.02409% |
| `bdos-caller` | speed | dsp-braycurtis_distance | 87269 | 87230 | 2142 | 2142 | 0.04469% |
| `bdos-caller` | speed | dsp-bubble_sort | 127349 | 126725 | 941 | 941 | 0.48999% |
| `bdos-caller` | speed | dsp-canberra_distance | 151841 | 151802 | 2230 | 2230 | 0.02568% |
| `bdos-caller` | speed | dsp-chebyshev_distance | 40773 | 40734 | 1871 | 1871 | 0.09565% |
| `bdos-caller` | speed | dsp-cityblock_distance | 50416 | 50377 | 1561 | 1561 | 0.07736% |
| `bdos-caller` | speed | dsp-clip | 48011 | 47387 | 825 | 825 | 1.29970% |
| `bdos-caller` | speed | dsp-cmplx_conj | 30154 | 29530 | 524 | 524 | 2.06938% |
| `bdos-caller` | speed | dsp-cmplx_dot_prod | 67045 | 66967 | 5034 | 5034 | 0.11634% |
| `bdos-caller` | speed | dsp-cmplx_mag | 147875 | 147563 | 4461 | 4461 | 0.21099% |
| `bdos-caller` | speed | dsp-cmplx_mag_squared | 51021 | 50709 | 4202 | 4202 | 0.61151% |
| `bdos-caller` | speed | dsp-cmplx_mult_cmplx | 76095 | 75471 | 5034 | 5034 | 0.82003% |
| `bdos-caller` | speed | dsp-cmplx_mult_real | 46039 | 45415 | 4010 | 4010 | 1.35537% |
| `bdos-caller` | speed | dsp-conv | 438417 | 437520 | 5034 | 5034 | 0.20460% |
| `bdos-caller` | speed | dsp-conv_partial | 259389 | 258804 | 5034 | 5034 | 0.22553% |
| `bdos-caller` | speed | dsp-copy | 30917 | 30293 | 487 | 487 | 2.01831% |
| `bdos-caller` | speed | dsp-correlate | 456672 | 455463 | 5290 | 5290 | 0.26474% |
| `bdos-caller` | speed | dsp-correlation_distance | 260612 | 260573 | 6829 | 6829 | 0.01496% |
| `bdos-caller` | speed | dsp-cosine_distance | 142406 | 142367 | 6317 | 6317 | 0.02739% |
| `bdos-caller` | speed | dsp-dot_prod | 37228 | 37189 | 4778 | 4778 | 0.10476% |
| `bdos-caller` | speed | dsp-entropy | 993038 | 992999 | 6467 | 6467 | 0.00393% |
| `bdos-caller` | speed | dsp-euclidean_distance | 83062 | 83023 | 4525 | 4525 | 0.04695% |
| `bdos-caller` | speed | dsp-fir | 164918 | 164294 | 5034 | 5034 | 0.37837% |
| `bdos-caller` | speed | dsp-fir_decimate | 99412 | 99100 | 5546 | 5546 | 0.31385% |
| `bdos-caller` | speed | dsp-fir_interpolate | 328102 | 326854 | 5290 | 5290 | 0.38037% |
| `bdos-caller` | speed | dsp-fir_lattice | 349136 | 348512 | 5290 | 5290 | 0.17873% |
| `bdos-caller` | speed | dsp-hamming | 849075 | 848451 | 7900 | 7900 | 0.07349% |
| `bdos-caller` | speed | dsp-hanning | 822009 | 821385 | 7900 | 7900 | 0.07591% |
| `bdos-caller` | speed | dsp-heap_sort | 240097 | 239473 | 1480 | 1480 | 0.25989% |
| `bdos-caller` | speed | dsp-hft90d | 3455931 | 3455307 | 8156 | 8156 | 0.01806% |
| `bdos-caller` | speed | dsp-iir_lattice | 565546 | 564922 | 5290 | 5290 | 0.11034% |
| `bdos-caller` | speed | dsp-insertion_sort | 85099 | 84475 | 897 | 897 | 0.73326% |
| `bdos-caller` | speed | dsp-jensenshannon_distance | 1962370 | 1962331 | 7525 | 7525 | 0.00199% |
| `bdos-caller` | speed | dsp-kullback_leibler | 876444 | 876405 | 7010 | 7010 | 0.00445% |
| `bdos-caller` | speed | dsp-logsumexp | 1004685 | 1004646 | 5369 | 5369 | 0.00388% |
| `bdos-caller` | speed | dsp-mat_add | 14798 | 14642 | 1698 | 1698 | 1.05420% |
| `bdos-caller` | speed | dsp-mat_cmplx_mult | 75761 | 75449 | 5546 | 5546 | 0.41182% |
| `bdos-caller` | speed | dsp-mat_cmplx_trans | 17261 | 16949 | 671 | 671 | 1.80754% |
| `bdos-caller` | speed | dsp-mat_mult | 26365 | 26209 | 5034 | 5034 | 0.59169% |
| `bdos-caller` | speed | dsp-mat_scale | 14035 | 13879 | 4010 | 4010 | 1.11151% |
| `bdos-caller` | speed | dsp-mat_sub | 14975 | 14819 | 1711 | 1711 | 1.04174% |
| `bdos-caller` | speed | dsp-mat_trans | 11713 | 11557 | 708 | 708 | 1.33185% |
| `bdos-caller` | speed | dsp-mat_vec_mult | 15428 | 15350 | 5802 | 5802 | 0.50557% |
| `bdos-caller` | speed | dsp-max | 16483 | 16405 | 814 | 814 | 0.47321% |
| `bdos-caller` | speed | dsp-mean | 28205 | 28166 | 2034 | 2034 | 0.13827% |
| `bdos-caller` | speed | dsp-merge_sort | 155355 | 154731 | 1405 | 1405 | 0.40166% |
| `bdos-caller` | speed | dsp-min | 15307 | 15229 | 814 | 814 | 0.50957% |
| `bdos-caller` | speed | dsp-minkowski_distance | 4493124 | 4493085 | 9697 | 9697 | 0.00087% |
| `bdos-caller` | speed | dsp-mse | 72909 | 72870 | 4778 | 4778 | 0.05349% |
| `bdos-caller` | speed | dsp-mult | 46463 | 45839 | 3754 | 3754 | 1.34300% |
| `bdos-caller` | speed | dsp-negate | 31157 | 30533 | 491 | 491 | 2.00276% |
| `bdos-caller` | speed | dsp-nuttall3 | 1639391 | 1638767 | 7900 | 7900 | 0.03806% |
| `bdos-caller` | speed | dsp-offset | 46156 | 45532 | 1425 | 1425 | 1.35194% |
| `bdos-caller` | speed | dsp-power | 47569 | 47530 | 3946 | 3946 | 0.08199% |
| `bdos-caller` | speed | dsp-quaternion2rotation | 178745 | 177341 | 5994 | 5994 | 0.78548% |
| `bdos-caller` | speed | dsp-quaternion_conjugate | 29625 | 29001 | 604 | 604 | 2.10633% |
| `bdos-caller` | speed | dsp-quaternion_inverse | 128558 | 127934 | 5738 | 5738 | 0.48538% |
| `bdos-caller` | speed | dsp-quaternion_norm | 88057 | 87901 | 5229 | 5229 | 0.17716% |
| `bdos-caller` | speed | dsp-quaternion_normalize | 177714 | 177090 | 5997 | 5997 | 0.35113% |
| `bdos-caller` | speed | dsp-quaternion_product | 137097 | 136473 | 6058 | 6058 | 0.45515% |
| `bdos-caller` | speed | dsp-quick_sort | 135656 | 135032 | 1464 | 1464 | 0.45999% |
| `bdos-caller` | speed | dsp-rms | 65003 | 64964 | 4973 | 4973 | 0.06000% |
| `bdos-caller` | speed | dsp-scale | 44458 | 43834 | 3690 | 3690 | 1.40357% |
| `bdos-caller` | speed | dsp-selection_sort | 142557 | 141933 | 993 | 993 | 0.43772% |
| `bdos-caller` | speed | dsp-std | 107270 | 107231 | 5229 | 5229 | 0.03636% |
| `bdos-caller` | speed | dsp-sub | 47976 | 47352 | 1501 | 1501 | 1.30065% |
| `bdos-caller` | speed | dsp-var | 94537 | 94498 | 4970 | 4970 | 0.04125% |
| `bdos-caller` | speed | dsp-vexp | 1013780 | 1013156 | 3481 | 3481 | 0.06155% |
| `bdos-caller` | speed | dsp-vlog | 1596468 | 1595844 | 3406 | 3406 | 0.03909% |
| `bdos-caller` | speed | dsp-weighted_average | 57131 | 57092 | 5290 | 5290 | 0.06826% |
| `bdos-caller` | speed | dsp-welch | 112631 | 112007 | 5674 | 5674 | 0.55402% |
| `bdos-caller` | speed | echo | 8249 | 8184 | 356 | 356 | 0.78797% |
| `bdos-caller` | speed | expand | 145131 | 143259 | 1253 | 1253 | 1.28987% |
| `bdos-caller` | speed | hangman | 338532 | 338064 | 9319 | 9319 | 0.13824% |
| `bdos-caller` | speed | head | 30215 | 30215 | 875 | 873 | 0.00000% |
| `bdos-caller` | speed | icvt | 285030 | 283405 | 978 | 978 | 0.57012% |
| `bdos-caller` | speed | l3 | 29267 | 28435 | 206 | 206 | 2.84279% |
| `bdos-caller` | speed | number | 102998 | 102907 | 5665 | 5665 | 0.08835% |
| `bdos-caller` | speed | od | 654061 | 653541 | 2998 | 2998 | 0.07950% |
| `bdos-caller` | speed | ray-Clamp | 2822 | 2783 | 623 | 623 | 1.38200% |
| `bdos-caller` | speed | ray-FloatEquals | 9031 | 8992 | 5262 | 5262 | 0.43185% |
| `bdos-caller` | speed | ray-Lerp | 5046 | 5007 | 4662 | 4662 | 0.77289% |
| `bdos-caller` | speed | ray-MatrixAdd | 36645 | 36021 | 2811 | 2811 | 1.70282% |
| `bdos-caller` | speed | ray-MatrixCompose | 138103 | 137479 | 12882 | 12882 | 0.45184% |
| `bdos-caller` | speed | ray-MatrixDeterminant | 30841 | 30802 | 6762 | 6762 | 0.12646% |
| `bdos-caller` | speed | ray-MatrixFrustum | 60528 | 59904 | 6210 | 6210 | 1.03093% |
| `bdos-caller` | speed | ray-MatrixInvert | 98209 | 97585 | 10346 | 10346 | 0.63538% |
| `bdos-caller` | speed | ray-MatrixLookAt | 132790 | 132166 | 7761 | 7761 | 0.46991% |
| `bdos-caller` | speed | ray-MatrixMultiply | 83395 | 82771 | 9642 | 9642 | 0.74825% |
| `bdos-caller` | speed | ray-MatrixMultiplyValue | 35610 | 34986 | 4718 | 4718 | 1.75232% |
| `bdos-caller` | speed | ray-MatrixOrtho | 58769 | 58145 | 2719 | 2719 | 1.06178% |
| `bdos-caller` | speed | ray-MatrixPerspective | 88331 | 87707 | 8650 | 8650 | 0.70643% |
| `bdos-caller` | speed | ray-MatrixRotate | 220676 | 220052 | 10434 | 10434 | 0.28277% |
| `bdos-caller` | speed | ray-MatrixRotateXYZ | 253688 | 253064 | 8924 | 8924 | 0.24597% |
| `bdos-caller` | speed | ray-MatrixRotateZYX | 250134 | 249510 | 8924 | 8924 | 0.24947% |
| `bdos-caller` | speed | ray-MatrixScale | 22931 | 22307 | 743 | 743 | 2.72121% |
| `bdos-caller` | speed | ray-MatrixSubtract | 37393 | 36769 | 2819 | 2819 | 1.66876% |
| `bdos-caller` | speed | ray-MatrixTrace | 6507 | 6468 | 1632 | 1632 | 0.59935% |
| `bdos-caller` | speed | ray-MatrixTranslate | 22991 | 22367 | 761 | 761 | 2.71411% |
| `bdos-caller` | speed | ray-MatrixTranspose | 25798 | 25174 | 1235 | 1235 | 2.41879% |
| `bdos-caller` | speed | ray-Normalize | 8977 | 8938 | 1859 | 1859 | 0.43444% |
| `bdos-caller` | speed | ray-QuaternionCubicHermiteSpline | 84167 | 84011 | 8817 | 8817 | 0.18535% |
| `bdos-caller` | speed | ray-QuaternionFromAxisAngle | 131253 | 131097 | 9666 | 9666 | 0.11885% |
| `bdos-caller` | speed | ray-QuaternionFromEuler | 200901 | 200745 | 8668 | 8668 | 0.07765% |
| `bdos-caller` | speed | ray-QuaternionFromMatrix | 38968 | 38812 | 7277 | 7277 | 0.40033% |
| `bdos-caller` | speed | ray-QuaternionFromVector3ToVector3 | 73257 | 73101 | 7519 | 7519 | 0.21295% |
| `bdos-caller` | speed | ray-QuaternionLerp | 17461 | 17305 | 5198 | 5198 | 0.89342% |
| `bdos-caller` | speed | ray-QuaternionMultiply | 20351 | 20195 | 5706 | 5706 | 0.76655% |
| `bdos-caller` | speed | ray-QuaternionNlerp | 51875 | 51719 | 6737 | 6737 | 0.30072% |
| `bdos-caller` | speed | ray-QuaternionNormalize | 33161 | 33005 | 5949 | 5949 | 0.47043% |
| `bdos-caller` | speed | ray-QuaternionSlerp | 129534 | 129378 | 12697 | 12697 | 0.12043% |
| `bdos-caller` | speed | ray-QuaternionToEuler | 56681 | 56564 | 10908 | 10908 | 0.20642% |
| `bdos-caller` | speed | ray-QuaternionToMatrix | 47313 | 46689 | 5946 | 5946 | 1.31888% |
| `bdos-caller` | speed | ray-Remap | 13107 | 13068 | 5182 | 5182 | 0.29755% |
| `bdos-caller` | speed | ray-Vector2Angle | 24050 | 24011 | 8927 | 8927 | 0.16216% |
| `bdos-caller` | speed | ray-Vector2CrossProduct | 5003 | 4964 | 4666 | 4666 | 0.77953% |
| `bdos-caller` | speed | ray-Vector2LineAngle | 84944 | 84905 | 5980 | 5980 | 0.04591% |
| `bdos-caller` | speed | ray-Vector2Rotate | 107185 | 107107 | 8156 | 8156 | 0.07277% |
| `bdos-caller` | speed | ray-Vector3Angle | 106661 | 106622 | 9450 | 9450 | 0.03656% |
| `bdos-caller` | speed | ray-Vector3Barycenter | 57487 | 57370 | 7258 | 7258 | 0.20352% |
| `bdos-caller` | speed | ray-Vector3Clamp | 13946 | 13829 | 1569 | 1569 | 0.83895% |
| `bdos-caller` | speed | ray-Vector3ClampValue | 26304 | 26187 | 6209 | 6209 | 0.44480% |
| `bdos-caller` | speed | ray-Vector3CrossProduct | 14041 | 13924 | 4930 | 4930 | 0.83327% |
| `bdos-caller` | speed | ray-Vector3CubicHermite | 65918 | 65801 | 6750 | 6750 | 0.17749% |
| `bdos-caller` | speed | ray-Vector3Distance | 24569 | 24530 | 4421 | 4421 | 0.15874% |
| `bdos-caller` | speed | ray-Vector3DotProduct | 6236 | 6197 | 4674 | 4674 | 0.62540% |
| `bdos-caller` | speed | ray-Vector3Length | 19090 | 19051 | 4921 | 4921 | 0.20430% |
| `bdos-caller` | speed | ray-Vector3Lerp | 14739 | 14622 | 4934 | 4934 | 0.79381% |
| `bdos-caller` | speed | ray-Vector3Max | 10204 | 10087 | 1119 | 1119 | 1.14661% |
| `bdos-caller` | speed | ray-Vector3Min | 9697 | 9580 | 1119 | 1119 | 1.20656% |
| `bdos-caller` | speed | ray-Vector3MoveTowards | 51860 | 51743 | 6473 | 6473 | 0.22561% |
| `bdos-caller` | speed | ray-Vector3Normalize | 29625 | 29508 | 5689 | 5689 | 0.39494% |
| `bdos-caller` | speed | ray-Vector3Perpendicular | 12439 | 12322 | 5456 | 5456 | 0.94059% |
| `bdos-caller` | speed | ray-Vector3Project | 21542 | 21425 | 5698 | 5698 | 0.54313% |
| `bdos-caller` | speed | ray-Vector3Reflect | 15147 | 15030 | 5186 | 5186 | 0.77243% |
| `bdos-caller` | speed | ray-Vector3Refract | 43093 | 42976 | 6217 | 6217 | 0.27151% |
| `bdos-caller` | speed | ray-Vector3Reject | 24895 | 24778 | 5698 | 5698 | 0.46997% |
| `bdos-caller` | speed | ray-Vector3RotateByAxisAngle | 138244 | 138127 | 10446 | 10446 | 0.08463% |
| `bdos-caller` | speed | ray-Vector3RotateByQuaternion | 42575 | 42458 | 7238 | 7238 | 0.27481% |
| `bdos-caller` | speed | ray-Vector3Transform | 20104 | 19987 | 5750 | 5750 | 0.58197% |
| `bdos-caller` | speed | ray-Vector3Unproject | 182578 | 182461 | 15542 | 15542 | 0.06408% |
| `bdos-caller` | speed | ray-Wrap | 12382 | 12343 | 6316 | 6316 | 0.31497% |
| `bdos-caller` | speed | rev | 240078 | 234436 | 958 | 958 | 2.35007% |
| `bdos-caller` | speed | sort-lines | 403488 | 396897 | 1965 | 1965 | 1.63351% |
| `bdos-caller` | speed | swab | 111244 | 110412 | 313 | 313 | 0.74791% |
| `bdos-caller` | size | cat | 127970 | 118280 | 989 | 987 | 0.20222% |
| `bdos-caller` | size | head | 30454 | 30454 | 850 | 848 | 0.23529% |
