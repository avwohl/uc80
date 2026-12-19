"""Constraint errors that the compiler gives before it generates code.

  - an undeclared name is an error with file:line (C23 has no implicit
    declarations), for variables and for functions;
  - ++, --, = and op= on a const object are errors (6.5.16, 6.5.2.4,
    6.5.3.1), also through const-qualified lvalues;
  - invalid variable length array declarations are diagnosed;
  - a two-file --no-whole-program program builds and runs when crt0.rel is
    linked first.

The error tests check the exact file:line.  The run tests execute the code.
"""

import subprocess
import sys

import pytest

from tests.test_struct_return_abi import CPMEMU, LIB_DIR, REPO, pytestmark  # noqa: F401


def compile_c(tmp_path, files, flags=(), name="main"):
    paths = []
    for fname, text in files.items():
        (tmp_path / fname).write_text(text)
        if fname.endswith(".c"):
            paths.append(fname)
    return subprocess.run(
        [sys.executable, "-m", "uc80.main", *paths, *flags, "-o",
         str(tmp_path / (name + ".mac"))],
        capture_output=True, text=True, cwd=str(tmp_path),
        env={**__import__("os").environ,
             "PYTHONPATH": str(REPO / "src") + ":" + __import__("os").environ.get("PYTHONPATH", "")})


def run_program(tmp_path, units, flags=()):
    """Compile each unit alone (--no-whole-program), link with crt0.rel
    first, run under cpmemu, return the program output."""
    rels = []
    for fname, text in units.items():
        r = compile_c(tmp_path, {fname: text}, ["--no-whole-program",
                      "--printf", "int", *flags], name=fname[:-2])
        assert r.returncode == 0, r.stderr
        mac = tmp_path / (fname[:-2] + ".mac")
        rel = tmp_path / (fname[:-2] + ".rel")
        subprocess.run(["um80", str(mac), "-o", str(rel)], check=True,
                       capture_output=True, cwd=str(tmp_path))
        rels.append(str(rel))
    com = tmp_path / "prog.com"
    subprocess.run(["ul80", str(LIB_DIR / "crt0.rel"), *rels,
                    str(LIB_DIR / "libc.lib"), str(LIB_DIR / "runtime.lib"),
                    "-o", str(com)], check=True, capture_output=True)
    run = subprocess.run([str(CPMEMU), str(com)], capture_output=True,
                         text=True, timeout=60, cwd=str(tmp_path))
    return [ln for ln in run.stdout.replace("\r", "").split("\n")
            if not ln.startswith(("CPU mode", "Loaded ", "Program exit",
                                  "Note:"))]


def errors_of(r):
    return [ln for ln in r.stderr.splitlines() if ln.startswith("uc80: error")]


STRICT_CONVERSION = "-Werror=constant-conversion"


def test_literal_and_destination_have_different_widths(tmp_path):
    source = {"u.c": """int main(void) {
    long minAverage = 9223372036854775807;
    return minAverage == 0;
}
"""}
    message = "implicit conversion to 32-bit long changes 9223372036854775807 to -1"
    normal = compile_c(tmp_path, source, ["--long=32"], name="normal")
    assert normal.returncode == 0, normal.stderr
    assert "u.c:2: warning: " + message in normal.stderr
    narrow = compile_c(tmp_path, source, ["--long=32", STRICT_CONVERSION])
    assert narrow.returncode == 1
    assert "u.c:2: " + message in narrow.stderr
    assert not (tmp_path / "main.mac").exists()
    wide = compile_c(tmp_path, source, ["--long=64", STRICT_CONVERSION])
    assert wide.returncode == 0, wide.stderr
    assert "conversion" not in wide.stderr


def test_int_width_controls_conversion(tmp_path):
    src = {"u.c": "int main(void) { int x = 45801; return x; }"}
    for width, expected in [(16, 1), (32, 0)]:
        r = compile_c(tmp_path, src, [f"--int={width}", STRICT_CONVERSION])
        assert r.returncode == expected, r.stderr
        assert ("changes 45801 to -19735" in r.stderr) == (width == 16)


def test_unsigned_short_assignment(tmp_path):
    src = {"u.c": "int main(void) {\n    unsigned short int i;\n    i = 70000;\n    return 0;\n}"}
    message = "implicit conversion to 16-bit unsigned short changes 70000 to 4464"
    normal = compile_c(tmp_path, src, name="normal")
    assert normal.returncode == 0, normal.stderr
    assert "u.c:3: warning: " + message in normal.stderr
    strict = compile_c(tmp_path, src, [STRICT_CONVERSION])
    assert strict.returncode == 1
    assert "u.c:3: " + message in strict.stderr
    assert not (tmp_path / "main.mac").exists()


