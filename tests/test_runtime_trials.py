"""Guard the isolation, legality checks and archived trial comparisons."""

import csv
import importlib.util
import os
from pathlib import Path
import subprocess
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import check_call_eval
    import check_general_drivers as drivers
    import corpus
    from experiments import runtime
    import general_trials
    import retention
    import retention_report as report
    import runtime_trials as trials
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("name", runtime.TRIALS)
def test_private_trial_copy(tmp_path, name):
    retention.variant(tmp_path, None, historical=True)
    package = tmp_path / "uc80"
    runtime.install(package, name)
    for module in ("main", "trial", "reglocals_gen", "codegen"):
        path = package / (module + ".py")
        compile(path.read_text(), str(path), "exec")
    with pytest.raises(ValueError, match="repeated"):
        runtime.install(package, name)


@pytest.fixture
def local_pass(tmp_path):
    retention.variant(tmp_path, None, historical=True)
    path = tmp_path / "uc80"
    runtime.install(path, "reload")
    spec = importlib.util.spec_from_file_location("uc80.trial", path / "trial.py")
    trial = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(trial)
    var = trial.rl.Var("word", "a", 2, 2, 2)

    def run(method, lines, *, reads=trial.rl.ALL7):
        text = [line if line.endswith(":") else "\t" + line for line in lines]
        env = trial.rl.Env(callee_reads=lambda _: reads)
        return trial.promote(text, [var], env, getattr(trial, method))

    return run


@pytest.mark.parametrize("intervening,forward", [
    ("inc A", True), ("inc H", False), ("call _f", False),
    ("ld (??AUTO+3),A", False), ("ld BC,??AUTO+2", False),
])
def test_reload_needs_agreement_and_a_private_slot(local_pass, intervening, forward):
    read = "ld HL,(??AUTO+2)"
    lines = [read, "jp Z,join", intervening, "join:", read]
    result = local_pass("reload", lines)
    assert result.count("\t" + read) == (1 if forward else 2)


def test_split_spills_only_if_live_after_the_call(local_pass):
    from uc80 import reglocals

    store = "ld (??AUTO+2),HL"
    read = "ld DE,(??AUTO+2)"
    lines = [store, "inc HL", read, "inc HL", read, "call _consume"]
    # An opaque callee can require every register, leaving no scratch pair.
    assert local_pass("split", lines).count("\t" + read) == 2
    for later in ([], [read]):
        out = local_pass("split", lines + later + ["ld BC,0"], reads=reglocals.D | reglocals.E)
        before = out[:out.index("\tcall _consume")]
        assert "\t" + read not in before
        assert sum("??AUTO" in x for x in before) == len(later)
        if later:
            assert out[-2] == "\t" + read


def test_bounds_keep_a_wide_fallback(tmp_path):
    retention.variant(tmp_path, None, historical=True)
    runtime.install(tmp_path / "uc80", "bounds")
    src = tmp_path / "check.c"
    out = tmp_path / "out.mac"
    src.write_text("""
volatile unsigned long arg = 450;
static unsigned long f(unsigned long a) {
    if (a < 60000UL) return a / 17UL;
    return a / 3UL;
}
int main(void) { return (int)f(arg); }
""")
    subprocess.run([sys.executable, "-m", "uc80.main", "--opt-code-speed", "--no-inlining",
                    str(src), "-o", str(out)], check=True, cwd=tmp_path,
                   env=dict(os.environ, PYTHONPATH=str(tmp_path)))
    body = out.read_text().split("_f:", 1)[1].split("@f_ret:", 1)[0]
    assert "call\t__div16" in body and "call\t__div32" in body


def test_full_results_and_prior_builds():
    rows = corpus.load(trials.SAVED, trials.CONTROLS)
    earlier = corpus.load(general_trials.SAVED, general_trials.CONTROLS)
    assert trials.render(rows) == trials.REPORT.read_text()
    for (key, mode, name), row in rows.items():
        if key == "call-eval" or (key == "on" and mode == "speed"):
            assert row == earlier[key, mode, name]
        if key == "call-eval" and mode == "size":
            assert row == dict(earlier["on", mode, name], compiler=row["compiler"])
    for key, modes in {"call-eval": retention.MODES, **trials.EXPERIMENTS}.items():
        for mode in modes:
            pair = trials.paired(rows, key, mode)
            result = report.evaluate(pair, key, mode)
            assert not result.problems and result.excluded == ["exp"]
            assert len(result.pairs) == 500
            assert report.general_pass(result.unix) == (key == "call-eval")
            if key == "call-eval":
                by_ratio = sorted(result.unix, key=lambda p: p[0] / p[1])
                assert all(x <= y for x, y in by_ratio)
                assert report.general_pass([(1, 1)] * 2 + by_ratio[2:])


def test_alternate_output_module():
    rows = corpus.load(trials.SAVED, trials.CONTROLS)
    changed = drivers.affected(rows, "call-eval", "size")
    with (BENCH / "results/size_drivers.csv").open() as f:
        records = list(csv.DictReader(f))
    index = {(r["name"], r["side"]): r for r in records}
    assert len(index) == len(records) == 2 * len(changed)
    for name in changed:
        a, b = (index[name, side] for side in ("on", "off"))
        assert a["source"] == b["source"] != rows["on", "size", name]["source"]
        assert int(a["image"]) < int(b["image"])


def test_fresh_and_runtime_inputs():
    with (BENCH / "results/call_eval_size.csv").open() as f:
        records = list(csv.DictReader(f))
    rows = {(r["name"], r["mode"], r["compiler"]): r for r in records}
    assert len(rows) == len(records)
    expected = 0
    for spec in (*check_call_eval.EXAMPLES, *check_call_eval.FRESH):
        fresh = spec in check_call_eval.FRESH
        variants = {"fixed": 0, "changed": 1, "volatile": 0}
        if fresh:
            variants.update({"stdin-a": 0, "stdin-b": 1})
        for variant, i in variants.items():
            name = f"verify-{spec[2]}-{variant}"
            want = corpus.early.digest(chr(33 + spec[-1][i][1]) + "\n")
            for mode in retention.MODES:
                control = rows[name, mode, "verify-call-eval"]
                keys = ["on", "call-eval"]
                if fresh and mode == "speed":
                    keys.extend(runtime.TRIALS)
                for key in keys:
                    r = rows[name, mode, "verify-" + key]
                    expected += 1
                    assert r["status"] == "PASS" and r["output"] == want
                    assert r["source"] == control["source"]
                    if variant == "stdin-b":
                        assert r["binary"] == rows[name[:-1] + "a", mode, "verify-" + key]["binary"]
                    if key == "on" and variant not in ("fixed", "changed"):
                        assert r["binary"] == control["binary"]
    assert expected == len(records)
