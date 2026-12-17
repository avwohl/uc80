# Math48 Library - Converted from z88dk

This directory contains the 48-bit floating point library converted from z88dk
using the `z88dk_to_um80.py` converter.

## Source

Original source: z88dk's math48 library (Anders Hejlsberg's 1980 floating point routines)
- Location: `z88dk/libsrc/math/float/math48/z80/`

## Format

- 48-bit (6 bytes) floating point representation
- BCDEH = 40-bit mantissa with sign in B bit 7
- L = 8-bit exponent with bias 128

## Assembly and linkage

All 185 converted `.mac` files assembled with um80 0.4.4 in the
16 December 2026 check. There are 36 `mm48_*` core files and 149
`am48_*` files. The earlier external-`EQU` assembly failures did not
recur. In a link test using a caller and a stand-in definition for
`mm48_sin`, ul80 assigned `am48_sin` and `mm48_sin` the same address.
The [actual wrapper](am48_sin.mac) requires no jump trampoline.

This checks assembly and one alias. It does not establish numerical
accuracy or compatibility with uc80's C calling convention. The
[standard runtime](../../../../docs/FLOAT_STATUS.md) uses binary32 for
all three C floating-point types.

To repeat the assembly check from the repository root, run

```sh
out=$(mktemp -d)
for file in src/uc80/lib/math48/*.mac; do
    um80 "$file" -o "$out/$(basename "$file" .mac).rel" || exit 1
done
```

## Converter

The conversion used `tools/z88dk_to_um80.py` in the uada80 project.
The converted sources are checked in here. Building uc80 does not
require that external converter.

Converter handles:
- `$xx` hex -> `xxH`
- `0xXXXX` hex -> `0XXXXH`
- `%binary` -> `binaryB`
- `SECTION` -> removed (CSEG added)
- `EXTERN` -> `EXTRN`
- `DEFQ` (32-bit) -> 4x DB bytes
- `DEFC name = const` -> `name EQU const`
- Local labels `.name` -> `global$name`
