"""Check the source and order of each byte that replaces a constant."""

import pytest

from uc80 import peep_flow as flow, volatile_fence
from .test_peer_optimizations import SIZE, SPEED, compare
from .test_struct_return_abi import pytestmark as tools_required


@pytest.fixture
def reuse(monkeypatch):
    monkeypatch.setattr(flow, "CONSTANT_REUSE", True)
    monkeypatch.setattr(flow, "STACK_FUNCS", {"_f": 0})

    def apply(*lines):
        code = "_f:\n" + "\n".join(
            line if line.endswith(":") else "    " + line for line in lines)
        rs = flow._parse(volatile_fence.fence_regions(code).splitlines())
        flow._const_forward(rs, reuse=flow.CONSTANT_REUSE)
        return [line.strip().replace("\t", " ") for r in rs
                if r.kind == "ins" and not r.dead for line in r.line.splitlines()]

    return apply


def test_keep_one_byte_or_use_two_registers(reuse):
    assert reuse("ld HL,1234h", "ld HL,1235h", "ld HL,2435h", "ld HL,2424h") == [
        "ld HL,1234h", "ld L,53", "ld H,36", "ld L,H"]
    assert reuse("ld DE,-2", "ld BC,0xfeff") == ["ld DE,-2", "ld B,E", "ld C,D"]
    assert reuse("xor A", "ld DE,0") == ["xor A", "ld D,A", "ld E,A"]


def test_do_not_overwrite_a_source_or_make_a_load_slower(reuse):
    assert reuse("ld BC,1234h", "ld BC,3412h") == ["ld BC,1234h", "ld BC,3412h"]
    assert reuse("ld H,0", "ld DE,1") == ["ld H,0", "ld DE,1"]
    assert reuse("ld D,1", "ld E,2", "ld A,1", "ld DE,0201h") == [
        "ld D,1", "ld E,2", "ld A,D", "ld D,E", "ld E,A"]


def test_exchange_transfers_partial_and_complete_values(reuse):
    assert reuse("ld HL,1", "ld DE,0", "ex DE,HL", "ld HL,0") == [
        "ld HL,1", "ld D,H", "ld E,H", "ex DE,HL"]
    assert reuse("ld D,2", "ex DE,HL", "ld B,2", "ld E,7") == [
        "ld D,2", "ex DE,HL", "ld B,H", "ld E,7"]


def test_fold_an_address_before_replacing_its_constant(reuse):
    code = "_f:\n\tld DE,7\n\tadd HL,DE\n\tadd HL,HL\n\tld DE,12\n"
    code += "\tadd HL,DE\n\tdec HL\n\tdec HL\n\tld DE,17\n\tret"
    after = flow.optimize(code)
    assert "dec HL" not in after and "\tld\tE,10" in after


def test_store_and_accumulator_operands(reuse):
    assert reuse("ld B,7", "ld (HL),7", "ld (IX-2),7", "ld (IY+0),7",
                 "cp 7", "adc A,7", "sbc A,7", "xor 7") == [
        "ld B,7", "ld (HL),B", "ld (IX-2),B", "ld (IY+0),B",
        "cp B", "adc A,B", "sbc A,B", "xor B"]
    assert reuse("ld A,1", "add A,1", "ld C,1") == ["ld A,1", "add A,A", "ld C,1"]


@pytest.mark.parametrize("between", [
    "pop BC", "inc B", "dec BC", "ld B,(HL)", "ld BC,(_v)", "call _f", "call z,_f",
    "@join:", "_unknown:", "dseg", "jr nz,$+6",
])
def test_forget_values_on_writes_or_at_boundaries(reuse, between):
    assert reuse("ld B,42", between, "ld E,42")[-1] == "ld E,42"


def test_never_substitute_relocations_or_fenced_stores(reuse):
    assert reuse("ld C,0", "ld HL,_table+0", "ld A,(_table)") == [
        "ld C,0", "ld HL,_table+0", "ld A,(_table)"]
    store = "ld (HL),0"
    assert reuse("ld C,0", volatile_fence.VOL_BEGIN, store, volatile_fence.VOL_END)[-1] == store


def test_switch_preserves_the_original_deletion_rule(reuse, monkeypatch):
    monkeypatch.setattr(flow, "CONSTANT_REUSE", False)
    assert reuse("ld B,42", "ld B,42", "ld C,42") == ["ld B,42", "ld C,42"]


@tools_required
@pytest.mark.parametrize("mode", [SIZE, SPEED])
def test_word_stores_keep_all_their_bytes(tmp_path, mode):
    source = r"""
#include <stdio.h>
unsigned data[6];
volatile unsigned index = 3;
void fill(void) {
    data[0] = 0x1234;
    data[1] = 0x1235;
    data[2] = 0x2435;
    data[3] = 0x2424;
    data[4] = 0x2425;
    data[5] = 0x2524;
}
int main(void) {
    unsigned i;
    fill();
    for (i = 0; i != 6; ++i) printf("%u ", data[i]);
    printf("%u\n", data[index]);
    return 0;
}
"""
    old, new = compare(tmp_path, source, "--no-constant-reuse", (mode,),
                       "4660 4661 9269 9252 9253 9508 9252\n")
    assert "\tld\tHL,4661" in old and "\tld\tL,53" in new
    assert "\tld\tHL,9508" in new
