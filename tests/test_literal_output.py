"""Check output equivalence, binding, and helper costs on unrelated C programs."""
import re
import subprocess
import sys

import pytest

from .test_k2_size import needs_tools, run_both
from .test_struct_return_abi import LIB_DIR


def compile_source(tmp_path, body, *flags, prefix=""):
    src, out = tmp_path / "output.c", tmp_path / "output.mac"
    src.write_text('#include <stdio.h>\n' + prefix + '\nint main(void){' + body + 'return 0;}')
    subprocess.run([sys.executable, "-m", "uc80.main", str(src), "-o", str(out),
                    *flags], check=True, capture_output=True)
    return out.read_text()


@needs_tools
@pytest.mark.parametrize("mode", ["speed", "size"])
@pytest.mark.parametrize("body,entry", [
    (r'puts("h" "i"); printf("ok");', "__conout"),
    (r'putchar(42); puts("75%"); puts(""); putchar(33);', "__putchar_v"),
    (r'for (int j=0; j<4; ++j) { puts("Z"); putchar(65+j); }', "__conout"),
    (r'printf("ok\n"); puts("!");', "__conout"),
])
def test_literal_output(tmp_path, body, entry, mode):
    code = "#include <stdio.h>\nint main(void){" + body + "return 0;}"
    host, target, asm = run_both(tmp_path, code, "--opt-code-" + mode)
    assert host == target
    if mode == "speed":
        assert "__puts_s" in asm
        return
    assert entry in asm
    assert "__puts_s" not in asm and "_cputs" not in asm
    if "putchar" not in body:
        assert "__putchar_v" not in asm


@needs_tools
def test_library_costs_follow_the_assembled_modules(tmp_path):
    from uc80.literal_output import _HELPER_BYTES
    for name, expected in _HELPER_BYTES.items():
        stem = "puts_s" if name == "puts" else name
        result = subprocess.run(["um80", str(LIB_DIR / "lc" / f"lc_{stem}.mac"),
                                 "-o", str(tmp_path / "obj.rel")],
                                check=True, capture_output=True, text=True)
        assert re.search(rf"Code segment:\s*{expected} bytes", result.stdout + result.stderr)


@pytest.mark.parametrize("body", [
    'puts("a longer message");',   # more than the entire helper
    'puts("abc"); puts("def"); puts("ghi");',  # cannot spend helper bytes three times
    'int n = puts("hi"); putchar(n+48);',
    'puts("hi"); puts(getenv("NAME"));',
    r'puts("a\0b");',
])
def test_keep_string_calls(tmp_path, body):
    asm = compile_source(tmp_path, body, "--opt-code-size", prefix="#include <stdlib.h>")
    assert "__puts_s" in asm and "__conout" not in asm


@pytest.mark.parametrize("flags", [
    (), ("-O0",), ("--opt-code-speed",), ("--opt-code-size", "--no-literal-output"),
    ("--opt-code-size", "--no-puts-small"), ("--opt-code-size", "--no-void-putchar"),
    ("--opt-code-size", "--optnone", "main"), ("--opt-code-size", "--no-whole-program"),
])
def test_output_controls(tmp_path, flags):
    asm = compile_source(tmp_path, 'puts("hi");', *flags)
    assert "__conout" not in asm and "__putchar_v" not in asm
    assert "_puts" in asm


@needs_tools
@pytest.mark.parametrize("declaration", [
    'int puts(const char *s) { return putchar(65); }',
    'int alt(const char *s) { return putchar(65); }',
])
def test_user_binding_wins(tmp_path, declaration):
    local = "" if "int puts" in declaration else "int (*puts)(const char *) = alt;"
    source = '#include <stdio.h>\n' + declaration + '\nint main(void){' + local + (
        'puts("hello");return 0;}')
    host, target, _ = run_both(tmp_path, source, "--opt-code-size")
    assert host == target == "A"


@pytest.mark.parametrize("enabled", [True, False])
def test_console_argument_registers(enabled):
    from uc_core.frontend import parse
    from uc80 import reglocals
    from uc80.codegen import CodeGenerator

    gen = CodeGenerator("example", whole_program=True)
    gen.enable_literal_output = enabled
    gen.generate(parse('#include <stdio.h>\nint main(void){puts("abc");return 0;}', "<test>"))
    env = gen._rl_env()
    assert env.callee_reads("__conout") == (reglocals.E if enabled else reglocals.ALL7)
    assert env.callee_writes("__conout") == reglocals.ALL7
