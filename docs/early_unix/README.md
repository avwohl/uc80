# Early Unix report index

See the [Unix subset](../early_unix.md#unix-subset-of-the-1001-program-suite)
and the [index of 1,000 programs](../test_programs.md).
The [earlier comparison](../corpus_peers.md) covers 501 inputs. For each change, run the
[full checks](../../AGENTS.md), including both presets on all 139 Unix
inputs. See [source retrieval](../early_unix.md#retrieve-the-programs)
for the original files and porting steps.

The reports here preserve the measurements, controls and peer versions
of individual studies. In particular, [current.md](current.md) records
uc80 at [d385b78](https://github.com/avwohl/uc80/tree/d385b78).
Its name refers to the compiler at the time of that comparison.

| Study | Evidence |
|---|---|
| Original 111-program comparison | [Best peer by program](programs.md), [all builds and failures](builds.md), [preset gains](optimizations.md) and the separate [CRC experiment](crc.md) |
| 0.10.4 release | [Changes from 0.10.3](audit.md), [application checks](validation.md), [individual controls](retention.md), [evidence still needed at release](review.md) and [multiply routine size](multiply.md) |
| First changes after 0.10.4 | [Individual checks](peer_improvements.md) for [evaluation, block transfers and formatting](../peer_improvements.md) |
| Six compilers on 139 Unix inputs | [Full comparison](current.md), [analysis](../peer_gaps.md) and [follow-up controls](peer_passes.md) |
| Optimization survey at 3e5ff47 | [Six controls](optimization_survey.md) for the [technique survey](../optimization_survey.md) |

The older all-compiler comparisons require every participating build to
pass. The current best-peer comparison needs one correct competitor on
the same program. Comparing the raw win totals across these groups
would mix changes in coverage with changes in generated code.
