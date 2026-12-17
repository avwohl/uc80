# Compiler Options

Back to the [README](../README.md). Library lookup is in [libraries.md](libraries.md); inline assembly is in [inline_assembly.md](inline_assembly.md).

## Best Optimization (Whole-Program)

For smallest binaries, compile all `.c` files in a single invocation.
This enables whole-program optimizations that are not possible when
compiling files separately:

```bash
# Compile both source files as one program.
uc80 main.c utils.c -o program.mac
um80 program.mac -o program.rel
ul80 program.rel $LIB/libc.lib $LIB/runtime.lib -o program.com
```

The default build enables these optimizations.
- **Whole-program mode**: Dead function elimination across all files
- **Shared storage**: Non-recursive functions use static allocation instead of stack frames
- **Function inlining**: Small functions expanded at call sites
- **Constant propagation**: Interprocedural constant folding
- **AST optimization**: Expression simplification, strength reduction
- **Assembly DCE**: Dead code elimination at assembly level
- **Peephole optimization**: Pattern-based instruction replacement
- **Printf auto-detection**: Scans format strings to link only needed handlers;
  rewrites `printf("...\n")` and `printf("%s\n", s)` to `puts` when the
  result is unused (whole-program mode only; see the Printf Control section)
- **Embedded runtime**: Runtime functions included as source, DCE removes unused ones

## Optimization presets

The [optimization policy](optimization_policy.md) defines the evidence
needed to keep an optimization and links to the individual measurements.

The two presets are mutually exclusive. Omit both switches to use the
default optimization settings.

```bash
uc80 --opt-code-size main.c utils.c -o program-small.mac
uc80 --opt-code-speed main.c utils.c -o program-fast.mac
```

Both presets can remove a parameter when all callers supply the same
constant, object address or function and the compiler can account for
every entry to the function. This requires a whole-program CP/M build
with 16-bit `int`. Use `--no-known-args` to disable this step before
inlining.

Both presets can evaluate direct calls on known integer arguments and
fully initialized local integer arrays. The interpreter allows local
scalar updates and bounded reads. Unknown effects or exhausted work
limits leave the call in place. This requires a whole-program CP/M build,
16-bit `int` and pointers, and constant propagation. The size preset also
requires the embedded runtime. Use `--no-call-eval` to disable just this
step. The broader `--no-loop-eval` switch disables both evaluators.
See the [trials and independent checks](optimization_next.md).

For short literal output, both presets can replace a discarded string
call with character calls when the estimated linked code shrinks. The
decision accounts for other uses of the same library routine. Use
`--no-literal-output` to disable [this choice](address_optimization.md).

When only a byte result is needed, both presets can select one byte
from a wider integer, rotate it and mask the result. Use
`--no-byte-extract` to disable this [instruction selection](byte_extract.md).

### Optimize for speed

With `--opt-code-speed`, uc80 can evaluate a bounded integer loop before
generating assembly when it knows every input and can account for every
store. Use `--no-loop-eval` to keep that work at runtime. The pass runs
in whole-program CP/M builds with 16-bit `int`. A volatile input or an
unknown call prevents evaluation.

The speed preset also uses `LDIR` for forward byte copies and fills
controlled by a pre-decremented 16-bit counter. It preserves the final
pointers and count. Use `--no-byte-transfer` to disable this transformation.
See the [measurements and examples](peer_improvements.md).

For small loops uc80 can keep a count and two pointers, or a wide
value, in registers across iterations. Use `--no-resident-loops` to
disable this allocation. With the built-in CP/M runtime, the compiler
can also generate native Z80 code for the math library's byte programs.
This can increase image size. Use `--no-native-math` to retain the
interpreter. See the [measurements and limits](peer_passes.md).

In speed mode uc80 can also keep a byte search in registers and select
`CPIR` or `CPDR` for bounded scans. Use `--no-scan-loops` to disable that
decision separately. See the [eligibility and results](corpus_trials.md).

The default build folds division of normal floating-point literals when
the result rounds to a normal binary32 value.