@pytest.mark.parametrize("ctype,literal,converted", [
    ("signed char", "-129", 127),
    ("unsigned char", "-1", 255),
    ("unsigned char", "0x100", 0),
    ("short", "0b1000000000000000", -32768),
    ("unsigned short", "0200000", 0),
    ("unsigned int", "65'536UL", 0),
    ("unsigned long", "4294967296ULL", 0),
    ("long long", "18446744073709551615ULL", -1),
    ("unsigned long long", "-1", 18446744073709551615),
    ("unsigned _BitInt(5)", "32", 0),
    ("_BitInt(5)", "16", -16),
    ("unsigned char", "256uwb", 0),
    ("bool", "2", 1),
])
def test_integer_literal_must_fit_destination(tmp_path, ctype, literal, converted):
    src = {"u.c": f"int main(void) {{ {ctype} x = {literal}; return 0; }}"}
    r = compile_c(tmp_path, src, [STRICT_CONVERSION])
    assert r.returncode == 1, r.stderr
    assert len(errors_of(r)) == 1, r.stderr
    assert f"to {converted} [-Wconstant-conversion]" in r.stderr


def test_unsigned_limits_follow_selected_widths(tmp_path):
    src = {"u.c": """unsigned int a = 65536;
unsigned long b = 4294967296;
int main(void) { return 0; }
"""}
    narrow = compile_c(tmp_path, src, [STRICT_CONVERSION])
    assert len(errors_of(narrow)) == 2, narrow.stderr
    wide = compile_c(tmp_path, src, ["--int=32", "--long=64", STRICT_CONVERSION])
    assert wide.returncode == 0, wide.stderr
    assert "conversion" not in wide.stderr


def test_literals_in_aggregate_initializers_and_bit_fields(tmp_path):
    src = {"u.c": """struct S { unsigned narrow : 3; unsigned char c; };
struct S s = { 7, 256 };
struct S t = { .c = 255, .narrow = 8 };
unsigned char a[4] = { [3] = 257 };
int main(void) {
    s.narrow = 10;
    return (unsigned short){ 70000 };
}
"""}
    r = compile_c(tmp_path, src, [STRICT_CONVERSION])
    assert r.returncode == 1
    errors = errors_of(r)
    assert len(errors) == 5, r.stderr
    for line, values in [(2, "256 to 0"), (3, "8 to 0"), (4, "257 to 1"),
                         (6, "10 to 2"), (7, "70000 to 4464")]:
        assert any(f"u.c:{line}:" in e and f"changes {values}" in e for e in errors)


def test_integer_conversion_sites(tmp_path):
    src = """typedef long i32;
i32 g = {2147483648};
int a[] = {32768, -32769};
struct S { int x; };
void sink(signed char c) {}
short test(struct S *s) {
    long x; x = 9223372036854775807;
    s->x = -40000;
    sink(255);
    return 32768;
}
int main(void) { return 0; }
"""
    r = compile_c(tmp_path, {"u.c": src}, [STRICT_CONVERSION])
    assert r.returncode == 1
    errors = errors_of(r)
    assert len(errors) == 7, r.stderr
    for line, err in zip([2, 3, 3, 7, 8, 9, 10], errors):
        assert f"u.c:{line}: implicit conversion" in err
    assert "changes -32769 to 32767" in r.stderr
    assert "changes 255 to -1" in r.stderr


def test_representable_values_and_explicit_casts(tmp_path):
    src = """#include <limits.h>
long minimum = -2147483648;
long maximum = LONG_MAX;
long long exact = 9223372036854775807;
unsigned long long decimal = 18446744073709551615ULL;
unsigned long long hex = 0xFFFFFFFFFFFFFFFF;
unsigned long long octal = 01777777777777777777777;
unsigned long long binary = 0b1111111111111111111111111111111111111111111111111111111111111111;
int main(void) {
    int low = -32768, high = +32767;
    unsigned int mask = 65535;
    unsigned short kept = 65535ULL;
    unsigned short cast = (unsigned short)70000;
    unsigned char sentinel = (unsigned char)-1;
    unsigned char byte = 0xff;
    unsigned char wrapped_byte = -65535U;
    unsigned long largest = 4294967295UL;
    unsigned _BitInt(5) small = 31;
    bool yes = 1;
    long converted = (long)9223372036854775807;
    int wrapped = -65535U;
    return 0;
}
"""
    r = compile_c(tmp_path, {"u.c": src}, [STRICT_CONVERSION])
    assert r.returncode == 0, r.stderr
    assert "conversion" not in r.stderr


