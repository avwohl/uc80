# uc80 implementation and current architecture

uc80 compiles C for the Z80. The language baseline is C23
(ISO/IEC 9899:2024), with selected extensions and
[documented limits](ANSI_C_COMPLIANCE.md). The [original implementation
plan](https://github.com/avwohl/uc80/blob/2eecb1c/docs/implementation_plan.md)
records the early milestones and test counts.

## From source to an image

1. The [driver](../src/uc80/main.py) configures the target and
   [integer widths](configurable_int_sizes.md). It uses the shared
   `uc_core` preprocessor and C frontend. The uplox parser produces
   a [declarator-based syntax tree](../CODEGEN_MIGRATION.md).
2. The compiler checks declarations and expressions, simplifies the
   tree and analyzes functions and calls. Whole-program compilation
   lets it inspect callers, discard unreachable code and choose
   [register arguments](calling_convention.md) where safe.
3. The [Z80 code generator](../src/uc80/codegen.py) walks the tree.
   Some speed optimizations use an [intermediate representation for
   loops](../src/uc80/ir_loops.py). The compiler also optimizes the
   generated assembly. [Volatile accesses](volatile.md) and
   [inline assembly](inline_assembly.md) restrict these transformations.
4. The normal output is MACRO-80 assembly. `um80` creates relocatable
   objects and `ul80` links the image. For an example, see the
   [quick start](../README.md#quick-start). See the
   [compiler options](compiler_options.md) for separate compilation,
   startup and runtime selection, and the two optimization presets.

## Targets and libraries

- **CP/M** is the default. A whole-program build normally embeds
  startup code. The [library guide](libraries.md) describes how to
  rebuild and locate libraries and link separately compiled objects.
- **ROM** builds use `--target=rom` and a library without CP/M system
  calls. See [startup and linking](rom.md), [hardware](rom_hardware.md)
  and [SDCC interoperability](rom_interop.md). The [image builder](images.md)
  also handles banked Neo Geo sound ROMs and CP/M disk overlays.
- [Runtime helpers](../src/uc80/lib/rt/) implement operations that
  need support beyond the generated instructions. The
  [C library modules](../src/uc80/lib/lc/) include
  [code generated from C](libc_c_sources.md) and
  [math routines for the float interpreter](libm_vm.md).
  All three floating types use [binary32 storage](FLOAT_STATUS.md).

## Testing and further work

Follow [the required checks](../AGENTS.md) for every change. They
include the Python test suite, all [CP/M inputs](corpus.md) with
both presets and the independent correctness checks. The
[compiler comparison](corpus_peers.md) identifies opportunities.
Use the [retention policy](optimization_policy.md) to measure
each proposed optimization against the same compiler with that
one change disabled. The [optimization survey](optimization_survey.md)
links the experiments and their outcomes.
