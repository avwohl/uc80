"""End-to-end checks of the changes prompted by the Unix peer comparison."""

import subprocess
import sys

import pytest

from .test_struct_return_abi import build_and_run, pytestmark  # noqa: F401

SPEED = "--opt-code-speed"
SIZE = "--opt-code-size"


def assembly(tmp_path, source, *flags):
    src = tmp_path / "obj.c"
    out = tmp_path / "obj.mac"
    src.write_text(source)
    run = subprocess.run([sys.executable, "-m", "uc80.main", str(src), *flags, "-o", str(out)],
                         capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    return out.read_text()


def compare(tmp_path, source, switch, flags, expected):
    for name, options in (("control", (*flags, switch)), ("t", flags)):
        assert build_and_run(tmp_path, source, options, name=name) == expected
    return [(tmp_path / (n + ".mac")).read_text() for n in ("control", "t")]


@pytest.mark.parametrize("mode", [SPEED, SIZE])
@pytest.mark.parametrize("body,want", [
    (r'printf("value: %d %i %d %u %u\n", -12, 32767, -32767-1, 65535u, 0u)',
     "value: -12 32767 -32768 65535 0\n"),
    (r'printf("%% %s %c %i" " %u %s%%\n", "hi", 65, -101, 60002u, "")',
     "% hi A -101 60002 %\n"),
    (r'printf("%% %c%c!\n", 321, 346)', "% AZ!\n"),
    (r'printf("done: 100%%\n")', "done: 100%\n"),
    (r'printf("%s-%s\n", "test", "abc")', "test-abc\n"),
    (r'printf("%s%s", "' + "x"*190 + '", "' + "y"*100 + '")', "x"*190 + "y"*100),
])
def test_small_printf_abi(tmp_path, mode, body, want):
    source = f"""
#include <stdio.h>
int main(void) {{
    int n = {body};
    if (n != {len(want)}) putchar('!');
    return 0;
}}
"""
    old, new = compare(tmp_path, source, "--no-small-printf", (mode,), want)
    assert "@uc80_printf:" in new and "__printf_format_table:" not in new
    assert "@uc80_printf:" not in old


@pytest.mark.parametrize("body,options", [
    ('printf("%04d", i);', ()), ('printf("%ld", 1L);', ()),
    ('printf("%*s", i, "test");', ()), ('printf("%.2s", "hello");', ()),
    ('printf("%d", i); sprintf(b, "%d", i);', ()),
    ('printf(i ? "%d" : "%u", i);', ()),
    ('printf("%d", i);', ("--no-whole-program",)),
    ('printf("%d", i);', ("--printf", "all")),
    ('printf("%d", i);', ("--int", "32")),
    ('int (*p)(const char *, ...) = printf; printf("%d", i); p("%x", i);', ()),
])
def test_full_formatter_on_unknown_requirements(tmp_path, body, options):
    code = '#include <stdio.h>\nint main(void) {volatile int i=7; char b[16];' + body + 'return 0;}'
    assert "@uc80_printf:" not in assembly(tmp_path, code, SPEED, *options)


@pytest.mark.parametrize("flags", [(), ("--no-shared-storage",)])
@pytest.mark.parametrize("loop,exit_count", [
    ("while (--n >= 0) BODY", -1), ("while (0 <= --n) BODY", -1),
    ("do { BODY } while (--n);", 0), ("do { BODY } while (--n != 0);", 0),
])
def test_transfer_overlap_and_live_exits(tmp_path, flags, loop, exit_count):
    source = r"""
#include <stdio.h>
static char data[320];
void update(int n, int c) {
    char *p = data, *q = data + 2;
    int saved = n;
    FILL
    printf("%d %d ", p-data, n);
    n = saved;
    data[0] = 34;
    data[1] = 63;
    p = data;
    COPY
    printf("%d %d %d %d %d %d\n", p-data, q-data, n, data[2], data[3], data[302]);
}
int main(void) {
    update(1, 97);
    update(300, 301);
    return 0;
}
""".replace("FILL", loop.replace("BODY", "*p++ = c;")).replace(
        "COPY", loop.replace("BODY", "*q++ = *p++;"))
    want = (f"1 {exit_count} 1 3 {exit_count} 34 0 0\n"
            f"300 {exit_count} 300 302 {exit_count} 34 63 0\n")
    off, on = compare(tmp_path, source, "--no-byte-transfer", (SPEED, *flags), want)
    assert "@BYTEDONE" in on and "@BYTEDONE" not in off
    assert "ldir" in on


def test_signed_nonpositive_count(tmp_path):
    code = r"""
#include <stdio.h>
void fill(int n) {
    char array[3]="ab", *p=array;
    while (--n >= 0) *p++='z';
    printf("%s %d %d\n", array, p-array, n);
}
int main(void) {fill(0); fill(-8); fill(1); return 0;}
"""
    _, on = compare(tmp_path, code, "--no-byte-transfer", (SPEED,),
                    "ab 0 -1\nab 0 -9\nzb 1 -1\n")
    assert "@BYTEDONE" in on


@pytest.mark.parametrize("before,after", [
    ("char *p", "volatile char *p"), ("int n", "unsigned n"),
    ("--n >= 0", "--n >= 0u"), ("int n", "volatile int n"),
    ("*p++ = k", "*p++ = n"), ("*p++ = k", "*p++ = k++"),
    ("int k", "volatile int k"), ("*p++ = k", "*p-- = k"),
    ("while", "char **volatile a = &p; while"),
])
def test_transfer_bailout(tmp_path, before, after):
    code = "void fill(char *p, int n, int k) {while (--n >= 0) *p++ = k;}"
    code = code.replace(before, after) + "char a[8]; int main(void) {fill(a,4,1);return a[2];}"
    assert "@BYTEDONE" not in assembly(tmp_path, code, SPEED, "--no-inlining")


def test_typed_loop_across_calls_and_live_stores(tmp_path):
    source = r"""
#include <stdio.h>
static unsigned long state;
void begin(unsigned seed) {state = seed;}
unsigned long advance(void) {return state = (state * 333331UL + 47u) ^ 0x12345UL;}
int main(void) {
    unsigned long x=0;
    unsigned i;
    begin(17);
    for (i=0; i<77; i+=2) x ^= advance();
    printf("%lu %lu %u\n", state, x, i);
    return 0;
}
"""
    state, x = 17, 0
    for _ in range(39):
        state = ((state * 333331 + 47) ^ 0x12345) & 0xffffffff
        x ^= state
    off, on = compare(tmp_path, source, "--no-loop-eval", (SPEED, "--loop-eval",), f"{state} {x} 78\n")
    assert "__mul32" in off and "__mul32" not in on


def test_signed_division_and_final_condition_effect(tmp_path):
    code = r"""
#include <stdio.h>
int combine(int a, int b) { return a/b + 11*(a%b); }
int main(void) {
    int i=0, x=0, y=0;
    while (i++ < 13) {
        x += combine(i * -719, 17);
        y += combine(i * 719, -17);
    }
    printf("%d %d %d\n",x,y,i);
    return 0;
}
"""
    # Both quotients truncate toward zero. Each remainder follows its dividend.
    qr = [divmod(i * 719, 17) for i in range(1, 14)]
    x = sum(-q - 11*r for q, r in qr)
    y = sum(-q + 11*r for q, r in qr)
    off, on = compare(tmp_path, code, "--no-loop-eval", (SPEED, "--loop-eval",), f"{x} {y} 14\n")
    assert "@WHILE" in off and "@WHILE" not in on


@pytest.mark.parametrize("loop", [
    "for (unsigned i=0; i<43; ++i) x = x*23u+1u;",
    "while (i<43) { x *= 23u; ++x; ++i; }",
])
def test_typed_loop_preserves_unsigned_wrap(tmp_path, loop):
    code = '#include <stdio.h>\nint main(void){unsigned i=0,x=9;' + loop + r'''
    printf("%u\n",x);return 0;}'''
    value = 9
    for _ in range(43):
        value = (value * 23 + 1) & 65535
    # A for initializer may hide an outer i. The pass can decline shadowing.
    if loop.startswith("for"):
        code = code.replace("i=0,x", "x")
    off, on = compare(tmp_path, code, "--no-loop-eval", (SPEED, "--loop-eval",), str(value)+"\n")
    assert "@FOR" in off or "@WHILE" in off
    assert "@FOR" not in on and "@WHILE" not in on


@pytest.mark.parametrize("decl,loop", [
    ("volatile unsigned x=3;", "for(i=0;i<37;i++) x*=11u;"),
    ("unsigned x=3;", "for(i=0;i<37;i++) x+=getchar();"),
    ("unsigned x=3;", "for(i=0;i<50000u;i++) x*=11u;"),
    ("unsigned x=3;", "for(i=0;i<37;i++) {if (x>100) break; x+=i;}"),
    ("unsigned x=3;", "for(i=0;i<37;i++) x+=source;"),
    ("unsigned x=3;", "for(i=0;i<37;i++) x+=step();"),
    ("unsigned x=3;", "for(i=0;i<37;i++) x+=x/(i-i);"),
])
def test_no_eval_for_unknown_effects_or_excessive_work(tmp_path, decl, loop):
    code = '#include <stdio.h>\nstatic unsigned source; unsigned step(void){return source++;}'
    code += "int main(void){unsigned i;" + decl + loop + "return x;}"
    text = assembly(tmp_path, code, SPEED, "--loop-eval", "--no-inlining")
    assert "@FOR" in text or "@WHILE" in text


def test_unknown_seed_keeps_live_arithmetic(tmp_path):
    code = r"""
#include <stdio.h>
static unsigned long word;
void reset(unsigned v) { word = v; }
unsigned long next_word(void) { return word = word * 78901UL + 39; }
int main(void) {
    unsigned i;
    unsigned long sum = 0;
    reset(getchar());
    for (i=0; i!=50; ++i) sum += next_word();
    printf("%lu\n", sum);
    return 0;
}
"""
    for seed in (b"3", b"z"):
        word, total = seed[0], 0
        for _ in range(50):
            word = (word * 78901 + 39) & 0xffffffff
            total = (total + word) & 0xffffffff
        out = build_and_run(tmp_path, code, (SPEED,), input_bytes=seed + b"\n")
        assert out.endswith(f"{total}\n")
        assert "__mul32" in (tmp_path / "t.mac").read_text()


@pytest.mark.parametrize("bits", [16, 32])
def test_compound_arithmetic_at_target_width(tmp_path, bits):
    import operator
    kind, suffix = ("unsigned", "u") if bits == 16 else ("unsigned long", "UL")
    mask = (1 << bits) - 1
    functions, calls, expected = [], [], []
    for j, (op, apply) in enumerate([
        ("+", operator.add), ("-", operator.sub), ("*", operator.mul),
        ("&", operator.and_), ("|", operator.or_), ("^", operator.xor),
        ("<<", operator.lshift), (">>", operator.rshift),
        ("/", operator.floordiv), ("%", operator.mod),
    ]):
        functions.append(f"""
void f{j}(void) {{
    {kind} x = {mask-3}{suffix}, y = 257;
    unsigned i;
    for (i=0; i<29; i++) {{
        x {op}= 7{suffix};
        y ^= x + i;
        x += y;
    }}
    printf("%lu %lu\\n", (unsigned long)x, (unsigned long)y);
}}""")
        calls.append(f"f{j}();")
        x, y = mask-3, 257
        for i in range(29):
            x = apply(x, 7) & mask
            y ^= (x + i) & mask
            x = (x + y) & mask
        expected.append(f"{x} {y}\n")
    source = "\n".join(["#include <stdio.h>", *functions, "int main(void) {", *calls, "return 0;}"])
    off, on = compare(tmp_path, source, "--no-loop-eval", (SPEED, "--loop-eval", "--no-inlining"),
                      "".join(expected))
    assert "@FOR" in off and "@FOR" not in on
