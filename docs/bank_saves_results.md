# Individual optimization results

[Decisions](bank_saves.md) · [Measurements](../bench/results/bank_saves.csv.gz)

Both arms use the same isolated compiler. Only the control adds `--no-bank-saves`. Positive savings are improvements. Wins and the 1% rule use speed cycles or size image bytes. The sensitivity column replaces the two biggest wins with ties. Only the full result determines whether the threshold is met.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | Without top two gains | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| bank-saves | speed | 500 | 120 | 0 | 0.15264% | 0.04137% | 0.13741% | No |
| bank-saves | size | 500 | 14 | 0 | 0.00241% | 0.00235% | 0.00180% | No |

## Results by source family

| Trial | Preset | Family | Programs | Family saving | Rest of suite |
| --- | --- | --- | ---: | ---: | ---: |
| bank-saves | speed | unix | 138 | 0.17269% | 0.14500% |
| bank-saves | speed | ray | 63 | 0.46277% | 0.10785% |
| bank-saves | speed | dsp | 82 | 0.08232% | 0.16643% |
| bank-saves | speed | algo | 136 | 0.04211% | 0.19391% |
| bank-saves | speed | ex | 52 | 0.12510% | 0.15584% |
| bank-saves | speed | lib | 29 | 0.14864% | 0.15289% |
| bank-saves | size | unix | 138 | 0.00224% | 0.00239% |
| bank-saves | size | ray | 63 | 0.00584% | 0.00185% |
| bank-saves | size | dsp | 82 | 0.00608% | 0.00162% |
| bank-saves | size | algo | 136 | 0.00000% | 0.00323% |
| bank-saves | size | ex | 52 | 0.00000% | 0.00263% |
| bank-saves | size | lib | 29 | 0.00000% | 0.00250% |

## All changed executables

