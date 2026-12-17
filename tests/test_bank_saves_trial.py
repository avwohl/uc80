"""Safety and cost checks for the isolated Z80 register bank experiment."""
import csv
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import bank_saves_trial as trial
    import address_trials
    import corpus
    import early
    import loop_state_trial as loops
    import retention
finally:
    sys.path.pop(0)


@pytest.fixture(scope="module")
def banks():
    spec = importlib.util.spec_from_file_location(
        "uc80.bank_saves", BENCH / "experiments/bank_saves.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def asm(*ops):
    return [s if s.endswith(":") else "\t" + s.replace(" ", "\t", 1) for s in ops]


def f(*ops):
    return asm("push AF", *ops, "pop AF")


def pairs(*ops):
    return asm("push BC", "push DE", *ops, "pop DE", "pop BC")


def test_private_install(tmp_path):
    with pytest.raises(ValueError, match="fresh compiler"):
        trial.install(retention.SOURCE)
    retention.variant(tmp_path, None)
    package = tmp_path / "uc80"
    trial.install(package)
    with pytest.raises(ValueError, match="fresh compiler"):
        trial.install(package)
    for name in ["bank_saves.py", "main.py"]:
        path = package / name
        compile(path.read_text(), str(path), "exec")
    assert "--no-bank-saves" not in (retention.SOURCE / "main.py").read_text()


def test_all_pairs_switch_together(banks):
    ops = ("ld D,A", "ld BC,777", "ld A,C", "add A,D")
    for small in [False, True]:
        assert banks.function(pairs(*ops), small) == asm("exx", *ops, "exx")
        assert banks.function(pairs("ld H,0", "ld BC,45"), small) is None
        assert banks.function(pairs("ld B,9", "ld A,C"), small) is None
        assert banks.function(pairs("ld B,9", "ld A,(HL)"), small) is None
        # A later overwrite of H makes that dead scratch legal.
        before = pairs("ld H,0", "ld BC,45") + asm("ld H,A")
        assert banks.function(before, small) == asm("exx", "ld H,0", "ld BC,45", "exx", "ld H,A")


def test_af_is_separate_and_includes_the_flags(banks):
    before = f("ld A,(HL)", "ld E,A", "cp B")
    assert banks.function(before, False) == asm("ex AF,AF'", "ld A,(HL)", "ld E,A",
                                                "cp B", "ex AF,AF'")
    assert banks.function(before, True) is None
    for ops in [("ld E,A", "ld A,5"), ("ld A,8", "adc A,E"), ("ld A,7", "rr E")]:
        assert banks.function(f(*ops), False) is None


@pytest.mark.parametrize("bad", [
    "call _leaf", "call 5", "rst 8", "jr NZ,$+3", "ex (SP),HL", "ld SP,HL",
    "inc SP", "add HL,SP", "inside:", "ex AF,AF'", "db 0", "ldir"
])
def test_barriers(banks, bad):
    assert banks.function(pairs("ld BC,1", bad, "ld DE,2"), False) is None


def test_stack_addresses_and_carry(banks):
    def address(literal):
        return asm("push HL", f"ld HL,{literal}", "add HL,SP", "ld A,(HL)", "pop HL")
    assert banks.function(address(8), False) == asm(
        "exx", "ld HL,6", "add HL,SP", "ld A,(HL)", "exx")
    for n in [0, 1, -1, 65535, "local"]:
        assert banks.function(address(n), False) is None
    assert banks.function(address(8) + asm("adc A,B"), False) is None
    assert banks.function(asm("push HL", "ld HL,17", "pop DE"), False) is None


def test_function_guards(banks):
    code = "\n".join(["; Function f", "_f:", *pairs("ld BC,7", "ld A,C"), "@f_ret:"])
    assert banks.optimize(code, False, set()).count("exx") == 2
    for marker in ["; __UC80_ASM_BEGIN__", "; __UC80_BARRIER", ";#noopt"]:
        guarded = code.replace("_f:", "_f:\n" + marker)
        assert banks.optimize(guarded, False, banks.excluded(guarded)) == guarded
    for hazard in ["exx", "ex AF,AF'"]:
        foreign = code.replace("_f:", "_f:\n\t" + hazard)
        assert banks.optimize(foreign, False, set()) == foreign


@pytest.mark.skipif(not (early.ticks_path().is_file() and shutil.which("um80")
                         and shutil.which("ul80")), reason="needs um80, ul80 and z88dk-ticks")
def test_exchange_execution_and_timing(tmp_path, banks):
    # The alternate bank starts with different data. A wrong displacement
    # reads a saved register. A lost carry changes the final printed byte.
    head = asm(".z80", "ld SP,57000", "ld BC,111", "ld HL,222", "ld DE,333",
               "exx", "ld A,45", "or A", "ex AF,AF'", "ld HL,69", "push HL",
               "ld HL,5", "ld DE,7", "ld BC,9", "scf")
    body = asm("push DE", "push HL", "ld HL,4", "add HL,SP", "ld E,(HL)",
               "ld A,E", "pop HL", "pop DE", "or A", "scf") + f("ld A,13", "or A")
    tail = asm("adc A,L", "add A,E", "add A,C", "ld E,A", "ld C,2", "call 5",
               "pop HL", "jp 0", "end")
    times = []
    for k, variant in enumerate([body, banks.function(body, False)]):
        folder = tmp_path / str(k)
        folder.mkdir()
        (folder / "prog.mac").write_text("\n".join(head + variant + tail) + "\n")
        for command in (["um80", "prog.mac", "-o", "prog.rel"],
                        ["ul80", "prog.rel", "-o", "prog.com"]):
            subprocess.run(command, cwd=folder, check=True)
        out, cycles = early.run_ticks(folder / "prog.com", timeout=30)
        assert out == chr(69 + 1 + 5 + 7 + 9)
        times.append(cycles)
    assert times[0] - times[1] == (42 - 8) + (21 - 8)


def test_archived_trial():
    previous = corpus.load(address_trials.SAVED, address_trials.CONTROLS)
    rows = corpus.load(trial.SAVED, trial.CONTROLS)
    for (control, mode, name), row in rows.items():
        if control == "bank-saves":
            assert row == dict(previous["on", mode, name], compiler=row["compiler"])
            assert row["output"] == rows["on", mode, name]["output"]
    for mode in retention.MODES:
        result = corpus.report.evaluate(rows, "bank-saves", mode)
        assert not result.problems and result.excluded == ["exp"]
        assert len(result.pairs) == 500
        assert not corpus.report.general_pass(result.unix)
    assert trial.render(rows) == trial.REPORT.read_text()


def test_counters_match_each_changed_scored_speed_image():
    with (BENCH / "results/register_traces.csv").open() as f:
        records = list(csv.DictReader(f))
    for key, experiment in [("loop-state", loops), ("bank-saves", trial)]:
        rows = corpus.load(experiment.SAVED, experiment.CONTROLS)
        # Only correctly executing pairs have cycle counts. The archive
        # check above independently verifies the excluded output and status.
        scored = corpus.report.evaluate(rows, key, "speed").pairs
        changed = {n for n in scored
                   if rows["on", "speed", n]["binary"] != rows[key, "speed", n]["binary"]}
        for row in records:
            if row["trial"] != key:
                continue
            name = row["program"]
            changed.remove(name)
            before = int(rows[key, "speed", name]["cycles"])
            after = int(rows["on", "speed", name]["cycles"])
            assert before == int(row["control_cycles"])
            assert after == int(row["trial_cycles"])
            if key == "bank-saves":
                assert before - after == (int(row["removed_stack"]) - int(row["added_exx"])
                                          - int(row["added_af"]))
        assert not changed
