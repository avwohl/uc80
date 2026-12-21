"""Exercise the isolated loop allocator, including entry and exit paths."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys

import pytest
import uc80
from uc80 import reglocals as rl

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import address_trials
    import corpus
    import early
    import loop_state_trial as trial
    import retention
finally:
    sys.path.pop(0)


@pytest.fixture(scope="module")
def ls():
    with pytest.MonkeyPatch.context() as patch:
        for name in ("joint_ir", "loop_state"):
            spec = importlib.util.spec_from_file_location(
                "uc80." + name, (retention.SOURCE if name == "joint_ir" else BENCH / "experiments") / (name + ".py"))
            module = importlib.util.module_from_spec(spec)
            patch.setitem(sys.modules, spec.name, module)
            patch.setattr(uc80, name, module, raising=False)
            spec.loader.exec_module(module)
        yield module


def test_isolated_install(tmp_path):
    with pytest.raises(ValueError, match="fresh compiler"):
        trial.install(retention.SOURCE)
    retention.variant(tmp_path, None, historical=True)
    package = tmp_path / "uc80"
    trial.install(package)
    for name in ("main", "codegen", "reglocals_gen", "joint_ir", "loop_state"):
        path = package / (name + ".py")
        compile(path.read_text(), str(path), "exec")
    with pytest.raises(ValueError, match="fresh compiler"):
        trial.install(package)
    assert "--no-loop-state" not in (retention.SOURCE / "main.py").read_text()


def asm(*ops):
    return [s if s.endswith(":") else "\t" + s.replace(" ", "\t", 1) for s in ops]


def step(down):
    return ["ld A,(IX+12)", "sub 1" if down else "add A,1", "ld (IX+12),A",
            "jr NC,@ok", ("dec " if down else "inc ") + "(IX+13)", "@ok:"]


def scan(pair="BC", down=True, high=0):
    other = "DE" if pair == "BC" else "BC"
    return [f"ld {other[0]},{high}", "ld A,(IX+12)", "or (IX+13)", "jr Z,@out",
            "@top:", f"ld H,{pair[0]}", f"ld L,{pair[1]}", "ld L,(HL)", "ld H,0",
            "or A", f"sbc HL,{other}", "jr Z,@out", f"inc {pair}", *step(down),
            "ld A,(IX+12)", "or (IX+13)", "jp NZ,@top", "@out:",
            "ld A,(IX+12)", "or (IX+13)", "ret"]


def count():
    return rl.Var("distance", "x", 12, 2, 2)


def rewrite(ls, ops, live=rl.A, small=False, var=None):
    flow = ls.Flow(asm(*ops), [var or count()], live)
    return flow.rewrite(small, [0])


@pytest.mark.parametrize("pair,src", [("BC", "E"), ("DE", "C")])
@pytest.mark.parametrize("down", [False, True])
@pytest.mark.parametrize("small", [False, True])
def test_address_count_and_conditional_exit(ls, pair, src, down, small):
    out = rewrite(ls, scan(pair, down), small=small)
    assert out[:4] == asm(*scan(pair, down)[:4])
    assert out[4:7] == asm("ld L,(IX+12)", "ld H,(IX+13)", "@top:")
    body = out[7:out.index("@LSAVE0:")]
    assert body == asm(f"ld A,({pair})", f"cp {src}", "jr Z,@LSAVE0",
                       f"inc {pair}", "dec HL" if down else "inc HL",
                       "ld A,L", "or H", "jp NZ,@top")
    assert out[-6:] == asm("ld (IX+12),L", "ld (IX+13),H", "@out:",
                           "ld A,(IX+12)", "or (IX+13)", "ret")


def test_absolute_pointer_and_deferred_increment(ls):
    x = rl.Var("next", "a", 7, 2, 2)
    ops = ["@foo:", "ld A,(BC)", "ld HL,(??AUTO+7)", "inc HL", "ld (??AUTO+7),HL",
           "dec HL", "ld D,(HL)", "cp D", "inc BC", "jp Z,@foo", "@done:", "ret"]
    out = rewrite(ls, ops, var=x)
    assert out[1:7] == asm("@foo:", "ld A,(BC)", "cp (HL)", "inc BC", "inc HL", "jp Z,@foo")
    assert out[-3:] == asm("ld (??AUTO+7),HL", "@done:", "ret")
    for escape in ["ld HL,??AUTO+7", "ld HL,(??AUTO+6)", "ld BC,(??AUTO+8)"]:
        assert rewrite(ls, [escape, *ops], var=x) is None


def test_byte_lanes_and_frame_bounds(ls):
    ops = ["@bar:", "ld D,(IX+12)", "dec D", "ld (IX+12),D", "ld A,D",
           "or A", "jr NZ,@bar", "@done:", "ret"]
    assert rewrite(ls, ops)[0:5] == asm("ld D,(IX+12)", "@bar:", "dec D", "ld A,D", "or A")
    assert rewrite(ls, ops, live=rl.D | rl.A) is None
    nodes = rl.parse(asm(*ops), rl.Env())
    assert not ls.private_slots(nodes, [count(), count()])
    assert not ls.private_slots(nodes, [rl.Var("arg", "x", 12, 1, 2)])
    assert not ls.private_slots(rl.parse(asm("ld A,(IX+127)"), rl.Env()),
                                [rl.Var("end", "x", 127, 2, 2)])


@pytest.mark.parametrize("extra", ["call _unknown", "inc IX", "djnz @top", "ld D,H"])
def test_conflicts(ls, extra):
    ops = scan()
    ops.insert(5, extra)
    assert rewrite(ls, ops) is None


def test_proofs_for_word_and_byte_operations(ls):
    assert rewrite(ls, scan(high=1)) is None
    assert rewrite(ls, scan(), live=rl.A | rl.L | rl.H) is None
    for op in ["jr C,@out", "ld E,A", "ld E,H"]:
        ops = scan()
        ops.insert(11, op)
        assert rewrite(ls, ops) is None
    for op in ["jr C,@out", "ld E,A"]:
        ops = scan()
        ops.insert(ops.index("@ok:") + 1, op)
        f = ls.Flow(asm(*ops), [count()], rl.A)
        assert ls.word_step(f.nodes, ops.index("sub 1") - 1, ls.Slot("x", 12, 2),
                            f.pred, f.live, f.flags) is None


def test_foreign_entries_and_opaque_instructions(ls):
    for entry in ["jp NZ,@top", "jp Z,@ok"]:
        assert rewrite(ls, [entry, *scan()]) is None
    for op in ["exx", "jr NZ,$+3", "db 42", "; __UC80_BARRIER"]:
        with pytest.raises(rl.Bail):
            ls.Flow(asm(op, *scan()), [count()], rl.A)
    code = "\n".join(["; Function probe", "_probe:", *asm(*scan()), "@probe_ret:"])
    assert ls.optimize(code, {}, False) == code
    slots = {"probe": ([count()], rl.A)}
    assert ls.optimize(code, slots, False) != code
    collision = "@LSAVE42:\n" + code
    assert ls.optimize(collision, slots, False) == collision
    assert "probe" in ls.j.excluded(code.replace("_probe:", "; __UC80_VOLATILE"))


@pytest.mark.skipif(not (early.ticks_path().is_file() and shutil.which("um80")
                         and shutil.which("ul80")), reason="needs um80, ul80 and z88dk-ticks")
@pytest.mark.parametrize("pair,down", [("BC", True), ("DE", False)])
def test_machine_code_at_word_boundaries(tmp_path, ls, pair, down):
    # Check the live pointer and both bytes in memory after the loop. Derive
    # expected values independently, including a direct jump over the loop.
    ops = scan(pair, down)
    other = "E" if pair == "BC" else "C"
    for tag, body in [("baseline", asm(*ops)), ("trial", rewrite(ls, ops))]:
        folder = tmp_path / tag
        folder.mkdir()
        program = [".z80", "ld SP,57344", "ld IX,49152"]
        total = 0
        for length in (0, 1, 2, 255, 256, 257, 513, 65535):
            for hit in (0, 1, 254, 255, 256, 512, 900):
                steps = min(length, hit)
                before = (length if down else -length) % 65536
                after = (before + (-steps if down else steps)) % 65536
                program += [f"ld {pair},data", f"ld {other},57", "ld A,57",
                            f"ld (data+{hit}),A", f"ld (IX+12),{before % 256}",
                            f"ld (IX+13),{before // 256}", "call search",
                            f"ld HL,data+{steps}", "or A", f"sbc HL,{pair}",
                            "jp NZ,done", "ld A,(IX+12)", f"cp {after % 256}",
                            "jp NZ,done", "ld A,(IX+13)", f"cp {after // 256}",
                            "jp NZ,done", "xor A", f"ld (data+{hit}),A",
                            "ld E,89", "ld C,2", "call 5"]
                total += 1
        text = asm(*program, "done:", "jp 0", "search:") + body + asm("data:", "defs 901", "end")
        (folder / "prog.mac").write_text("\n".join(text) + "\n")
        for command in (["um80", "prog.mac", "-o", "prog.rel"],
                        ["ul80", "prog.rel", "-o", "prog.com"]):
            subprocess.run(command, cwd=folder, check=True)
        out, cycles = early.run_ticks(folder / "prog.com", timeout=30)
        assert cycles and out == "Y" * total


def test_archived_trial():
    previous = corpus.load(address_trials.SAVED, address_trials.CONTROLS)
    rows = corpus.load(trial.SAVED, trial.CONTROLS)
    for (control, mode, name), row in rows.items():
        if control == "loop-state":
            assert row == dict(previous["on", mode, name], compiler=row["compiler"])
            assert row["output"] == rows["on", mode, name]["output"]
    for mode in retention.MODES:
        result = corpus.report.evaluate(rows, "loop-state", mode)
        assert not result.problems and result.excluded == ["exp"]
        assert len(result.pairs) == 500
        assert not corpus.report.general_pass(result.unix)
    assert trial.render(rows) == trial.REPORT.read_text()
