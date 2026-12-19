"""Check changes to array values, loop entry and nested arithmetic."""

import pytest

from ._faml import needs_toolchain, run_both, uc80_output
from .test_peer_optimizations import SPEED, SIZE, assembly


@needs_toolchain
def test_move_product_with_read_and_square(tmp_path):
    source = r"""
#include <stdio.h>
static int factor[] = {4, -2, 7};
volatile int width = 4;
int match(int k, int scale) {
    int count = 0;
    for (int i = 1; i < 7; ++i)
        for (int j = 0; j < 18; ++j)
            if (i*i + factor[k]*scale > j) ++count;
    return count;
}
int main(void) {
    for (int k = 0; k < 3; k++) printf("%d ", match(k, width));
    return 0;
}
"""
    expected, got, text = run_both(tmp_path, source, SPEED)
    assert got == expected
    for flags in ((SPEED, "--no-invariant-load"), (SPEED, "--no-square-step"), (SIZE,)):
        result, other = uc80_output(tmp_path, source, *flags)
        assert result == expected and text != other


@pytest.mark.parametrize("kind,limit,guard,change", [
    ("int", "0", "", ""),
    ("int", "n", "", ""),
    ("volatile int", "8", "", ""),
    ("int", "8", "n && ", ""),
    ("int", "8", "", "table[0]++;"),
    ("int", "8", "", "++key;"),
    ("int", "8", "", "++*p;"),
    ("int", "8", "", "mutate();"),
    ("int", "8", "", "jump: if (n < 0) goto jump;"),
])
def test_do_not_assume_an_unconditional_read(tmp_path, kind, limit, guard, change):
    source = f"""
{kind} table[5];
void mutate(void);
int count(int key, int n, int *p) {{
    int total = 0;
    for (int i = 0; i < {limit}; ++i) {{
        if ({guard}table[key] * n > i) ++total;
        {change}
    }}
    return total;
}}
"""
    flags = (SPEED, "--entry=count")
    assert assembly(tmp_path, source, *flags) == assembly(tmp_path, source, *flags, "--no-invariant-load")


@needs_toolchain
def test_alias_can_change_the_array_during_the_loop(tmp_path):
    source = r"""
#include <stdio.h>
int table[3] = {1, 2, 3};
volatile int value = 2;
int sum(int key, int scale, int *p) {
    int total = 0;
    for (int i = 0; i < 6; i++) {
        total += table[key] * scale;
        ++*p;
    }
    return total;
}
int main(void) {
    printf("%d\n", sum(1, value, &table[1]));
    return 0;
}
"""
    expected, got, text = run_both(tmp_path, source, SPEED)
    assert expected == got == "54"
    assert text == uc80_output(tmp_path, source, SPEED, "--no-invariant-load")[1]
