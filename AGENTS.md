# Test every program

For every change, run the full project test suite and all the test programs.
Focused tests are useful during development. Always include the following
checks before finishing.

```sh
python3 -m pytest tests/
python3 bench/early.py --check
python3 bench/corpus.py --check
python3 bench/check_modbus.py
python3 bench/check_loop_ir.py
python3 bench/check_loop_eval.py
python3 bench/check_call_eval.py
python3 bench/check_literal_output.py
python3 bench/check_z80_bench.py --source snapshot
```

The early Unix check runs all 139 historical inputs with both uc80
presets, including programs excluded from comparisons because a peer
failed. The corpus check also runs 862 modern inputs for 1,001 total
and 1,000 measured pairs per preset. Keep new programs in the full run
as the collection grows. The [call evaluation check](docs/optimization_next.md)
runs additional source extracts with fixed, volatile and runtime inputs
separately from the 1,000 scored pairs. The [output check](docs/address_optimization.md)
uses four unedited external C tests with their own expected outputs.
See [the full inventory](docs/corpus.md).
See [the setup and source recipes](docs/early_unix.md) for the tools and
verified downloads. Report any skipped checks, mismatches or regressions.
Keep the original sources, generated ports and build artifacts in the
ignored work directory. Do not change reference outputs to hide failures.

## Deciding which optimizations to keep

Apply the [optimization policy](docs/optimization_policy.md) to each
optimization individually. Compare enabled and disabled builds of every
program with everything else fixed. For speed measure cycles. For size
measure image bytes.

- Record established, published general methods separately. Cite the
  method and check that the code implements it. Show the 1% result
  for each preset. A published method can stay below 1%.
- Other general optimizations need at least a 1% geometric mean reduction.
- Specialized optimizations need at least a 5% reduction on each of at
  least three independent non-benchmark programs.
- Accept no correctness regressions. Reject benchmark-specific shortcuts
  regardless of their measured performance.

Record the classification, control, evidence and tradeoffs in Markdown.
Use `bench/corpus.py --check --disable NAME` for an enabled versus
`--no-NAME` comparison. It uses the exact thresholds from
`bench/retention_report.py` across the full inventory. Review
the source and independence of the examples. A preset comparison or a
win against a peer cannot establish the effect of a single optimization.
