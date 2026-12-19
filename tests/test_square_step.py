"""Check consecutive squares in both directions and at integer limits."""

import pytest

from ._faml import needs_toolchain, run_both, uc80_output
from .test_peer_optimizations import SIZE, SPEED, assembly


@needs_toolchain
def test_square_in_condition_and_body(tmp_path):
    source = r"""
#include <stdio.h>
volatile long limit = 200000L;
long sum(long n) {
    long total = 0;
    for (long value = 3; value * value < n; ++value) {
        if (value == 7) continue;
        if (value * value > 180000L) break;
        total += value * value;
    }
    return total;
}
int main(void) {
    printf("%ld %ld %ld\n", sum(0), sum(limit), sum(100));
    return 0;
}
"""
    expected, got, text = run_both(tmp_path, source, SPEED)
    assert got == expected and "__mul32" not in text
    for flags in ((SPEED, "--no-square-step"), (SIZE,), (SPEED, "--optnone", "sum")):
        got, other = uc80_output(tmp_path, source, *flags)
        assert got == expected
        assert "__mul32" in other


@needs_toolchain
def test_count_down_crosses_zero_and_preserves_final_counter(tmp_path):
    source = r"""
#include <stdio.h>
volatile int stop = -9;
int main(void) {
    int j, sum = 0;
    for (j = 6; j > stop; --j) {
        if (j == 2) continue;
        sum += j * j;
    }
    printf("%d %d\n", sum, j);
    return 0;
}
"""
    expected, got, text = run_both(tmp_path, source, SPEED)
    assert got == expected
    other, baseline = uc80_output(tmp_path, source, SPEED, "--no-square-step")
    assert other == got and text != baseline


@needs_toolchain
def test_unsigned_wrap_and_large_initial_square(tmp_path):
    source = r"""
#include <stdio.h>
int main(void) {
    int left = 4;
    for (unsigned n = 65534u; left; n++) {
        printf("%u ", n * n);
        --left;
    }
    for (unsigned long k = 65535ul; k < 65538ul; ++k)
        printf("%lu ", k * k);
    return 0;
}
"""
    expected = "4 1 0 1 4294836225 0 131073"
    got, text = uc80_output(tmp_path, source, SPEED)
    other, baseline = uc80_output(tmp_path, source, SPEED, "--no-square-step")
    assert got == other == expected
    assert text != baseline


@pytest.mark.parametrize("declaration,init,update,extra", [
    ("volatile int", "0", "i++", ""),
    ("int", "start", "i++", ""),
    ("int", "0", "i += 2", ""),
    ("int", "0", "i++", "i += start;"),
    ("int", "0", "i++", "edit(&i);"),
    ("int", "0", "i++", "{ int i = start; n += i*i; }"),
    ("int", "0", "i++", "again: if (n < 0) goto again;"),
])
def test_require_one_update_and_no_other_entry(tmp_path, declaration, init, update, extra):
    source = f"""
void edit(int *);
int sum(int start) {{
    int n = 0;
    for ({declaration} i = {init}; i < 10; {update}) {{
        {extra}
        n += i*i;
    }}
    return n;
}}
"""
    flags = (SPEED, "--entry=sum")
    assert assembly(tmp_path, source, *flags) == assembly(tmp_path, source, *flags, "--no-square-step")