`--opt-code-speed` lets uc80 replace recognized software CRC loops
with byte-at-a-time lookup tables for CP/M. It supports unsigned
8-, 16-, and 32-bit state. Eight shifts with the same conditional XOR
can use a table whether the high bit or low bit is tested. The shifts
can appear in a counted loop or as consecutive statements. The state
must be a local variable with no volatile access or exposed address.
Each combination of direction, width and polynomial uses 256 bytes per
output byte plus alignment padding.
The [integer loop analysis](loop_ir.md) also handles equivalent counter
tests, countdowns, initialized `while` loops, and updates of 8, 16, 24 or
32 steps. It keeps the counter's final value available after the loop.
Use `--no-loop-ir` to disable just this analysis in a speed build.

The tables require um80 and ul80 0.4.4 or later for `.ALIGN` and the
corresponding REL extension. Installing uc80 supplies these tools.
The speed preset also uses Z80 `LDIR` for forward byte-copy loops and
eligible fills. Overlapping copies retain their forward-copy behavior.
Multiplication by a literal `2.0` uses a shorter path for normal
floating-point values. The speed preset permits more unrolling of short loops,
including loops bounded by constant arguments in internal functions.
Whole-program CP/M builds with the default embedded runtime and MACRO-80
assembly output use faster binary32 arithmetic and widening word products.
Binary32 addition and subtraction keep normal operands in the Z80 register
banks. Multiplication and squaring use 2 KB of page-aligned quarter-square
lookup tables.
The arithmetic keeps the runtime's round-to-nearest, ties-to-even behavior.

### Optimize for size

`--opt-code-size` selects compact integer and floating-point routines in a
whole-program build with the default embedded runtime. It shares repeated
instruction sequences and return tails, and disables inlining and loop
rotation. It can reduce execution speed and adds a return address on the
stack each time an outlined sequence is called. The size preset applies
when uc80 embeds its standard runtime. Separate compilation and builds
using `--no-embed-runtime` or a custom `--runtime-lib` skip the size preset.

### Experimental optimizations

Three older rules are off by default following the
[individual comparison](benchmark_behavior.md). Each has a separate
switch for testing. The last switch for a rule wins.

| Enable | Disable | Effect when eligible |
|---|---|---|
| `--crc-stream` | `--no-crc-stream` | Combine the outer byte loop with CRC feedback. Use a table in speed mode and compact carry-driven shifts otherwise. |
| `--byte-stores` | `--no-byte-stores` | Lower indexed byte fills in both presets and strided stores in speed mode. |
| `--byte-shift-xor` | `--no-byte-shift-xor` | Use carry from doubling a byte for a conditional polynomial XOR. |

These options leave the separate inner loop analysis, ordinary fill
optimizer and block transfer switches intact. `-O0` and per-function
`optnone` suppress the experimental rules.

## Register calling convention

In whole-program mode, a function that only direct calls reach takes its first two scalar parameters in registers (A or HL, then E or DE). The caller pushes no word for these parameters, and a small function needs no IX frame. `--no-register-cc` passes every argument on the stack. [calling_convention.md](calling_convention.md) lists the rules.

A custom startup file keeps the stack convention for C functions it names.
Other eligible functions can use registers. Startup files that use
macros or include additional assembly retain the stack convention for the
whole program because the compiler cannot see every reference.

In the same mode, up to two scalar locals of a function live in BC or DE instead of memory. One pointer local lives in IY, and a field access through the pointer is `(IY+d)`. `--no-register-locals` keeps every local in memory. [register_locals.md](register_locals.md) lists the rules.

The pass computes a repeated element address (`a[i]` read and written, or `a[i]` and `a[i + 1]`) one time. The pass keeps the address in a new pointer local. `--no-addr-cse` computes each address again. The statement `a[i] = b[j] = 1;` makes one constant store for each target. `--no-chain-store` keeps the chain. [addr_cse.md](addr_cse.md) lists the rules and the debug switches.

The dead-local pass removes a local that no expression reads, with all its stores, and a store that a later store of the same list overwrites. A right side with an effect (a call, `++`, a volatile access) stays as a statement. `--no-dead-store` keeps every store. [dead_store.md](dead_store.md) lists the rules and the debug switches.

