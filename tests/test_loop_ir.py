"""Equivalence and rejection checks for optional CRC tables."""


import pytest

from uc80 import ir_loops
from uc_core import loop_ir
from .test_struct_return_abi import build_and_run, pytestmark as tools_required


TABLES = ("--opt-code-speed", "--crc-tables")


def test_shared_analysis():
    assert ir_loops.ir is loop_ir


@tools_required
@pytest.mark.parametrize("flags,enabled", [
    (("--opt-code-speed",), False),
    (("--opt-code-size", "--crc-tables"), False),
    (("--crc-tables",), False),
    ((*TABLES, "-O0"), False),
    ((*TABLES, "--no-crc-tables"), False),
    ((*TABLES, "--no-loop-ir"), False),
    (("--no-crc-tables", *TABLES), True),
    (TABLES, True),
])
def test_crc_tables_need_explicit_speed_and_table_options(tmp_path, flags, enabled):
    source = r"""
#include <stdio.h>
volatile unsigned seed = 485;
int main(void) {
    unsigned a = seed, b = seed, i;
    for (i = 0; i < 8; ++i) {
        if (a & 0x8000u) a = (a << 1) ^ 0x5be1u;
        else a <<= 1;
    }
    i = 0;
    while (i < 8) {
        if (b & 1) b = (b >> 1) ^ 0x8353u;
        else b >>= 1;
        ++i;
    }
    printf("%u %u\n", a, b);
    return 0;
}
"""
    a = expected(16, 0x5be1, False, 8, 485)
    b = expected(16, 0x8353, True, 8, 485)
    assert build_and_run(tmp_path, source, flags) == f"{a} {b}\n"
    asm = (tmp_path / "t.mac").read_text()
    assert ("CRCTAB" in asm) == enabled
    assert ("CRCREF" in asm) == enabled


@tools_required
@pytest.mark.parametrize("loop", ["for (i=0; i<8; ++i)", "i=0; while (i<8)"])
def test_lookup_register_control_keeps_table_and_exit_value(tmp_path, loop):
    update = "++i;" if "while" in loop else ""
    source = f"""
#include <stdio.h>
unsigned fold(unsigned value, unsigned char byte) {{
    unsigned i;
    value ^= byte;
    {loop} {{
        unsigned low = value & 1;
        value >>= 1;
        if (low) value ^= 0xb79du;
        {update}
    }}
    return value + i;
}}
volatile unsigned seed = 485u;
int main(void) {{
    unsigned s = seed, k;
    for (k=0; k<29; k++) s=fold(s,k);
    printf("%u\\n",s);
    return 0;
}}
"""
    s = 485
    for k in range(29):
        s = (expected(16, 0xb79d, True, 8, s ^ k) + 8) & 65535
    accesses = {}
    for name, flags in [("on", ()), ("off", ("--no-loop-ir-regs",))]:
        opts = (*TABLES, "--no-inlining", *flags)
        assert build_and_run(tmp_path, source, opts, name=name) == f"{s}\n"
        asm = (tmp_path / f"{name}.mac").read_text()
        body = asm.split("\n_fold:")[1].split("@fold_ret:")[0]
        assert "CRCREF" in body
        accesses[name] = body.count("(??AUTO+")
    assert accesses["on"] < accesses["off"]


@pytest.mark.parametrize("right", [True, False])
def test_byte_schedule_preserves_source(right):
    for width in (1, 2, 4):
        overwritten = set()
        for op in ir_loops.schedule(width, right):
            assert op.source is None or (0 <= op.source < width and op.source not in overwritten)
            assert op.dest not in overwritten and op.page == op.dest
            overwritten.add(op.dest)
        assert overwritten == set(range(width))


def expected(bits, poly, right, count, seed):
    mask = (1 << bits) - 1
    x = seed & mask
    for _ in range(count):
        if right:
            x = (x >> 1) ^ (poly if x & 1 else 0)
        else:
            x = ((x << 1) & mask) ^ (poly if x >> (bits-1) else 0)
    return x


