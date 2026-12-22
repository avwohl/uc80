"""Exercise the speed-mode byte loops through the assembler and emulator."""

import pytest

from tests.test_struct_return_abi import build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize("bits,poly", [(8, 0x9B), (16, 0x1021), (32, 0x04C11DB7)])
@pytest.mark.parametrize("storage", [(), ("--no-shared-storage",)])
def test_byte_crc_table_and_loop_agree(tmp_path, bits, poly, storage):
    data = bytes((i * 73 + 19) & 255 for i in range(256))
    seed = (1 << bits) - 1
    mix = "*p++" if bits == 8 else f"(uint{bits}_t)*p++ << {bits - 8}"
    source = f"""
#include <stdint.h>
#include <stdio.h>
static unsigned char input[] = {{ {','.join(map(str, data))} }};
static unsigned check_remaining;
static unsigned check_counter;
static unsigned check_pointer;
static uint{bits}_t run(const uint8_t *p, uint16_t remaining) {{
    const uint8_t *start = p;
    uint{bits}_t state = {seed}UL;
    uint8_t i = 91;
    while (remaining--) {{
        state ^= {mix};
        for (i = 0; i < 8; ++i) {{
            if (state & {1 << (bits - 1)}UL)
                state = (uint{bits}_t)(state << 1) ^ {poly}UL;
            else
                state <<= 1;
        }}
    }}
    check_counter = i;
    check_remaining = remaining;
    check_pointer = p - start;
    return state;
}}
int main(void) {{
    unsigned long result = run(input, 256);
    printf("%lx %u %u %u\\n", result, check_remaining, check_counter, check_pointer);
    result = run(input, 0);
    printf("%lx %u %u %u\\n", result, check_remaining, check_counter, check_pointer);
    return 0;
}}
"""
    value = seed
    top = 1 << (bits - 1)
    for byte in data:
        value ^= byte << (bits - 8)
        for _ in range(8):
            value = ((value << 1) ^ (poly if value & top else 0)) & seed
    want = f"{value:x} 65535 8 256\n{seed:x} 65535 91 0\n"
    assert build_and_run(tmp_path, source, storage, name="plain") == want
    assert "CRC_BIT" not in (tmp_path / "plain.mac").read_text()
    assert build_and_run(tmp_path, source, (*storage, "--crc-stream"), name="loop") == want
    compact = (tmp_path / "loop.mac").read_text()
    assert "CRC_BIT" in compact and "CRCTAB" not in compact
    assert build_and_run(tmp_path, source, (*storage, "--opt-code-speed", "--crc-stream"),
                         name="tab") == want
    assert "CRCTAB" in (tmp_path / "tab.mac").read_text()


@pytest.mark.parametrize("storage", [(), ("--no-shared-storage",)])
def test_forward_copy_with_overlap(tmp_path, storage):
    source = r"""
#include <stdio.h>
#include <stdint.h>
static unsigned char buf[8] = "abc____";
static void copy(unsigned char *dst, const unsigned char *src, uint16_t n) {
    const unsigned char *begin = src;
    while (n--)
        *dst++ = *src++;
    printf("%u %u %u\n", (unsigned)(dst - buf), (unsigned)(src - begin), n);
}
int main(void) {
    copy(buf + 3, buf, 4);
    copy(buf + 3, buf, 0);
    puts((char *)buf);
    return 0;
}
"""
    expected = "7 4 65535\n3 0 65535\nabcabca\n"
    flags = (*storage, "--opt-code-speed")
    assert build_and_run(tmp_path, source, flags, name="copy") == expected
    assert "COPYDONE" not in (tmp_path / "copy.mac").read_text()


def test_speed_preset_matches_reflected_crc16_for_each_byte(tmp_path):
    source = r"""
#include <stdint.h>
#include <stdio.h>
static uint16_t crc_byte(uint8_t data, uint16_t crc) {
    uint8_t i, mix = 0, carry = 0;
    for (i = 0; i < 8; ++i) {
        mix = (uint8_t)((data & 1) ^ ((uint8_t)crc & 1));
        data >>= 1;
        if (mix == 1) {
            crc ^= 0x0811;
            carry = 1;
        } else
            carry = 0;
        crc >>= 1;
        if (carry)
            crc |= 0x8000;
        else
            crc &= 0x7fff;
    }
    return crc;
}
int main(void) {
    for (uint16_t i = 0; i < 256; ++i)
        printf("%x\n", crc_byte((uint8_t)i, 0x6b47));
    return 0;
}
"""
    default = build_and_run(tmp_path, source, name="reference")
    assert build_and_run(tmp_path, source, ("--opt-code-speed", "--crc-tables"), name="speed") == default
    assert "CRCREF" not in (tmp_path / "speed.mac").read_text()


