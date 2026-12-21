"""Check the costs and boundaries of shared instruction sequences."""

import pytest

from uc80 import outline
from uc80.asm_dce import ASM_BEGIN_MARKER, ASM_END_MARKER
from uc80.z80_intrinsics import BARRIER_BEGIN, BARRIER_END
from .test_peer_optimizations import SIZE, SPEED, compare
from .test_struct_return_abi import pytestmark as tools_required


# Ten bytes and thirty bytes. Each sequence has ten instructions.
SHORT = ["\tinc " + reg for reg in "A B C D E H L BC DE HL".split()]
LONG = [f"\tld HL,{i}" for i in range(10)]


def program(*runs):
    lines = ["; Function f"]
    for run in runs:
        lines.extend(run)
        lines.append("\tret")
    return lines


def test_two_calls_become_one_across_comments():
    lines = program(SHORT + ["; location"] + LONG, SHORT + LONG)
    before = outline.pick_blocks(lines, merge=False)
    assert [len(copies) for _, copies in before] == [2, 2]
    [(code, copies)] = outline.pick_blocks(lines)
    assert len(code) == 20 and len(copies) == 2
    assert 11 not in copies[0]
    for site in copies:
        assert tuple(outline._instruction(lines[i])[0] for i in site) == code


def test_same_size_with_fewer_calls():
    # Two helpers save 10 + 23 bytes. One saves 33 with the third copy inline.
    lines = program(SHORT + LONG, SHORT + LONG, SHORT)
    [(code, sites)] = outline.pick_blocks(lines)
    assert len(code) == 20
    assert [s[0] for s in sites] == [1, 22]


def test_keep_a_helper_when_its_other_use_would_cost_too_much():
    lines = program(SHORT + LONG, SHORT + LONG, LONG)
    before = outline.pick_blocks(lines, merge=False)
    assert sorted(len(sites) for _, sites in before) == [2, 3]
    assert outline.pick_blocks(lines) == before


@pytest.mark.parametrize("boundary", [
    ["@enter:"], ["\tcall _f"], ["\tld HL,$+3"], ["\tadd HL,SP"],
    [";#noopt begin", *LONG, ";#noopt end"],
    [ASM_BEGIN_MARKER, *LONG, ASM_END_MARKER],
    [BARRIER_BEGIN, *LONG, BARRIER_END],
])
def test_do_not_extend_through_a_boundary(boundary):
    run = SHORT + boundary + LONG
    lines = program(run, run)
    assert outline.pick_blocks(lines) == outline.pick_blocks(lines, merge=False)
    assert len(outline.pick_blocks(lines)) == 2


def test_frozen_instruction_blocks_extension():
    lines = program(SHORT + LONG, SHORT + LONG)
    blocks = outline.pick_blocks(lines, frozen={11})
    assert all(11 not in site for _, sites in blocks for site in sites)
    assert max(len(code) for code, _ in blocks) == 10


def test_overlapping_copies_never_use_one_instruction_twice():
    lines = program(["\tinc HL"] * 113)
    blocks = outline.pick_blocks(lines)
    indices = [i for _, sites in blocks for site in sites for i in site]
    assert indices and len(indices) == len(set(indices))
    assert all(len(code) <= 32 for code, _ in blocks)


@tools_required
@pytest.mark.parametrize("mode", [SIZE, SPEED])
def test_fill_two_ranges(tmp_path, mode):
    source = r"""
#include <stdio.h>
unsigned a[6];
volatile unsigned u = 5, v = 40;

unsigned first(unsigned x) {
    a[0] = x;
    a[1] = x + 1;
    a[2] = x + 2;
    a[3] = x + 3;
    a[4] = x + 4;
    a[5] = x + 5;
    return a[2];
}

unsigned second(unsigned x) {
    a[0] = x;
    a[1] = x + 1;
    a[2] = x + 2;
    a[3] = x + 3;
    a[4] = x + 4;
    a[5] = x + 5;
    return a[4];
}

int main(void) {
    printf("%u ", first(u));
    printf("%u ", second(v));
    printf("%u %u\n", a[1], a[5]);
    return 0;
}
"""
    old, new = compare(tmp_path, source, "--no-outline-merge", (mode,), "7 44 41 45\n")
    call = "\tcall\t@uc80_outline_"
    if mode == SIZE:
        assert old.count(call) == 4 and new.count(call) == 2
    else:
        assert call not in old and call not in new
