# Test every program

For every change, run the full project test suite and all the test programs.
Focused tests are useful during development. Always include the following
checks before finishing.

```sh
python3 -m pytest tests/
python3 bench/early.py --check
python3 bench/check_modbus.py
python3 bench/check_z80_bench.py --source snapshot
```

The early Unix check runs all 139 historical inputs with both uc80
presets, including programs excluded from comparisons because a peer
failed. Keep new programs in the full run as the collection grows.
See [the setup and source recipes](docs/early_unix.md) for the tools and
verified downloads. Report any skipped checks, mismatches or regressions.
Keep the original sources, generated ports and build artifacts in the
ignored work directory. Do not change reference outputs to hide failures.
