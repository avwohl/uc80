"""Validate the joint selector on machine operations and assembled programs."""
import importlib.util
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys

import pytest
from uc80 import reglocals as rl

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import address_trials
    import corpus
    import early
    import joint_trial
    import retention
finally:
    sys.path.pop(0)


@pytest.fixture(scope="module")
def ir():
    spec = importlib.util.spec_from_file_location(
        "uc80.trial_joint_ir", BENCH / "experiments/joint_ir.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_private_copy(tmp_path, monkeypatch):
    with monkeypatch.context() as env:
        env.setattr(retention, "SOURCE", tmp_path)
        with pytest.raises(ValueError, match="fresh compiler"):
            joint_trial.install(tmp_path)
    retention.variant(tmp_path, None)
    package = tmp_path / "uc80"
    joint_trial.install(package)
    for name in ("main", "joint_ir"):
        file = package / (name + ".py")
        compile(file.read_text(), str(file), "exec")
    with pytest.raises(ValueError, match="fresh compiler"):
        joint_trial.install(package)


def asm(*lines):
    return [s if s.endswith(":") else "\t" + s.replace(" ", "\t", 1) for s in lines]


def random_block(ir, rng):
    def byte():
        return rng.choice(ir.BYTES)

    def pair_name():
        return rng.choice(ir.PAIRS)

    ops = []
    for _ in range(rng.randint(2, 6)):
        a, b, pair = byte(), byte(), pair_name()
        options = [
            [f"ld {a},{b}", f"sub {a}"],
            [f"ld {a},(IX+{rng.randrange(8)})", f"adc A,{a}"],
            [f"ld {a},{rng.randrange(256)}", f"sbc A,{a}"],
            [f"ld {pair},{rng.randrange(65536)}", f"sub {pair[1]}", f"sbc A,{pair[0]}"],
            [f"push {pair}", f"pop {pair_name()}"],
            [f"ld (IX+{rng.randrange(8)}),{a}", f"ld {b},(IX+{rng.randrange(8)})"],
            [f"ld {pair},(49152)", "ex DE,HL", f"add HL,{pair_name()}"],
            [f"ld (49154),{pair}", f"ld {pair_name()},(49154)"],
            ["ld BC,49154", "ld H,B", "ld L,C", "ld A,(HL)"],
            ["ld HL,49152", f"ld (HL),{a}", f"ld {b},(HL)", f"and {b}"],
            [f"ld {a},{b}", f"inc {a}", f"rl {a}", f"xor {a}"],
            [f"dec {pair}", f"add HL,{pair_name()}"],
            [f"ld {pair},(49156)", f"or {pair[0]}", f"cp {pair[1]}"],
        ]
        ops.extend(rng.choice(options))
    nodes = rl.parse(asm(*ops), rl.Env())
    assert all(ir.supported(n) for n in nodes)
    return nodes


DUMP = """
    jp 0
snapshot:
    push AF
    push BC
    push DE
    push HL
    ld HL,0
    add HL,SP
    call emit8
    ld HL,49152
    call emit8
    pop HL
    pop DE
    pop BC
    pop AF
    ret
emit8:
    ld B,8
again:
    ld A,(HL)
    rrca
    rrca
    rrca
    rrca
    call nibble
    ld A,(HL)
    call nibble
    inc HL
    djnz again
    ret
nibble:
    and 15
    add A,65
    ld E,A
    ld C,2
    push BC
    push HL
    call 5
    pop HL
    pop BC
    ret
    end
"""


def differential(ir, work, small, count, seed):
    rng = Random(seed)
    programs = [["    .z80", "    ld SP,57344", "    ld IX,49152"] for _ in range(2)]
    changed = 0
    for _ in range(count):
        original = random_block(ir, rng)
        live = [j for j in ir.ENTRY if rng.getrandbits(1)]
        after = ir.select(original, [live] * len(original), small)
        if after == original:
            continue
        changed += 1
        init = []
        for i in range(8):
            init.append(f"ld (IX+{i}),{rng.randrange(256)}")
        init += [f"ld HL,{rng.randrange(65536)}", "push HL", "pop AF"]
        init += [f"ld {r},{rng.randrange(65536)}" for r in ir.PAIRS]
        mask = [f"ld {r},0" for j, r in enumerate(ir.BYTES) if j not in live]
        for program, nodes in zip(programs, (original, after)):
            program.extend(asm(*init) + rl.render(nodes) + asm(*mask, "call snapshot"))
    assert changed > 0
    outputs = []
    for i, program in enumerate(programs):
        folder = work / str(i)
        folder.mkdir(parents=True)
        (folder / "prog.mac").write_text("\n".join(program) + "\n" + DUMP)
        for command in (["um80", "prog.mac", "-o", "prog.rel"],
                        ["ul80", "prog.rel", "-o", "prog.com"]):
            proc = subprocess.run(command, cwd=folder, capture_output=True, text=True)
            assert not proc.returncode, proc.stderr + proc.stdout
        image = folder / "prog.com"
        assert image.stat().st_size + 256 < 49152
        out, cycles = early.run_ticks(image, timeout=30)
        assert cycles and len(out) == changed * 32
        outputs.append(out)
    assert outputs[0] == outputs[1]
    return changed


@pytest.mark.skipif(not (early.ticks_path().is_file() and shutil.which("um80")
                         and shutil.which("ul80")), reason="needs um80, ul80 and z88dk-ticks")
@pytest.mark.parametrize("small", [False, True])
def test_registers_flags_and_memory_on_emulator(tmp_path, ir, small):
    differential(ir, tmp_path, small, 64, 778)


def rewrite(ir, ops, live="A", small=False):
    nodes = rl.parse(asm(*ops), rl.Env())
    mask = sum(rl.BYTE_BIT[r.lower()] for r in live)
    masks = rl.liveness(nodes, rl.build_cfg(nodes), mask)
    needs = [[j for j, r in enumerate(ir.BYTES) if v & rl.BYTE_BIT[r.lower()]]
             for v in masks[1:]]
    return rl.render(ir.select(nodes, needs, small))


@pytest.mark.parametrize("small", [False, True])
@pytest.mark.parametrize("before,after", [
    (["ld H,B", "ld L,C", "ld A,(HL)"], ["ld A,(BC)"]),
    (["ld H,D", "ld L,E", "ld A,(HL)"], ["ld A,(DE)"]),
    (["ld B,(HL)", "sub B"], ["sub (HL)"]),
    (["ld D,(IX+1)", "ld E,(IX+0)", "ld A,L", "sub E", "ld A,H", "sbc A,D"],
     ["ld A,L", "sub (IX+0)", "ld A,H", "sbc A,(IX+1)"]),
    (["ld BC,274", "ld A,L", "sub C", "ld A,H", "sbc A,B"],
     ["ld A,L", "sub 18", "ld A,H", "sbc A,1"]),
    (["ld BC,(??AUTO+2)", "ld H,B", "ld L,C", "ld A,(HL)"],
     ["ld HL,(??AUTO+2)", "ld A,(HL)"]),
])
def test_physical_forms(ir, small, before, after):
    assert rewrite(ir, before, small=small) == asm(*after)


def test_exit_cost_and_memory_aliases(ir):
    ops = ["ld E,(HL)", "add A,E"]
    assert rewrite(ir, ops, live="AE") == asm(*ops)
    ops = ["ld E,(HL)", "ld (IX+0),B", "add A,E"]
    assert rewrite(ir, ops) == asm(*ops)
    ops = ["ld D,(HL)", "inc HL", "add A,D"]
    assert rewrite(ir, ops, live="AHL") == asm(*ops)
    ops = ["ld H,B", "ld L,C", "inc HL", "ld B,H", "ld C,L"]
    assert rewrite(ir, ops, live="BC") == asm("inc BC")


def test_live_across_call_and_taken_branch(ir):
    seq = asm("ld H,B", "ld L,C", "ld A,(HL)")
    for rest in [["call _use"], ["jp NZ,@keep", "ld HL,0", "@keep:", "push HL"],
                 ["jr NZ,$+3", "inc HL", "add HL,BC"]]:
        code = seq + asm(*rest)
        assert ir.function(code, False) == code


@pytest.mark.parametrize("marker", ["__UC80_VOL_BEGIN__", "__UC80_ASM_BEGIN__",
                                    "__UC80_BARRIER_BEGIN__", "#noopt begin"])
def test_barrier_survives_marker_removal(ir, marker):
    body = asm("ld H,B", "ld L,C", "ld A,(HL)", "cp E", "ld HL,0")
    program = "\n".join(["; Function f", "_f:", *body, "@f_ret:", "\tret"])
    skip = ir.excluded(program.replace("_f:", "_f:\n; " + marker))
    assert ir.optimize(program, False, skip) == program
    assert ir.optimize(program, False, set()) != program


def test_independent_replay_rejects_wrong_operand(ir, monkeypatch):
    def broken(n, before, after, recipes, state):
        if n.op == "ld":
            yield state, None
        else:
            yield after, ir.instruction("adc", "A", "(HL)")
    monkeypatch.setattr(ir, "variants", broken)
    ops = ["ld E,(HL)", "add A,E"]
    assert rewrite(ir, ops) == asm(*ops)


PROGRAM = r"""
#include <stdint.h>
#include <stdio.h>

static uint16_t count(const uint8_t *text, const uint8_t *delim) {
    uint16_t n = 0;
    while (*text) {
        const uint8_t *p = delim;
        while (*p && *p != *text) ++p;
        if (*p) ++n;
        ++text;
    }
    return n;
}
static uint16_t fold(const uint8_t *p, uint16_t seed, uint16_t n) {
    uint16_t x = seed;
    for (uint16_t i = 0; i < n; ++i) {
        x += *p++;
        x ^= (uint16_t)(x << 3);
        if (x < 0x1201u) x ^= 0x8000u;
        if (x == 0xff00u) break;
    }
    return x;
}
static void show(uint16_t x) {
    for (int i=0; i<4; ++i) {
        putchar('A' + (x & 15));
        x >>= 4;
    }
}
static volatile uint8_t salt;
static uint16_t read_twice(void) {
    uint8_t a = salt;
    salt++;
    return 256u * a + salt;
}
int main(void) {
    uint8_t buf[27];
    const uint8_t match[] = {1,127,128,255,34,17,0};
    uint16_t n = getchar() - 'A';
    for (uint16_t i=0; i<n; ++i) buf[i] = 1 + ((i*17+n) % 255);
    buf[n] = 0;
    salt = 255 - n;
    show(count(buf,match));
    show(fold(buf,65530u,n));
    show(fold(match,0x7fffu,6));
    show(read_twice());
    putchar(10);
    return 0;
}
"""


@pytest.mark.skipif(not (early.ticks_path().is_file() and
                        all(shutil.which(t) for t in ("cc", "uc80", "um80", "ul80"))),
                    reason="needs cc, uc80, um80, ul80 and z88dk-ticks")
@pytest.mark.parametrize("mode", retention.MODES)
@pytest.mark.parametrize("frame", [False, True])
def test_runtime_pointers_carry_and_volatile(tmp_path, monkeypatch, mode, frame):
    retention.variant(tmp_path, None)
    joint_trial.install(tmp_path / "uc80")
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    src = tmp_path / "test.c"
    src.write_text(PROGRAM)
    expected = {s: early.host(src, stdin=s) for s in ("A", "B", "C", "F", "Q", "Z")}
    binaries = []
    for enabled in (False, True):
        flags = [] if enabled else ["--no-joint-ir"]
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


def test_reproduce_joint_trial():
    previous = corpus.load(address_trials.SAVED, address_trials.CONTROLS)
    rows = corpus.load(joint_trial.SAVED, joint_trial.CONTROLS)
    for (control, mode, name), row in rows.items():
        if control == "joint-ir":
            assert row == dict(previous["on", mode, name], compiler=row["compiler"])
    for mode in retention.MODES:
        result = corpus.report.evaluate(rows, "joint-ir", mode)
        assert not result.problems and result.excluded == ["exp"]
        assert len(result.pairs) == 500
        assert not corpus.report.general_pass(result.unix)
    assert joint_trial.render(rows) == joint_trial.REPORT.read_text()
