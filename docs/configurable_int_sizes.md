# Configurable Integer Type Sizes

## Supported configurations

Use `--int=16` or `--int=32` and `--long=32` or `--long=64`.
The default is a 16-bit `int` and a 32-bit `long`. Both options take
widths in bits. A byte is eight bits. `short` and pointers occupy two
bytes and `long long` occupies eight. The only accepted values for
`--ptr` and `--long-long` are 16 and 64 respectively.

```sh
uc80 --int=32 main.c util.c -o wide.mac
uc80 --int=32 --long=64 main.c util.c -o wider.mac
```

The [driver](../src/uc80/main.py) constructs `uc_core.type_config.TypeConfig`
before preprocessing. Integer limits, constant folding, arithmetic,
conversions and storage layout depend on this configuration. The
[headers](../src/uc80/lib/include/) use target macros including
`__SIZEOF_INT__`, `__SIZEOF_LONG__` and `__SIZEOF_POINTER__`.
Use `sizeof` to check a type size in bytes.

## ABI and library limits

Use the same widths across translation units that share an interface.
Widening `int` changes argument and return widths and can change the
layout of a structure. The prebuilt CP/M library uses the default ABI.
Changing compiler switches does not rebuild handwritten library routines.
For calls across that boundary, check the actual declaration and the
width the routine consumes. Use the default ABI for [CP/M services](cpm_library.md).

The [printf guide](printf.md) describes argument handling, including
the limits of `hh` and `%n`. With `--int=32` the [scanf](scanf.md#limits)
rewrite adjusts selected literal integer conversions. A format supplied
at runtime cannot be rewritten this way. Some optimizations require a
16-bit `int`. See [compiler options](compiler_options.md#optimization-presets).

The [header tests](../tests/test_headers_int_sizes.py) and
[code generator tests](../tests/test_type_config_codegen.py) check the
configured widths. The [original design notes](https://github.com/avwohl/uc80/blob/2eecb1c/docs/configurable_int_sizes.md)
include proposed spellings and estimates made before implementation.

## Operands narrower than int under --int=32

With `--int=32`, an operand of type `char`, `short` or a smaller
bit-field becomes an `int` of 32 bits (C23 6.3.1.1). The code generator
uses 16-bit code for a few operations, because the 16-bit result is the
same. The function `_is_long_expr` in `codegen.py` decides. The rule is:
an operation uses 32 bits when its result can need more than 15 bits.

- `+ - * & | ^ <<` of operands narrower than int use 32 bits, unless the
  bound of the result is 15 bits or less (`_int32_bits`).
- `us >> n`, `us / n` and `us % n` with an `unsigned short` `us` can give
  32768 to 65535. A consumer sign-extends an int, so these operations use
  32 bits too. A constant shift count of 1 or more, a constant divisor of
  2 or more and a constant modulus of 1 to 32768 keep the 16-bit code
  (`_int32_wide_quotient`).
- `short / short` gives 32768 for -32768 / -1, so a divisor that is not a
  constant (or is -1) uses 32 bits.
- A unary `+`, `-` or `~` uses 32 bits when its operand is such an
  operation (`_int32_int_result`).

`bench/ccfuzz.py --flags=--int=32` and `bench/ccfuzz.py --narrow` test
this rule. They make chains of narrow operands. Each subexpression has an interval,
so no program has undefined behavior. The tests compare the output with
the host build, where `int` has 32 bits.
