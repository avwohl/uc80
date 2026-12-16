# Individual optimization results

[Decisions](optimization_followup.md) · [Measurements](../bench/results/general_trials.csv.gz)

All changes are compared separately to the same control. Positive savings are improvements. Wins and the 1% rule use speed cycles or size image bytes. The sensitivity column replaces the two biggest wins with ties. Only the full result determines whether the threshold is met.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | Without top two gains | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| regions | speed | 500 | 4 | 0 | 0.00127% | -0.00069% | 0.00006% | No |
| typed | speed | 500 | 2 | 0 | 0.56633% | 0.25344% | 0.00000% | No |
| upper | size | 500 | 91 | 20 | 0.00102% | 0.00395% | 0.00136% | No |
| call-eval | speed | 500 | 20 | 0 | 3.89964% | 1.74182% | 3.05020% | Yes |
| call-eval | size | 500 | 0 | 0 | 0.00000% | 0.00000% | 0.00000% | No |

## Results by source family

| Trial | Preset | Family | Programs | Family saving | Rest of suite |
| --- | --- | --- | ---: | ---: | ---: |
| regions | speed | unix | 138 | 0.00020% | 0.00168% |
| regions | speed | ray | 63 | 0.00000% | 0.00145% |
| regions | speed | dsp | 82 | 0.00000% | 0.00152% |
| regions | speed | algo | 136 | 0.00357% | 0.00041% |
| regions | speed | ex | 52 | 0.00000% | 0.00142% |
| regions | speed | lib | 29 | 0.00417% | 0.00109% |
| typed | speed | unix | 138 | 0.00000% | 0.78138% |
| typed | speed | ray | 63 | 0.00000% | 0.64771% |
| typed | speed | dsp | 82 | 0.00000% | 0.67705% |
| typed | speed | algo | 136 | 0.00000% | 0.77710% |
| typed | speed | ex | 52 | 0.00000% | 0.63186% |
| typed | speed | lib | 29 | 9.32791% | 0.00000% |
| upper | size | unix | 138 | 0.00246% | 0.00452% |
| upper | size | ray | 63 | 0.01958% | 0.00170% |
| upper | size | dsp | 82 | 0.02269% | 0.00028% |
| upper | size | algo | 136 | -0.01095% | 0.00952% |
| upper | size | ex | 52 | 0.00061% | 0.00434% |
| upper | size | lib | 29 | 0.00000% | 0.00420% |
| call-eval | speed | unix | 138 | 0.00000% | 5.34588% |
| call-eval | speed | ray | 63 | 0.00000% | 4.44915% |
| call-eval | speed | dsp | 82 | 0.00000% | 4.64661% |
| call-eval | speed | algo | 136 | 13.60493% | 0.00000% |
| call-eval | speed | ex | 52 | 0.00000% | 4.34231% |
| call-eval | speed | lib | 29 | 0.00000% | 4.13472% |
| call-eval | size | unix | 138 | 0.00000% | 0.00000% |
| call-eval | size | ray | 63 | 0.00000% | 0.00000% |
| call-eval | size | dsp | 82 | 0.00000% | 0.00000% |
| call-eval | size | algo | 136 | 0.00000% | 0.00000% |
| call-eval | size | ex | 52 | 0.00000% | 0.00000% |
| call-eval | size | lib | 29 | 0.00000% | 0.00000% |

## All changed executables

