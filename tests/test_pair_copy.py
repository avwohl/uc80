"""Check pair operands, register lifetimes and character reads in a loop."""

import pytest

from uc80 import peep_flow as flow, volatile_fence
from .test_peer_optimizations import SIZE, SPEED, compare
from .test_struct_return_abi import pytestmark as tools_required


@pytest.fixture
def forward(monkeypatch):
    monkeypatch.setattr(flow, "STACK_FUNCS", {"_f": 0})

    def apply(*lines):
        code = "_f:\n" + "\n".join(
            line if line.endswith(":") else "    " + line for line in lines)
        rs = flow._parse(volatile_fence.fence_regions(code).splitlines())
        flow._pair_copies(rs)
        return [r.line.strip().replace("\t", " ") for r in rs if not r.dead][1:]

    return apply


@pytest.mark.parametrize("before,after", [
    ("ld A,(HL)", "ld A,(BC)"), ("ld (HL),A", "ld (BC),A"),
    ("push HL", "push BC"), ("ld (_Word+2),HL", "ld (_Word+2),BC"),
])
def test_pair_uses(forward, before, after):
    assert forward("ld L,C", "or A", "ld H,B", before, "ld HL,0") == [
        "or A", after, "ld HL,0"]


@pytest.mark.parametrize("op", ["add", "adc", "sbc"])
@pytest.mark.parametrize("src", ["BC", "HL"])
def test_keep_arithmetic_destination_and_carry(forward, op, src):
    assert forward(f"ld D,{src[0]}", f"ld E,{src[1]}", "scf",
                   f"{op} HL,DE", "pop DE") == ["scf", f"{op} HL,{src}", "pop DE"]


@pytest.mark.parametrize("between", [
    "ld A,H", "ld (HL),A", "inc H", "dec C", "pop BC", "ld B,(IX-5)",
    "ex DE,HL", "call _f", "call nz,_f", "jr nz,@exit", "@join:", "_other:",
    "jr nz,$+6", "dw @join+2",
])
def test_keep_moves_at_a_read_write_or_boundary(forward, between):
    lines = ["ld H,B", "ld L,C", between, "push HL", "ld HL,0", "@exit:"]
    assert forward(*lines) == lines


@pytest.mark.parametrize("high,low,use", [
    ("H,C", "L,B", "push HL"), ("H,B", "L,E", "push HL"),
    ("H,B", "L,C", "ld D,(HL)"), ("H,B", "L,C", "ld (HL),2"),
    ("H,B", "L,C", "add HL,HL"), ("D,B", "E,C", "ex DE,HL"),
])
def test_require_an_encodable_source(forward, high, low, use):
    lines = [f"ld {high}", f"ld {low}", use, "ld HL,0", "ld DE,0"]
    assert forward(*lines) == lines


def test_keep_a_live_byte_on_either_path(forward):
    lines = ["ld B,D", "ld C,E", "push BC", "jr z,@out", "ld BC,0",
             "@out:", "ld A,C", "pop BC"]
    assert forward(*lines) == lines
    assert forward("ld B,D", "ld C,E", "push BC", "pop BC") == ["push DE", "pop BC"]


def test_keep_the_save_and_restore_for_register_pruning(forward):
    lines = ["ld D,H", "ld E,L", "push DE ; RL84", "add HL,BC", "pop DE ; RL84"]
    assert forward(*lines) == lines


def test_preserve_volatile_access_and_debug_marker(forward):
    code = ["ld H,D", "ld L,E", "ld A,(HL)", "ld HL,0"]
    fenced = forward(*code[:2], volatile_fence.VOL_BEGIN, code[2],
                     volatile_fence.VOL_END, code[3])
    assert [s for s in fenced if s.startswith("ld ")] == code
    assert forward(code[0], ";#line 1 5", *code[1:]) == [
        ";#line 1 5", "ld A,(DE)", "ld HL,0"]


@tools_required
@pytest.mark.parametrize("mode", [SPEED, SIZE])
def test_scan_characters(tmp_path, mode):
    source = r"""
#include <stdio.h>
unsigned sum(const unsigned char *p) {
    unsigned n = 0;
    for (; *p; ++p) {
        if (*p != 'x') n += *p;
    }
    return n;
}
int main(void) {
    printf("%u %u\n", sum((const unsigned char *)"abx"), sum((const unsigned char *)"y"));
    return 0;
}
"""
    compare(tmp_path, source, "--no-pair-copy", (mode,), "195 121\n")
    # Joint selection can also remove the copy. Isolate the pair pass.
    old, new = compare(tmp_path, source, "--no-pair-copy",
                       (mode, "--no-joint-ir"), "195 121\n")
    assert "\tld\tH,B\n\tld\tL,C\n\tld\tA,(HL)" in old
    assert "\tld\tA,(BC)" in new
