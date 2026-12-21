"""Check byte loads, overlapping stores and register changes."""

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
        flow._byte_forward(rs)
        return [r.line.strip().replace("\t", " ") for r in rs if not r.dead][1:]

    return apply


@pytest.mark.parametrize("pair", ["BC", "DE", "HL"])
@pytest.mark.parametrize("store", [False, True])
def test_word_bytes(forward, pair, store):
    op = f"ld (??AUTO+7),{pair}" if store else f"ld {pair},(??AUTO+7)"
    assert forward(op, "ld A,(??AUTO+8)", "ld A,(??AUTO+7)") == [
        op, "ld A," + pair[0], "ld A," + pair[1]]


def test_partial_overlap_and_wrap(forward):
    assert forward("ld (_x),BC", "ld (_x-1),HL", "ld A,(_x)", "ld A,(_x+1)") == [
        "ld (_x),BC", "ld (_x-1),HL", "ld A,H", "ld A,B"]
    assert forward("ld (_x),HL", "ld (_x+65535),DE", "ld A,(_x)")[-1] == "ld A,D"
    assert forward("ld (_x),HL", "ld (_x),A", "ld A,(_x+1)")[-1] == "ld A,H"
    assert forward("ld (_x),HL", "ld A,(_X)")[-1] == "ld A,(_X)"


def test_indexed_bytes_and_copies(forward):
    assert forward("ld (IX-3),L", "ld (IX-4),L", "ld L,(IX-3)") == [
        "ld (IX-3),L", "ld (IX-4),L"]
    assert forward("ld (IY+4),A", "ld E,A", "xor A", "ld C,(IY+4)")[-1] == "ld C,E"
    assert forward("ld A,(IX-3)", "ld (IX-4),A", "ld L,(IX-3)")[-1] == "ld L,A"


@pytest.mark.parametrize("op", ["and", "cp", "add A,", "sbc A,"])
def test_memory_operands(forward, op):
    prefix = op if op.endswith(",") else op + " "
    assert forward("ld (HL),B", "scf", prefix + "(HL)") == [
        "ld (HL),B", "scf", prefix + "B"]


@pytest.mark.parametrize("between", [
    "inc IX", "ld IX,0", "add IX,DE", "ld (HL),A", "ld (IY-4),B", "ld (_x),A",
    "ld (IX-4),1", "set 1,(IX-4)", "inc (IX-4)", "ldir", "rld", "ex (SP),HL",
    "inc HL", "rr L", "ld L,A", "ex DE,HL", "push AF", "pop HL", "call _g",
    "call nc,_g", "jr nz,@out", "@join:", "_g:", "jr nz,$+6", "dw @out+1",
])
def test_require_unchanged_storage_and_register(forward, between):
    lines = ["ld (IX-4),L", between, "ld A,(IX-4)", "@out:"]
    assert forward(*lines) == lines


@pytest.mark.parametrize("address,change", [
    ("(HL)", "inc L"), ("(BC)", "inc BC"), ("(DE)", "ld D,H"),
])
def test_indirect_address(forward, address, change):
    lines = [f"ld {address},A", change, f"ld A,{address}"]
    assert forward(*lines) == lines
    assert forward(lines[0], lines[2]) == lines[:1]
    assert forward("ld H,(HL)", "ld A,(HL)") == ["ld H,(HL)", "ld A,(HL)"]


def test_volatile_fences_and_function_scope(forward):
    lines = ["ld (IX-3),A", "ld L,(IX-3)"]
    fenced = forward(volatile_fence.VOL_BEGIN, *lines, volatile_fence.VOL_END)
    assert [s for s in fenced if s.startswith("ld ")] == lines
    assert forward("_other:", *lines) == ["_other:", *lines]
    assert forward(lines[0], ";#line 1 5", lines[1]) == [lines[0], ";#line 1 5", "ld L,A"]


@tools_required
@pytest.mark.parametrize("mode", [SPEED, SIZE])
def test_return_low_byte(tmp_path, mode):
    source = r"""
#include <stdio.h>
unsigned total;
unsigned char low(unsigned v) {
    total = v + 3;
    return (unsigned char)total;
}
int main(void) {
    volatile unsigned a = 508;
    unsigned b = low(a);
    printf("%u %u\n", b, total);
    a += 2;
    b = low(a);
    printf("%u %u\n", b, total);
    return 0;
}
"""
    old, new = compare(tmp_path, source, "--no-byte-forward", (mode,), "255 511\n1 513\n")
    assert "\tld\t(_total),HL\n\tld\tA,(_total)" in old
    assert "\tld\t(_total),HL\n@low_ret:" in new