V7 `exp` produced the known mismatch throughout and has no score. Every other omitted pair had identical executable hashes.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `bank-saves` | speed | algo-20 | 8585 | 8507 | 844 | 844 | 0.90856% |
| `bank-saves` | speed | algo-28 | 10732 | 10472 | 545 | 545 | 2.42266% |
| `bank-saves` | speed | algo-4 | 28275 | 28262 | 6186 | 6186 | 0.04598% |
| `bank-saves` | speed | algo-50 | 12246 | 12233 | 4906 | 4906 | 0.10616% |
| `bank-saves` | speed | algo-647 | 34041 | 33404 | 461 | 461 | 1.87127% |
| `bank-saves` | speed | algo-79 | 28303 | 28212 | 1281 | 1281 | 0.32152% |
| `bank-saves` | speed | atan | 688675 | 688369 | 6513 | 6513 | 0.04443% |
| `bank-saves` | speed | atof | 134321 | 133508 | 7238 | 7238 | 0.60527% |
| `bank-saves` | speed | awk-fields | 1461283 | 1458748 | 5961 | 5961 | 0.17348% |
| `bank-saves` | speed | c_cos | 1017130 | 1016586 | 11350 | 11350 | 0.05348% |
| `bank-saves` | speed | c_div | 257558 | 256570 | 7480 | 7480 | 0.38360% |
| `bank-saves` | speed | c_log | 880673 | 880401 | 10350 | 10350 | 0.03089% |
| `bank-saves` | speed | c_sin | 1016909 | 1016365 | 11350 | 11350 | 0.05350% |
| `bank-saves` | speed | c_sqrt | 383860 | 383484 | 6203 | 6203 | 0.09795% |
| `bank-saves` | speed | cabs | 465687 | 465466 | 6456 | 6456 | 0.04746% |
| `bank-saves` | speed | cb | 135173 | 134406 | 3208 | 3208 | 0.56742% |
| `bank-saves` | speed | checkeq | 179727 | 178245 | 1721 | 1721 | 0.82458% |
| `bank-saves` | speed | comm | 72496 | 72353 | 1276 | 1276 | 0.19725% |
| `bank-saves` | speed | dsp-biquad_cascade_df1 | 344455 | 340103 | 5546 | 5546 | 1.26345% |
| `bank-saves` | speed | dsp-biquad_cascade_stereo_df2T | 322244 | 320068 | 5802 | 5802 | 0.67526% |
| `bank-saves` | speed | dsp-blackman_harris_92db | 2589801 | 2588700 | 7900 | 7900 | 0.04251% |
| `bank-saves` | speed | dsp-canberra_distance | 151841 | 151297 | 2230 | 2228 | 0.35827% |
| `bank-saves` | speed | dsp-cmplx_mag | 147875 | 147603 | 4461 | 4461 | 0.18394% |
| `bank-saves` | speed | dsp-cmplx_mag_squared | 51021 | 50749 | 4202 | 4202 | 0.53311% |
| `bank-saves` | speed | dsp-cmplx_mult_cmplx | 76095 | 75551 | 5034 | 5034 | 0.71490% |
| `bank-saves` | speed | dsp-hft90d | 3455931 | 3454286 | 8156 | 8156 | 0.04760% |
| `bank-saves` | speed | dsp-jensenshannon_distance | 1962370 | 1962162 | 7525 | 7525 | 0.01060% |
| `bank-saves` | speed | dsp-nuttall3 | 1639391 | 1638834 | 7900 | 7900 | 0.03398% |
| `bank-saves` | speed | dsp-quaternion2rotation | 178745 | 177889 | 5994 | 5994 | 0.47889% |
| `bank-saves` | speed | dsp-quaternion_inverse | 128558 | 128150 | 5738 | 5738 | 0.31737% |
| `bank-saves` | speed | dsp-quaternion_norm | 88057 | 87649 | 5229 | 5229 | 0.46334% |
| `bank-saves` | speed | dsp-quaternion_normalize | 177714 | 177306 | 5997 | 5997 | 0.22958% |
| `bank-saves` | speed | dsp-quaternion_product | 137097 | 135465 | 6058 | 5802 | 1.19040% |
| `bank-saves` | speed | dsp-welch | 112631 | 112423 | 5674 | 5674 | 0.18467% |
| `bank-saves` | speed | ecvt | 160963 | 160924 | 7455 | 7455 | 0.02423% |
| `bank-saves` | speed | ex-hamming | 19751 | 19400 | 791 | 791 | 1.77713% |
| `bank-saves` | speed | ex-intergalactic-transmission | 686713 | 684997 | 3851 | 3851 | 0.24989% |
| `bank-saves` | speed | ex-pascals-triangle | 304228 | 303188 | 4167 | 4167 | 0.34185% |
| `bank-saves` | speed | ex-phone-number | 292538 | 290276 | 3326 | 3326 | 0.77323% |
| `bank-saves` | speed | ex-rail-fence-cipher | 92369 | 91056 | 1971 | 1971 | 1.42147% |
| `bank-saves` | speed | ex-say | 4979084 | 4978876 | 19515 | 19515 | 0.00418% |
| `bank-saves` | speed | ex-space-age | 79723 | 79645 | 3452 | 3452 | 0.09784% |
| `bank-saves` | speed | ex-variable-length-quantity | 98366 | 96598 | 3664 | 3664 | 1.79737% |
| `bank-saves` | speed | fgrep | 521822 | 516050 | 4907 | 4907 | 1.10612% |
| `bank-saves` | speed | fortune | 252941 | 248658 | 2628 | 2626 | 1.69328% |
| `bank-saves` | speed | grep | 696885 | 696872 | 6075 | 6075 | 0.00187% |
| `bank-saves` | speed | hangman | 338532 | 338051 | 9319 | 9319 | 0.14208% |
| `bank-saves` | speed | head | 30215 | 29747 | 875 | 875 | 1.54890% |
| `bank-saves` | speed | icvt | 285030 | 283405 | 978 | 978 | 0.57012% |
| `bank-saves` | speed | j0 | 828112 | 828112 | 10223 | 10223 | 0.00000% |
| `bank-saves` | speed | j1 | 852124 | 851614 | 10223 | 10223 | 0.05985% |
| `bank-saves` | speed | join | 230831 | 229310 | 4145 | 4145 | 0.65892% |
| `bank-saves` | speed | lib-atof | 169099 | 169086 | 9767 | 9767 | 0.00769% |
| `bank-saves` | speed | lib-memcmp | 9497 | 9146 | 609 | 609 | 3.69590% |
| `bank-saves` | speed | lib-strtol | 41209 | 41092 | 3561 | 3561 | 0.28392% |
| `bank-saves` | speed | lib-strtoul | 40727 | 40623 | 3464 | 3464 | 0.25536% |
| `bank-saves` | speed | log | 613457 | 612437 | 6761 | 6761 | 0.16627% |
| `bank-saves` | speed | look | 88302 | 88263 | 1506 | 1506 | 0.04417% |
| `bank-saves` | speed | number | 102998 | 102764 | 5665 | 5665 | 0.22719% |
| `bank-saves` | speed | od | 654061 | 652618 | 2998 | 2998 | 0.22062% |
| `bank-saves` | speed | pow_di | 359053 | 358728 | 4917 | 4917 | 0.09052% |
| `bank-saves` | speed | pow_ii | 395293 | 395046 | 2555 | 2555 | 0.06249% |
| `bank-saves` | speed | pow_zi | 217094 | 215326 | 5432 | 5432 | 0.81439% |
| `bank-saves` | speed | qsort | 119642 | 118550 | 857 | 857 | 0.91272% |
| `bank-saves` | speed | ray-FloatEquals | 9031 | 8997 | 5262 | 5262 | 0.37648% |
| `bank-saves` | speed | ray-MatrixAdd | 36645 | 36619 | 2811 | 2811 | 0.07095% |
| `bank-saves` | speed | ray-MatrixDeterminant | 30841 | 30059 | 6762 | 6762 | 2.53559% |
| `bank-saves` | speed | ray-MatrixFrustum | 60528 | 60324 | 6210 | 6210 | 0.33703% |
| `bank-saves` | speed | ray-MatrixInvert | 98209 | 96543 | 10346 | 10090 | 1.69638% |
| `bank-saves` | speed | ray-MatrixLookAt | 132790 | 132246 | 7761 | 7761 | 0.40967% |
| `bank-saves` | speed | ray-MatrixMultiply | 83395 | 81659 | 9642 | 9642 | 2.08166% |
| `bank-saves` | speed | ray-MatrixOrtho | 58769 | 58667 | 2719 | 2713 | 0.17356% |
| `bank-saves` | speed | ray-MatrixPerspective | 88331 | 88127 | 8650 | 8650 | 0.23095% |
| `bank-saves` | speed | ray-MatrixRotate | 220676 | 220404 | 10434 | 10434 | 0.12326% |
| `bank-saves` | speed | ray-MatrixRotateXYZ | 253688 | 253552 | 8924 | 8924 | 0.05361% |
| `bank-saves` | speed | ray-MatrixRotateZYX | 250134 | 249998 | 8924 | 8924 | 0.05437% |
| `bank-saves` | speed | ray-MatrixSubtract | 37393 | 37367 | 2819 | 2819 | 0.06953% |
| `bank-saves` | speed | ray-MatrixTrace | 6507 | 6439 | 1632 | 1628 | 1.04503% |
| `bank-saves` | speed | ray-Normalize | 8977 | 8943 | 1859 | 1857 | 0.37875% |
| `bank-saves` | speed | ray-QuaternionCubicHermiteSpline | 84167 | 83984 | 8817 | 8561 | 0.21742% |
| `bank-saves` | speed | ray-QuaternionFromAxisAngle | 131253 | 131083 | 9666 | 9666 | 0.12952% |
| `bank-saves` | speed | ray-QuaternionFromEuler | 200901 | 200765 | 8668 | 8668 | 0.06770% |
| `bank-saves` | speed | ray-QuaternionFromVector3ToVector3 | 73257 | 72883 | 7519 | 7519 | 0.51053% |
| `bank-saves` | speed | ray-QuaternionMultiply | 20351 | 19943 | 5706 | 5706 | 2.00482% |
| `bank-saves` | speed | ray-QuaternionNlerp | 51875 | 51671 | 6737 | 6737 | 0.39325% |
| `bank-saves` | speed | ray-QuaternionNormalize | 33161 | 33059 | 5949 | 5949 | 0.30759% |
| `bank-saves` | speed | ray-QuaternionSlerp | 129534 | 129215 | 12697 | 12441 | 0.24627% |
| `bank-saves` | speed | ray-QuaternionToEuler | 56681 | 56485 | 10908 | 10908 | 0.34579% |
| `bank-saves` | speed | ray-QuaternionToMatrix | 47313 | 47196 | 5946 | 5946 | 0.24729% |
| `bank-saves` | speed | ray-Remap | 13107 | 13039 | 5182 | 5182 | 0.51881% |
| `bank-saves` | speed | ray-Vector2Angle | 24050 | 23982 | 8927 | 8927 | 0.28274% |
| `bank-saves` | speed | ray-Vector2CrossProduct | 5003 | 4969 | 4666 | 4666 | 0.67959% |
| `bank-saves` | speed | ray-Vector2Rotate | 107185 | 107117 | 8156 | 8156 | 0.06344% |
| `bank-saves` | speed | ray-Vector3Angle | 106661 | 106423 | 9450 | 9450 | 0.22314% |
| `bank-saves` | speed | ray-Vector3Barycenter | 57487 | 56977 | 7258 | 7002 | 0.88716% |
| `bank-saves` | speed | ray-Vector3ClampValue | 26304 | 26236 | 6209 | 6209 | 0.25852% |
| `bank-saves` | speed | ray-Vector3CrossProduct | 14041 | 13939 | 4930 | 4930 | 0.72644% |
| `bank-saves` | speed | ray-Vector3CubicHermite | 65918 | 65369 | 6750 | 6750 | 0.83285% |
| `bank-saves` | speed | ray-Vector3Distance | 24569 | 24501 | 4421 | 4421 | 0.27677% |
| `bank-saves` | speed | ray-Vector3DotProduct | 6236 | 6168 | 4674 | 4674 | 1.09044% |
| `bank-saves` | speed | ray-Vector3Length | 19090 | 19022 | 4921 | 4921 | 0.35621% |
| `bank-saves` | speed | ray-Vector3MoveTowards | 51860 | 51792 | 6473 | 6473 | 0.13112% |
| `bank-saves` | speed | ray-Vector3Normalize | 29625 | 29557 | 5689 | 5689 | 0.22954% |
| `bank-saves` | speed | ray-Vector3Perpendicular | 12439 | 12269 | 5456 | 5456 | 1.36667% |
| `bank-saves` | speed | ray-Vector3Project | 21542 | 21406 | 5698 | 5698 | 0.63132% |
| `bank-saves` | speed | ray-Vector3Reflect | 15147 | 15079 | 5186 | 5186 | 0.44893% |
| `bank-saves` | speed | ray-Vector3Refract | 43093 | 42889 | 6217 | 6217 | 0.47339% |
| `bank-saves` | speed | ray-Vector3Reject | 24895 | 24759 | 5698 | 5698 | 0.54629% |
| `bank-saves` | speed | ray-Vector3RotateByAxisAngle | 138244 | 137972 | 10446 | 10446 | 0.19675% |
| `bank-saves` | speed | ray-Vector3RotateByQuaternion | 42575 | 41453 | 7238 | 7238 | 2.63535% |
| `bank-saves` | speed | ray-Vector3Transform | 20104 | 19798 | 5750 | 5494 | 1.52209% |
| `bank-saves` | speed | ray-Wrap | 12382 | 12314 | 6316 | 6316 | 0.54918% |
| `bank-saves` | speed | refer-shell | 240335 | 231235 | 343 | 343 | 3.78638% |
| `bank-saves` | speed | sinh | 882835 | 882506 | 7727 | 7727 | 0.03727% |
| `bank-saves` | speed | soelim | 143706 | 140326 | 1292 | 1292 | 2.35202% |
| `bank-saves` | speed | sort-lines | 403488 | 402188 | 1965 | 1965 | 0.32219% |
| `bank-saves` | speed | tanh | 1512900 | 1512390 | 8700 | 8700 | 0.03371% |
| `bank-saves` | speed | tr | 329341 | 329003 | 1663 | 1663 | 0.10263% |
| `bank-saves` | speed | unexpand | 177629 | 174743 | 1077 | 1077 | 1.62473% |
| `bank-saves` | speed | uudecode | 72461 | 70472 | 726 | 726 | 2.74492% |
| `bank-saves` | speed | uuencode | 476648 | 470876 | 2835 | 2835 | 1.21096% |
| `bank-saves` | size | atan | 2834184 | 2833878 | 2652 | 2650 | 0.07541% |
| `bank-saves` | size | c_log | 3674943 | 3674671 | 4468 | 4466 | 0.04476% |
| `bank-saves` | size | dsp-canberra_distance | 275128 | 274584 | 1914 | 1912 | 0.10449% |
| `bank-saves` | size | dsp-cmplx_mag | 276471 | 276199 | 1822 | 1820 | 0.10977% |
| `bank-saves` | size | dsp-cmplx_mag_squared | 179298 | 179026 | 1551 | 1549 | 0.12895% |
| `bank-saves` | size | dsp-jensenshannon_distance | 7664609 | 7664575 | 4003 | 4001 | 0.04996% |
| `bank-saves` | size | dsp-kullback_leibler | 3745404 | 3744860 | 3563 | 3561 | 0.05613% |
| `bank-saves` | size | dsp-nuttall3 | 7735585 | 7735041 | 4056 | 4054 | 0.04931% |
| `bank-saves` | size | fortune | 364236 | 363658 | 2321 | 2319 | 0.08617% |
| `bank-saves` | size | ray-FloatEquals | 19205 | 19171 | 2139 | 2137 | 0.09350% |
| `bank-saves` | size | ray-Normalize | 15355 | 15321 | 1446 | 1444 | 0.13831% |
| `bank-saves` | size | ray-Vector2CrossProduct | 23317 | 23283 | 1471 | 1469 | 0.13596% |
| `bank-saves` | size | sinh | 4289469 | 4289231 | 3844 | 3842 | 0.05203% |
| `bank-saves` | size | tanh | 5165423 | 5164913 | 3904 | 3902 | 0.05123% |
