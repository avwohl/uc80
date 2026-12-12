"""Infinity and NaN: the values math.h hands out, and how printf shows them.

`INFINITY` was `((double)0x7FFFFFFF)` and `NAN` was `((double)0)`, so
`isinf(INFINITY)` was false and `NAN` compared equal to zero -- both silent.
They are now folded from the GCC builtins, which makes them real constant
expressions with the right bit patterns, usable in a static initializer.

A literal too large for binary32 used to stop the compiler with "internal
error: float too large to pack with f format"; C23 6.3.1.5p2 says it
becomes an infinity.

And `%f` printed a NaN as `inf`: it tested only the exponent, and it tested
it after a rounding pass that does not preserve the mantissa telling the two
apart.  `%F` printed lowercase where C17 7.21.6.1p8 asks for `INF` / `NAN`.
"""

import struct

import pytest

from tests.test_struct_return_abi import build_and_run  # noqa: F401
from tests.test_struct_return_abi import pytestmark  # noqa: F401


def test_size_mode_converts_every_unsigned_byte_to_binary32(tmp_path):
    source = r"""
#include <stdio.h>
typedef union { unsigned long bits; float value; } float_bits;
static volatile unsigned char current;
int main(void) {
    for (unsigned i = 0; i < 256; ++i) {
        float_bits x;
        current = (unsigned char)i;
        x.value = current;
        printf("%08lx\n", x.bits);
    }
    return 0;
}
"""
    expected = "".join(struct.pack(">f", value).hex() + "\n" for value in range(256))
    assert build_and_run(tmp_path, source, ("--opt-code-size",)) == expected
    assert "__u8tof:" in (tmp_path / "t.mac").read_text()


def test_speed_mode_float_doubling(tmp_path):
    source = r"""
#include <stdio.h>
typedef union { unsigned long bits; float value; } float_bits;
static volatile unsigned long patterns[] = {
    0, 0x80000000UL, 1, 0x80000001UL,
    0x00800000UL, 0x3fc00000UL, 0xbfc00000UL, 0xbfe12345UL,
    0x7effffffUL, 0x7f000000UL, 0xff800000UL, 0x7fc12345UL
};
int main(void) {
    for (unsigned i = 0; i < sizeof patterns / sizeof patterns[0]; ++i) {
        float_bits x, result;
        x.bits = patterns[i];
        result.value = (i & 1) ? x.value * 2.0f : 2.0f * x.value;
        printf("%08lx\n", result.bits);
    }
    return 0;
}
"""
    expected = (
        "00000000\n80000000\n00000000\n80000000\n01000000\n"
        "40400000\nc0400000\nc0612345\n7f7fffff\n7f800000\nff800000\n7fc00000\n"
    )
    assert build_and_run(tmp_path, source, name="runtime") == expected
    assert build_and_run(tmp_path, source, ("--opt-code-speed",), name="fast") == expected
    assert "FDOUBLE_DONE" in (tmp_path / "fast.mac").read_text()


def test_literal_division_rounds_to_binary32(tmp_path):
    source = r"""
#include <stdio.h>
typedef union { unsigned long bits; float value; } float_bits;
int main(void) {
    float_bits a, b, c;
    a.value = 3.0f / 32;
    b.value = 2.4f / 24;
    c.value = -17.0f / 3;
    printf("%08lx %08lx %08lx\n", a.bits, b.bits, c.bits);
    return 0;
}
"""
    expected = "3dc00000 3dcccccd c0b55555\n"
    assert build_and_run(tmp_path, source, ("-O0",), name="runtime") == expected
    assert build_and_run(tmp_path, source, name="fast") == expected
    assert "__fdiv:" in (tmp_path / "runtime.mac").read_text()
    assert "__fdiv:" not in (tmp_path / "fast.mac").read_text()


