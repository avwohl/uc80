# Individual optimization results

[Decisions](region_allocation.md) · [Measurements](../bench/results/region_ir.csv.gz)

Both builds use the same temporary compiler. The control adds `--no-region-ir`. Positive savings are improvements. Wins and the 1% rule use speed cycles or size image bytes. The sensitivity column replaces the two biggest wins with ties. Only the full result determines whether the threshold is met.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Bytes saved | Without top two gains | ≥1% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| region-ir | speed | 500 | 5 | 3 | -0.03284% | -0.05953% | -0.04959% | No |
| region-ir | size | 500 | 0 | 10 | 0.29920% | -0.05111% | -0.05111% | No |

## Results by source family

| Trial | Preset | Family | Programs | Family saving | Rest of suite |
| --- | --- | --- | ---: | ---: | ---: |
| region-ir | speed | unix | 138 | -0.09797% | -0.00802% |
| region-ir | speed | ray | 63 | 0.00000% | -0.03757% |
| region-ir | speed | dsp | 82 | 0.00000% | -0.03928% |
| region-ir | speed | algo | 136 | 0.00000% | -0.04511% |
| region-ir | speed | ex | 52 | -0.05697% | -0.03004% |
| region-ir | speed | lib | 29 | 0.00203% | -0.03498% |
| region-ir | size | unix | 138 | -0.15727% | -0.01067% |
| region-ir | size | ray | 63 | 0.00000% | -0.05848% |
| region-ir | size | dsp | 82 | 0.00000% | -0.06114% |
| region-ir | size | algo | 136 | 0.00000% | -0.07021% |
| region-ir | size | ex | 52 | -0.01471% | -0.05534% |
| region-ir | size | lib | 29 | -0.10686% | -0.04768% |

## All changed executables

V7 `exp` produced the known mismatch throughout and has no score. Every other omitted pair had identical executable hashes.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `region-ir` | speed | ex-reverse-string | 20195 | 20802 | 915 | 924 | -3.00569% |
| `region-ir` | speed | l3 | 29267 | 29015 | 206 | 239 | 0.86104% |
| `region-ir` | speed | lib-strndup | 13612 | 13604 | 589 | 596 | 0.05877% |
| `region-ir` | speed | make-suffix | 16014 | 15982 | 556 | 571 | 0.19983% |
| `region-ir` | speed | s_copy | 86314 | 82154 | 367 | 369 | 4.81961% |
| `region-ir` | speed | strlen | 25616 | 32166 | 328 | 340 | -25.56996% |
| `region-ir` | speed | tsort | 73678 | 73811 | 1578 | 1593 | -0.18052% |
| `region-ir` | speed | uucp | 42947 | 41498 | 684 | 719 | 3.37393% |
| `region-ir` | size | colcrt | 3049214 | 1220452 | 1472 | 1485 | -0.88315% |
| `region-ir` | size | ex-reverse-string | 20526 | 20712 | 912 | 919 | -0.76754% |
| `region-ir` | size | l3 | 31833 | 29106 | 229 | 238 | -3.93013% |
| `region-ir` | size | lib-heapsort | 147943 | 147079 | 1492 | 1502 | -0.67024% |
| `region-ir` | size | lib-strndup | 14468 | 14194 | 488 | 500 | -2.45902% |
| `region-ir` | size | make-suffix | 18686 | 17895 | 388 | 400 | -3.09278% |
| `region-ir` | size | s_copy | 98544 | 83598 | 341 | 352 | -3.22581% |
| `region-ir` | size | strlen | 38654 | 32174 | 329 | 342 | -3.95137% |
| `region-ir` | size | tsort | 83011 | 82358 | 1528 | 1545 | -1.11257% |
| `region-ir` | size | uucp | 48550 | 44909 | 659 | 698 | -5.91806% |