@pytest.mark.parametrize("bits,poly", [(8, 0x1D), (16, 0x1021)])
def test_compact_crc_can_return_its_register_result(tmp_path, bits, poly):
    top = 1 << (bits - 1)
    mask = (top << 1) - 1
    mix = "*p++" if bits == 8 else "(uint16_t)*p++ << 8"
    source = f"""
#include <stdint.h>
#include <stdio.h>
static const uint8_t data[] = {{0xa5, 0x17, 0x42}};
static volatile uint16_t length;
static uint{bits}_t digest(const uint8_t *p, uint16_t n) {{
    uint{bits}_t crc = {mask};
    uint8_t i;
    while (n--) {{
        crc ^= {mix};
        for (i = 0; i < 8; ++i) {{
            if (crc & {top}) crc = (uint{bits}_t)(crc << 1) ^ {poly};
            else crc <<= 1;
        }}
    }}
    return crc;
}}
int main(void) {{
    printf("%x ", (unsigned)digest(data, length));
    length = sizeof data;
    printf("%x\\n", (unsigned)digest(data, length));
    return 0;
}}
"""
    value = mask
    for byte in (0xA5, 0x17, 0x42):
        value ^= byte << (bits - 8)
        for _ in range(8):
            value = ((value << 1) ^ (poly if value & top else 0)) & mask
    expected = f"{mask:x} {value:x}\n"
    for flags in ((), ("--no-register-cc", "--no-shared-storage")):
        assert build_and_run(tmp_path, source, flags) == expected
        assert build_and_run(tmp_path, source, (*flags, "--crc-stream")) == expected


@pytest.mark.parametrize("storage", [(), ("--no-shared-storage",)])
def test_indexed_byte_stores_keep_the_final_index(tmp_path, storage):
    source = r"""
#include <stdio.h>
#include <stdint.h>
static unsigned char buf[8] = ".......";
static volatile uint16_t count;
static volatile uint16_t step = 65535u;
static uint16_t fill(uint16_t n) {
    uint16_t i;
    for (i = 0; i < n; ++i)
        buf[i] = 'x';
    return i;
}
static uint16_t stride(uint16_t n, uint16_t start, uint16_t delta) {
    uint16_t i;
    for (i = start; i < n; i += delta)
        buf[i] = 'y';
    return i;
}
int main(void) {
    printf("%u %s\n", fill(count), (char *)buf);
    count = 1;
    printf("%u %s\n", fill(count), (char *)buf);
    count = 7;
    printf("%u %s\n", fill(count), (char *)buf);
    printf("%u %s\n", stride(count, 3, step), (char *)buf);
    printf("%u %s\n", stride(count, 7, step), (char *)buf);
    return 0;
}
"""
    expected = "0 .......\n1 x......\n7 xxxxxxx\n65535 yyyyxxx\n7 yyyyxxx\n"
    flags = (*storage, "--opt-code-speed", "--no-inlining")
    assert build_and_run(tmp_path, source, flags, name="plain") == expected
    assert "STORE_DONE" not in (tmp_path / "plain.mac").read_text()
    assert build_and_run(tmp_path, source, (*flags, "--byte-stores"), name="stores") == expected
    text = (tmp_path / "stores.mac").read_text()
    assert "STORE_DONE" in text
    assert "STORE_BODY" in text


