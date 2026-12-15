"""Exercise CP/M disk and Neo Geo bank transitions on running Z80 code."""
import json
import subprocess
import sys

import pytest

from uc80 import images
from .test_struct_return_abi import CPMEMU, REPO, pytestmark  # noqa: F401

sys.path.insert(0, str(REPO / "bench"))
from romrun import Machine  # noqa: E402


def build(path, target, root, modules, *flags):
    def write(name, source):
        f = path / (name + ".c")
        f.write_text(source)
        return str(f)

    out = path / ("TEST.COM" if target == "cpm" else "TEST.bin")
    args = [target, write("root", root), "-o", str(out), *flags]
    for name, source in modules:
        args.extend(["-m", name + "=" + write(name, source)])
    images.main(args)
    return json.loads(out.with_suffix(".json").read_text())


def execute(path):
    run = subprocess.run([str(CPMEMU), "TEST.COM"], cwd=path, capture_output=True,
                         check=True, timeout=15)
    return run.stdout.decode("latin-1").replace("\r", "")


ROOT = r"""
#include <stdio.h>
#include <overlay.h>
int shared;
extern unsigned char ovl_window[];
int callback(int k) { return k+123; }
int main(void) {
    int i, result = -99;
    if (ovl_call("ONE.OVL", 0, (int *)ovl_window) != OVL_POINTER ||
        ovl_call("*.OVL", 0, 0) != OVL_NAME) return 1;
    for (i=0; i<4; ++i) {
        int s = ovl_call(i==2 ? "TWO.OVL" : "ONE.OVL", i, &result);
        printf("%d %d %d\n", s, result, shared);
    }
    return 0;
}
"""
MODULES = [("one", """
extern int callback(int);
extern int shared;
static int n = 5;
int b[128];
int overlay_main(int a) { ++n; ++b[127]; shared += 1; return callback(a) + n + b[127]; }
"""), ("two", """
#include <overlay.h>
int overlay_main(int x) { return ovl_call("ONE.OVL", x, 0); }
""")]


def test_overlay_reload_callback_and_bad_images(tmp_path):
    info = build(tmp_path, "cpm", ROOT, MODULES, "--window", "512")
    resident = info["resident"]
    a = info["modules"]["one"]
    assert a["symbols"]["_CALLBACK"] == resident["_CALLBACK"]
    assert info["window"] + 512 <= resident["__END__"] <= 0xe400 - 512
    assert a["symbols"]["__END__"] <= info["window"] + 512
    assert execute(tmp_path) == "0 130 1\n0 131 2\n0 -1 2\n0 133 3\n"
    # A failing load must not run stale code or store a result. A different
    # overlay should still work immediately after every error.
    file = tmp_path / "ONE.OVL"
    good = file.read_bytes()
    assert len(good) == a["bytes"] + 128 and len(good) % 128 == 0
    file.unlink()
    assert execute(tmp_path) == "-3 -99 0\n-3 -99 0\n0 -1 0\n-3 -1 0\n"
    for status, contents in [
        (-4, b"FAIL" + good[4:]),
        (-4, good[:4] + bytes(b ^ 1 for b in good[4:12]) + good[12:]),
        (-4, (tmp_path / "TWO.OVL").read_bytes()),
        (-5, good[:-128]),
        (-6, good + bytes(128)),
        (-6, good[:23] + b"\x80\x02" + good[25:]),
        (-7, good[:-1] + bytes([good[-1] ^ 1])),
    ]:
        file.write_bytes(contents)
        assert execute(tmp_path) == f"{status} -99 0\n{status} -99 0\n0 -1 0\n{status} -1 0\n"

    # The real TPA may be smaller than the one used at link time.
    m = Machine(mode="cpm")
    m.load_com((tmp_path / "TEST.COM").read_bytes())
    m.cpu.mem[6:8] = (resident["__END__"] + 511).to_bytes(2, "little")
    assert m.run(max_tstates=300).reason == "exit"
    assert not m.console


@pytest.mark.parametrize("flags", [
    ("--window", "128"), ("--window", "129"), ("--bdos", "0x400"),
])
def test_oversize_images_do_not_replace_good_builds(tmp_path, flags):
    out = tmp_path / "TEST.COM"
    out.write_bytes(b"original")
    with pytest.raises(SystemExit):
        build(tmp_path, "cpm", ROOT, MODULES, *flags)
    assert out.read_bytes() == b"original" and not list(tmp_path.glob("*.OVL"))


def test_nested_banks_and_interrupts(tmp_path):
    root = """
int first(int);
volatile int answer, interrupts;
#pragma uc80 nmi test_nmi
void test_nmi(void) { interrupts += first(3); }
int main(void) { answer=first(4); return 0; }
"""
    info = build(tmp_path, "neogeo", root, [
        ("first", """
static const unsigned char p[] = {2, 3};
extern int second(int);
int bank_main(int x) { return second(x) + p[x&1]; }
"""), ("second", "int bank_main(int x) { return 2*x+1; }")])
    rom = tmp_path / "TEST.bin"
    assert rom.stat().st_size == 0x10000
    assert info["modules"]["second"]["bank"] == 3
    resident = info["resident"]
    # Sweep the bank select/restore instructions as well as the banked code.
    for nmi in [None, *range(450, 1050, 4)]:
        m = Machine(ram_fill=0xA5, rom_write="fault")
        m.load_rom(str(rom))
        if nmi is not None:
            m.add_nmi_at(nmi)
        assert m.run(max_tstates=20000).reason == "halt", nmi
        assert m.cpu.mem[resident["_ANSWER"]] == 11, nmi
        assert m.cpu.mem[resident["_INTERRUPTS"]] == (10 if nmi else 0), nmi
        assert m.bank_state[11] == 2
        assert not m.rom_writes


@pytest.mark.parametrize("bad", [
    "int count; int bank_main(int x) {return count += x;}",
    "int count = 12; int bank_main(int x) {return count += x;}",
    "int wrong_entry(int x) {return x;}",
])
def test_bad_bank_fails_before_output(tmp_path, bad):
    with pytest.raises(SystemExit):
        build(tmp_path, "neogeo", "int main(void) {return 0;}", [("bad", bad)])
    assert not (tmp_path / "TEST.bin").exists()
