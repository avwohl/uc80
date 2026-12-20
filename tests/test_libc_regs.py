"""Check both ways to call the same CP/M library routines."""

import pytest

from uc80.regcc import LIB_REGS
from .test_peer_optimizations import SIZE, SPEED, assembly, compare
from .test_struct_return_abi import build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_library_register_entries(tmp_path, preset):
    source = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned calls;
static unsigned count(void) { ++calls; return 5; }
int main(void) {
    char a[20], b[20];
    unsigned n;
    char *p = malloc(16);
    if (!p || strcpy(p, "ab" "c") != p || strcat(p, "de") != p) return 1;
    n = strlen(p);
    if (n != 5 || strcmp(p, "abcdf") >= 0 || strchr(p, 'c') != p+2) return 2;
    if (memset(a, '*', n) != a || memchr(a, '*', n) != a) return 3;
    if (memcpy(b, p, count()) != b || calls != 1 || memcmp(b, a, n) <= 0) return 4;
    if (memmove(b+1, b, n) != b+1 || memcmp(b+1, p, n)) return 5;
    b[n+1] = 0;
    puts(b);
    free(p);
    return 0;
}
"""
    off, on = compare(tmp_path, source, "--no-libc-regs", (preset, "--no-inlining"), "aabcde\n")
    for entry in LIB_REGS.values():
        assert entry.label not in off
        assert "call\t" + entry.label in on


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_same_library_through_direct_and_indirect_calls(tmp_path, preset):
    source = r"""
#include <stdio.h>
#include <string.h>
static unsigned via(unsigned (*strlen)(const char *), const char *s) {
    return strlen(s);
}
int main(void) {
    char s[] = "two";
    printf("%u %u\n", strlen(s), via(strlen, s+1));
    return 0;
}
"""
    assert build_and_run(tmp_path, source, [preset, "--no-inlining"]) == "3 2\n"
    asm = (tmp_path / "t.mac").read_text()
    assert "__strlen_hl" in asm and "_strlen\n" in asm
    assert "__callhl" in asm


@pytest.mark.parametrize("flags", [
    (), ("-O0",), (SPEED, "--no-register-cc"), (SIZE, "--no-whole-program"),
    (SPEED, "--optnone", "main"), (SIZE, "--no-embed-runtime"), (SPEED, "--int=32"),
])
def test_stack_options(tmp_path, flags):
    source = '#include <string.h>\nint main(void) { return strlen("abc"); }'
    asm = assembly(tmp_path, source, *flags)
    assert "__strlen_hl" not in asm and "_strlen" in asm


def test_local_definition_and_volatile_argument(tmp_path):
    source = r"""
#include <stdio.h>
#include <string.h>
unsigned strlen(const char *p) { return *p; }
char *volatile text = "A";
int main(void) {
    printf("%u\n", strlen("C"));
    puts(text);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, [SPEED, "--no-inlining"]) == "67\nA\n"
    asm = (tmp_path / "t.mac").read_text()
    assert "__strlen_hl" not in asm
    assert "__puts_s_hl" not in asm
