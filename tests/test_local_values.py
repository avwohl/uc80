"""Check local value numbering on Z80 instructions and on compiled C."""

import pytest

from uc80 import peep_flow as flow
from uc80 import volatile_fence
from .test_struct_return_abi import build_and_run, pytestmark as tools_required


@pytest.fixture
def number(monkeypatch):
    monkeypatch.setattr(flow, "STACK_FUNCS", {"_f": 0})

    def apply(*lines):
        code = "_f:\n" + "\n".join(
            line if line.endswith(":") else "    " + line for line in lines)
        rs = flow._parse(volatile_fence.fence_regions(code).splitlines())
        flow._local_values(rs)
        return [r.line.strip() for r in rs if r.kind == "ins" and not r.dead]

    return apply


def test_repeated_address_on_the_fall_through_path(number):
    address = ["ld HL,(??AUTO+2)", "ld E,(HL)", "inc HL", "ld D,(HL)",
               "ex DE,HL", "add HL,BC", "ld A,(HL)"]
    out = number(*address, "cp 35", "jr z,@end", *address, "cp 46", "@end:", "ret")
    assert out == [*address, "cp 35", "jr z,@end", "cp 46", "ret"]


def test_reuse_only_an_available_byte(number):
    out = number("ld B,(IX+4)", "ld C,(IX+4)", "ret")
    assert out == ["ld B,(IX+4)", "ld\tC,B", "ret"]
    out = number("ld B,(IX+4)", "inc BC", "ld C,(IX+4)", "ret")
    assert "ld C,(IX+4)" in out


@pytest.mark.parametrize("between", [
    "ld (DE),A", "ld (HL),C", "inc (HL)", "inc HL", "ld H,B",
    "ex DE,HL", "push BC", "call _unknown", "@entry:", "ld A,I",
])
def test_aliases_changes_and_barriers(number, between):
    load = "ld A,(HL)"
    out = number(load, "cp 35", between, load, "ret")
    assert out.count(load) == 2


def test_volatile_reads_and_fixed_jump_offsets(number):
    load = "ld A,(HL)"
    out = number(volatile_fence.VOL_BEGIN, load, load, volatile_fence.VOL_END, "ret")
    assert out.count(load) == 2
    assert number(load, "jr z,$+3", "inc L", load, "ret").count(load) == 2
    assert number(load, "jr z,$+4", load, load, "ret").count(load) == 3


def test_flags_must_be_dead_after_a_duplicate_expression(number):
    expr = ["ld A,(HL)", "xor 128"]
    code = [*expr, "cp 35", "jr z,@end", *expr]
    assert number(*code, "jr c,@end", "@end:", "ret").count("xor 128") == 2
    assert number(*code, "cp 60", "@end:", "ret").count("xor 128") == 1


def test_preserve_a_live_scratch_byte(number):
    code = ["ld A,(BC)", "cp 35", "jr z,@end", "ld H,B", "ld L,C", "ld A,(HL)"]
    assert "ld H,B" in number(*code, "ld L,0", "@end:", "ret")
    assert "ld H,B" not in number(*code, "ld HL,0", "@end:", "ret")


@tools_required
@pytest.mark.parametrize("mode", ["speed", "size"])
def test_indexed_character_tests(tmp_path, mode):
    source = r"""
#include <stdio.h>
static int classify(unsigned char *p, unsigned n) {
    if (p[n] == 35 || p[n] == 46 || p[n] == 95) return 7;
    if (p[n] <= 32) return 2;
    return p[n];
}
static unsigned char values[] = {35, 9, 46, 95, 224, 16, 91};
volatile unsigned count = 7;
int main(void) {
    unsigned i;
    for (i=0;i<count;++i) printf("%u ",(unsigned)classify(values,i));
    puts("done");
    return 0;
}
"""
    reads = {}
    for name, flags in [("on", ()), ("off", ("--no-local-values",))]:
        opts = (f"--opt-code-{mode}", "--no-inlining", *flags)
        assert build_and_run(tmp_path, source, opts, name=name) == "7 2 7 7 224 2 91 done\n"
        asm = (tmp_path / f"{name}.mac").read_text()
        body = asm.split("\n_classify:")[1].split("@classify_ret:")[0]
        reads[name] = body.count("ld\tA,(HL)")
    assert reads["on"] < reads["off"]