The inline block-operation pass changes a call of `memset` or `memcpy` with a constant size (1 to 65535) into `LDIR` or `LDI` code, when the program does not use the result and no argument is volatile. `--no-blockops` keeps the library calls. [blockops.md](blockops.md) lists the rules and the switches.

Three switches belong to family I step 1. `--no-discard-comma` computes the right operand of a comma expression for its value, also when no code uses the value. `--no-peep-pairs` keeps the copies between BC, DE and HL that the pair rules remove. [peephole_pairs.md](peephole_pairs.md) lists the rules. `--no-slot-fold` keeps a local in memory when the code reaches the local with `ld HL,slot` and an operation on `(HL)`, and treats each call as a call that returns. [register_locals.md](register_locals.md) describes both changes.

Three switches belong to family I step 2. `--no-licm` computes a loop-invariant integer expression in each pass of the loop ([licm.md](licm.md)). `--no-range-cmp` uses the signed 16-bit compare for a counter that is never negative ([range_compare.md](range_compare.md)). `--no-narrow-index` computes a 32-bit array index in 32 bits, although only the low 16 bits reach the address ([narrow_index.md](narrow_index.md)).

The switches of family J are all off-switches. Each one is in the page of its pass:

- `--no-fast-bss-clear` ([startup_fast.md](startup_fast.md)): embeds `crt0_slow.mac`, the start-up code from before family J. This file is not the default small start-up code.
- `--no-void-putchar` ([void_putchar.md](void_putchar.md)): a `putchar` statement calls `_putchar`.
- `--no-rt-shortcuts` ([runtime_shortcuts.md](runtime_shortcuts.md)): the embedded runtime has no early exits.
- `--no-char-ret-mask` ([char_return_mask.md](char_return_mask.md)): `f(x) & 0x80` is an `int` use of `f`.
- `--no-param-reg` ([param_reg.md](param_reg.md)): a byte parameter keeps its slot, dead register copies stay, no `ret cc`.
- `--no-frame-drop` ([frame_drop.md](frame_drop.md)): a frame without slots stays.
- `--no-dead-test` ([dead_test.md](dead_test.md)): an `if` with an empty body stays.
- `--no-pair-cmp` ([pair_compare.md](pair_compare.md)): a register pair is copied to HL for a compare or an index.
- `--no-loop-rotate` ([loop_rotation.md](loop_rotation.md)): the test of a loop is at the top only.
- `--no-fill-idiom` ([fill_idiom.md](fill_idiom.md)): a loop that fills a byte array stays a loop.
- `--no-shl-inline` ([shl_inline.md](shl_inline.md)): `1 << n` calls `__shl16`.
- `--no-licm-load` ([licm_load.md](licm_load.md)): a loop loads an array element and computes a row address in each pass.
- `--no-byte-regs` ([byte_regs.md](byte_regs.md)): at most two register locals, a byte local only in C or E.
- `--no-rl-addr-taken` ([byte_regs.md](byte_regs.md)): a function that has its address taken keeps its locals in memory.
- `--no-range-byte-cmp` ([range_compare.md](range_compare.md)): a counter of the range 0 to 255 is compared as 16 bits.
- `--no-byte-cse` ([byte_cse.md](byte_cse.md)): a reload of A after a compare and a jump stays.
- `--no-range-div` ([range_div.md](range_div.md)): `x / k` and `x % k` run at run time, also when the range of `x` gives the result.
- `--no-skip-auto-clear` ([startup_fast.md](startup_fast.md)): the start-up code clears the shared automatic storage `??AUTO`.

The switches of family K step 1 are off-switches, with one exception. Each one is in [k1_link_size.md](k1_link_size.md):

