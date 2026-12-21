"""Check that register exchanges preserve saved words and live bytes."""

import pytest

from uc80 import peep_flow as flow
from uc80 import volatile_fence
from .test_peer_optimizations import SIZE, SPEED, compare
from .test_struct_return_abi import pytestmark as tools_required


@pytest.fixture
def exchange(monkeypatch):
    monkeypatch.setattr(flow, "STACK_FUNCS", {"_f": 0})

    def apply(*lines):
        code = "_f:\n" + "\n".join(
            line if line.endswith(":") else "    " + line for line in lines)
        rs = flow._parse(volatile_fence.fence_regions(code).splitlines())
        flow._stack_exchange(rs)
        return [r.line.strip().replace("\t", " ") for r in rs
                if r.kind == "ins" and not r.dead]

    return apply


def test_transfer_and_cancel(exchange):
    work = ["ld L,(IX+4)", "ld H,(IX+5)", "add HL,BC"]
    code = ["push HL", *work, "pop DE", "ret"]
    assert exchange(*code) == ["ex DE,HL", *work, "ret"]
    assert exchange("ex DE,HL", *code) == [*work, "ret"]
    assert exchange("push DE", "ld DE,7", "pop HL", "ret") == [
        "ex DE,HL", "ld DE,7", "ret"]


def test_restore_preserves_carry_and_result(exchange):
    work = ["ld HL,(_high)", "adc HL,BC", "ex DE,HL"]
    assert exchange("push HL", *work, "pop HL", "ret") == ["ex DE,HL", *work, "ret"]
    code = ["push HL", "ld HL,(_count)", "dec HL", "ld (_count),HL", "pop HL"]
    assert exchange(*code, "ret") == [*code, "ret"]
    assert exchange(*code, "ld DE,0", "ret") == [
        "ex DE,HL", *code[1:-1], "ex DE,HL", "ld DE,0", "ret"]


def test_live_bytes_on_either_branch(exchange):
    code = ["push HL", "ld L,A", "pop DE"]
    end = ["jr z,@use", "ld H,B", "@use:", "ret"]
    assert exchange(*code, *end)[:3] == code
    assert exchange(*code, "ld H,B", "ret") == ["ex DE,HL", "ld L,A", "ld H,B", "ret"]
    code = ["push HL", "ld L,A", "ex DE,HL", "pop HL", "ret"]
    assert exchange(*code) == code


@pytest.mark.parametrize("between", [
    "inc H", "ld L,(HL)", "ld A,E", "ld D,0", "ld A,(DE)", "add HL,SP",
    "ld (_saved),SP", "inc SP", "push BC", "call _g", "@enter:", "jr z,@enter",
    "ex (SP),HL", "ex DE,HL", "ldir", "ret z",
])
def test_dependencies_and_barriers(exchange, between):
    code = ["push HL", between, "ld HL,7", "pop DE", "ret"]
    assert "push HL" in exchange(*code)


def test_fences_and_fixed_offsets(exchange):
    code = ["push HL", "ld HL,(_x)", "pop DE", "ret"]
    assert "push HL" in exchange(volatile_fence.VOL_BEGIN, *code, volatile_fence.VOL_END)
    assert "push HL" in exchange("jr z,$+5", *code)
    assert "push HL" in exchange("_unknown:", *code)


@tools_required
@pytest.mark.parametrize("mode", [SPEED, SIZE])
def test_table_and_variable_shift(tmp_path, mode):
    source = r"""
#include <stdio.h>
unsigned words[] = {30, 82, 60000, 33};
unsigned amount;
unsigned pick(unsigned i) {
    return words[i] >> (amount - 1);
}
int main(void) {
    unsigned i;
    for (i = 0; i < 4; ++i) {
        amount = i + 1;
        printf("%u ", pick(i));
    }
    puts("ok");
    return 0;
}
"""
    off, on = compare(tmp_path, source, "--no-stack-exchange",
                      (mode, "--no-inlining"), "30 41 15000 4 ok\n")
    # The speed preset can remove the same push and pop in the pair pass.
    if mode == SPEED:
        off, on = compare(tmp_path, source, "--no-stack-exchange",
                          (mode, "--no-inlining", "--no-fast-pairs"), "30 41 15000 4 ok\n")
    before, after = [s.split("\n_pick:")[1].split("@pick_ret:")[0] for s in (off, on)]
    assert "push\tHL" in before and "pop\tDE" in before
    assert "push\tHL" not in after and "pop\tDE" not in after
    assert "ld\tD,(HL)" in after and "ld\tHL,(_amount)" in after