@pytest.mark.parametrize("literal", [
    "9223372036854775808", "9'223'372'036'854'775'808LL",
    "18446744073709551616ULL", "0x10000000000000000", "0b1" + "0" * 64,
])
def test_literal_must_fit_a_permitted_type_before_conversion(tmp_path, literal):
    src = f"int main(void) {{\n    return sizeof({literal});\n}}"
    r = compile_c(tmp_path, {"u.c": src})
    assert r.returncode == 1, r.stderr
    assert len(errors_of(r)) == 1
    assert "u.c:2: integer literal is too large" in r.stderr
    assert not (tmp_path / "main.mac").exists()


# ----- undeclared names -------------------------------------------------

def test_variable_outside_its_block_is_an_error_with_file_and_line(tmp_path):
    r = compile_c(tmp_path, {
        "hdr.h": "/* header */\n#define ONE 1\nint hf(void);\n",
        "u.c": '#include "hdr.h"\n\nint main(void)\n{\n    {\n'
               '        int d6 = ONE;\n        (void)d6;\n    }\n'
               '    return d6;\n}\n'})
    assert r.returncode == 1
    errs = errors_of(r)
    assert len(errs) == 1, r.stderr
    assert errs[0].startswith("uc80: error: u.c:9: 'd6' undeclared"), errs


def test_assignment_to_undeclared_name_is_an_error(tmp_path):
    r = compile_c(tmp_path, {"u.c": "int main(void)\n{\n    d = 4;\n"
                                    "    return sizeof(d);\n}\n"})
    assert r.returncode == 1
    assert errors_of(r)[0].startswith("uc80: error: u.c:3: 'd' undeclared")


def test_unused_function_is_checked_too(tmp_path):
    r = compile_c(tmp_path, {"u.c": "static int unused(void)\n{\n"
                                    "    return zz;\n}\nint main(void){return 0;}\n"})
    assert r.returncode == 1
    assert errors_of(r)[0].startswith("uc80: error: u.c:3: 'zz' undeclared")


def test_call_without_declaration_is_an_error(tmp_path):
    r = compile_c(tmp_path, {"u.c": "int main(void)\n{\n    return foo(3);\n}\n"})
    assert r.returncode == 1
    e = errors_of(r)
    assert e[0].startswith("uc80: error: u.c:3: implicit declaration of "
                           "function 'foo'"), e


def test_option_makes_implicit_function_a_warning(tmp_path):
    r = compile_c(tmp_path, {"u.c": "int main(void)\n{\n    return foo(3);\n}\n"},
                  ["--allow-implicit-functions"])
    assert r.returncode == 0, r.stderr
    assert "u.c:3: warning: implicit declaration of function 'foo'" in r.stderr


def test_valid_scopes_are_not_reported(tmp_path):
    src = r'''
#include <stdio.h>
#include <stddef.h>
typedef struct node { int v; struct node *next; } node;
enum { A = 3, B = A + 1 };
static int tab[B];
int fwd(int);
struct pt { int x, y; };
int use(node *n) { return n->v + offsetof(struct pt, y) + sizeof(tab); }
int main(void)
{
    node n = { 5, NULL };
    int i, s = 0;
    for (int k = 0; k < B; k++) { int t = k * 2; tab[k] = t; s += t; }
    { int fwd2(int); (void)fwd2; }
    i = fwd(2) + use(&n) + (int)sizeof(struct pt) + __LINE__ * 0;
    printf("%d %d %s\n", s, i, __func__);
    goto done;
done:
    return 0;
}
int fwd(int v) { return v + A; }
'''
    r = compile_c(tmp_path, {"u.c": src})
    assert r.returncode == 0, r.stderr


# ----- const modification -------------------------------------------------

PRE = ("#include <stdint.h>\nstruct S { int m; const int c; int a[2]; };\n"
       "struct T { const int c; };\nstruct U { struct T t; };\n"
       "int g(void);\nconst int *gp(void);\n")

