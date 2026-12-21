"""Compare the restored arithmetic routines with host execution and the ordinary runtime."""

import pytest

from .test_k2_size import needs_tools, run_both

pytestmark = needs_tools


@pytest.mark.parametrize("extra", [(), ("--no-fast-div16",), ("--no-div16-compact",)])
def test_division_across_byte_and_word_boundaries(tmp_path, extra):
    source = r"""
#include <stdio.h>
#include <stdint.h>
static volatile uint16_t x[] = {0,1,2,127,254,255,256,257,32767,32768,65534,65535};
int main(void) {
    unsigned i, j;
    for (i = 0; i < sizeof x / sizeof x[0]; i++)
        for (j = 1; j < sizeof x / sizeof x[0]; j++) {
            uint16_t n = x[i], d = x[j];
            printf("%u %u\n", (unsigned)(n / d), (unsigned)(n % d));
        }
    return 0;
}
"""
    host, got, asm = run_both(tmp_path, source, "--opt-code-speed", *extra)
    assert got == host
    assert ("__div16_bits:" in asm) == (not extra)


@pytest.mark.parametrize(
    "mode, extra",
    [
        ("speed", ()),
        ("speed", ("--no-fast-fsub",)),
        ("speed", ("--no-float-compare",)),
        ("speed", ("--no-fast-unpack",)),
        ("size", ()),
        ("size", ("--no-compact-fcmp",)),
    ],
)
def test_subtract_and_compare_runtime_operands(tmp_path, mode, extra):
    source = r"""
#include <stdio.h>
static volatile float inputs[] = {-8.0f,-0.0f,0.0f,0.125f,1.0f,2.0f,4.0f};
int main(void) {
    unsigned i,j;
    for (i = 0; i < 7; ++i)
        for (j = 0; j < 7; ++j) {
            float a = inputs[i], b = inputs[j], x = a - b;
            printf("%d %d %d %d %d %d %d\n", (int)(x * 8.0f), x < 0.0f, x == 0.0f,
                   x >= 2.0f, x != 1.0f, a > b, a == b);
        }
    return 0;
}
"""
    host, got, asm = run_both(tmp_path, source, "--opt-code-" + mode, *extra)
    assert got == host
    assert ("__fsub_fast:" in asm) == (mode == "speed" and "--no-fast-fsub" not in extra)
    assert ("__fcmp_positive_pow2:" in asm) == (mode == "speed" and "--no-float-compare" not in extra)
    assert ("@cfcmp_nan:" in asm) == (mode == "size" and "--no-compact-fcmp" not in extra)


def unroll_changes_code(tmp_path, source, mode, expected):
    outputs = []
    for name, flags in (("normal", ()), ("ordinary", ("--no-speed-unroll",))):
        work = tmp_path / name
        work.mkdir()
        host, got, asm = run_both(work, source, "--opt-code-" + mode, *flags)
        assert got == host == expected
        outputs.append(asm)
    return outputs[0] != outputs[1]


@pytest.mark.parametrize("mode", ["speed", "size"])
def test_short_counted_loop_and_final_counter(tmp_path, mode):
    source = r"""
#include <stdio.h>
static volatile unsigned source = 83;
int main(void) {
    unsigned x = source, n = 0;
    int i;
    for (i = 7; i >= 0; --i)
        n += (x >> i) & 1;
    printf("%u %d\n", n, i);
    return 0;
}
"""
    assert unroll_changes_code(tmp_path, source, mode, "4 -1") == (mode == "speed")


@pytest.mark.parametrize("condition, expand", [("x < 20", False), ("i < 4", True)])
def test_unroll_conditional_update_only_when_counter_simplifies_it(tmp_path, condition, expand):
    source = r"""
#include <stdio.h>
static volatile unsigned input = 17;
int main(void) {
    int i;
    unsigned x = input;
    for (i = 0; i < 7; ++i)
        x = CONDITION ? x + 3 : x - 1;
    printf("%u %d\n", x, i);
    return 0;
}
""".replace("CONDITION", condition)
    expected = "26 7" if expand else "22 7"
    assert unroll_changes_code(tmp_path, source, "speed", expected) == expand
