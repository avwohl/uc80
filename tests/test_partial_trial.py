"""Control-flow, execution and reproducibility checks for the private allocator."""
import importlib.util
from itertools import combinations
from pathlib import Path
from random import Random
import shutil
import sys

import pytest
from uc80 import reglocals as rl

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import address_trials
    import corpus
    import early
    import partial_trial
    import retention
finally:
    sys.path.pop(0)


@pytest.fixture(scope="module")
def ir():
    spec = importlib.util.spec_from_file_location(
        "uc80.trial_partial_ir", BENCH / "experiments/partial_ir.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_private_copy(tmp_path, monkeypatch):
    with monkeypatch.context() as env:
        env.setattr(retention, "SOURCE", tmp_path)
        with pytest.raises(ValueError, match="fresh compiler"):
            partial_trial.install(tmp_path)
    retention.variant(tmp_path, None)
    package = tmp_path / "uc80"
    partial_trial.install(package)
    for name in ("main", "codegen", "reglocals_gen", "partial_ir"):
        file = package / (name + ".py")
        compile(file.read_text(), str(file), "exec")
    with pytest.raises(ValueError, match="fresh compiler"):
        partial_trial.install(package)


def test_transfer_cost_minimum(ir):
    rng = Random(88)
    for count in range(1, 8):
        vertices = range(count)
        for _ in range(20):
            edges = [(rng.choice([ir.SOURCE, *vertices]),
                      rng.choice([ir.SINK, *vertices]), rng.randrange(15))
                     for _ in range(count * 5)]
            graph = ir.Cut()
            for edge in edges:
                graph.edge(*edge)

            def cost(side):
                return sum(w for u, v, w in edges if u in side and v not in side)

            chosen = graph.solve()
            assert ir.SOURCE in chosen and ir.SINK not in chosen
            assert cost(chosen) == min(cost({ir.SOURCE, *s}) for k in range(count+1)
                                       for s in combinations(vertices, k))


def asm(*lines):
    return [s if s.endswith(":") else "\t" + s.replace(" ", "\t", 1) for s in lines]


def word():
    return rl.Var("word", "a", 12, 2, 2)


@pytest.mark.parametrize("size", [True, False])
def test_join_preserves_live_carry(ir, size):
    code = asm("ld (??AUTO+12),HL", "jp Z,@skip", "ld HL,(??AUTO+12)",
               "inc HL", "ld (??AUTO+12),HL", "@skip:", "ld HL,(??AUTO+12)",
               "adc HL,DE")
    assert ir.allocate(code, [word()], rl.Env(), size) == asm(
        "jp Z,@skip", "inc HL", "@skip:", "adc HL,DE")


@pytest.mark.parametrize("size", [True, False])
def test_back_edge_exit_and_rotation_labels(ir, size):
    code = asm("ld (IX-2),A", "@WHILE1:", "ld A,(IX-2)", "dec A",
               "ld (IX-2),A", "jp NZ,@WHILE1", "@ENDWHILE2:", "ld C,(IX-2)")
    slot = rl.Var("n", "x", -2, 1, 1)
    assert ir.allocate(code, [slot], rl.Env(), size) == asm(
        "@WHILE1:", "dec A", "jp NZ,@WHILE1", "@ENDWHILE2:", "ld C,A")


def test_call_spills_and_reloads(ir):
    code = asm("ld (??AUTO+12),HL", "inc HL", "ld BC,(??AUTO+12)", "add HL,BC",
               "ld DE,(??AUTO+12)", "or A", "sbc HL,DE", "call _foo",
               "ld HL,(??AUTO+12)", "inc HL", "ld DE,(??AUTO+12)", "add HL,DE")
    out = ir.allocate(code, [word()], rl.Env(), False)
    i = out.index("\tcall\t_foo")
    assert [s for s in out[:i] if "??AUTO" in s] == asm("ld (??AUTO+12),DE")
    assert [s for s in out[i:] if "??AUTO" in s] == asm("ld DE,(??AUTO+12)")


def test_partial_read_needs_current_memory(ir):
    code = asm("ld (??AUTO+12),HL", "ld HL,(??AUTO+12)", "ld A,(??AUTO+13)",
               "ld HL,(??AUTO+12)", "ld HL,(??AUTO+12)")
    assert ir.allocate(code, [word()], rl.Env(), True) == asm(
        "ld (??AUTO+12),HL", "ld A,(??AUTO+13)", "ld HL,(??AUTO+12)")


@pytest.mark.parametrize("barrier", ["ld DE,??AUTO+15", "jp (HL)", "db 1",
                                     "; __UC80_BARRIER", "ld HL,??AUTO+1+3"])
def test_escape_invalidates_entire_long_or_bails(ir, barrier):
    code = asm(barrier, "ld (??AUTO+12),HL", "ld HL,(??AUTO+12)", "ld HL,(??AUTO+12)")
    assert ir.allocate(code, [rl.Var("wide", "a", 12, 4, 4)], rl.Env(), False) == code


def test_relative_jump_and_duplicate_homes(ir):
    code = asm("ld (??AUTO+12),HL", "jr NZ,$+5", "ld HL,(??AUTO+12)",
               "ld HL,(??AUTO+12)", "inc HL")
    assert ir.allocate(code, [word()], rl.Env(), True) == code
    del code[1]
    assert ir.allocate(code, [word(), word()], rl.Env(), True) == code
    assert ir.allocate(code, [word()], rl.Env(), True) != code


PROGRAM = r"""
#include <stdint.h>
#include <stdio.h>
static volatile uint16_t sink;
static uint16_t record(uint16_t x) {
    sink = x;
    return sink ^ 123;
}
static uint32_t combine(uint16_t a, uint16_t b, uint16_t c, uint16_t n) {
    uint32_t sum = 0x1fff4UL;
    uint16_t saved = c + a;
    while (n--) {
        if (n & 1) {
            sum += c;
            a += saved;
        } else {
            a -= c;
            sum += a;
        }
        b += c;
        if (a & 4) b += record(saved);
        sum += b;
        sum += c;
    }
    return sum + c + saved + a;
}
static uint16_t nested(uint16_t x, uint16_t n) {
    if (!n) return x;
    uint16_t y = x + n;
    uint16_t z = nested(y, n - 1);
    if (z & 1) z += y;
    return z + y + x;
}
static void inc(uint16_t *p) { ++*p; }
static void show(uint16_t x) {
    for (int i = 0; i < 4; i++) {
        putchar('A' + (x & 15));
        x >>= 4;
    }
}
int main(void) {
    uint16_t n = getchar() - 'A';
    uint16_t a = n + 65530u;
    uint32_t k = combine(a, 2048, n + 17, n);
    show(k); show(k >> 16); show(sink);
    inc(&a); show(a); show(nested(a, n));
    putchar(10);
    return 0;
}
"""


@pytest.mark.skipif(not (early.ticks_path().is_file() and
                        all(shutil.which(t) for t in ("cc", "uc80", "um80", "ul80"))),
                    reason="needs cc, uc80, um80, ul80 and z88dk-ticks")
@pytest.mark.parametrize("mode", retention.MODES)
@pytest.mark.parametrize("frame", [False, True])
def test_runtime_branches_calls_and_long_carry(tmp_path, monkeypatch, mode, frame):
    retention.variant(tmp_path, None)
    partial_trial.install(tmp_path / "uc80")
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    src = tmp_path / "test.c"
    src.write_text(PROGRAM)
    expected = {s: early.host(src, stdin=s) for s in ("A", "B", "C", "F", "Q", "Z")}
    binaries = []
    for enabled in (False, True):
        flags = [] if enabled else ["--no-partial-ir"]
        if frame:
            flags.append("--no-shared-storage")
        monkeypatch.setenv("UC80_BENCH_FLAGS", " ".join(flags))
        work = tmp_path / ("on" if enabled else "off")
        work.mkdir()
        build = early.LocalUc80().build([src], [], [], work, mode)
        assert build.ok, build.log
        binaries.append(build.com.read_bytes())
        for s, want in expected.items():
            got, cycles = early.run_ticks(build.com, stdin=s, timeout=30)
            assert cycles and got.replace("\r", "") == want
    assert binaries[0] != binaries[1]


def test_reproduce_partial_trial():
    previous = corpus.load(address_trials.SAVED, address_trials.CONTROLS)
    rows = corpus.load(partial_trial.SAVED, partial_trial.CONTROLS)
    for (control, mode, name), row in rows.items():
        if control == "partial-ir":
            assert row == dict(previous["on", mode, name], compiler=row["compiler"])
    for mode in retention.MODES:
        result = corpus.report.evaluate(rows, "partial-ir", mode)
        assert not result.problems and result.excluded == ["exp"]
        assert len(result.pairs) == 500
        assert not corpus.report.general_pass(result.unix)
    assert partial_trial.render(rows) == partial_trial.REPORT.read_text()