CASES = [
    ("volatile uint8_t *const p = (volatile uint8_t *)0x8000; *p--;",
     "decrement of read-only variable 'p'"),
    ("int *const p = 0; p++;", "increment of read-only variable 'p'"),
    ("int *const p = 0; ++p;", "increment of read-only variable 'p'"),
    ("const int x = 1; x = 2;", "assignment of read-only variable 'x'"),
    ("const int x = 1; x += 2;", "assignment of read-only variable 'x'"),
    ("const int x = 1; x <<= 2;", "assignment of read-only variable 'x'"),
    ("const int x = 1; x--;", "decrement of read-only variable 'x'"),
    ("const struct S s = {0}; s.m = 1;", "read-only member 'm'"),
    ("struct S s = {0}; s.c = 1;", "read-only member 'c'"),
    ("struct S s = {0}; struct S *p = &s; p->c++;", "read-only member 'c'"),
    ("struct S s = {0}; const struct S *p = &s; p->m = 1;",
     "read-only member 'm'"),
    ("const struct S s = {0}; s.a[1] = 1;", "read-only location"),
    ("const int *p = 0; *p = 1;", "read-only location '*p'"),
    ("const int a[2] = {1, 2}; a[0] = 1;", "read-only location"),
    ("int x; *(const int *)&x = 1;", "read-only location"),
    ("*gp() = 1;", "read-only location"),
    ("struct T a = {0}, b = {1}; a = b;", "structure with a read-only member"),
    ("struct U a = {{0}}, b = {{1}}; a = b;",
     "structure with a read-only member"),
    ("const int *const p = 0; p++;", "increment of read-only variable 'p'"),
]


@pytest.mark.parametrize("body,fragment", CASES)
def test_modifying_a_const_object_is_an_error(tmp_path, body, fragment):
    src = PRE + "void f(void)\n{\n    " + body + "\n}\n"
    r = compile_c(tmp_path, {"c.c": src})
    assert r.returncode == 1, r.stderr
    line = PRE.count("\n") + 3
    e = errors_of(r)
    assert len(e) == 1 and e[0].startswith(f"uc80: error: c.c:{line}: "), e
    assert fragment in e[0], e


def test_const_parameter_and_through_typedef(tmp_path):
    src = ("typedef const int CI;\nvoid f(const int n, CI *q)\n{\n"
           "    n++;\n    *q = 1;\n}\n")
    r = compile_c(tmp_path, {"c.c": src})
    e = errors_of(r)
    assert r.returncode == 1 and len(e) == 2, e
    assert "c.c:4: " in e[0] and "c.c:5: " in e[1], e


def test_legal_modifications_compile_and_run(tmp_path):
    src = r'''
#include <stdio.h>
struct S { int m; const int c; int a[2]; };
struct V { int *const p; int v; };
static int arr[3] = {1, 2, 3};
int main(void)
{
    const int *p = arr;
    int *const q = arr;
    struct S s = { 1, 2, { 3, 4 } };
    const struct S *cs = &s;
    struct V v = { arr, 7 };
    const char *msg = "abc";
    int n = 0;
    p++;
    *q = 10;
    s.m = 5;
    s.a[1] += 6;
    v.v++;
    *v.p = 11;
    msg += 2;
    n += *p + *q + s.m + s.a[1] + cs->c + v.v + arr[0] + (int)*msg;
    printf("%d %d %d %d\n", n, *p, s.a[1], arr[0]);
    return 0;
}
'''
    assert run_program(tmp_path, {"p.c": src})[0] == "148 2 10 11"


# ----- variable length arrays ---------------------------------------------

def test_vla_with_static_storage_is_an_error(tmp_path):
    src = ("int f(int k)\n{\n    static short v[k + 2];\n    v[0] = 1;\n"
           "    return v[0];\n}\n")
    r = compile_c(tmp_path, {"v.c": src})
    assert r.returncode == 1
    e = errors_of(r)
    assert e[0].startswith("uc80: error: v.c:3: variable length array"), e
    assert "requires automatic storage" in e[0]


def test_stdc_no_vla_is_absent_and_constant_arrays_still_work(tmp_path):
    src = r'''
#include <stdio.h>
enum { N = 3 };
int main(void)
{
    int a[N * 2], b[sizeof(long)], c[1 ? 4 : 5];
    static int d[N + 1];
    a[5] = 1; b[0] = 2; c[3] = 3; d[3] = 4;
#ifdef __STDC_NO_VLA__
#error VLAs are available
#endif
    printf("%d\n", a[5] + b[0] + c[3] + d[3]);
    return 0;
}
'''
    assert run_program(tmp_path, {"p.c": src})[0] == "10"


