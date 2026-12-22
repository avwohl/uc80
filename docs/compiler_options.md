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

The two presets are mutually exclusive. Omit both switches to use the
default optimization settings.

```bash
uc80 --opt-code-size main.c utils.c -o program-small.mac
uc80 --opt-code-speed main.c utils.c -o program-fast.mac
```

See the [preset review](retention_1000.md) for measurements on uc80 0.11.0.

Both presets can evaluate direct calls on known integer arguments and
fully initialized local integer arrays. The interpreter allows local
scalar updates and bounded reads. Unknown effects or exhausted work
limits leave the call in place. This requires a whole-program CP/M build,
16-bit `int` and pointers, and constant propagation. The size preset also
requires the embedded runtime. See the [independent checks](optimization_next.md).

For short literal output, the size preset can replace a discarded string
call with character calls when the estimated linked code shrinks. The
decision accounts for other uses of the same library routine.

### Optimize for speed

The speed preset uses `LDIR` for forward byte copies and fills
controlled by a pre-decremented 16-bit counter. It preserves the final
pointers and count.
See the [measurements and examples](peer_improvements.md).

With the built-in CP/M runtime, the compiler can generate native Z80
code for the math library's byte programs.
This can increase image size. See the [measurements and limits](peer_passes.md).

In speed mode uc80 can also keep a byte search in registers and select
`CPIR` or `CPDR` for bounded scans. See the [eligibility and results](corpus_trials.md).

Whole-program CP/M builds with the default embedded runtime and MACRO-80
output use faster binary32 addition, multiplication, division and integer
conversion. Multiplication uses 2 KB of page-aligned quarter-square tables.
The arithmetic keeps the runtime's round-to-nearest, ties-to-even behavior.

### Optional CRC tables

Both presets leave CRC tables off by default. To request lookup tables
for eligible loops, use both options together.

```bash
uc80 --opt-code-speed --crc-tables main.c -o program-fast.mac
```

Use `--no-crc-tables` to cancel an earlier `--crc-tables` option.
The last of these two options takes precedence. Without the speed preset
or with `-O0`, neither option changes the output.

The [integer loop analysis](loop_ir.md) must prove that a counted loop
computes a CRC recurrence. It supports unsigned 8-, 16- and 32-bit local
state and updates of 8, 16, 24 or 32 steps. It accepts several forms
of the counter test, countdowns and initialized `while` loops.
It preserves the final counter value.

A table needs 256 bytes for each output byte. Alignment can add more bytes.
Compare the [cycle counts and linked image sizes](crc_tables.md) before
you select this option. The tables require um80 and ul80 0.4.4 or later
for `.ALIGN` and the corresponding REL extension. The uc80 package
includes these dependencies.

### Optimize for size

`--opt-code-size` shares repeated straight-line instruction sequences and
uses a compact significand product for binary32 multiplication.
Inlining and loop rotation follow the usual compiler options. Sharing
sequences can slow execution and adds a return address on the
stack each time an outlined sequence is called. The size preset applies
when uc80 embeds its standard runtime. Separate compilation and builds
using `--no-embed-runtime` or a custom `--runtime-lib` skip the size preset.

## Debugging

Use `-O0` (also `--no-optimize`) to disable the presets and peephole
optimization. Some earlier optimizations can still run. To keep specific
functions unoptimized for a debugger, use [`--optnone`](optnone.md)
with a comma-separated list of names or `all`.

## Register calling convention

In whole-program mode, a function that only direct calls reach takes its first two scalar parameters in registers (A or HL, then E or DE). The caller pushes no word for these parameters, and a small function needs no IX frame. `--no-register-cc` passes every argument on the stack. [calling_convention.md](calling_convention.md) lists the rules.

A custom startup file keeps the stack convention for C functions it names.
Other eligible functions can use registers. Startup files that use
macros or include additional assembly retain the stack convention for the
whole program because the compiler cannot see every reference.

The [register calling convention](calling_convention.md) and external
`#pragma uc80 regcall` declarations are separate. `--no-regcall` ignores
those declarations. Verify that the external routines accept stack arguments.

## Printf Control

In whole-program mode, an expression statement `printf("text\n");` or
`printf("%s\n", s);` can become `puts("text");` or `puts(s);`. This
can remove the whole printf core from the linked program. The compiler
rewrites the calls only when it can remove all remaining printf-family
calls. The original call stays when the result is used, when the literal
holds `%` (other than the exact `%s\n` form), `\0` or a non-ASCII character, when the program defines its own
`printf`, `puts` or `cputs`, or with `--no-whole-program`. A non-empty literal
without a newline, such as `printf("Hello");`, becomes `cputs("Hello");`.
The libc function `cputs` writes a string without a newline. An eligible
one-character format can use `putchar` directly. The size preset can also
[lower the resulting string calls](address_optimization.md) after this step.

In whole-program CP/M builds with 16-bit `int`, the speed and size presets
can use a compact console formatter. Every remaining printf-family call
must be a direct `printf` with an ordinary string literal using only
`%d`, `%i`, `%u`, `%s`, `%c` and `%%`. Widths, flags, precision, length
modifiers, explicit format settings and indirect references to `printf`
keep the general formatter.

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

The headers use the selected widths for type definitions and limits.
For a 64-bit `long` and a 16-bit `int`, no standard integer type has
exactly 32 bits. In this configuration, `<stdint.h>` supplies 64-bit
`int_least32_t` and `uint_least32_t`. It omits `int32_t` and `uint32_t`.
Use `--int=32 --long=64` if the program also requires an exact 32-bit type.

Use matching widths in all modules. The prebuilt CP/M library uses the
default ABI. In particular, `%n` still stores a 16-bit count, and the
32-bit `int` rewrite for `scanf` needs a literal format. See
[integer widths and ABI limits](configurable_int_sizes.md).

### Integer constants

uc80 rejects an integer literal if no permitted type can hold its value.
For a decimal literal without a suffix, uc80 tries `int`, `long` and
`long long` in that order. A 32-bit `long` still permits a 64-bit
`long long` literal.

By default, uc80 warns if an integer literal does not fit the destination
of an implicit integer conversion. The check uses the selected widths
and applies to signed and unsigned types. The message gives the original
value and the result. Use `-Werror=constant-conversion` to stop compilation
before uc80 generates code.

```c
#include <limits.h>
long a = 9223372036854775807;  /* With a 32-bit long, the value becomes -1. */
long b = LONG_MAX;             /* Maximum for the selected long width. */
unsigned short c = 70000;      /* The 16-bit result is 4464. */
unsigned short d = 65535ULL;   /* The value fits. No warning. */
```

The check covers integer literals with an optional unary sign in
initializers, simple assignments, fixed function arguments and return
values. It also checks `_BitInt` types and bit fields with literal widths.
It does not evaluate arbitrary expressions. Use an explicit cast only
if you intend to change the value.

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

