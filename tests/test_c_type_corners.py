"""Type corner cases: the type of a character constant, C23 auto, an inlined
uint16_t parameter, a compound literal behind a local pointer, typeof of a
function type.

* sizeof('a') and typeof('a') are int (C23 6.4.4.5); the code generator
  keeps the constant as a char internally and sizeof said 1.
* `auto x = 1.5;` made an int: the declaration had no type specifier and
  the initializer was ignored.  The type is now the unqualified type of the
  initializer after array and function decay.
* An inlined function whose parameter is a uint16_t kept a decimal literal
  such as 40000 (a long) as the argument, so `x + x` was a 32-bit sum.
"""

import pytest

from tests.test_struct_return_abi import build_and_run  # noqa: F401
from tests.test_struct_return_abi import pytestmark  # noqa: F401
from tests.test_integrate11_repair import compile_error

CONFIGS = [
    pytest.param((), id="default"),
    pytest.param(("--no-ast-optimize",), id="no-ast-optimize"),
    pytest.param(("--no-inlining",), id="no-inlining"),
]
PRINTF = ("--printf", "all")

CHAR_CONST = r"""#include <stdio.h>
int main(void) {
    printf("%d %d\n", (int)sizeof('a'), (int)sizeof(typeof('a')));
    typeof('a') x = 300;
    printf("%d\n", x);
    printf("%d\n", _Generic('a', char: 1, int: 2, default: 3));
    _Static_assert(sizeof('a') == sizeof(int), "char constant is an int");
    return 0;
}
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_character_constant_is_an_int(tmp_path, flags):
    out = build_and_run(tmp_path, CHAR_CONST, PRINTF + flags)
    assert out == "2 2\n300\n2\n", out


def test_c23_literal_types_and_inlined_function_name(tmp_path):
    source = r"""