def test_float_division_respects_unsigned_negation(tmp_path):
    source = r"""
#include <stdio.h>
int main(void) {
    float value = -1U / 2.0f;
    printf("%lu\n", (unsigned long)value);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, ("--no-ast-optimize",)) == "32767\n"


MACROS = """#include <stdio.h>
#include <math.h>
static double si = INFINITY;
static double sn = NAN;
int main(void) {
    double i = INFINITY, n = NAN;
    printf("%d %d %d %d\\n", isinf(i), isnan(n), isinf(si), isnan(sn));
    printf("%d\\n", n == 0.0);
    return 0;
}
"""


def test_infinity_and_nan_are_what_they_claim(tmp_path):
    out = build_and_run(tmp_path, MACROS, ("--printf", "int"))
    assert "1 1 1 1\n" in out, out
    # NAN used to be 0.0, so this compared equal.  (A NaN compares
    # unordered now: tests/test_float_nan_compare.py.)
    assert "0\n" in out, out


OVERFLOW = """#include <stdio.h>
#include <math.h>
static double s = 1e40;
int main(void) {
    double a = 1e40, b = -1e40;
    printf("%d %d %d\\n", isinf(a), isinf(b), isinf(s));
    return 0;
}
"""


def test_a_literal_too_large_for_a_float_becomes_an_infinity(tmp_path):
    out = build_and_run(tmp_path, OVERFLOW, ("--printf", "int"))
    assert "1 1 1\n" in out, out


PRINTING = """#include <stdio.h>
#include <math.h>
int main(void) {
    double n = NAN, i = INFINITY, m = -INFINITY;
    printf("[%f][%F][%e][%g]\\n", n, n, n, n);
    printf("[%f][%F][%e][%g]\\n", i, i, i, i);
    printf("[%f][%F]\\n", m, m);
    return 0;
}
"""


def test_printf_names_an_infinity_and_a_nan_apart(tmp_path):
    out = build_and_run(tmp_path, PRINTING, ("--printf", "float"))
    assert "[nan][NAN][nan][nan]\n" in out, out
    assert "[inf][INF][inf][inf]\n" in out, out
    assert "[-inf][-INF]\n" in out, out


DETECTION = """#include <stdio.h>
int under_default(int n) {
    switch (n) {
    default:
        printf("[%f]\\n", 1.5);
    }
    return 0;
}
int in_an_initializer(void) {
    int a[2] = { printf("[%f]\\n", 2.5), 0 };
    return a[1];
}
int main(void) { under_default(0); in_an_initializer(); return 0; }
"""


def test_a_printf_anywhere_registers_its_conversions(tmp_path):
    """Auto-detection decides which handlers the dispatch table carries.  A
    printf it cannot see leaves the conversion to be echoed verbatim."""
    out = build_and_run(tmp_path, DETECTION)
    assert "[1.500000]\n" in out, out
    assert "[2.500000]\n" in out, out


def test_a_constant_that_does_not_fit_a_float_is_diagnosed(tmp_path):
    """C23 6.4.4p2 makes the value of a constant being representable a
    constraint, so becoming an infinity needs saying.  It used to stop the
    compiler with an internal error instead."""
    import subprocess
    import sys
    from tests.test_struct_return_abi import REPO
    src = tmp_path / "o.c"
    src.write_text("static float g = 1e39f;\nint main(void){ return 0; }\n")
    r = subprocess.run(
        [sys.executable, "-m", "uc80.main", str(src), "-o", str(tmp_path / "o.mac")],
        capture_output=True, text=True, cwd=str(REPO))
    assert r.returncode == 0, r.stderr
    assert "outside the range a float can represent" in r.stderr, r.stderr


def test_infinity_itself_is_not_diagnosed(tmp_path):
    import subprocess
    import sys
    from tests.test_struct_return_abi import REPO
    src = tmp_path / "i.c"
    src.write_text("#include <math.h>\nstatic double i = INFINITY;\n"
                   "int main(void){ return isinf(i); }\n")
    r = subprocess.run(
        [sys.executable, "-m", "uc80.main", str(src), "-o", str(tmp_path / "i.mac")],
        capture_output=True, text=True, cwd=str(REPO))
    assert r.returncode == 0, r.stderr
    assert "outside the range" not in r.stderr, r.stderr
