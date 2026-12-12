"""Run the language features through the CP/M compiler, linker and emulator."""

import pytest

from tests.test_semcheck import compile_c, run_program
from tests.test_struct_return_abi import REPO, build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize(("example", "input_bytes", "output"), [
    ("vla_edit_distance", b"kitten\nsitting\n", "3\n"),
    ("vla_edit_distance", b"openai\nopen\n", "2\n"),
    ("bitint_sequence", None, "4 accepted, latest 2\n"),
])
def test_example_programs(tmp_path, example, input_bytes, output):
    source = (REPO / "examples" / f"{example}.c").read_text()
    assert build_and_run(tmp_path, source, input_bytes=input_bytes) == output


def test_omitted_conditional_evaluates_left_once(tmp_path):
    source = r"""
#include <stdio.h>
static unsigned calls;
static long pick(long value) { ++calls; return value; }
static const long value = 3 ?: 6L;
int main(void) {
    long a = pick(70000L) ?: pick(9);
    long b = pick(0) ?: pick(80);
    unsigned long long c = 4 ?: 0x100000000ULL;
    char text[] = "yes";
    char *p = (char *)0 ?: text;
    double d = -0.0 ?: 2.5;
    printf("%ld %ld %lu %u %s %d %ld\n", a, b, (unsigned long)c, calls,
           p, (int)d, value);
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "70000 80 4 3 yes 2 3\n"


@pytest.mark.parametrize("declaration", [
    'static_assert(0, "file assertion");',
    'struct S { int n; static_assert(0, "member assertion"); };',
    'static int f(void) { return (static_assert(0, "discarded function"), 1); }',
    'int main(void) { return sizeof(int[1 + _Generic(static_assert(0), void: 1)]); }',
    'int f(int x) { return (static_assert(x), 2); }',
])
def test_static_assertion_diagnostics(tmp_path, declaration):
    result = compile_c(tmp_path, {"asserts.c": declaration})
    assert result.returncode != 0
    assert "static assertion" in result.stderr
    assert "internal error" not in result.stderr


def test_static_assertion_uses_lexical_types(tmp_path):
    source = r"""
