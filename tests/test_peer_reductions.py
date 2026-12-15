"""Small defined-behavior examples for operations in the z88dk suite."""
import pytest

from .test_struct_return_abi import build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize("flags", [(), ("-O0",), ("--opt-code-size",), ("--opt-code-speed",)])
def test_indexing_and_loop_scope(tmp_path, flags):
    source = r"""
#include <stdio.h>
volatile int i = 1;
volatile unsigned char data[] = {12, 235, 45};
static int f(void) { return 1; }
int main(void) {
    long values[] = {1234567L, 8888888L, 7654321L};
    long *p = values;
    int j = 23, sum = 0;
    int a[3];
    i[p] = 1000000L + i[data];
    ++2[values];
    for (int j = 1; j <= 3; ++j) {
        sum += j;
        for (int j = 0; j < 2; ++j) sum += j;
        sum += j;
    }
    printf("%ld %ld %ld %d %d %d\n", 0[p], p[1], values[2], &i[values] == &p[1], j, sum);
    printf("%d %d %d\n", _Generic(a, int*:1, default:0),
           _Generic(f, int (*)(void):2, default:0), sizeof(i[data]));
    return 0;
}
"""
    assert "1234567 1000235 7654322 1 23 15\n1 2 1\n" in build_and_run(tmp_path, source, flags)


@pytest.mark.parametrize("flags", [("--opt-code-size",), ("--opt-code-speed",)])
def test_unsigned_product_and_signed_shifts(tmp_path, flags):
    source = r"""
#include <stdio.h>
volatile unsigned long a = 715827883UL, b = 3;
volatile long long v = -9223372036854775807LL - 1LL;
volatile unsigned long long u = 1ULL << 63;
int main(void) {
    unsigned i;
    if (a*b != 2147483649UL || -a*b != 2147483647UL) return 1;
    for (i = 1; i < 64; ++i) {
        if ((u >> i) != (1ULL << (63-i))) return 2;
        if ((v >> i) != -(1LL << (63-i))) return 3;
    }
    puts("arithmetic ok");
    return 0;
}
"""
    assert "arithmetic ok" in build_and_run(tmp_path, source, flags)


def test_separate_peephole_regions_share_one_label_namespace():
    from uc80.main import _Peephole

    class NoChange:
        def optimize(self, text):
            return text

    piece = "\n".join("\t" + op.replace(" ", "\t") for op in (
        "ld A,H", "xor 128", "ld D,A", "ld A,L", "sub 1", "ld A,D",
        "sbc A,128", "jp nc,@there"))
    opt = _Peephole(NoChange())
    one, two = opt.optimize(piece), opt.optimize(piece)
    assert "@SG" in one and "@SG" in two and one != two


@pytest.mark.parametrize("flags", [(), ("--int=32",)])
def test_stdbit_generic_width_and_single_evaluation(tmp_path, flags):
    source = r"""
#include <stddef.h>
#include <stdbit.h>
#include <stdio.h>
int main(void) {
    unsigned char c = 7;
    unsigned short s = 1;
    unsigned long x = 0x80000000UL;
    unsigned long long y = 0x8000000000000001ULL;
    nullptr_t p = nullptr;
    if (p != nullptr) return 1;
    if (stdc_count_ones(c++) != 3 || c != 8 || stdc_leading_zeros(c) != 4) return 2;
    if (stdc_trailing_zeros(s) || stdc_leading_zeros(s) != 15) return 3;
    if (stdc_bit_width(x) != 32 || stdc_bit_width(y) != 64) return 4;
    if (stdc_count_zeros(y) != 62 || stdc_bit_floor(y) != y-1) return 5;
    if (stdc_first_leading_zero(0U) != 1 || stdc_first_trailing_one(0U) != 0) return 6;
    if (stdc_bit_ceil(0U) != 1 || stdc_leading_zeros(0U) != sizeof(unsigned)*8) return 7;
    if (sizeof(stdc_bit_ceil(c)) != 1 || sizeof(stdc_bit_floor(y)) != 8) return 8;
    puts("bits ok");
    return 0;
}
"""
    assert "bits ok" in build_and_run(tmp_path, source, flags)
