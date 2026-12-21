"""Check branch destinations, protected code and execution in both presets."""

import pytest

from uc80 import looprot
from uc80.asm_dce import ASM_BEGIN_MARKER, ASM_END_MARKER
from .test_peer_optimizations import SIZE, SPEED, compare
from .test_struct_return_abi import pytestmark as tools_required


def fold(code):
    return looprot.fold_branches(code, {"_f": 0})


@pytest.mark.parametrize("condition,inverse", [
    ("nz", "z"), ("z", "nz"), ("nc", "c"), ("c", "nc"),
    ("po", "pe"), ("pe", "po"), ("p", "m"), ("m", "p"),
])
def test_reverse_condition(condition, inverse):
    prefix = "_f:\n@top:\n\tor A\n"
    tail = "@skip:\n\tret"
    branch = f"\tjp {condition.upper()},@skip\n"
    op = "jr" if inverse in ("z", "nz", "c", "nc") else "jp"
    assert fold(prefix + branch + "\tjr @top\n" + tail) == (
        prefix + f"\t{op}\t{inverse},@top\n" + tail)
    assert fold(prefix + branch + "\tret\n" + tail) == (
        prefix + f"\tret\t{inverse}\n" + tail)


def test_keep_absolute_jump_debug_markers_and_other_entries():
    code = ("_f:\n\tjr nz,@skip\n\t;#line 1 12\n\tjp @out\n\t;#line 1 14\n"
            "@skip:\n\tinc HL\n\tjp c,@skip\n@out:\n\tret")
    assert fold(code) == code.replace("jr nz,@skip", "jp\tz,@out").replace("\tjp @out\n", "")


@pytest.mark.parametrize("middle", [
    "\tjp (HL)", "\tjp @out+1", "\tjr c,@out", "\tret nz", "\tcall _f",
    "@entry:\n\tjp @out", "\tinc HL\n\tret", "\tjr @out\n\tdb 0",
])
def test_leave_other_exits_alone(middle):
    code = f"_f:\n\tjr z,@skip\n{middle}\n@skip:\n\tinc HL\n@out:\n\tret"
    assert fold(code) == code


@pytest.mark.parametrize("before,after", [
    (ASM_BEGIN_MARKER, ASM_END_MARKER),
    (";#noopt begin", ";#noopt end"),
    ("\tjp @start+2", ""), ("\tdw @start+2", ""), ("\tjr $+4", ""),
    ("_other:", ""), ("", "@skip:"),
])
def test_protected_instructions_and_ambiguous_labels(before, after):
    code = f"_f:\n{before}\n@start:\n\tjr z,@skip\n\tjr @out\n@skip:\n\tnop\n@out:\n\tret\n{after}"
    assert fold(code) == code


@tools_required
@pytest.mark.parametrize("mode", [SPEED, SIZE])
def test_skip_part_of_a_loop_at_runtime(tmp_path, mode):
    source = r"""
#include <stdio.h>
volatile unsigned char mask = 4;
int count(unsigned char x) {
    int n = 0;
    for (unsigned i = 0; i < 24; i++) {
        if ((i & x) == 0) continue;
        n += i;
    }
    return n;
}
int main(void) {
    printf("%d %d %d\n", count(mask), count(0), count(mask+1));
    return 0;
}
"""
    old, new = compare(tmp_path, source, "--no-branch-fold", (mode,), "162 0 222\n")
    assert "jr nz,@ENDIF" in old and "jr\tz,@FORUPD" in new
