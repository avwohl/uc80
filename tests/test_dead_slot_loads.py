"""Check the liveness of stack and shared slot loads in both presets."""

import pytest

from uc80 import peep_flow as flow
from uc80 import volatile_fence
from .test_struct_return_abi import build_and_run, pytestmark as tools_required


@pytest.fixture
def optimize(monkeypatch):
    monkeypatch.setattr(flow, "STACK_FUNCS", {"_f": 0, "_word": flow._HL})
    monkeypatch.setattr(flow, "DEAD_SLOT_LOADS", True)
    monkeypatch.setattr(flow, "ENABLED", True)
    return flow.optimize


def test_slot_loads_across_join_and_exchange(optimize):
    code = """_f:
    ld HL,(??AUTO+2)
    ld DE,(??AUTO+4)
    ex DE,HL
    jr z,@used
    ld H,0
@used:
    call _word
    ret"""
    out = optimize(code)
    assert "(??AUTO+2)" not in out
    assert "(??AUTO+4)" in out


def test_one_live_byte_keeps_the_pair(optimize):
    code = """_f:
    ld DE,(??AUTO+0)
    ex DE,HL
    ld L,0
    call _word
    ret"""
    assert "(??AUTO+0)" in optimize(code)


@pytest.mark.parametrize("source", ["(IX-2)", "(IX+6)", "(??AUTO+4)"])
def test_protected_loads(optimize, source):
    load = f"    ld A,{source}"
    code = f"_f:\n{load}\n    call _word\n    ret"
    assert source not in optimize(code)
    assert source in optimize(code.replace("_word", "_unknown"))
    assert source in optimize(code.replace("_f:", "_outside:"))
    fenced = code.replace(load, f"{volatile_fence.VOL_BEGIN}\n{load}\n{volatile_fence.VOL_END}")
    assert source in optimize(volatile_fence.fence_regions(fenced))


@pytest.mark.parametrize("source", ["(_port)", "(HL)", "(IY+2)", "(1234)"])
def test_other_memory_is_out_of_scope(optimize, source):
    assert source in optimize(f"_f:\n    ld A,{source}\n    call _word\n    ret")


@tools_required
@pytest.mark.parametrize("mode", ["speed", "size"])
@pytest.mark.parametrize("expr,want", [("x >> 16", "2468"), ("(unsigned)x", "acf0")])
def test_live_halves_and_volatile_parameter(tmp_path, mode, expr, want):
    source = r"""
#include <stdio.h>
static volatile unsigned result;
static void use(unsigned word) { result += word; }
static void half(unsigned long x) { use(EXPR); }
static void read_all(volatile unsigned long x) { use(EXPR); }
volatile unsigned long input = 0x12345678UL;
int main(void) {
    half(input);
    read_all(input);
    printf("%x\n", result);
    return 0;
}
""".replace("EXPR", expr)
    for name, flags in [("on", ()), ("off", ("--no-dead-slot-loads",))]:
        opts = (f"--opt-code-{mode}", "--no-inlining", *flags)
        assert build_and_run(tmp_path, source, opts, name=name) == want + "\n"
        asm = (tmp_path / f"{name}.mac").read_text()

        def loads(fn):
            return asm.split(f"\n_{fn}:")[1].split(f"@{fn}_ret:")[0].count("(IX+")

        assert loads("half") == (2 if name == "on" else 4)
        assert loads("read_all") == 4
