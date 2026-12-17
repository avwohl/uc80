"""Byte shift and XOR, including changes that must change the result."""
import pytest

from .test_struct_return_abi import build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize("mode", ["speed", "size"])
def test_byte_reduction_all_inputs(tmp_path, mode):
    source = r"""
#include <stdio.h>
typedef unsigned char byte;
static byte reduce(byte a) {
    return (0x9b * ((a >> 7) & 1)) ^ (a << 1);
}
static byte split(byte a) {
    byte twice = a << 1;
    byte high = a >> 7;
    return twice ^ high * 0x9b;
}
static byte other(byte a, byte b) {
    return (a << 1) ^ (((b >> 7) & 1) * 0x9b);
}
static byte next_bit(byte a) {
    return (a << 1) ^ (((a >> 6) & 1) * 0x9b);
}
int main(void) {
    for (unsigned i = 0; i < 256; ++i)
        printf("%u %u %u %u\n", (unsigned)reduce(i), (unsigned)split(i),
               (unsigned)other(i, 255-i), (unsigned)next_bit(i));
    return 0;
}
"""
    def reference(value, test):
        return (value * 2 % 256) ^ (0x9b if test else 0)

    expected = ""
    for i in range(256):
        reduced = reference(i, i >= 128)
        expected += f"{reduced} {reduced} {reference(i, i < 128)} {reference(i, i & 64)}\n"
    # Keep the byte parameter visible. Inlining into an unsigned int loop
    # can replace it with a truncated wider expression.
    flags = ("--opt-code-" + mode, "--no-inlining")
    assert build_and_run(tmp_path, source, flags) == expected
    assert "BYTEPOLY" not in (tmp_path / "t.mac").read_text()
    assert build_and_run(tmp_path, source, (*flags, "--byte-shift-xor"), name="poly") == expected
    assert "BYTEPOLY" in (tmp_path / "poly.mac").read_text()
