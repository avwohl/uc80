# Results of five CP/M optimization trials

[Decisions and method](corpus_trials.md) · [Baseline by program](corpus_results.md) · [All measurements](../bench/results/corpus_trials.csv.gz)

Wins and losses use cycles for speed and image bytes for size. Both savings columns are geometric means across all correct pairs. A negative saving is a regression. The 5% count precedes independence review. Both builds of V7 `exp` produced the same known mismatch in each comparison.

| Trial | Preset | Pairs | Wins | Losses | Cycles saved | Image saved | ≥1% overall | ≥5% cases | Reviewed ≥5% | Rule |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| scan-loops | speed | 500 | 4 | 0 | 0.298% | -0.049% | No | 3 | 3 | Meets |
| scan-loops | size | 500 | 0 | 0 | 0.000% | 0.000% | No | 0 | 0 | Inactive |
| stride | speed | 500 | 1 | 0 | 0.010% | -0.00027% | No | 0 | 0 | Below |
| paths | size | 500 | 13 | 0 | 0.026% | 0.093% | No | 3 | 0 | Below |
| invariants | speed | 500 | 0 | 0 | 0.000% | 0.000% | No | 0 | 0 | Below |
| divpair | speed | 500 | 1 | 0 | 0.068% | 0.003% | No | 1 | 0 | Below |

## Every changed binary

Off is the control. On adds just the indicated optimization. The final column uses the preset’s primary measure. All omitted correct pairs have identical COM files.

| Trial | Preset | Program | Cycles off | Cycles on | Bytes off | Bytes on | Saved |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `scan-loops` | speed | index | 21599 | 19099 | 330 | 342 | 11.575% |
| `scan-loops` | speed | lib-memrchr | 9019 | 7240 | 416 | 448 | 19.725% |
| `scan-loops` | speed | lib-strrchr | 6059 | 5784 | 437 | 469 | 4.539% |
| `scan-loops` | speed | memchr | 61249 | 20289 | 379 | 405 | 66.875% |
| `stride` | speed | ex-diamond | 323744 | 308173 | 5253 | 5260 | 4.810% |
| `paths` | size | algo-1137 | 4075 | 3983 | 354 | 322 | 9.040% |
| `paths` | size | algo-50 | 56307 | 56277 | 1640 | 1620 | 1.220% |
| `paths` | size | cat | 127970 | 116040 | 989 | 948 | 4.146% |
| `paths` | size | comm | 73575 | 73536 | 1225 | 1180 | 3.673% |
| `paths` | size | expand | 164403 | 164349 | 1191 | 1176 | 1.259% |
| `paths` | size | fold | 136958 | 136958 | 938 | 920 | 1.919% |
| `paths` | size | fortune | 364236 | 362824 | 2321 | 2161 | 6.894% |
| `paths` | size | head | 30454 | 30454 | 850 | 807 | 5.059% |
| `paths` | size | rdwr | 138859 | 138034 | 491 | 477 | 2.851% |
| `paths` | size | sum | 347237 | 347237 | 3322 | 3273 | 1.475% |
| `paths` | size | tsort | 83011 | 83011 | 1528 | 1505 | 1.505% |
| `paths` | size | unexpand | 185693 | 185639 | 1045 | 1002 | 4.115% |
| `paths` | size | uuencode | 485324 | 485312 | 2836 | 2780 | 1.975% |
| `divpair` | speed | od | 654061 | 464504 | 2998 | 2953 | 28.982% |
