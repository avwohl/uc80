"""Bounded direct-call evaluation, including observable fallback cases."""

import pytest

from .test_peer_optimizations import SPEED, SIZE, assembly, compare
from .test_struct_return_abi import pytestmark  # noqa: F401


OFF = "--no-call-eval"


@pytest.fixture(params=[SPEED, SIZE])
def flags(request):
    return (request.param, "--no-inlining", "--no-known-args")


@pytest.mark.parametrize("items,limit,total", [
    ("0,1,2", 3, 5), ("10,-3,4,2", 4, 13), ("99,2,3", 0, 0),
])
def test_local_array_and_nested_integer_call(tmp_path, flags, items, limit, total):
    src = f"""
#include <stdio.h>
static int square(int a) {{ return a * a; }}
static int reduce(const int *p, int n) {{
    int sum = 0;
    for (int k=0; k<n; k++) {{
        if (p[k] > 8) sum += p[k];
        else if (p[k] < 0) return sum - p[k];
        else sum += square(p[k]);
    }}
    return sum;
}}
int main(void) {{
    const int data[] = {{{items}}};
    int length = {limit};
    int result = reduce(data, length);
    printf("%d\\n", result);
    return 0;
}}
"""
    old, new = compare(tmp_path, src, OFF, flags, f"{total}\n")
    assert "_reduce:" in old and "_reduce:" not in new


def test_integer_promotions_and_read_only_length(tmp_path, flags):
    src = r"""
#include <stdio.h>
static unsigned long accum(int *a, int n) {
    unsigned long v = 65530UL;
    while (n > 0) v += a[--n];
    return v;
}
int main(void) {
    int samples[4] = {1,2,3,4}, n = sizeof samples / sizeof samples[0];
    printf("%lu\n", accum(samples,n));
    return 0;
}
"""
    old, new = compare(tmp_path, src, OFF, flags, "65540\n")
    assert "_accum:" in old and "_accum:" not in new


@pytest.mark.parametrize("declaration,body,output", [
    ("volatile int v = 3;", "return v + n;", "7 2"),
    ("int v;", "++v; return v;", "1 2"),
    ("", "p[0]++; return *p;", "3 3"),
    ("", "return opaque(n);", "9 2"),
    ("", "if (n) return step(p,n-1); return *p;", "2 2"),
    ("", "for (int i=0;i<5000;i++) n ^= i; return n;", "4 2"),
])
def test_unknown_effects_recursion_and_budget(tmp_path, flags, declaration, body, output):
    src = f"""
#include <stdio.h>
{declaration}
static int opaque(int x) {{ static int z=5; return x+z++; }}
static int step(int *p, int n) {{ {body} }}
int main(void) {{
    int a[] = {{2,7}};
    int r = step(a,4);
    printf("%d %d\\n", r, a[0]);
    return 0;
}}
"""
    old, new = compare(tmp_path, src, OFF, flags, output+"\n")
    assert old.splitlines()[1:] == new.splitlines()[1:]


@pytest.mark.parametrize("expr", ["v[2]", "v[-1]", "1 << n", "n / 0",
                                   "32767 + n", "(-32767-1) / (n-17)"])
def test_refuse_bounds_or_undefined_arithmetic(tmp_path, flags, expr):
    # Compile only. Executing undefined C cannot supply a reference result.
    src = f"""
static int calc(int *v, int n) {{ return {expr}; }}
int main(void) {{ int a[]={{1,2}}; return calc(a,16); }}
"""
    assert assembly(tmp_path, src, *flags) == assembly(tmp_path, src, *flags, OFF)


@pytest.mark.parametrize("context", ["volatile int n=1;", "int n=getchar();",
                                      "int n=1; escape(&n);"])
def test_unknown_or_escaped_input(tmp_path, flags, context):
    src = f"""
#include <stdio.h>
extern void escape(int *);
static int calc(int n) {{return 4*n;}}
int main(void) {{ {context} return calc(n); }}
"""
    assert assembly(tmp_path, src, *flags) == assembly(tmp_path, src, *flags, OFF)


@pytest.mark.parametrize("options", [(), (SIZE, "--no-embed-runtime"),
                                     (SIZE, "--no-whole-program"), (SPEED, "--no-whole-program"),
                                     (SIZE, "--no-const-propagation"),
                                     (SPEED, "--no-const-propagation")])
def test_requires_preset_and_analyses(tmp_path, options):
    src = "static int cube(int n){return n*n*n;} int main(void){return cube(4);}"
    assert assembly(tmp_path, src, *options) == assembly(tmp_path, src, *options, OFF)


def test_mixed_known_and_runtime_arguments(tmp_path, flags):
    src = r"""
#include <stdio.h>
volatile int x = 3;
static int cube(int n) { return n*n*n; }
int main(void) {
    int a = cube(4);
    int b = cube(x);
    printf("%d %d\n", a, b);
    return 0;
}
"""
    old, new = compare(tmp_path, src, OFF, flags, "64 27\n")
    assert "_cube:" in new
    assert new.count("_cube") == old.count("_cube") - 1


def test_loop_switch_does_not_disable_call_evaluation(tmp_path, flags):
    src = "static int cube(int n){return n*n*n;} int main(void){return cube(4);}"
    on = assembly(tmp_path, src, *flags)
    assert on == assembly(tmp_path, src, *flags, "--no-loop-eval")
    assert on != assembly(tmp_path, src, *flags, "--no-loop-eval", OFF)


def test_standalone_loop_is_opt_in_and_speed_only(tmp_path):
    src = """
int main(void) {
    unsigned long x=27UL;
    for (int k=0; k<13; ++k) x = (x * 709UL) ^ k;
    return (int)x;
}
"""
    for mode in (SIZE, SPEED):
        off = assembly(tmp_path, src, mode, "--no-loop-eval")
        assert off == assembly(tmp_path, src, mode)
        on = assembly(tmp_path, src, mode, "--loop-eval")
        assert (off != on) == (mode == SPEED)
