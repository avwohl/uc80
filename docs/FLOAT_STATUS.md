# Floating Point Implementation Status

## Representation and limits

`float`, `double` and `long double` use the same 32-bit IEEE binary32
storage on this target. Arithmetic runs in software. Basic arithmetic
can treat a subnormal operand as zero or flush a subnormal result to
zero. Source literals retain their bits. The [math library](libm.md#limits)
describes special cases and the limits of exception handling.

The [runtime modules](../src/uc80/lib/rt/) are split by operation.
For example, `__fadd` is in `rt_fadd.mac` and `__fcmp` in `rt_fcmp.mac`.
Eligible [speed builds](compiler_options.md#optimize-for-speed) can
embed faster arithmetic with different code and table costs.

### Arithmetic
- `__fadd` - Addition (DEHL + __tmp32), rounds to nearest even, handles inf and NaN
- `__fsub` - Subtraction (DEHL - __tmp32)
- `__fmul` - Multiplication (24x24 partial products)
- `__fdiv` - Division (long division, 26-bit quotient, rounds to nearest even), handles inf, NaN and the sign of a zero result
- `__fcmp` - Comparison. It gives the Z flag for equal and the C flag for less than. When an operand is a NaN, it sets Z and C together (unordered). The code generator tests that pair, so `==`, `<`, `<=`, `>` and `>=` are false and `!=` is true for a NaN, as Annex F says. The check costs about 59 T-states in each call.
- `__fneg` - Negation (sign bit flip)

### Conversions
- `__itof` / `__ltof` - Signed 32-bit int to float (rounds to nearest even)
- `__uitof` - Unsigned 32-bit int to float
- `__ftoi` - Float to signed int (truncate toward zero)
- `__lltof` / `__ulltof` - Signed and unsigned 64-bit int (in `__acc64`) to float (rounds to nearest even; lib/rt/rt_lltof.mac)
- `__ftoll` / `__ftoull` - Float to signed and unsigned 64-bit int in `__acc64`, truncated, with the nearest limit for a value that does not fit (lib/rt/rt_ftoll.mac). `__ftoull` also converts to a 32-bit unsigned long.

### Internal Helpers
- `__funpack` - Extract sign, exponent, mantissa from IEEE 754
- `__fpack` - Combine sign, exponent, mantissa into IEEE 754
- `__fnorm` - Normalize mantissa and adjust exponent

### Printf float conversions (lib/lc/lc_prt_float.mac)
- `%f %F %e %E %g %G` with flags, width and precision
- The digits are exact and rounded to nearest, a tie to even: the output is the
  output of the host `printf` for the same float value ([printf](printf.md))
- Formatting uses integer arithmetic. A program can print a floating
  value without linking the floating arithmetic operators.
- uc80 infers handlers from literal formats. See [printf](printf.md)
  for `%a`, `%A`, dynamic formats and explicit handler selection.

### Math Library (lib/lc/lc_*.mac, from lib/vmsrc/*.vc and lib/csrc/*.c)
The [accuracy study](libm.md#accuracy) observed errors of up to 3 ulp
for `tan` and `expm1` in its sample. Those measurements do not establish
a bound for all inputs. Many functions run on a [bytecode interpreter](libm_vm.md)
by default and in size mode. Eligible speed builds generate native Z80
code for these programs. Use `--no-native-math` to retain the interpreter.
The following are examples of the available operations.
- Trigonometric: sin, cos, tan, asin, acos, atan, atan2
- Hyperbolic functions include `sinh`, `cosh`, `tanh` and their inverses.
- Exponential: exp, log, log10, log2, pow
- Roots: sqrt (correctly rounded), cbrt, hypot
- Rounding: floor, ceil, trunc, round
- Utilities: fabs, fmod, remainder, copysign, frexp, ldexp, modf

All functions have float (`sinf` etc.) and long double (`sinl` etc.) variants
that map to the same 32-bit implementation.

## 64-bit integer arithmetic in the runtime modules

Full `long long` (64-bit) support via memory-based accumulator/temporary:
- `__add64`, `__sub64`, `__neg64` - arithmetic
- `__mul64`, `__div64`, `__mod64` - multiply/divide/modulo
- `__sdiv64`, `__smod64` - signed divide/modulo
- `__shl64`, `__shr64`, `__sar64` - shifts
- `__and64`, `__or64`, `__xor64`, `__not64` - bitwise
- `__cmp64`, `__ucmp64` - signed/unsigned compare
- `__sext64`, `__zext64` - sign/zero extend from 32-bit
- `__load64`, `__store64` - memory access
- Printf: %lld, %llu, %llx via lc_prt_dec64.mac

Convention: 64-bit values in `__acc64` (accumulator) and `__tmp64` (operand), 8 bytes each in DSEG.

## Math48

The [converted z88dk sources](../src/uc80/lib/math48/README.md) use a
separate six-byte format. They assemble with um80 0.4.4. They are
outside the standard C floating-point implementation.

## Register Convention

- Float values passed in DEHL (D=sign+exp high, E=exp low+mantissa high, HL=mantissa low)
- Second operand stored in `__tmp32` (DSEG)
- 64-bit values use `__acc64` / `__tmp64` (DSEG, 8 bytes each)
- Working variables: `__fman1/2`, `__fexp1/2`, `__fsgn1/2` in DSEG