#include <stdio.h>
#include <stddef.h>
struct packet { unsigned char tag; unsigned short length; };
enum { limit = 2, next = limit + 1 };
static_assert(offsetof(struct packet, length) == 1);
static_assert(next == 3);
#define COUNT(x) (static_assert(sizeof(x) > 2), sizeof(x) / sizeof((x)[0]))
int main(void) {
    unsigned short values[3];
    typedef char element;
    static_assert(sizeof(element) == 1);
    int n = COUNT(values);
    { typedef long element; static_assert(sizeof(element) == sizeof(long)); }
    printf("%d %d\n", n, _Generic(static_assert(1), void: 1, default: 0));
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "3 1\n"


def test_unicode_linkage_macros_and_pasting(tmp_path):
    units = {
        "entry.c": r"""
#include <stdio.h>
#define JOIN(x, y) x ## y
#define μ(δ) ((δ) + 1)
extern int \u03bc\u03ad\u03c4\u03c1\u03bf(int);
int main(void) {
    int JOIN(caf, é) = 9;
#if defined(μ)
    printf("%d %d\n", μέτρο(caf\u00e9), μ(4));
#endif
    return 0;
}
""",
        "metric.c": "int μέτρο(int n) { return 2 * n; }\n",
    }
    assert run_program(tmp_path, units)[0] == "18 5"


@pytest.mark.parametrize("flags", [(), ("-O0",), ("--int=32",)])
def test_variable_array_bounds_and_scope_exit(tmp_path, flags):
    source = r"""
#include <stdio.h>
static unsigned count;
static unsigned extent(unsigned n) { ++count; return n; }
static unsigned exercise(unsigned r, unsigned c) {
    unsigned sum = 0;
    unsigned a[extent(r)][extent(c)];
    unsigned i;
    for (i = 0; i < r; ++i) {
        unsigned scratch[c + 3];
        scratch[0] = i + 10;
        if (i == 1)
            continue;
        if (i == 3)
            break;
        a[i][c - 1] = scratch[0];
        sum += a[i][c - 1];
    }
    {
        int scratch[c];
        scratch[0] = 1;
        sum += scratch[0];
        goto finished;
    }
finished:
    c = 1; /* Changing a bound variable does not change an existing array. */
    return sum + sizeof a / sizeof(unsigned) + sizeof a[0] / sizeof(unsigned);
}
int main(void) {
    unsigned i, sum = 0;
    for (i = 0; i < 150; ++i)
        sum += exercise(5, 7);
    printf("%u %u\n", sum, count);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, flags) == "9750 300\n"


def test_goto_into_vla_scope_is_rejected(tmp_path):
    result = compile_c(tmp_path, {"vla.c": "void f(int n) { goto use; int a[n]; use: a[0] = 2; }"})
    assert result.returncode == 1
    assert "goto enters the scope of a variable length array" in result.stderr


@pytest.mark.parametrize("flags", [(), ("--int=32",)])
def test_bit_precise_conversions_and_arithmetic(tmp_path, flags):
    source = r"""
#include <stdio.h>
typedef unsigned _BitInt(9) u9;
typedef _BitInt(12) s12;
typedef unsigned _BitInt(40) u40;
enum { phase_bits = 3 };
enum phase : unsigned _BitInt(phase_bits) { FIRST, LAST = 7 };
static u9 object = 1023;
static u9 call(u9 n) { return n + 1; }
int main(void) {
    u9 p = object++;
    u9 q = object;
    s12 negative = (s12)4093;
    u9 sum = (u9)500 + (u9)50;
    unsigned sign = (_BitInt(9))-1 == (u9)511;
    u40 wide = 0xffffffffffuLL;
    wide++;
    enum phase phase = LAST;
    ++phase;
    printf("%u %u %d %u %u %u %u %u\n",
           (unsigned)p, (unsigned)q, (int)negative, (unsigned)sum,
           (unsigned)call(1023), sign, (unsigned)wide, (unsigned)phase);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, flags) == "511 0 -3 38 0 1 0 0\n"


@pytest.mark.parametrize("flags", [(), ("--int=32",)])
def test_vla_typedef_pointer_parameter_and_runtime_sizeof(tmp_path, flags):
    source = r"""
#include <stdio.h>
static unsigned queries;
static unsigned extent(unsigned n) { ++queries; return n; }
static int inspect(unsigned rows, unsigned cols, int matrix[rows][cols]) {
    typedef int Row[cols];
    Row *p = matrix;
    p += 2;
    p--;
    p -= 1;
    ++p;
    unsigned initial = cols;
    cols = 1;
    return (*p)[initial - 1] + sizeof *p / sizeof(int) + (p - matrix);
}
int main(void) {
    volatile unsigned rows = 2, cols = 5;
    int a[rows][cols];
    a[1][4] = 7;
    unsigned size = sizeof(int[extent(cols)]);
    int *flat = &a[0][0];
    unsigned from_cast = ((int (*)[cols])flat)[1][4];
    printf("%d %u %u %u\n", inspect(rows, cols, a), size / sizeof(int), queries, from_cast);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, flags) == "13 5 1 7\n"


def test_precise_integer_constants_are_normalized(tmp_path):
    source = r"""
#include <stdio.h>
#include <limits.h>
static_assert(BITINT_MAXWIDTH == 64);
static_assert((_BitInt(9))-1 == 511uwb, "comparison uses unsigned precision");
static_assert((511uwb + 1uwb) == 0, "addition wraps at 9 bits");
static unsigned _BitInt(17) x = { 131075UL };
typedef unsigned _BitInt(11) small;
static struct { small field; } s = { 4097 };
int main(void) {
    small y = { 2049 };
    unsigned _BitInt(17) z = (unsigned _BitInt(17))65536UL + x;
    printf("%lu %u %u\n", (unsigned long)z, (unsigned)s.field, (unsigned)y);
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "65539 1 1\n"


def test_precise_integer_operators_at_two_storage_widths(tmp_path):
    source = r"""
#include <stdio.h>
typedef unsigned _BitInt(40) u40;
typedef _BitInt(12) s12;
static void unsigned_operations(u40 a, u40 b) {
    printf("%llx %llx %llx %llx %llx %d %llx\n",
           (unsigned long long)(a * b), (unsigned long long)(a / b),
           (unsigned long long)(a % b), (unsigned long long)(a >> 1),
           (unsigned long long)(a << 2), a >= b, (unsigned long long)~a);
}
static void signed_operations(s12 a, s12 b) {
    printf("%d %d %d %d %d %d\n", (int)(a * b), (int)(a / b),
           (int)(a % b), (int)(a >> 1), a >= b, (int)(a ^ b));
}
int main(void) {
    unsigned_operations(0xabcd123487ULL, 0x27617);
    signed_operations(-543, 3);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, ("--printf=all",)) == (
        "1a39e6f221 45cd20 6a7 55e6891a43 af3448d21c 1 5432edcb78\n"
        "-1629 -181 0 -272 0 -542\n"
    )


@pytest.mark.parametrize(("source", "diagnostic"), [
    ("int f(x) int x; { return x; }", "unexpected token"),
    ("int cafe\u0301;", "Unicode NFC"),
    ("int f(); int g(void) { return f(1); }", "function expects 0 argument"),
    ("struct T; void f(void) { struct T x; }", "has incomplete type"),
    ("void f(void) { static int g(void); }", "block-scope function declaration"),
    ("inline int f(int n);", "has no definition"),
    ("int x = 4; extern _Alignas(int) int x;", "missing its alignment specifier"),
    ("void f(const void);", "void must be the only parameter"),
    ("static int a[] = \"text\";", "requires an array of character type"),
    ("struct S; static struct S value;", "tentative definition"),
    ("static int x; void f(void) { int x; { extern int x; } }", "both internal and external linkage"),
    ("#define CAT(x,y) x##y\nint CAT(\\,u03b4);", "token pasting cannot form"),
    ("#if 1 ? 1 : \"x\"[0]\n#endif", "string literal in preprocessor integer expression"),
    ("/* incomplete", "unterminated block comment"),
    ("struct S; void f(struct S *p) { (void)*p; }", "value of an incomplete"),
    ("#include <stdarg.h>\nvoid f(int x){ va_list a; va_start(a); }", "requires a variadic function"),
    ("extern int x; _Static_assert(1 || x);", "requires an integer constant expression"),
    ("struct S { int x; int y : sizeof ((struct S *)0)->x; };", "member access requires a complete"),
    ("struct S { int x; }; _Atomic struct S o; int f(void) { return o.x; }", "member access on an atomic"),
])
def test_language_constraint_diagnostics(tmp_path, source, diagnostic):
    result = compile_c(tmp_path, {"bad.c": source})
    assert result.returncode != 0
    assert diagnostic in result.stderr
    assert "internal error" not in result.stderr
