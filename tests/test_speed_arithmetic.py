"""Differential checks for speed-mode arithmetic and loop registers."""

import re

import pytest

from ._faml import needs_toolchain, run_both

pytestmark = needs_toolchain
SPEED = "--opt-code-speed"


@pytest.mark.parametrize("order", ["r = x % d; q = x / d;", "q = x / d; r = x % d;",
                                    "r = x % d; x /= d; q = x;", "q = x / d; x %= d; r = x;"])
@pytest.mark.parametrize("unsigned", [False, True])
def test_wide_pairs(tmp_path, order, unsigned):
    source = r"""
#include <stdio.h>
typedef TYPE num;
static volatile num inputs[] = { 0, 1, -1, -9223372036854775807LL,
                                0x123456789abcdefLL, -9876543210LL };
static volatile num divisors[] = { 1, -1, 231, -65537LL, 0x123456789LL };
static void calculate(num x, num d) {
    num q, r;
    PAIR
    printf("%lx %lx %lx %lx\n",
           (unsigned long)(q >> 32) & 0xffffffffUL, (unsigned long)q & 0xffffffffUL,
           (unsigned long)(r >> 32) & 0xffffffffUL, (unsigned long)r & 0xffffffffUL);
}
int main(void) {
    int i, j;
    for (i=0; i<6; i++)
        for (j=0; j<5; j++) calculate(inputs[i], divisors[j]);
    return 0;
}
""".replace("TYPE", "unsigned long long" if unsigned else "long long").replace("PAIR", order)
    want, got, code = run_both(tmp_path, source, SPEED)
    assert got == want
    assert "call\t__smod64" not in code and "call\t__mod64" not in code
    assert ("call\t__div64" if unsigned else "call\t__sdiv64") in code


@pytest.mark.parametrize("extra", [(), ("--no-divmod-pair",)])
def test_wide_index_and_expression(tmp_path, extra):
    src = r"""
#include <stdio.h>
static long long out[10];
static volatile long long input = -1099511627779LL;
int main(void) {
    unsigned i;
    long long x;
    for (i=0; i<10; i++) {
        x = input;
        out[i] = x % (i * 7 + 3);
        x /= i * 7 + 3;
        printf("%lx %ld\n", (unsigned long)x & 0xffffffffUL, (long)out[i]);
    }
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, SPEED, *extra)
    assert got == want
    assert ("call\t__smod64" in code) == bool(extra)


@pytest.mark.parametrize("first, second", [
    ("r = x % d", "x /= d + 1"),
    ("r = x % d++", "x /= d"),
    ("r = x % v", "x /= v"),
    ("d = x % d", "x /= d"),
    ("x = x % d", "x /= d"),
    ("a[0] = x % d", "x /= d"),
    ("if (d) r = x % d", "x /= d"),
    ("r = x % d; x += 13", "x /= d"),
    ("r = x % d", "d = x /= d"),
])
def test_unsafe_pair_stays_separate(tmp_path, first, second):
    src = r"""
#include <stdio.h>
static volatile long long input = 100000003;
static volatile unsigned v = 7;
int main(void) {
    long long x = input, r = 0;
    unsigned d = v;
    ALIAS
    FIRST;
    SECOND;
    printf("%ld %ld\n", (long)x, (long)r);
    return 0;
}
""".replace("ALIAS", "long long *a = &x;" if "a[0]" in first else "")
    want, got, code = run_both(tmp_path, src.replace("FIRST", first).replace("SECOND", second), SPEED)
    assert got == want
    assert "call\t__smod64" in code


@pytest.mark.parametrize("count", [1, 5, 17, 31])
def test_register_loop(tmp_path, count):
    src = r"""
#include <stdio.h>
static volatile unsigned long input = 0x93af047bUL;
static unsigned long mix(unsigned long x) {
    unsigned i;
    for (i = 0; i < COUNT; i++) {
        x = x << 1;
        if (x & 0x08000000UL) x ^= 0xa41003UL;
    }
    return x;
}
int main(void) {
    printf("%lx\n", mix(input) & 0xffffffffUL);
    return 0;
}
""".replace("COUNT", str(count))
    want, got, code = run_both(tmp_path, src, SPEED)
    assert got == want
    if count == 17:
        assert re.search(r"@FORB\d+:\s+add\s+HL,HL", code, re.I)
        assert re.search(r"djnz\s+@FORB", code, re.I)


def test_loop_observable_updates(tmp_path):
    src = r"""
#include <stdio.h>
static volatile unsigned long seed = 0x76543210UL;
static unsigned long update(unsigned long seed_value) {
    volatile unsigned long v = seed_value;
    unsigned i;
    for (i=0; i<13; i++) {
        v = v << 1;
        if (v & 0x40000UL) v ^= 0x91UL;
        if (v & 0x200000UL) break;
    }
    return v;
}
int main(void) {
    printf("%lx\n", update(seed) & 0xffffffffUL);
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, SPEED)
    assert got == want
    assert not re.search(r"djnz\s+@FORB", code, re.I)


def test_unsigned_update_identities(tmp_path):
    src = r"""
#include <stdio.h>
static volatile unsigned inputs[] = {1, 2, 255, 256, 32767, 32768, 65535};
int main(void) {
    unsigned x, y, i;
    for (i=0; i<7; i++) {
        x = inputs[i];
        y = x; y ^= x; y |= x;
        printf("%u ", y);
        y = ~x; y |= x; y ^= x;
        printf("%u ", y & 65535u);
        y = x; y += x; y -= x;
        printf("%u ", y);
        y = x; y /= x; y *= x;
        printf("%u ", y);
        y = x; y %= x;
        printf("%u ", y);
        y = x; y += x; y ^= x;
        printf("%u\n", y & 65535u);
    }
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, SPEED)
    assert got == want
    assert "call\t__div16" not in code and "call\t__mul16" not in code