V7 `exp` produced the known mismatch throughout and has no score. Every other omitted pair had identical executable hashes.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `regions` | speed | algo-119 | 23223 | 23111 | 547 | 549 | 0.48228% |
| `regions` | speed | algo-8 | 1064595 | 1064567 | 12530 | 12530 | 0.00263% |
| `regions` | speed | fold | 131779 | 131743 | 979 | 979 | 0.02732% |
| `regions` | speed | lib-strtol | 41345 | 41295 | 3593 | 3596 | 0.12093% |
| `regions` | speed | sort-lines | 403488 | 403488 | 1965 | 1963 | 0.00000% |
| `typed` | speed | lib-strchr | 50957 | 14210 | 1015 | 633 | 72.11374% |
| `typed` | speed | lib-strchrnul | 71210 | 14924 | 1001 | 619 | 79.04227% |
| `typed` | speed | lib-strcspn | 22895 | 22895 | 1410 | 1028 | 0.00000% |
| `upper` | size | algo-10 | 5673 | 5701 | 437 | 440 | -0.68650% |
| `upper` | size | algo-101 | 4746 | 4747 | 648 | 644 | 0.61728% |
| `upper` | size | algo-110 | 16154 | 16165 | 662 | 661 | 0.15106% |
| `upper` | size | algo-112 | 9304 | 9315 | 583 | 583 | 0.00000% |
| `upper` | size | algo-1147 | 29447 | 29463 | 1215 | 1217 | -0.16461% |
| `upper` | size | algo-1207 | 8528034 | 8528038 | 1108 | 1110 | -0.18051% |
| `upper` | size | algo-125 | 19119 | 19123 | 628 | 630 | -0.31847% |
| `upper` | size | algo-141 | 6349 | 6353 | 539 | 541 | -0.37106% |
| `upper` | size | algo-1657 | 141518 | 141522 | 1921 | 1923 | -0.10411% |
| `upper` | size | algo-1704 | 6873 | 6918 | 450 | 451 | -0.22222% |
| `upper` | size | algo-1752 | 4899 | 4896 | 497 | 495 | 0.40241% |
| `upper` | size | algo-20 | 9808 | 9805 | 897 | 895 | 0.22297% |
| `upper` | size | algo-217 | 34318 | 34322 | 805 | 807 | -0.24845% |
| `upper` | size | algo-231 | 2125 | 2122 | 296 | 294 | 0.67568% |
| `upper` | size | algo-234 | 7627 | 7631 | 638 | 640 | -0.31348% |
| `upper` | size | algo-236 | 23557 | 23579 | 1202 | 1203 | -0.08319% |
| `upper` | size | algo-242 | 20121 | 20125 | 547 | 549 | -0.36563% |
| `upper` | size | algo-278 | 6673 | 6631 | 365 | 364 | 0.27397% |
| `upper` | size | algo-367 | 1198184 | 1198188 | 442 | 444 | -0.45249% |
| `upper` | size | algo-404 | 6381 | 6372 | 578 | 576 | 0.34602% |
| `upper` | size | algo-520 | 4700 | 4704 | 440 | 440 | 0.00000% |
| `upper` | size | algo-567 | 21995 | 21999 | 1129 | 1132 | -0.26572% |
| `upper` | size | algo-79 | 32103 | 32135 | 1368 | 1374 | -0.43860% |
| `upper` | size | algo-8 | 4597682 | 4597682 | 4704 | 4703 | 0.02126% |
| `upper` | size | algo-9 | 10102 | 10099 | 585 | 584 | 0.17094% |
| `upper` | size | algo-953 | 13098 | 13114 | 657 | 660 | -0.45662% |
| `upper` | size | algo-965 | 4505 | 4509 | 587 | 587 | 0.00000% |
| `upper` | size | algo-98 | 13544 | 13499 | 702 | 700 | 0.28490% |
| `upper` | size | c_log | 3674943 | 3674943 | 4468 | 4467 | 0.02238% |
| `upper` | size | chmod | 44883 | 44871 | 1216 | 1215 | 0.08224% |
| `upper` | size | d_nint | 748067 | 748067 | 1889 | 1888 | 0.05294% |
| `upper` | size | dsp-accumulate | 45404 | 45404 | 1153 | 1152 | 0.08673% |
| `upper` | size | dsp-add | 70572 | 70572 | 1226 | 1225 | 0.08157% |
| `upper` | size | dsp-biquad_cascade_df1 | 1733964 | 1733964 | 2327 | 2326 | 0.04297% |
| `upper` | size | dsp-biquad_cascade_df2T | 1958240 | 1958240 | 2112 | 2111 | 0.04735% |
| `upper` | size | dsp-biquad_cascade_stereo_df2T | 1856269 | 1856269 | 2482 | 2481 | 0.04029% |
| `upper` | size | dsp-chebyshev_distance | 68948 | 68948 | 1497 | 1496 | 0.06680% |
| `upper` | size | dsp-cityblock_distance | 98764 | 98764 | 1274 | 1273 | 0.07849% |
| `upper` | size | dsp-cmplx_dot_prod | 349214 | 349214 | 1913 | 1912 | 0.05227% |
| `upper` | size | dsp-cmplx_mag | 276687 | 276687 | 1901 | 1900 | 0.05260% |
| `upper` | size | dsp-cmplx_mag_squared | 179514 | 179514 | 1630 | 1629 | 0.06135% |
| `upper` | size | dsp-cmplx_mult_cmplx | 337342 | 337342 | 1878 | 1877 | 0.05325% |
| `upper` | size | dsp-conv | 1620667 | 1620667 | 1871 | 1870 | 0.05345% |
| `upper` | size | dsp-conv_partial | 1053891 | 1053891 | 1975 | 1974 | 0.05063% |
| `upper` | size | dsp-correlate | 1651511 | 1651511 | 2117 | 2116 | 0.04724% |
| `upper` | size | dsp-dot_prod | 177309 | 177309 | 1667 | 1666 | 0.05999% |
| `upper` | size | dsp-entropy | 4120078 | 4120078 | 3129 | 3128 | 0.03196% |
| `upper` | size | dsp-euclidean_distance | 258319 | 258319 | 1959 | 1958 | 0.05105% |
| `upper` | size | dsp-fir | 707940 | 707940 | 1976 | 1975 | 0.05061% |
| `upper` | size | dsp-fir_decimate | 356865 | 356865 | 2299 | 2298 | 0.04350% |
| `upper` | size | dsp-fir_interpolate | 1410497 | 1410497 | 2093 | 2092 | 0.04778% |
| `upper` | size | dsp-fir_lattice | 1543660 | 1543660 | 2023 | 2022 | 0.04943% |
| `upper` | size | dsp-iir_lattice | 2524420 | 2524420 | 2211 | 2210 | 0.04523% |
| `upper` | size | dsp-logsumexp | 1755737 | 1755737 | 3770 | 3769 | 0.02653% |
| `upper` | size | dsp-mat_add | 25779 | 25779 | 1372 | 1371 | 0.07289% |
| `upper` | size | dsp-mat_cmplx_mult | 356172 | 356172 | 2248 | 2247 | 0.04448% |
| `upper` | size | dsp-mat_mult | 87025 | 87025 | 1991 | 1990 | 0.05023% |
| `upper` | size | dsp-mat_sub | 26198 | 26198 | 1391 | 1390 | 0.07189% |
| `upper` | size | dsp-mat_vec_mult | 46508 | 46508 | 2570 | 2569 | 0.03891% |
| `upper` | size | dsp-offset | 68649 | 68649 | 1155 | 1154 | 0.08658% |
| `upper` | size | dsp-power | 186935 | 186935 | 1584 | 1583 | 0.06313% |
| `upper` | size | dsp-quaternion2rotation | 771469 | 771469 | 2529 | 2528 | 0.03954% |
| `upper` | size | dsp-quaternion_norm | 233022 | 233022 | 2032 | 2031 | 0.04921% |
| `upper` | size | dsp-quaternion_product | 682648 | 682648 | 2404 | 2403 | 0.04160% |
| `upper` | size | dsp-sub | 73431 | 73431 | 1245 | 1244 | 0.08032% |
| `upper` | size | ex-all-your-base | 14299013 | 14299013 | 6332 | 6331 | 0.01579% |
| `upper` | size | ex-allergies | 71199 | 70839 | 3177 | 3176 | 0.03148% |
| `upper` | size | ex-atbash-cipher | 625960 | 625174 | 1993 | 1991 | 0.10035% |
| `upper` | size | ex-isogram | 116029 | 116085 | 1343 | 1345 | -0.14892% |
| `upper` | size | ex-largest-series-product | 8024733 | 8024391 | 2234 | 2232 | 0.08953% |
| `upper` | size | ex-leap | 17219 | 17255 | 904 | 907 | -0.33186% |
| `upper` | size | ex-list-ops | 496592 | 496577 | 5136 | 5135 | 0.01947% |
| `upper` | size | ex-luhn | 130766 | 130756 | 1868 | 1868 | 0.00000% |
| `upper` | size | ex-matching-brackets | 90805 | 89872 | 1536 | 1530 | 0.39062% |
| `upper` | size | ex-meetup | 15661178 | 15661151 | 8165 | 8163 | 0.02449% |
| `upper` | size | ex-pangram | 223005 | 223007 | 1440 | 1440 | 0.00000% |
| `upper` | size | ex-run-length-encoding | 4424888 | 4424852 | 7791 | 7790 | 0.01284% |
| `upper` | size | ex-say | 17192731 | 17192725 | 12438 | 12437 | 0.00804% |
| `upper` | size | ex-sublist | 61467 | 61517 | 1808 | 1809 | -0.05531% |
| `upper` | size | ex-wordy | 593386 | 593418 | 4435 | 4436 | -0.02255% |
| `upper` | size | ex-zebra-puzzle | 411564169 | 412152649 | 1925 | 1927 | -0.10390% |
| `upper` | size | floor | 332199 | 332199 | 3255 | 3254 | 0.03072% |
| `upper` | size | hangman | 355464 | 355461 | 6078 | 6077 | 0.01645% |
| `upper` | size | inet_addr | 124604 | 124598 | 1139 | 1138 | 0.08780% |
| `upper` | size | pow_zi | 1181396 | 1181396 | 2104 | 2103 | 0.04753% |
| `upper` | size | ray-FloatEquals | 19421 | 19421 | 2218 | 2217 | 0.04509% |
| `upper` | size | ray-Lerp | 16987 | 16987 | 1467 | 1466 | 0.06817% |
| `upper` | size | ray-MatrixAdd | 56195 | 56195 | 2524 | 2523 | 0.03962% |
| `upper` | size | ray-MatrixCompose | 528713 | 528713 | 6615 | 6614 | 0.01512% |
| `upper` | size | ray-MatrixDeterminant | 95547 | 95547 | 3241 | 3240 | 0.03085% |
| `upper` | size | ray-MatrixMultiply | 262448 | 262448 | 5146 | 5145 | 0.01943% |
| `upper` | size | ray-MatrixRotateXYZ | 1140940 | 1140940 | 4592 | 4591 | 0.02178% |
| `upper` | size | ray-MatrixRotateZYX | 1133828 | 1133828 | 4690 | 4689 | 0.02132% |
| `upper` | size | ray-MatrixSubtract | 58523 | 58523 | 2543 | 2542 | 0.03932% |
| `upper` | size | ray-MatrixTrace | 10933 | 10933 | 1351 | 1350 | 0.07402% |
| `upper` | size | ray-QuaternionFromEuler | 957497 | 957497 | 4270 | 4269 | 0.02342% |
| `upper` | size | ray-QuaternionLerp | 61429 | 61429 | 1901 | 1900 | 0.05260% |
| `upper` | size | ray-QuaternionMultiply | 69302 | 69302 | 2454 | 2453 | 0.04075% |
| `upper` | size | ray-QuaternionToEuler | 239363 | 239363 | 5035 | 5034 | 0.01986% |
| `upper` | size | ray-QuaternionToMatrix | 187906 | 187906 | 2452 | 2451 | 0.04078% |
| `upper` | size | ray-Vector2Angle | 85867 | 85867 | 4053 | 4052 | 0.02467% |
| `upper` | size | ray-Vector2CrossProduct | 23533 | 23533 | 1550 | 1549 | 0.06452% |
| `upper` | size | ray-Vector2LineAngle | 155756 | 155756 | 4110 | 4109 | 0.02433% |
| `upper` | size | ray-Vector2Rotate | 497458 | 497458 | 3887 | 3886 | 0.02573% |
| `upper` | size | ray-Vector3Angle | 359335 | 359335 | 4663 | 4662 | 0.02145% |
| `upper` | size | ray-Vector3CrossProduct | 69795 | 69795 | 1808 | 1807 | 0.05531% |
| `upper` | size | ray-Vector3CubicHermite | 378748 | 378748 | 3091 | 3090 | 0.03235% |
| `upper` | size | ray-Vector3Distance | 55892 | 55892 | 1991 | 1990 | 0.05023% |
| `upper` | size | ray-Vector3DotProduct | 33419 | 33419 | 1634 | 1633 | 0.06120% |
| `upper` | size | ray-Vector3Length | 47529 | 47529 | 1822 | 1821 | 0.05488% |
| `upper` | size | ray-Vector3Lerp | 49565 | 49565 | 1781 | 1780 | 0.05615% |
| `upper` | size | ray-Vector3Perpendicular | 34268 | 34268 | 2128 | 2127 | 0.04699% |
| `upper` | size | ray-Vector3Reflect | 99736 | 99736 | 1876 | 1875 | 0.05330% |
| `upper` | size | ray-Vector3Refract | 188384 | 188384 | 2607 | 2606 | 0.03836% |
| `upper` | size | ray-Vector3RotateByQuaternion | 180693 | 180693 | 3370 | 3369 | 0.02967% |
| `upper` | size | ray-Vector3Transform | 74817 | 74817 | 2369 | 2368 | 0.04221% |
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