@pytest.mark.parametrize("preset", ["--opt-code-speed", "--opt-code-size"])
def test_byte_fill_with_an_invariant_computed_bound(tmp_path, preset):
    source = r"""
#include <stdio.h>
#include <stdint.h>
static char dst[] = "abcdefgh";
static volatile uint16_t bound = 24;
static unsigned fill(uint16_t n) {
    uint16_t j;
    for (j = 0; j < n / 8 + 1; ++j)
        dst[j] = 'x';
    return j;
}
int main(void) {
    printf("%u %s\n", fill(bound), dst);
    bound = 0;
    printf("%u %s\n", fill(bound), dst);
    return 0;
}
"""
    flags = (preset, "--no-inlining")
    expected = "4 xxxxefgh\n1 xxxxefgh\n"
    assert build_and_run(tmp_path, source, flags, name="plain") == expected
    assert "STORE_DONE" not in (tmp_path / "plain.mac").read_text()
    assert build_and_run(tmp_path, source, (*flags, "--byte-stores"), name="fill") == expected
    text = (tmp_path / "fill.mac").read_text()
    assert "STORE_DONE" in text


@pytest.mark.parametrize("bits,poly", [(8, 0x8C), (16, 0xA001), (32, 0xEDB88320)])
@pytest.mark.parametrize("reflected", [False, True])
@pytest.mark.parametrize("storage", [(), ("--no-shared-storage",)])
def test_independent_crc_rounds(tmp_path, bits, poly, reflected, storage):
    # No byte pointer, length or tail return. Keep both results live and
    # exercise both conditional syntax forms with a signed word counter.
    top = 1 << (bits - 1)
    mask = (top << 1) - 1
    if reflected:
        step = f"""if (1 & x) x = (x >> 1) ^ {poly}UL;
                   else x = x >> 1;"""
    else:
        step = f"x = (x & {top}UL) ? ({poly}UL ^ (x << 1)) : (x << 1);"
    source = f"""
#include <stdint.h>
#include <stdio.h>
int main(void) {{
    int j, k;
    uint{bits}_t x;
    for (j = 0; j < 16; ++j) {{
        x = j * 0x19283745UL;
        for (k = 0; k != 8; k++) {{
            {step}
        }}
        printf("%lx %d\\n", (unsigned long)x, k);
    }}
    return 0;
}}
"""
    want = ""
    for j in range(16):
        x = j * 0x19283745 & mask
        for _ in range(8):
            if reflected:
                x = (x >> 1) ^ (poly if x & 1 else 0)
            else:
                x = ((x << 1) ^ (poly if x & top else 0)) & mask
        want += f"{x:x} 8\n"
    assert build_and_run(tmp_path, source, (*storage, "--opt-code-speed", "--crc-tables")) == want
    assert ("CRCREF" if reflected else "CRCTAB") in (tmp_path / "t.mac").read_text()


@pytest.mark.parametrize("change", [
    ("unsigned x", "volatile unsigned x"),
    ("unsigned x", "int x"),
    ("1 & x", "2 & x"),
    ("i < 8", "i < 7"),
    ("x >>= 1", "x <<= 1"),
    ("0x1021", "i + 1"),
    ("x >>= 1", "x >>= 1; ++x"),
    ("unsigned i;", "unsigned i; volatile unsigned *alias = &x;"),
])
def test_crc_rounds_require_pure_updates(tmp_path, change):
    source = r"""
#include <stdio.h>
int main(void) {
    unsigned x = 123;
    unsigned i;
    for (i = 0; i < 8; ++i) {
        if (1 & x) x = (x >> 1) ^ 0x1021;
        else { x >>= 1; }
    }
    printf("%u %u\n", (unsigned)x, i);
    return 0;
}
""".replace(*change)
    want = build_and_run(tmp_path, source, name="reference")
    assert build_and_run(tmp_path, source, ("--opt-code-speed", "--crc-tables")) == want
    assert "CRCREF" not in (tmp_path / "t.mac").read_text()


@pytest.mark.parametrize("mixed", [False, True])
def test_unrolled_updates_use_ordinary_arithmetic(tmp_path, mixed):
    steps = []
    for i in range(8):
        k = 0x8C if mixed and i == 5 else 0xB8
        steps.append(f"x = x & 1 ? ((x >> 1) ^ {k}) : (x >> 1);")
    source = """
#include <stdio.h>
int main(void) {
    unsigned char x = 123;
    """ + "\n".join(steps) + r"""
    printf("%u\n", (unsigned)x);
    return 0;
}
"""
    want = build_and_run(tmp_path, source, name="reference")
    assert build_and_run(tmp_path, source, ("--opt-code-speed", "--crc-tables")) == want
    assert "CRCREF" not in (tmp_path / "t.mac").read_text()
