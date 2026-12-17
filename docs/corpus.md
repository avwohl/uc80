# 500 measured CP/M programs

[Current comparisons](corpus_peers.md) · [Latest measurements](address_results.md) · [Original baseline](corpus_results.md) · [First five trials](corpus_trials.md) · [Retention policy](optimization_policy.md) · [Required checks](../AGENTS.md)

uc80 compiles and runs **501 inputs in both presets**. The latest
[paired archive](../bench/results/address_trials.csv.gz) contains all 501
builds for each preset under `policy-on`. Only V7 `exp` missed the
reference. The [driver analysis](address_results.md#sensitivity-to-the-output-driver)
separates 310 programs that share a line-ending call from 190 others.

## Original baseline

At the
[pre-trial revision](https://github.com/avwohl/uc80/tree/7557374),
500 matched the reference output in both builds. Each preset produced
500 distinct correct COM files. All 278 historical measurements,
including the two known V7 `exp` failures, match the
[previous survey](early_unix/optimization_survey.md). No case depends
on how another Z80 compiler performs.

| Input family | Run | Scored per preset | What runs |
|---|---:|---:|---|
| [V7 Unix and BSD](early_unix.md) | 139 | 138 | Commands, games, application extracts and library functions |
| [TheAlgorithms/C](https://github.com/TheAlgorithms/C) | 136 | 136 | String, tree, list, array and numeric algorithms, one implementation per problem |
| [CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP) | 82 | 82 | Portable scalar floating-point filters, statistics, transforms, distances and sorts |
| [raylib](https://github.com/raysan5/raylib) | 63 | 63 | Individual raymath operations on vectors, matrices, quaternions and scalars |
| [Exercism C](https://github.com/exercism/c) | 52 | 52 | Reference solutions with upstream example tests and a small assertion runner |
| [Embedded Artistry libc](https://github.com/embeddedartistry/libc) | 29 | 29 | String and memory routines, conversions, search and sort |
| **Total** | **501** | **500** | **1,000 scored builds** |

Each row in the [detailed report](corpus_results.md) represents a
separate C program. A library case exercises a function and its required
helpers with a caller that makes the result observable. Repeating a call,
changing a data set or using the other preset earns no extra vote. Shared
drivers and dependencies still create correlations. The specialized
optimization rule requires separate review of the implementations that
improved. Benchmark programs and supplemental probes stay separate.

## Reproduce the baseline or test a change

Run in the repository root. The first two commands are offline. For
fresh builds install uc80 from the checkout and set up `Z88DK` as in
[the Unix instructions](early_unix.md). The host check needs a native
C compiler. Preparation downloads the source archives on first use.

```sh
python3 bench/corpus.py --saved
python3 bench/corpus_report.py
python3 bench/corpus.py --prepare
python3 bench/corpus.py --host
python3 bench/corpus.py --check -j 4 -o bench/_work/current.csv.gz
```

Use `--check --disable NAME` to run a second build of every program with
only `--no-NAME` added. Use `--saved PATH --disable NAME` to verify its
compressed CSV and recalculate the paired results. CI and the project
checks now run the full inventory. The older reports preserve their
original sources, results and denominators.

The [download list](../bench/modern/__init__.py) fixes revisions and
SHA-256 digests so trials can be repeated. These are test fixtures.
To refresh a project, update the revision and digest together, review
the [port and caller](../bench/modern/), and independently validate each
new [source hash and expected output](../bench/modern/golden.json).
The runner never learns answers from uc80. Source archives, generated
ports and executables stay under the ignored `bench/_work/early/`.
`--prepare` writes the inspected C files in `expanded/sources/`.
Upstream licenses apply to the original files.

## Measurement boundaries

- Both builds run on the CP/M emulator. Cycles include startup, the
  driver, computation and output. Image size includes linked code and
  initialized data. Report BSS separately. Check the loaded COM extent
  and the image plus BSS from `0x0100` against the entry stack at
  `0xC9FE`, reserving 2 KiB. The largest baseline image plus BSS was
  20,034 bytes (`ex-say`, speed). The static check does not measure peak
  heap or stack use. All scored cases also completed in the emulator.
- Pass the same relative filename, `unix.c`, to each build. Three cases
  (`ex-linked-list`, `ex-yacht`, `ex-zebra-puzzle`) use `assert`, which
  embeds the source filename. Those builds were repeated to remove a
  spurious size difference caused by different control directory names.
- Native `cc -std=c99 -O0 -fno-builtin` supplies the independent reference.
  During selection all 362 modern ports also reproduced their output
  with Clang address and undefined-behavior sanitizers at `-O1` with
  leak detection disabled. Neither check proves correctness for other data.
- The DSP and raymath callers check rounded binary32 results using
  the sign, exponent and top 11 fraction bits. This tolerates small
  numerical differences and cannot detect every low-bit error. Integer
  callers can print four letters per 16-bit word to avoid the cost of a
  decimal formatter. Exercism cases enable skipped example tests and
  report the number of successful assertions.
- The matching historical V7 `exp` discrepancy (2116 vs 2117) is
  checked against its recorded output and gets no timing credit. A
  changed failure, another mismatch, missing result or timeout makes the
  check fail. Two long Exercism cases, `prime-factors` and `zebra-puzzle`,
  exceeded six wall-clock seconds under load. Both passed with the same
  binaries and a 60-second emulator allowance. Target cycles are unchanged.

## Selection limits

The inventory was fixed before evaluating new passes. It favors portable
C with deterministic inputs and working output checks. It measures the
complete executable, so a large change in a small function may have a
small effect on the result. These timings cannot predict the performance
of the entire upstream applications.

Examples left out during screening include TheAlgorithms problem 5 and
Exercism `word-count` (host sanitizer failures), raymath `QuaternionInvert`
and libc `strpbrk` (different output in speed mode), and CMSIS-DSP
`nuttall4` (a rounded value differed). The cause of those output
differences is unresolved. We also excluded duplicate programs and trivial
exercises such as `hello-world`. These are admission decisions for new
inputs. Once admitted, a program must remain in the checks even if it
subsequently fails.
