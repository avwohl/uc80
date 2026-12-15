"""Link real SDCC and uc80 objects and check both directions of the ABI."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from uc80 import sdcc_compat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
from romrun import Machine  # noqa: E402


@pytest.mark.parametrize("declaration", [
    "int f(char x) __sdcccall(0);", "char f(int x) __sdcccall(0);",
    "int f(int x, ...) __sdcccall(0);", "int f(int x) __sdcccall(1);",
    "int f(long long x) __sdcccall(0);", "int f(float x) __sdcccall(0);",
    "void f(void) { int g(int) __sdcccall(0); }", "int f() __sdcccall(0);",
    "int (*p)(int) __sdcccall(0);", "int f(void) { __int128 x; }",
    "typedef __uint128_t wide;", "typedef __int128_t wide;",
])
def test_incompatible_signatures(declaration):
    with pytest.raises(sdcc_compat.SdccCompatError):
        sdcc_compat.prepass(declaration, "a.c", sdcc_compat.Found())


def test_stack_call_requires_compatible_build(tmp_path):
    path = tmp_path / "word.c"
    path.write_text("int f(int x) __sdcccall(0) {return x;}")
    for flags in ([], ["--no-whole-program", "--int=32"]):
        r = subprocess.run([sys.executable, "-m", "uc80.main", *flags, str(path)],
                           cwd=tmp_path, capture_output=True, text=True)
        assert r.returncode != 0 and "__sdcccall(0) needs" in r.stderr, r.stderr


@pytest.mark.skipif(not all(shutil.which(tool) for tool in ("sdcc", "sdasz80", "sdldz80")),
                    reason="SDCC toolchain missing")
def test_sdcc_round_trip(tmp_path):
    (tmp_path / "interop.c").write_text("""
extern unsigned long external(unsigned short a, unsigned long b) __sdcccall(0);
unsigned short add(unsigned short x, unsigned short *p) __sdcccall(0) { return x+*p; }
unsigned long call_peer(unsigned short x) __sdcccall(0) { return external(x, 0x12340000UL); }
""")
    (tmp_path / "peer.c").write_text("""
extern unsigned short add(unsigned short x, unsigned short *p) __sdcccall(0);
unsigned long external(unsigned short a, unsigned long b) __sdcccall(0) {
    unsigned short k=5;
    return b + add(a, &k);
}
""")
    (tmp_path / "start.s").write_text(""".module test
.globl _call_peer
.area _CODE
ld sp,#0
ld hl,#7
push hl
call _call_peer
pop bc
halt
""")
    for command in [
            [sys.executable, "-m", "uc80.main", "--target=rom", "--asm-syntax=sdas",
             "--no-whole-program", "interop.c", "-o", "interop.s"],
            ["sdcc", "-mz80", "-c", "peer.c", "-o", "peer.rel"],
            ["sdasz80", "-plosgff", "interop.rel", "interop.s"],
            ["sdasz80", "-o", "start.rel", "start.s"],
            ["sdldz80", "-n", "-i", "-m", "-b", "_CODE=0", "test.ihx",
             "start.rel", "interop.rel", "peer.rel"]]:
        subprocess.run(command, check=True, cwd=tmp_path, timeout=30)
    m = Machine()
    m.load_hex(str(tmp_path / "test.ihx"))
    assert m.run(max_tstates=50000).reason == "halt"
    regs = m.cpu.get()
    assert [regs[k] for k in ("D", "E", "H", "L", "SP")] == [0x12, 0x34, 0, 12, 0]