- `--no-printf-to-putchar`: `printf("\n");` and `printf("c");` stay calls of `printf`.
- `--no-drop-printf-tables`: the printf dispatch tables are in a program that calls no `printf`.
- `--fast-bss-clear` selects the push fill at 6000 BSS bytes or more even with `--opt-code-size`. See [start-up code](startup_fast.md).
- `--no-printf-literal-union` disables narrowing the handler set for [formats traced to literals](k1_link_size.md#formats-that-are-not-literals).
- `--no-div32w`: an unsigned 32-bit division by a narrow divisor calls `__div32` and `__mod32`.
- `--no-qsort-small`: `qsort` of a constant count of 32 or less calls the generic `qsort`.
- `--no-div16b`: an unsigned 16-bit division by a constant of 1 to 255 calls `__div16` and `__mod16`.
- `--no-shr32-loop`: a 32-bit shift right by a variable count calls `__shr32`.

The switches of family K step 2 are all off-switches. Each one is in [k2_code_size.md](k2_code_size.md):

- `--no-const-store`: the address of a function or a string is stored through a pointer with `push HL` and `pop DE`.
- `--no-for-entry`: a counted `for` loop tests the condition before the first pass.
- `--no-loop-unroll`: a counted loop of 1 to 4 passes stays a loop.
- `--no-branch-merge`: the two arms of an if and else keep their common start and end.
- `--no-sign-one`: the test `x < 1` of a 16-bit value uses the general signed compare.
- `--no-flow-opt`: the liveness pass of `peep_flow.py` does not run.
- `--no-sdivmod-merge`: a program that uses `__sdiv16` and `__smod16` links both routines.
- `--no-div16-compact`: `__div16` calls `__dv8w` for a divisor of 256 or more. The compact `__div16` is the default only when every 16-bit divide stands in `main` outside every loop (`--size-helpers` removes the rule).
- `--no-puts-small`: a call of `puts` uses the routine with the `IX` frame.
- `--no-mul16c`: a program that multiplies only in `main`, outside every loop, links `__mul16` and its helpers.
- `--size-helpers`: `__mul16c` (one loop level) and the shared signed divide (any place) are used also for calls in loops. The program gets smaller and slower.
- `--no-ret-jump`: a jump to a `ret` stays a jump.
- `--no-cp-zero`: `cp 0` stays before a conditional jump.

### Printf Control

In whole-program mode, an expression statement `printf("text\n");` or
`printf("%s\n", s);` can become `puts("text");` or `puts(s);`. This
can remove the whole printf core from the linked program. The compiler
rewrites the calls only when it can remove all remaining printf-family
calls. The original call stays when the result is used, when the literal
holds `%` (other than the exact `%s\n` form), `\0` or a non-ASCII character, when the program defines its own
`printf`, `puts` or `cputs`, or with `--no-whole-program`. A non-empty literal
without a newline, such as `printf("Hello");`, becomes `cputs("Hello");`.
The libc function `cputs` writes a string without a newline. An eligible
one-character format can use `putchar` directly. The presets can also
[lower the resulting string calls](address_optimization.md) after this step.

In whole-program CP/M builds with 16-bit `int`, the speed and size presets
can use a compact console formatter. Every remaining printf-family call
must be a direct `printf` with an ordinary string literal using only
`%d`, `%i`, `%u`, `%s`, `%c` and `%%`. Widths, flags, precision, length
modifiers, explicit format settings and indirect references to `printf`
keep the general formatter. `--no-small-printf` disables this selection.

The compiler auto-detects which printf format specifiers your program uses
and links only the needed handlers. That inference needs the whole program, so
under `--no-whole-program` it is not used — see [Separate
Compilation](#separate-compilation). You can also control this explicitly:

```bash
# Command line
uc80 program.c --printf int           # %d %u %x %o %s %c %p only
uc80 program.c --printf int --printf long  # add %ld %lu %lx
uc80 program.c --printf float         # add %f

# In source code
#pragma printf int
#pragma printf long
```

`%n`, `%a`, `%td`, `%lf`, `%llo`, `%llX` and `%hhd` need no `--printf` value: the
compiler links their code when a format string uses them
([printf](printf.md)). `--printf all` links all of them.

### Console Line Endings

Console output ends a line with CR LF, because that is what a real CP/M
terminal needs. An ADM-3A, a Kaypro or a Televideo treats a bare LF as
"cursor down" only, so output written with a bare LF stair-steps down the
screen. CP/M itself translates nothing, so the program must emit both bytes.
z88dk builds its CP/M library the same way, and C23 7.23.2 allows a text
stream to alter characters on output to match the host convention.

The [console routines](console_output.md) `__conout` and `__putchar_v`
share the previous character. They insert a CR before an LF that does not
already follow a CR, so a program that prints `"\r\n"` does not get
`"\r\r\n"`, and a `"\r"` progress-bar redraw still works.

To get raw LF instead:

```bash
uc80 --no-crlf program.c -o program.mac
```

```c
#include <stdio.h>       /* declares __crlf_mode */
__crlf_mode = 0;         /* raw LF from here on; 1 turns it back on */
```

Two things to know about `--no-crlf`. It only takes effect on the translation
unit that defines `main()`, because the flag is a runtime byte in libc and
the compiler zeroes it at the top of `main()`; libc ships prebuilt, so the
compiler cannot select different library source. And it links that byte's
module, about 44 bytes, into a program that would otherwise do no I/O.

File streams are never translated, with or without the flag. `fwrite` and
`fputc` to a `FILE *` write the exact bytes you hand them, in both `"w"` and
`"wb"` mode.

### Configurable Integer Sizes

By default `int` is 16 bits and `long` is 32 bits. Select a wider type
with a command-line option.

```bash
uc80 program.c --int=32 -o program.mac     # 32-bit int
uc80 program.c --long=64 -o program.mac    # 64-bit long
```

The bundled headers (`<limits.h>`, `<stdint.h>`, `<stddef.h>`, `<inttypes.h>`)
derive their typedefs and limit macros from compiler-supplied `__SIZEOF_*__`
and `__*_MAX__` macros, so the same header files work under every config.
Use matching widths in all modules. The prebuilt CP/M library uses the
default ABI. In particular, `%n` still stores a 16-bit count, and the
32-bit `int` rewrite for `scanf` needs a literal format. See
[integer widths and ABI limits](configurable_int_sizes.md).

### ROM target

`--target=rom` (or `-ffreestanding`) builds a Z80 ROM image with no CP/M. The option
`--stack-top EXPR` sets the first value of SP. See [rom.md](rom.md).

### Declarations

`--allow-implicit-functions` changes the error for a call of an undeclared
function to a warning. See [ANSI_C_COMPLIANCE.md](ANSI_C_COMPLIANCE.md).

### Separate Compilation

When compiling files separately for separate linking, use `--no-whole-program`:

```bash
uc80 --no-whole-program module.c -o module.mac
```

Link those with `crt0.rel` first — the compiler only embeds crt0 in
whole-program mode. A module that defines `main` gives a warning that says
this. If you link without `crt0.rel`, the program starts in the first
function of the first module. Then the program can print no output.
`--no-embed-startup` silences the warning when you supply the start-up
code:

```bash
LIB=$(uc80 --print-lib-dir)
ul80 $LIB/crt0.rel module.rel main.rel $LIB/libc.lib $LIB/runtime.lib -o prog.com
```

Each module keeps its zero-start data in one BSS block of its own, and the start-up code clears the block. `--no-module-bss` puts the data in the image (DSEG) as before. See [rom.md](rom.md).

`--no-direct-pointers` keeps every access through a pointer that holds a constant address as an access through the pointer. The default turns the access into a direct access. See [rom_hardware.md](rom_hardware.md).

Pass the **same `--printf`/`--scanf` set to every unit** of the program. Each
unit that calls `printf` emits the dispatch table, because the compiler's table
has to beat the 16-bit-int default in libc; L80 keeps the first definition of a
multiply-defined global and links on without complaint, so two units that
disagree about the table leave the link order deciding which conversions work.

Auto-detection cannot help here — a unit only ever sees its own format strings
— so with no explicit flag every handler is registered and uc80 says so:

```
uc80: warning: separate compilation (--no-whole-program) cannot see the format
strings in the other translation units, so every printf handler is registered;
pass an explicit --printf to select a smaller set
```

Passing a matching `--printf` to each unit silences it and shrinks the binary.

