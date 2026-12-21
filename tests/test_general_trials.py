"""Ensure accepted and rejected experiments use a common validated control."""

import csv
from pathlib import Path
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import check_call_eval
    import check_general_drivers as drivers
    import corpus
    import corpus_peers
    from experiments import general
    import general_trials as trials
    import retention
    import retention_report as report
finally:
    sys.path.pop(0)


def test_trial_inventory_baseline_and_decisions():
    rows = corpus.load(trials.SAVED, trials.CONTROLS)
    original = corpus_peers.load()
    assert trials.REPORT.read_text() == trials.render(rows)
    for (key, mode, name), row in rows.items():
        if key == "call-eval" or (key == "on" and mode == "size"):
            assert row == dict(original["uc80", mode, name], compiler="policy-" + key)
    for key, mode in {**general.TRIALS, "call-eval": "speed"}.items():
        pairs = trials.paired(rows, key, mode)
        result = report.evaluate(pairs, key, mode)
        assert not result.problems and result.excluded == ["exp"]
        assert len(result.pairs) == 500
        assert report.general_pass(result.unix) == (key == "call-eval")
        if key == "call-eval":
            assert all(x <= y for x, y in result.unix)
            ranked = sorted(result.unix, key=lambda pair: pair[0] / pair[1])
            assert report.general_pass([(1, 1)] * 2 + ranked[2:])


@pytest.mark.parametrize("name", general.TRIALS)
def test_trial_installation(tmp_path, name):
    retention.variant(tmp_path, None, historical=True)
    package = tmp_path / "uc80"
    general.install(package, name)
    for path in package.glob("*.py"):
        if path.name == "trial.py" or path.read_bytes() != (retention.SOURCE / path.name).read_bytes():
            compile(path.read_text(), str(path), "exec")
    with pytest.raises(ValueError, match="repeated"):
        general.install(package, name)


def test_independent_variants_and_controls():
    with (BENCH / "results/call_eval.csv").open() as f:
        records = list(csv.DictReader(f))
    rows = {(r["name"], r["mode"], r["compiler"]): r for r in records}
    assert len(rows) == len(records) == len(check_call_eval.EXAMPLES) * 3 * 2 * 2
    for _, _, function, _, variants in check_call_eval.EXAMPLES:
        for variant, (_, result) in zip(("fixed", "changed", "volatile"), (*variants, variants[0])):
            for mode in retention.MODES:
                name = "verify-" + function + "-" + variant
                a, b = (rows[name, mode, "verify-" + c] for c in ("on", "call-eval"))
                assert a["source"] == b["source"]
                assert a["status"] == b["status"] == "PASS"
                assert a["output"] == b["output"] == corpus.early.digest(chr(33 + result) + "\n")
                if variant == "volatile" or mode == "size":
                    assert a["binary"] == b["binary"]


def test_driver_check_pairs_match_the_changed_programs():
    rows = corpus.load(trials.SAVED, trials.CONTROLS)
    with (BENCH / "results/general_drivers.csv").open() as f:
        records = list(csv.DictReader(f))
    index = {(r["name"], r["mode"], r["side"]): r for r in records}
    assert len(index) == len(records) == 226
    for mode, key in (("speed", "call-eval"), ("size", "upper")):
        changed = drivers.affected(rows, key, mode)
        names = {n for n, m, side in index if m == mode}
        assert names <= changed
        if mode == "speed":
            assert names == changed
        for name in names:
            a, b = (index[name, mode, side] for side in ("on", "off"))
            assert a["source"] == b["source"] != rows["on", mode, name]["source"]
            if mode == "speed":
                assert int(a["cycles"]) < int(b["cycles"])