@tools_required
@pytest.mark.parametrize("flags", [(), ("--no-shared-storage",)])
@pytest.mark.parametrize("bits,poly", [(8, 0x9b), (16, 0xb401), (32, 0xa833982b)])
@pytest.mark.parametrize("right", [True, False])
def test_state_and_exit_counter(tmp_path, flags, bits, poly, right):
    test = 1 if right else 1 << (bits - 1)
    shift = ">>" if right else "<<"
    code = f"""
#include <stdint.h>
#include <stdio.h>
int main(void) {{
    uint32_t j;
    unsigned i;
    uint{bits}_t x;
    for (i = 0; i < 37; ++i) {{
        x = i * 0x34567891UL;
        for (j = 50; 2 < j; j -= 2) {{
            if ((x & {test}UL) == 0)
                x {shift}= 1;
            else
                x = (x {shift} 1) ^ {poly}UL;
        }}
        printf("%lx %lu\\n", (unsigned long)x, (unsigned long)j);
    }}
    return 0;
}}
"""
    want = "".join(f"{expected(bits, poly, right, 24, i * 0x34567891):x} 2\n"
                   for i in range(37))
    assert build_and_run(tmp_path, code, (*TABLES, *flags)) == want
    assert ("CRCREF" if right else "CRCTAB") in (tmp_path / "t.mac").read_text()


@tools_required
@pytest.mark.parametrize("loop", [
    "for (i = 0; 8 > i; ++i)",
    "for (i = 0; i != 8; i += 1)",
    "for (i = 8; i; i = i - 1)",
    "i = 0; while (i < 8)",
    "for (unsigned i = 8; i > 0; --i)",
])
def test_equivalent_spellings_and_shadowing(tmp_path, loop):
    update = "++i;" if "while" in loop else ""
    final = 71 if "unsigned" in loop else (0 if "i - 1" in loop else 8)
    code = f"""
#include <stdio.h>
int main(void) {{
    unsigned x, i = 71, j;
    for (j = 0; j < 256; ++j) {{
        x = j * 257u;
        {loop} {{
            unsigned char bit = x & 1;
            x >>= 1;
            if (bit != 0) x ^= 0x9e27;
            {update}
        }}
        printf("%x %u\\n", x, i);
    }}
    return 0;
}}
"""
    want = "".join(f"{expected(16, 0x9e27, True, 8, j*257):x} {final}\n" for j in range(256))
    flags = TABLES
    assert build_and_run(tmp_path, code, flags) == want
    assert "CRCREF" in (tmp_path / "t.mac").read_text()
    assert build_and_run(tmp_path, code, (*flags, "--no-loop-ir"), name="off") == want
    assert "CRCREF" not in (tmp_path / "off.mac").read_text()


@tools_required
@pytest.mark.parametrize("change", [
    ("unsigned x", "volatile unsigned x"), ("unsigned i", "volatile unsigned i"),
    ("unsigned i", "signed char i"), ("8 > i", "7 > i"),
    ("i += 1", "i += 2"), ("x & 1", "x & 3"), ("x & 1", "x & 2"),
    ("x & 1", "x++ & 1"), ("x & 1", "x & flag"),
    ("x >>= 1", "x >>= 2"), ("x >>= 1", "x >>= 1; ++flag"),
    ("x >>= 1", "if (i == 2) break; x >>= 1"),
    ("unsigned bit", "volatile unsigned bit"), ("unsigned bit", "static unsigned bit"),
    ("0x9e27", "0x9e27 + i"), ("x >>= 1", "x >>= 1; x += 1"),
    ("unsigned i;", "unsigned i; volatile unsigned *p = &x;"),
    ("unsigned i;", "unsigned i; volatile unsigned *p = &i;"),
])
def test_reject_near_misses(tmp_path, change):
    code = r"""
#include <stdio.h>
int main(void) {
    unsigned x = 491, flag = 1;
    unsigned i;
    for (i = 0; 8 > i; i += 1) {
        unsigned bit = x & 1;
        x >>= 1;
        if (bit) x ^= 0x9e27;
    }
    printf("%u %u %u\n", x, (unsigned)i, flag);
    return 0;
}
"""
    # A counter whose final value is outside the range of signed char.
    if "signed char" in change[1]:
        code = code.replace("i = 0; 8 > i", "i = 120; 128 > i").replace(
            "x >>= 1;", "if (i < 0) break; x >>= 1;")
    if "static unsigned bit" in change[1]:
        code = code.replace("x & 1", "1")
    code = code.replace(*change)
    flags = TABLES
    want = build_and_run(tmp_path, code, (*flags, "--no-loop-ir"), name="control")
    assert build_and_run(tmp_path, code, flags) == want
    assert "CRCREF" not in (tmp_path / "t.mac").read_text()


