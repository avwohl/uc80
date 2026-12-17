# Individual optimization results

[Decisions](loop_state.md) · [Measurements](../bench/results/loop_state.csv.gz)

Both arms use the same isolated compiler. Only the control adds `--no-loop-state`. Positive savings are improvements. Wins and the 1% rule use speed cycles or size image bytes. The sensitivity column replaces the two biggest wins with ties. Only the full result determines whether the threshold is met.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | Without top two gains | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| loop-state | speed | 500 | 20 | 2 | 0.23790% | 0.00999% | 0.07885% | No |
| loop-state | size | 500 | 9 | 0 | 0.16503% | 0.01080% | 0.00322% | No |

## Results by source family

| Trial | Preset | Family | Programs | Family saving | Rest of suite |
| --- | --- | --- | ---: | ---: | ---: |
| loop-state | speed | unix | 138 | 0.37775% | 0.18454% |
| loop-state | speed | ray | 63 | 0.00000% | 0.27215% |
| loop-state | speed | dsp | 82 | 0.00000% | 0.28450% |
| loop-state | speed | algo | 136 | 0.11991% | 0.28195% |
| loop-state | speed | ex | 52 | 0.15554% | 0.24745% |
| loop-state | speed | lib | 29 | 1.45321% | 0.16258% |
| loop-state | size | unix | 138 | 0.00402% | 0.01338% |
| loop-state | size | ray | 63 | 0.00000% | 0.01236% |
| loop-state | size | dsp | 82 | 0.00000% | 0.01292% |
| loop-state | size | algo | 136 | 0.00698% | 0.01223% |
| loop-state | size | ex | 52 | 0.00208% | 0.01181% |
| loop-state | size | lib | 29 | 0.13056% | 0.00342% |

## All changed executables

V7 `exp` produced the known mismatch throughout and has no score. Every other omitted pair had identical executable hashes.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `loop-state` | speed | algo-119 | 23007 | 22508 | 468 | 467 | 2.16891% |
| `loop-state` | speed | algo-1769 | 15132 | 14728 | 566 | 565 | 2.66984% |
| `loop-state` | speed | algo-242 | 18893 | 18413 | 496 | 496 | 2.54062% |
| `loop-state` | speed | algo-283 | 11785 | 11681 | 378 | 377 | 0.88248% |
| `loop-state` | speed | algo-32 | 39134 | 38814 | 1165 | 1165 | 0.81770% |
| `loop-state` | speed | algo-434 | 13711 | 12767 | 357 | 356 | 6.88498% |
| `loop-state` | speed | algo-8 | 1064379 | 1064339 | 12454 | 12454 | 0.00376% |
| `loop-state` | speed | atoi | 7269 | 7397 | 431 | 431 | -1.76090% |
| `loop-state` | speed | atol | 43810 | 43938 | 2422 | 2422 | -0.29217% |
| `loop-state` | speed | awk-fields | 1461283 | 1461187 | 5961 | 5960 | 0.00657% |
| `loop-state` | speed | bcd | 544953 | 544719 | 937 | 936 | 0.04294% |
| `loop-state` | speed | ecvt | 160963 | 160869 | 7455 | 7455 | 0.05840% |
| `loop-state` | speed | ex-binary | 23662 | 22370 | 936 | 935 | 5.46023% |
| `loop-state` | speed | ex-rail-fence-cipher | 92369 | 91629 | 1971 | 1967 | 0.80113% |
| `loop-state` | speed | ex-variable-length-quantity | 98366 | 96732 | 3664 | 3664 | 1.66114% |
| `loop-state` | speed | lib-memchr | 11098 | 7259 | 421 | 411 | 34.59182% |
| `loop-state` | speed | lib-strchr | 50821 | 50821 | 1011 | 1011 | 0.00000% |
| `loop-state` | speed | lib-strchrnul | 71074 | 71074 | 997 | 997 | 0.00000% |
| `loop-state` | speed | lib-strcspn | 22759 | 22759 | 1378 | 1378 | 0.00000% |
| `loop-state` | speed | make-suffix | 16014 | 14642 | 556 | 555 | 8.56750% |
| `loop-state` | speed | mktemp | 12827 | 12289 | 374 | 373 | 4.19428% |
| `loop-state` | speed | qsort | 119642 | 119642 | 857 | 857 | 0.00000% |
| `loop-state` | speed | s_copy | 86314 | 85194 | 367 | 367 | 1.29759% |
| `loop-state` | speed | strcmp | 50672 | 34932 | 416 | 414 | 31.06252% |
| `loop-state` | speed | uniq | 190638 | 190422 | 2547 | 2547 | 0.11330% |
| `loop-state` | speed | uucp | 42947 | 41971 | 684 | 682 | 2.27257% |
| `loop-state` | size | algo-119 | 23754 | 23246 | 455 | 454 | 0.21978% |
| `loop-state` | size | algo-1769 | 15428 | 15204 | 555 | 554 | 0.18018% |
| `loop-state` | size | algo-283 | 11815 | 11711 | 379 | 378 | 0.26385% |
| `loop-state` | size | algo-434 | 13765 | 12821 | 352 | 351 | 0.28409% |
| `loop-state` | size | ex-binary | 24130 | 22778 | 927 | 926 | 0.10787% |
| `loop-state` | size | lib-memchr | 12003 | 8134 | 318 | 308 | 3.14465% |
| `loop-state` | size | lib-memcmp | 10783 | 9503 | 507 | 504 | 0.59172% |
| `loop-state` | size | make-suffix | 18686 | 17048 | 388 | 387 | 0.25773% |
| `loop-state` | size | mktemp | 13138 | 12562 | 337 | 336 | 0.29674% |
