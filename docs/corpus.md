# 1,000 measured CP/M programs

The [program index](test_programs.md) lists all 1,000 scored programs.
Each entry gives the test ID, the original source file, a link to the
tested revision and a short description.

[Current review](speed_review.md) · [Full results](../bench/results/speed_corpus.csv.gz) · [Strength reduction](strength_reduction.md) · [0.11.0 review](retention_1000.md) · [Original peer comparison](corpus_peers.md) · [Retention policy](optimization_policy.md) · [Required checks](../AGENTS.md)

uc80 builds and runs **1,001 inputs per preset**. There are 139 historical
Unix inputs and 862 modern programs. The one known V7 `exp` discrepancy
stays in the run. Its unchanged incorrect output earns no timing credit.
The two presets together give 2,000 correct builds.

## Second group of 500

The [selection record](../bench/results/expansion_screen.csv) lists all
746 distinct candidates screened, recording the last attempted port of
each. We froze the [input hashes and expected outputs](../bench/expansion/golden.json)
on 18 December 2026 before any enabled-versus-disabled measurements on
this group. Its SHA-256 is
`8437e942bee5dbd09efee76101ccbc2289694da56d924a3763028acfbefd3932`.
These 500 had no role in choosing the earlier preset cleanup. Future
changes will have access to their scores.

| Source | Added | Scope |
|---|---:|---|
| [kenjin](https://github.com/kenjin/Awesome-LC-C-Cracker) | 138 | One scalar-result caller per additional problem, excluding IDs used by TheAlgorithms/C |
| [Rosetta Code](https://github.com/acmeism/RosettaCodeData) | 134 | One C implementation per task, including text processing, games, graph algorithms and numerical work |
| [URI Online Judge](https://github.com/maateusx/UriOnlineJudge) | 75 | Complete programs reading runtime input via standard input |
| [Tulip Indicators](https://github.com/TulipCharts/tulipindicators) | 60 | Batch time-series calculations on upstream input vectors |
| [GNU Scientific Library](https://github.com/ampl/gsl) | 33 | 16 statistical routines and 17 generator implementations |
| [TheAlgorithms/C](https://github.com/TheAlgorithms/C) | 26 | Search, sorting, checksums, numerical methods, a PID controller and other modules outside LeetCode |
| [C Algorithms](https://github.com/fragglet/c-algorithms) | 13 | Trees, heaps, lists, arrays, a queue, a trie and hash-based collections |
| [libfixmath](https://github.com/PetteriAimonen/libfixmath) | 13 | 16.16 arithmetic, conversions and elementary functions |
| [Small libraries](../bench/expansion/embedded.py) | 8 | [jsmn](https://github.com/zserge/jsmn), [inih](https://github.com/benhoyt/inih), [heatshrink](https://github.com/atomicobject/heatshrink), [tiny-regex-c](https://github.com/kokke/tiny-regex-c), [ht](https://github.com/benhoyt/ht), [vec](https://github.com/rxi/vec), [nanoprintf](https://github.com/charlesnicholson/nanoprintf) and [ParTcl](https://github.com/zserge/partcl) |
| **Total** | **500** | **One vote per program per preset** |

We required agreement between native builds at `-O0` and with address and
undefined-behavior sanitizers at `-O1`, then checked both CP/M presets.
The native screen required nonempty ASCII output of at most 8 KiB,
terminated by a newline. Its short timeouts were admission filters.
The full runner uses a 60-second emulator limit. The Rosetta derangements
example passed both presets on retry with this allowance. We kept the
median example after fixing deferred static initializers that had lost
the declaration scope. It now gives 4.85 and 4.60 on both systems.

Of the 169 cases labeled `screen`, 73 failed native screening. Another
62 differed in both CP/M runs, 30 timed out in at least one preset, three
failed to build and one was too large. Some differences involve the
target's narrower integer or floating-point types. These are candidate
screening observations, not established compiler regressions.
Of 577 matches, we set aside 43 related tasks, 13 simple examples, 10
with range concerns, 10 with host compiler warnings and one with only
whitespace output. We did not consider the size or speed gain of any
optimization in choosing the additions.

The [adapters](../bench/expansion/) add declarations and callers, assemble
needed headers and implementation files, or select portable routines.
Seven Rosetta callers finish the output line. Tulip uses binary32 and
prints three decimal places, GSL statistics print four. For inih we use
the [function form of isspace](partial_allocation.md) to avoid evaluating
a pointer decrement more than once. This remains a limitation of the
default header. Several of these libraries also appeared in earlier
supplemental experiments. No supplemental run gives the same library
a second vote. Shared code, callers, numerical precision and related
algorithms limit the independence of the results. A passing output on
one input cannot establish correctness on all inputs.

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

Each row in the [original report](corpus_results.md) represents a
separate C program. A library case exercises a function and its required
helpers with a caller that makes the result observable. Repeating a call,
changing a data set or using the other preset earns no extra vote. Shared
drivers and dependencies still create correlations. The specialized
optimization rule requires separate review of the implementations that
improved. Benchmark programs and supplemental probes stay separate.

## Reproduce the baseline or test a change

Run in the repository root. The first three commands are offline. For
fresh builds install uc80 from the checkout and set up `Z88DK` as in
[the Unix instructions](early_unix.md). The host check needs a native
C compiler. Preparation downloads the source archives on first use.

```sh
python3 bench/corpus.py --saved
python3 bench/check_presets.py --saved
python3 bench/corpus_report.py  # Historical 500-program report
python3 bench/corpus.py --prepare
python3 bench/corpus.py --host
python3 bench/corpus.py --check -j 4 -o bench/_work/current.csv.gz
```

Use `--check --disable NAME` to run a second build of every program with
only `--no-NAME` added. Use `--saved PATH --disable NAME` to verify its
compressed CSV and recalculate the paired results. CI and the project
checks now run the full inventory. The older reports preserve their
original sources, results and denominators.

The [original](../bench/modern/__init__.py) and [additional](../bench/expansion/__init__.py) download lists fix revisions and
SHA-256 digests so trials can be repeated. These are test fixtures.
To refresh a project, update the revision and digest together, review
the [port and caller](../bench/modern/), and independently validate each
new [source hash and expected output](../bench/modern/golden.json).
For the 75 programs reading stdin, the digest covers the UTF-8 C source,
a NUL byte and the input, including the final newline. The selection
record reports the source-only digest. The runner never learns answers
from uc80. Source archives, generated
ports and executables stay under the ignored `bench/_work/early/`.
`--prepare` writes the inspected C files and any companion `.stdin` files in `expanded/sources/`.
Upstream licenses apply to the original files.

## Measurement boundaries

- Both builds run on the CP/M emulator. Cycles include startup, the
  driver, computation and output. Image size includes linked code and
  initialized data. Report BSS separately. Check the loaded COM extent
  and the image plus BSS from `0x0100` against the entry stack at
  `0xC9FE`, reserving 2 KiB. The largest baseline image plus BSS was
  20,034 bytes (`ex-say`, speed). The static check does not measure peak
  heap or stack use. All scored cases also completed in the emulator.
- Pass the same relative filename, `unix.c`, to each build. Three original cases
  (`ex-linked-list`, `ex-yacht`, `ex-zebra-puzzle`) use `assert`, which
  embeds the source filename. Those builds were repeated to remove a
  spurious size difference caused by different control directory names.
- Native `cc -std=c99 -O0 -fno-builtin` supplies the independent reference.
  During selection all 862 modern ports also reproduced their output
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