#include <stdio.h>
#include <stdbool.h>
static int identify(void) {
    return __func__[0] == 'i' && sizeof __func__ == 9;
}
#if !true || false
#error "incorrect predefined Boolean constants"
#endif
int main(void) {
    int *p = nullptr;
    printf("%d %d %d %d\n", identify(),
           _Generic(u8"a"[0], unsigned char: 1, default: 0),
           _Generic(true, bool: 1, default: 0) && false == 0,
           p == 0 && _Generic(nullptr, typeof(nullptr): 1, default: 0));
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "1 1 1 1\n"


@pytest.mark.parametrize("flags", CONFIGS)
def test_generic_preserves_string_and_constant_expression_semantics(tmp_path, flags):
    source = r"""
#include <stdio.h>
static const char word[] = _Generic(0, default: _Generic(0, int: "word"));
enum { two = (int)_Generic(0, int: 2.5) };
int main(void) {
    int i = 0;
    int value = _Generic(++i, int: two, default: 0);
    printf("%d %s %d %d\n", (int)sizeof word, word, value, i);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, flags) == "5 word 2 0\n"


def test_countof_fixed_arrays_does_not_evaluate_the_operand(tmp_path):
    source = r"""
#include <stdio.h>
#include <stddef.h>
typedef int Row[3];
enum { rows = _Countof(Row[5]) };
int main(void) {
    Row a[rows];
    int i = 0;
    size_t cols = _Countof(a[i++]);
    printf("%d %d %d %d\n", (int)_Countof(a), (int)cols, i,
           (int)_Countof("ab" "cd"));
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "5 3 0 5\n"


def test_case_ranges_are_inclusive_and_preserve_fallthrough(tmp_path):
    source = r"""
#include <stdio.h>
static int f(long long x) {
    int result = 0;
    switch (x) {
    case -0x100000003LL ... -0x100000000LL: result += 1;
    case 2: result += 2; break;
    case 0x100000000LL ... 0x100000003LL: result = 4; break;
    case 9 ... 8: result = 9; break;
    default: result = 8;
    }
    return result;
}
int main(void) {
    printf("%d %d %d %d %d\n", f(-0x100000003LL), f(2),
           f(0x100000003LL), f(0x100000004LL), f(9));
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "3 2 4 8 8\n"


@pytest.mark.parametrize("source, message", [
    ("int main(void) { int *p = 0; return _Countof(p); }",
     "_Countof requires an array operand"),
    ("int main(void) { volatile int x = 1; switch (x) { case 1 ... 9: return 1; case 9: return 2; } return 0; }",
     "overlapping case values"),
    ("int main(void) { volatile unsigned x = 1; switch (x) { case -2 ... 2: return 1; } return 0; }",
     "outside the promoted switch type"),
    ("unsigned _BitInt(65) x; int main(void) { return x; }",
     "_BitInt width must be an integer constant from 1 to 64"),
    ("_Alignas(3) int x; int main(void) { return x; }",
     "alignment must be zero or a power of two"),
])
def test_array_count_range_and_alignment_diagnostics(tmp_path, source, message):
    rc, error = compile_error(tmp_path, source)
    assert rc != 0 and message in error


def test_positional_anonymous_aggregates(tmp_path):
    source = r"""
#include <stdio.h>
struct S { char first; union { int a; long b; }; int last; };
union U { struct { int a, b; }; long alternate; };
static struct S saved[] = { {1, 2, 3}, {4, {5}, 6} };
static union U saved_union = { {7, 8} };
static int f(int x) {
    struct S local = {1, x, 3};
    union U local_union = { {x, 4} };
    return local.a + local.last + local_union.a + local_union.b;
}
int main(void) {
    printf("%d %d %d %d %d %d %d\n", saved[0].first, saved[0].a, saved[0].last,
           saved[1].last, saved_union.a, saved_union.b, f(9));
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "1 2 3 6 7 8 25\n"


def test_static_object_alignment_survives_linking(tmp_path):
    source = r"""
#include <stdio.h>
#include <stdalign.h>
#include <stdint.h>
volatile char odd = 1;
alignas(256) volatile char table[] = {5, 6};
static alignas(32) volatile char buffer[3];
static volatile char *const address = buffer;
static unsigned check_static_local(void) {
    static alignas(64) volatile char local;
    local = table[0];
    return ((uintptr_t)&local & 63) + local;
}
int main(void) {
    buffer[2] = odd;
    printf("%u %u %d %u\n", (unsigned)((uintptr_t)table & 255),
           (unsigned)((uintptr_t)address & 31), address[2], check_static_local());
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "0 0 1 5\n"


def test_shared_automatic_objects_keep_their_alignment(tmp_path):
    source = r"""
#include <stdio.h>
#include <stdint.h>
static unsigned nested(unsigned live) {
    _Alignas(32) volatile char scratch[3];
    scratch[2] = live;
    return ((uintptr_t)scratch & 31) + scratch[2];
}
int main(void) {
    _Alignas(256) volatile char a[3];
    _Alignas(64) volatile char b[3];
    a[0] = 2;
    b[0] = 3;
    unsigned result = nested(a[0] + b[0]);
    printf("%u %u %u %d %d\n", (unsigned)((uintptr_t)a & 255),
           (unsigned)((uintptr_t)b & 63), result, a[0], b[0]);
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "0 0 5 2 3\n"


AUTO = r"""#include <stdio.h>
int main(void){
    auto a = 1.5;
    auto b = 1.5f;
    auto c = 1;
    auto d = 1L;
    auto e = 1u;
    auto f = 1ull;
    auto g = 'x';
    auto h = 1.5L;
    auto i = (short)3;
    auto j = (unsigned char)200;
    auto k = 3 > 2;
    auto l = "str";
    auto m = (float)2;
    auto n = 1.0 + 2;
    auto o = 2.5f * 2;
    auto p = (long long)5;
    auto q = &a;
    auto r = (const int)4;
    printf("%d %d %d %d %d %d %d %d\n", (int)sizeof a, (int)sizeof b, (int)sizeof c, (int)sizeof d, (int)sizeof e, (int)sizeof f, (int)sizeof g, (int)sizeof h);
    printf("%d %d %d %d %d %d %d %d %d %d\n", (int)sizeof i, (int)sizeof j, (int)sizeof k, (int)sizeof l, (int)sizeof m, (int)sizeof n, (int)sizeof o, (int)sizeof p, (int)sizeof q, (int)sizeof r);
    printf("%f %f %d %ld %u %d\n", a, b, c, d, e, g);
    printf("%f %f %f\n", h, n, o);
    printf("%d %d %f\n", i, j, m);
    printf("%d %s %lld %d\n", k, l, p, r);
    double aa = 2.5; auto s = aa * 2; printf("%f\n", s);
    auto t = 7 / 2.0; printf("%f %d\n", t, (int)sizeof t);
    return 0;
}
"""

AUTO_OUT = """4 4 2 4 2 8 2 4
2 1 2 2 4 4 4 8 2 2
1.500000 1.500000 1 1 1 120
1.500000 3.000000 5.000000
3 200 2.000000
1 str 5 4
5.000000
3.500000 4
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_auto_deduces_the_initializer_type(tmp_path, flags):
    out = build_and_run(tmp_path, AUTO, PRINTF + flags)
    assert out == AUTO_OUT, out


AUTO_MORE = r"""#include <stdio.h>
int arr[3] = {4, 5, 6};
struct S { int a; long b; };
int main(void) {
    auto p = arr;                 /* int * after decay */
    auto q = &arr[1];
    auto d = 2.5;
    const double cd = 7.5;
    auto e = cd;                  /* unqualified double */
    struct S s = {1, 2};
    auto t = s;
    auto u = s.b;
    for (auto x = 0.5; x < 2.0; x += 0.5) printf("%f ", x);
    p[1] = 9;
    printf("%d %d %f %f %d %ld %d\n", *q, (int)sizeof p, d, e, t.a, u,
           (int)sizeof t);
    return 0;
}
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_auto_with_arrays_structs_and_for(tmp_path, flags):
    out = build_and_run(tmp_path, AUTO_MORE, PRINTF + flags)
    assert out == "0.500000 1.000000 1.500000 9 2 2.500000 7.500000 1 2 6\n", out


INLINE16 = r"""#include <stdio.h>
#include <stdint.h>
volatile int vi = 7;
static long f1(uint16_t x) { return (uint16_t)(x * 2); }
static long f2(uint16_t x) { return (long)(x + x); }
static long f3(uint16_t x) { return x * 2UL; }
static long f4(uint16_t x) { return (long)(x - 70000L + 70000L); }
static int f5(uint16_t x) { return x * 2 < 1000; }
static int f6(uint16_t x) { return (x + 1) == 0; }
static long f7(uint16_t x) { return (long)(x << 1); }
static long f8(uint16_t x) { return -(long)x; }
static int f9(uint16_t x) { return (x ^ 0xFFFF) == 5; }
static int f10(uint16_t x) { return x + vi > 3; }
static long f11(uint16_t x) { return (long)(x + 1); }
static int f12(uint16_t x) { return (x >> 15) == 1; }
static uint16_t f13(uint16_t x) { return x + 0x8000; }
static int f14(unsigned x) { return (x + 1) == 0; }
int main(void) {
    printf("%ld %ld %ld %ld\n", f1(40000), f2(40000), f3(40000), f4(40000));
    printf("%d %d %ld %ld\n", f5(40000), f6(65535), f7(40000), f8(40000));
    printf("%d %d %ld %d\n", f9(65530), f10(65535), f11(65535), f12(40000));
    printf("%d %d\n", f13(40000), f14(65535));
    printf("%ld %ld\n", f1(0xA000), f2(0xA000));
    return 0;
}
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_inlined_uint16_parameter_with_a_decimal_literal(tmp_path, flags):
    out = build_and_run(tmp_path, INLINE16, PRINTF + flags)
    assert out == ("14464 14464 80000 40000\n0 1 14464 -40000\n"
                   "1 1 0 1\n7232 1\n16384 16384\n"), out


COMPOUND = r"""#include <stdio.h>
int sum(const int *p, int n){ int s=0; while(n--) s += *p++; return s; }
int f(int k){
    const int *p = (const int[]){1,2};
    return p[k];
}
int g(void){
    const int *p;
    p = (const int[]){5,6,7};
    return p[2];
}
int h(int k){
    const int *p = k ? (const int[]){1,2} : (const int[]){3,4};
    return p[1];
}
int main(void){
    int x = f(1);
    const char *s = (const char[]){'h','i',0};
    const int *q = (const int[]){1,2,3};
    int *r = (int[3]){4,5,6};
    printf("%d %d %d %s %d %d\n", x, g(), h(0), s, sum(q,3), sum(r,3));
    return 0;
}
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_local_pointer_to_a_compound_array_literal(tmp_path, flags):
    out = build_and_run(tmp_path, COMPOUND, PRINTF + flags)
    assert out == "2 7 4 hi 6 15\n", out


TYPEOF_FN = r"""#include <stdio.h>
typeof(int (void)) f;
int f(void) { return 7; }
typeof(int (int, int)) add;
int add(int a, int b) { return a + b; }
int main(void) {
    typeof(int (void)) *fp = f;
    typeof(add) *ap = add;
    printf("%d %d\n", fp(), ap(2, 3));
    return 0;
}
"""


def test_typeof_of_a_function_type(tmp_path):
    out = build_and_run(tmp_path, TYPEOF_FN, PRINTF)
    assert out == "7 5\n", out


INLINE16_SMALL = r"""#include <stdio.h>
#include <stdint.h>
static long f(uint16_t x) { return (long)(-x); }
static long g(uint16_t x) { return (long)(~x); }
static long h(uint16_t x) { return (long)(2 - x); }
static int k(uint16_t x) { return (-x) > 100; }
static long m(uint16_t x) { return (long)(x - 1); }
int main(void) {
    printf("%ld %ld %ld %d\n", f(300), g(300), h(300), k(300));
    printf("%ld %ld %ld\n", f(32767), f(sizeof(int)), m(0));
    printf("%ld %ld\n", f(300u), f(0));
    return 0;
}
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_inlined_uint16_parameter_with_a_small_literal(tmp_path, flags):
    # A plain decimal literal is a signed int: it must be converted to the
    # unsigned parameter type before -x, ~x or a comparison sees it.
    out = build_and_run(tmp_path, INLINE16_SMALL, PRINTF + flags)
    assert out == ("65236 65235 65238 1\n32769 65534 65535\n"
                   "65236 0\n"), out


AUTO_SHAPES = r"""#include <stdio.h>
int fn(void) { return 5; }
struct S { char c; long l; } gm;
long gl;
int main(void) {
    auto s = "str";
    auto s2 = "ye" "s";
    printf("%c %c %c %d\n", s[0], s[1], *(s + 2), (int)sizeof(*s));
    s2++;
    printf("%c %c\n", *s2, s2[1]);
    auto fp = fn;
    printf("%d\n", fp());
    auto x1 = 1.5, x2 = 2.5;
    printf("%d\n", (int)(x1 + x2));
    auto i1 = 100000L, i2 = 7L, i3 = i1 / i2;
    printf("%d %d\n", (int)i3, (int)sizeof i2);
    auto c1 = 'a', c2 = 1.5f;
    printf("%d %d\n", (int)sizeof c1, (int)sizeof c2);
    return 0;
}
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_auto_string_function_and_several_declarators(tmp_path, flags):
    out = build_and_run(tmp_path, AUTO_SHAPES, PRINTF + flags)
    assert out == "s t r 1\ne s\n5\n4\n14285 4\n2 4\n", out


SIZEOF_TYPEOF = r"""#include <stdio.h>
struct M { char c; long l; } gm;
long gl;
int main(void) {
    long ll;
    printf("%d %d %d %d\n", (int)sizeof(typeof(gl)), (int)sizeof(typeof(gm)),
           (int)sizeof(typeof(gm.l)), (int)sizeof(typeof(1L)));
    printf("%d %d\n", (int)sizeof(typeof(ll)), (int)sizeof(typeof(ll) *));
    printf("%d %d %d\n", (int)sizeof('a') == 2,
           (int)sizeof 'a' == (int)sizeof(int),
           (long)sizeof('a') == (long)sizeof(int));
    int a = (int)sizeof('a');
    printf("%d\n", a);
    return 0;
}
"""


@pytest.mark.parametrize("flags", CONFIGS)
def test_sizeof_of_typeof_and_char_constant_in_a_comparison(tmp_path, flags):
    out = build_and_run(tmp_path, SIZEOF_TYPEOF, PRINTF + flags)
    assert out == "4 5 4 4\n4 2\n1 1 1\n2\n", out


ROUND = r"""#include <stdio.h>
#include <math.h>
int main(void) {
    printf("%ld %ld %ld %ld\n", lround(2.5), lround(-2.5), lround(0.4),
           lround(123456.5));
    printf("%lld %lld %lld\n", llround(1e10), llround(-1e10), llround(-0.5));
    printf("%ld %ld\n", lround(1e30), lround(-1e30));
    printf("%lld %lld\n", llround(1e30), llround(-1e30));
    return 0;
}
"""


def test_lround_and_llround_saturate(tmp_path):
    out = build_and_run(tmp_path, ROUND, PRINTF)
    assert out == ("3 -3 0 123457\n10000000000 -10000000000 -1\n"
                   "2147483647 -2147483648\n"
                   "9223372036854775807 -9223372036854775808\n"), out


@pytest.mark.parametrize("flags", [(), ("--int=32",), ("--no-shared-storage",)])
def test_c23_va_start_with_or_without_named_parameters(tmp_path, flags):
    source = r"""
#include <stdarg.h>
#include <stdio.h>
static int first(...) {
    va_list ap;
    va_start(ap);
    return va_arg(ap, int);
}
static int after_named(int *side, long fixed, ...) {
    va_list ap;
    va_start(ap, ++*side);
    return fixed + va_arg(ap, int);
}
int main(void) {
    int side = 0;
    int a = first(7, 8);
    int b = after_named(&side, 20L, 6);
    printf("%d %d %d\n", a, b, side);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, flags) == "7 26 0\n"


def test_explicit_octal_and_delimited_escapes(tmp_path):
    source = r"""
#include <stdio.h>
#if 0O17U != 15 || '\o{101}' != 65 || '\x{42}' != 66
#error incorrect preprocessor value
#endif
static const char text[] = "\x{41}2\o{103}7";
int main(void) {
        if ('\x{41}' != 65 || '\o{102}' != 66)
            return 1;
    printf("%s %u\n", text, 0o3'77u);
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "A2C7 255\n"


def test_generic_type_operand_retains_qualifiers_and_array_shape(tmp_path):
    source = r"""
#include <stdio.h>
typedef const int CI;
typedef int matrix[3][2];
int main(void) {
    int ok = _Generic(CI, int: 0, const int: 1)
          && _Generic(const int *, int *: 0, const int *: 1)
          && _Generic(matrix, int[3][*]: 1, default: 0)
          && _Generic(matrix, int[*][2]: 1, default: 0)
          && _Generic(matrix, int[2][*]: 0, int[3][2]: 1)
          && _Generic(int (*)(long), int (*)(int): 0, int (*)(long): 1);
    if (!ok)
        return 1;
    puts(_Generic(matrix, int[*][*]: "matrix", default: "other"));
    return 0;
}
"""
    assert build_and_run(tmp_path, source) == "matrix\n"
