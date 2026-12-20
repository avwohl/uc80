"""Check the value and position of string length calls in loops."""

import pytest

from ._faml import needs_toolchain, run_both, uc80_output
from .test_peer_optimizations import SIZE, SPEED, assembly


@needs_toolchain
@pytest.mark.parametrize("header", [
    "for (int i = 0; i < strlen(p); ++i)",
    "int i; for (i = 0; strlen(p) > i && i < 8; ++i)",
    "int i = 0; while (i != strlen(p))",
])
def test_length_of_unchanged_input(tmp_path, header):
    source = r"""
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
unsigned visit(const char *p) {
    unsigned total = 0, counts[8] = {0};
    char *copy = calloc(9, 1);
    HEADER {
        counts[i] += p[i];
        copy[i] = p[i];
        total += counts[i] + strlen(p);
        STEP
    }
    puts(copy);
    free(copy);
    return total;
}
int main(void) {
    printf("%u\n", visit("abc"));
    printf("%u\n", visit(""));
    printf("%u\n", visit("abcdefg"));
    return 0;
}
""".replace("HEADER", header).replace("STEP", "++i;" if "while" in header else "")
    expected, got, text = run_both(tmp_path, source, SPEED)
    assert got == expected
    assert text.count("call\t__strlen_hl") == 1
    assert "call\t_strlen" not in text
    for flags in ((SPEED, "--no-string-length"), (SIZE,), (SPEED, "--optnone", "visit")):
        got, other = uc80_output(tmp_path, source, *flags)
        assert got == expected
        entry = "_strlen" if "--optnone" in flags else "__strlen_hl"
        assert other.count("call\t" + entry) == 2


@needs_toolchain
def test_length_can_change_or_stay_unevaluated(tmp_path):
    source = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void shorten(char *p) { p[1] = 0; }
int visit(char *s, char *out, int mode) {
    int i;
    char *q = calloc(6, 1);
    if (mode) { free(q); q = out; }
    for (i = 0; i < strlen(s); ++i) q[1] = 0;
    if (!mode) free(q);
    return i;
}
int mutate(char *s) {
    int i = 0;
    while (i < strlen(s)) { shorten(s); ++i; }
    return i;
}
int change(char *s) {
    int i;
    for (i = 0; i < strlen(s); i++) s++;
    return i;
}
int maybe(char *s, int n) {
    int i;
    for (i = 0; n && i < strlen(s); ++i) {}
    return i;
}
int main(void) {
    char a[] = "abcde", b[] = "abcde";
    printf("%d\n", visit(a, a, 0));
    printf("%d\n", visit(a, a, 1));
    printf("%d\n", mutate(b));
    printf("%d %d\n", change("abcdef"), maybe(0, 0));
    return 0;
}
"""
    expected, got, text = run_both(tmp_path, source, SPEED)
    assert got == expected == "5\n1\n1\n3 0"
    assert text == uc80_output(tmp_path, source, SPEED, "--no-string-length")[1]


@pytest.mark.parametrize("statement", [
    "other[1] = 0;",
    "p[i] = 0;",
    "strcpy(other, \"x\");",
    "unknown(p);",
    "char *p = other; n += strlen(p);",
    "if (i) p = other;",
    "char **a = &p; *a = other;",
])
def test_unproven_input_stays_in_the_loop(tmp_path, statement):
    source = """
#include <string.h>
void unknown(char *);
int visit(char *p, char *other) {
    int n = 0;
    for (int i=0; i < strlen(p); i++) {
        BODY
        n++;
    }
    return n;
}
""".replace("BODY", statement)
    flags = (SPEED, "--entry=visit")
    assert assembly(tmp_path, source, *flags) == assembly(tmp_path, source, *flags, "--no-string-length")


def test_program_can_supply_its_own_length_function(tmp_path):
    source = r"""
#include <stdio.h>
#include <string.h>
volatile unsigned count;
size_t strlen(const char *p) { ++count; return p[0] - '0'; }
int visit(const char *p) {
    int n = 0;
    for (int i=0; i < strlen(p); ++i) n++;
    return n;
}
int main(void) {
    int n = visit("3");
    printf("%d %u\n", n, count);
    return 0;
}
"""
    flags = (SPEED, "--no-inlining")
    assert assembly(tmp_path, source, *flags) == assembly(tmp_path, source, *flags, "--no-string-length")
