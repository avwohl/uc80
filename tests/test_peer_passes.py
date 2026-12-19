"""Independent tests of loop exits, observable arguments and saved values."""

import pytest

from .test_peer_optimizations import SPEED, SIZE, assembly, compare
from .test_struct_return_abi import pytestmark  # noqa: F401


@pytest.mark.parametrize("extra", [(), ("--no-shared-storage",)])
def test_registers_on_each_exit(tmp_path, extra):
    src = r"""
#include <stdio.h>
volatile int zero;
static void scan(char *left, char *right, int n) {
    char *x = left, *y = right;
    while (--n >= 0) {
        if (*x++ != *y++) break;
    }
    printf("%d %d %d\n", x-left, y-right, n);
}
static int diff(char *l, char *r, int n) {
    do {
        if (*l++ != *r++) return *--l - *--r + n;
    } while (--n);
    return n;
}
static void bits(unsigned long v) {
    unsigned count;
    for (count=0; !(v & 4); count++) v >>= 1;
    printf("%u %lu\n", count, v);
}
int main(void) {
    scan("abcd","aacd",4);
    scan("abc","abc",3);
    scan("","",zero);
    printf("%d %d\n", diff("abcd","abbd",4),diff("a","a",1));
    bits(4); bits(0x80000000UL);
    return 0;
}
"""
    old, new = compare(tmp_path, src, "--no-resident-loops", (SPEED, "--resident-loops", *extra),
                       "2 2 2\n3 3 -1\n0 0 -1\n3 0\n0 4\n29 4\n")
    assert "@REGLOOP" in new and "@REGLOOP" not in old
    assert "@REGLOOP" not in assembly(tmp_path, src, SPEED, *extra)


def test_word_stream_short_circuit_and_signed_shift(tmp_path):
    src = r"""
#include <stdio.h>
int flags;
int samples[] = {7, 120, 8, 121, 2, 122, 0};
int walk(int *p, int n) {
    while (--n >= 0 && (flags & *p++) == 0) p++;
    return *p;
}
int shift(long x) {
    int steps = 0;
    while (!(x & 1)) { ++steps; x >>= 1; }
    return (int)x + steps;
}
int main(void) {
    flags=8;
    printf("%d %d %d %d\n",walk(samples,0),walk(samples,3),walk(samples,1),shift(-32L));
    return 0;
}
"""
    _, new = compare(tmp_path, src, "--no-resident-loops", (SPEED, "--resident-loops",), "7 121 8 4\n")
    assert "@REGLOOP" in new


@pytest.mark.parametrize("change", ["volatile char *a", "unsigned char *a", "volatile int n",
                                   "unsigned n", "int *volatile p = &n;"])
def test_register_allocation_requires_private_compatible_values(tmp_path, change):
    src = """int f(char *a, char *b, int n) {
        while (--n >= 0) if (*a++ != *b++) break;
        return n;
    }"""
    if change.endswith(";"):
        src = src.replace("while", change + " while")
    else:
        src = src.replace("char *a" if "*a" in change else "int n", change)
    assert "@REGLOOP" not in assembly(tmp_path, src, SPEED, "--resident-loops")


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_inline_preserves_global_in_nested_block(tmp_path, preset):
    src = r"""
#include <stdio.h>
int i = 7;
int get_global(void) { return i; }
int twice(int i) { return i + i; }
int main(void) {
    {
        int i = 2;
        printf("%d %d\n", i + get_global(), twice(i));
    }
    return 0;
}
"""
    off, on = compare(tmp_path, src, "--no-inlining", (preset,), "9 4\n")
    assert "_twice:" in off and "_twice:" not in on


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_inline_preserves_global_in_callback(tmp_path, preset):
    src = r"""
#include <stdio.h>
int i;
int term(void) { return i; }
int sum(int *i, int (*f)(void)) {
    int total = 0;
    for (*i = 1; *i <= 4; ++*i) total += f();
    return total;
}
int main(void) {
    printf("%d\n", sum(&i, term));
    return 0;
}
"""
    off, on = compare(tmp_path, src, "--no-known-args", (preset, "--known-args"), "10\n")
    assert "__callhl" in off and "__callhl" not in on


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_recursive_argument_flow(tmp_path, preset):
    src = r"""
#include <stdio.h>
static int (*action)(int);
static int step;
static int twice(int x) { return 2*x; }
static int visit(int x) {
    int k;
    k = step;
    if (x <= 0) return 0;
    return (*action)(x) + visit(x-k);
}
static int start(int n, int delta, int (*f)(int));
static int start(int n, int delta, int (*f)(int)) {
    action = f;
    step = delta;
    return visit(n);
}
volatile int n=10;
int main(void) {printf("%d\n", start(n, 3, twice));return 0;}
"""
    off, on = compare(tmp_path, src, "--no-known-args", (preset, "--known-args", "--no-inlining"), "44\n")
    assert "__callhl" in off and "__callhl" not in on
    direct = assembly(tmp_path, src, preset, "--no-inlining")
    assert "__callhl" not in direct
    for flags, indirect in ((("--known-args", "--no-known-args"), True),
                            (("--no-known-args", "--known-args"), False)):
        assert ("__callhl" in assembly(tmp_path, src, preset, "--no-inlining", *flags)) == indirect


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_escaping_inputs_and_distinct_callers(tmp_path, preset):
    src = r"""
#include <stdio.h>
static volatile int counter;
static int data[] = {4,5,6};
static int delta;
static void change(void) {delta=6;}
static int add(int x) {return x+delta;}
static int run(int k, void (*f)(void)) {delta=k;f();return add(3);}
static int update(int n,int *p) {int *q=&n; ++*q; return n+p[0];}
static int read(int *p) {return *p + sizeof(p);}
static int varied(int n) {return n*n;}
int main(void) {
    int (*fn)(int) = varied;
    int a = update(2,data);
    int b = read(data);
    data[0] = 9;
    printf("%d %d %d %d %d %d %d\n",a,b,read(data),run(2,change),
           varied(3),fn(4),update(++counter,data));
    printf("%d\n",counter);
    return 0;
}
"""
    compare(tmp_path, src, "--no-known-args", (preset, "--known-args",), "7 6 11 9 9 16 11\n1\n")


def test_internal_entry_only(tmp_path):
    source = """int f(int n, int x) {return x*n;}
    volatile int i; int main(void) {return f(7, i);}"""
    for flag in ("--no-whole-program", "--no-const-propagation", "--entry=f"):
        opts = (SPEED, "--known-args", "--no-inlining", flag)
        assert assembly(tmp_path, source, *opts) == assembly(tmp_path, source, *opts, "--no-known-args")