def test_constexpr_and_offsetof_array_sizes_are_constants(tmp_path):
    src = r'''
#include <stdio.h>
#include <stddef.h>
struct S { int a, b, c; };
constexpr int N = 3;
int main(void)
{
    constexpr int M = N + 1;
    int a[N], b[M * 2];
    int c[offsetof(struct S, c)];
    a[2] = 1; b[7] = 2; c[3] = 3;
    printf("cx %d %d %d\n", a[2], b[7], c[3]);
    return 0;
}
'''
    assert run_program(tmp_path, {"p.c": src})[0] == "cx 1 2 3"


def test_runtime_const_int_array_size_is_a_vla(tmp_path):
    src = "int f(int n)\n{\n    const int k = n;\n    int a[k];\n    a[0] = n;\n    return a[0];\n}\n"
    r = compile_c(tmp_path, {"k.c": src})
    assert r.returncode == 0, r.stderr


def test_const_integer_array_size_and_shadowing(tmp_path):
    src = r'''
#include <stdio.h>
static const unsigned char n = 259;
static int a[n];
int main(void) {
    const int k = n + 1;
    int b[k];
    {
        const int k = 2;
        int c[k];
        printf("%u %u %u\n", _Countof(a), _Countof(b), _Countof(c));
    }
    return 0;
}
'''
    assert run_program(tmp_path, {"p.c": src})[0] == "3 4 2"


def test_named_break_and_continue(tmp_path):
    src = r'''
#include <stdio.h>
typedef int alias;
typedef int choose;
int main(void) {
    int i, j, sum = 0;
    outer: alias: for (i = 0; i < 5; ++i) {
        for (j = 0; j < 3; ++j) {
            choose: switch (i) {
            case 1: continue /* outer increment */ alias;
            case 2: break choose;
            case 4: break outer;
            }
            sum += 10 * i + j;
        }
    }
    printf("%d %d %d\n", i, j, sum);
    return 0;
}
'''
    assert run_program(tmp_path, {"p.c": src})[0] == "4 0 159"


def test_named_continue_requires_an_enclosing_loop(tmp_path):
    src = "int f(int n) { S: switch (n) { default: continue S; } return n; }"
    r = compile_c(tmp_path, {"k.c": src})
    assert r.returncode == 1
    assert "does not name an enclosing loop" in errors_of(r)[0]


def test_selection_declarations_and_named_switch(tmp_path):
    src = r'''
#include <stdio.h>
int main(void) {
    int value = 20, calls = 0, result = 0;
    if (int value = ++calls - 1)
        result = 99;
    else
        result = value + 3;
    selection: switch (int value = ++calls; value) {
    case 2:
        for (;;) {
            result += value;
            break selection;
        }
    default:
        result = 98;
    }
    printf("%d %d %d\n", value, calls, result);
    return 0;
}
'''
    assert run_program(tmp_path, {"p.c": src})[0] == "20 2 5"


# ----- --no-whole-program ---------------------------------------------------

TWO_A = r'''
#include <stdio.h>
extern int counter;
int bump(int);
static int local = 3;
const char *name = "two files";
int main(void)
{
    printf("%s %d %d\n", name, bump(4), local);
    printf("%d\n", counter);
    return 0;
}
'''
TWO_B = "int counter = 40;\nint zero;\nint bump(int v) { counter += v; return counter + zero; }\n"


def test_two_file_no_whole_program_program_runs(tmp_path):
    out = run_program(tmp_path, {"a.c": TWO_A, "b.c": TWO_B})
    assert out[:2] == ["two files 44 3", "44"], out


def test_main_module_warns_about_missing_startup_code(tmp_path):
    r = compile_c(tmp_path, {"a.c": TWO_A}, ["--no-whole-program",
                                             "--printf", "int"])
    assert r.returncode == 0
    assert "link crt0.rel first" in r.stderr
    r = compile_c(tmp_path, {"b.c": TWO_B}, ["--no-whole-program"])
    assert "crt0.rel" not in r.stderr
    r = compile_c(tmp_path, {"a.c": TWO_A}, ["--no-whole-program",
                  "--printf", "int", "--no-embed-startup"])
    assert "crt0.rel" not in r.stderr
