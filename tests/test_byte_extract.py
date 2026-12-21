"""Exercise constant bit extractions against independent integer arithmetic."""

import pytest

from .test_peer_optimizations import SPEED, SIZE, assembly, compare
from .test_struct_return_abi import pytestmark  # noqa: F401


ON = "--byte-extract"
OFF = "--no-byte-extract"


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_extraction_enabled_by_default(tmp_path, preset):
    src = r"""
#include <stdio.h>
unsigned long a;
int main(void) {
    a = (unsigned long)getchar() << 21;
    unsigned char b = a >> 24;
    unsigned char c = (a >> 22) & 1;
    printf("%u %u\n", (unsigned)b, (unsigned)c);
    return 0;
}
"""
    default = assembly(tmp_path, src, preset)
    assert default != assembly(tmp_path, src, preset, OFF)
    assert default == assembly(tmp_path, src, preset, ON)
    assert default != assembly(tmp_path, src, preset, ON, OFF)


@pytest.mark.parametrize("preset", [SPEED, SIZE])
@pytest.mark.parametrize("options", [(), ("--no-shared-storage", "--no-register-cc")])
def test_extract_bytes_and_sparse_masks(tmp_path, preset, options):
    # The low requested bit can lie in the byte after the shift position.
    # Vary every bit of each byte and use a nonconstant parameter.
    src = r"""
#include <stdint.h>
#include <stdio.h>
struct Packet { unsigned char code; uint32_t words[2]; };
static struct Packet packet;
static unsigned char high(uint16_t n) { return n >> 11; }
static unsigned char pick(uint32_t n) { return 0x58 & (n >> 13); }
static unsigned char low(uint16_t n) { return (n >> 1) & 127; }
int main(void) {
    for (unsigned i = 0; i < 256; ++i) {
        uint32_t v = (uint32_t)i * 0x01010101UL ^ 0x2c8ef529UL;
        packet.words[1] = v;
        unsigned char slice = packet.words[1] >> 24;
        unsigned char bit = (packet.words[1] >> 22) & 1;
        printf("%u %u %u %u %u\n", (unsigned)high(v), (unsigned)pick(v),
               (unsigned)low(v), (unsigned)slice, (unsigned)bit);
    }
    return 0;
}
"""
    expected = []
    for i in range(256):
        v = i * 0x01010101 ^ 0x2c8ef529
        expected.append(f"{v >> 11 & 31} {v >> 13 & 0x58} {v >> 1 & 127} "
                        f"{v >> 24} {v >> 22 & 1}\n")
    before, after = compare(tmp_path, src, OFF, (preset, ON, "--no-inlining", *options),
                            "".join(expected))
    assert before != after


@pytest.mark.parametrize("preset", [SPEED, SIZE])
def test_signed_shift_and_side_effects(tmp_path, preset):
    source = r"""
#include <stdio.h>
static volatile int n = -11926;
static int words[] = {-11926, 8};
int main(void) {
    int x = n;
    unsigned i = 0;
    unsigned char a = x >> 12;
    unsigned char b = (x >> 12) & 7;
    unsigned char c = (words[i++] >> 5) & 3;
    unsigned char d = (x >> 7) & 3;
    printf("%u %u %u %u %u\n", (unsigned)a, (unsigned)b,
           (unsigned)c, (unsigned)d, i);
    return 0;
}
"""
    x = -11926
    compare(tmp_path, source, OFF, (preset, ON),
            f"{x >> 12 & 255} {x >> 12 & 7} {x >> 5 & 3} {x >> 7 & 3} 1\n")


@pytest.mark.parametrize("declaration,expr", [
    ("volatile unsigned v;", "(v >> 9) & 3"),
    ("typedef volatile unsigned V; V v;", "v >> 11"),
    ("struct S { unsigned field; }; volatile struct S v;", "(v.field >> 10) & 3"),
    ("unsigned v;", "(v >> 7) & 3"),
    ("int v;", "v >> 13"),
    ("unsigned v, shift;", "(v >> shift) & 3"),
    ("unsigned *p;", "(*p++ >> 9) & 7"),
])
def test_fallback_uses_original_load(tmp_path, declaration, expr):
    src = f"{declaration} unsigned char sample(void) {{ return {expr}; }}"
    flags = (SPEED, ON, "--no-whole-program")
    assert assembly(tmp_path, src, *flags) == assembly(tmp_path, src, *flags, OFF)