@tools_required
@pytest.mark.parametrize("bits,limit,left,right", [
    (8, 256, 0x9f, 0x33),
    (16, 65536, 0x5be1, 0x8353),
    (32, 1024, 0xda27ad55, 0x87765dab),
])
def test_all_narrow_inputs_and_sampled_wide_inputs(tmp_path, bits, limit, left, right):
    """Cross-check both tables in one function, including intermediate register reuse."""
    stride = 0xd751d85b if bits == 32 else 1
    code = f"""
#include <stdio.h>
#include <stdint.h>
int main(void) {{
    unsigned long n;
    uint{bits}_t a, b;
    unsigned k;
    for (n = 0; n < {limit}UL; ++n) {{
        a = b = n * {stride}UL;
        for (unsigned t = 0; 16 > t; t += 1) {{
            if (!(a & {1 << (bits-1)}UL)) a <<= 1;
            else a = (a << 1) ^ {left}UL;
        }}
        k = 5;
        while (k < 37) {{
            unsigned low = b & 1;
            b = (b >> 1) ^ (low * {right}UL);
            k += 1;
        }}
        printf("%lx %lx %u\\n", (unsigned long)a, (unsigned long)b, k);
    }}
    return 0;
}}
"""
    lines = build_and_run(tmp_path, code, TABLES).splitlines()
    asm = (tmp_path / "t.mac").read_text()
    assert "CRCREF" in asm and "CRCTAB" in asm
    assert len(lines) == limit
    for n, line in enumerate(lines):
        a = expected(bits, left, False, 16, n * stride)
        b = expected(bits, right, True, 32, n * stride)
        assert line == f"{a:x} {b:x} 37", n


@tools_required
@pytest.mark.parametrize("state,high,bits,poly,accepted", [
    ("unsigned char", "unsigned char", 8, 0x39, True),
    ("unsigned short", "unsigned short", 16, 0x4c11, True),
    ("unsigned short", "unsigned char", 16, 0x4c11, False),
    ("unsigned char", "signed char", 8, 0x39, False),
    ("unsigned char", "volatile unsigned char", 8, 0x39, False),
])
def test_masked_temporary_conversion(tmp_path, state, high, bits, poly, accepted):
    code = f"""
#include <stdio.h>
int main(void) {{
    unsigned j, i;
    for (j = 0; j < 256; ++j) {{
        {state} x = j * 257u;
        for (i = 0; i < 8; ++i) {{
            {high} top = x & {1 << (bits-1)}u;
            x <<= 1;
            if (top) x ^= {poly};
        }}
        printf("%u ", (unsigned)x);
    }}
    return 0;
}}
"""
    opts = TABLES
    baseline = build_and_run(tmp_path, code, opts + ("--no-loop-ir",), name="control")
    result = build_and_run(tmp_path, code, opts)
    assert result == baseline
    if accepted:
        assert list(map(int, result.split())) == [
            expected(bits, poly, False, 8, j * 257) for j in range(256)]
    assert ("CRCTAB" in (tmp_path / "t.mac").read_text()) == accepted
