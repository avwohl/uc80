"""Check historical controls and diagnostic coverage without downloading sources."""
import csv
import gzip
import json
from pathlib import Path
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import check_call_inputs as calls
    import check_presets
    import check_z80_variants as variants
    import corpus
    import retention
finally:
    sys.path.pop(0)


def records(filename):
    with (BENCH / "results" / filename).open(newline="") as f:
        return list(csv.DictReader(f))


def test_controls_bypass_one_decision(monkeypatch):
    monkeypatch.setenv("UC80_BENCH_FLAGS", " ".join(variants.ENABLE))
    for mode in retention.MODES:
        enabled = corpus.Compiler("on")._flags(mode)
        assert set(variants.ENABLE) <= set(enabled)
        for name in variants.ARMS.keys() - {"on"}:
            assert corpus.Compiler(name)._flags(mode) == [*enabled, "--no-" + name]


def test_spelling_edits_detect_source_drift():
    with pytest.raises(ValueError, match="review upstream"):
        list(variants.spellings("aes256", "return new_expression;"))
    with pytest.raises(ValueError, match="review upstream"):
        variants.edit("x x", "x", "y")


def test_original_and_four_rewrites_in_both_presets():
    rows = records("z80_variants.csv")
    index = {(r["program"], r["preset"], r["spelling"]): r for r in rows}
    assert len(index) == len(rows) == 50
    for rule, programs in variants.RULES.items():
        for program in programs:
            original = index[program, "speed", "original"]
            for mode in retention.MODES:
                group = {s: r for (p, m, s), r in index.items() if (p, m) == (program, mode)}
                assert len(group) == 5 and {"original", "renamed"} <= group.keys()
                assert group["original"]["sha256_on"] == group["renamed"]["sha256_on"]
                assert group["original"]["sha256_on"] != group["original"]["sha256_off"]
                for r in group.values():
                    assert r["rule"] == rule and r["result"] == original["result"]
                    for side in ("on", "off"):
                        assert int(r["cycles_" + side]) > 0 and int(r["image_" + side]) > 0
                        assert len(r["sha256_" + side]) == 64


def test_extra_inputs_cover_every_changed_call():
    rows, apps = variants.load(BENCH / "results/z80_controls.csv.gz")
    assert len(apps) == len(variants.ARMS) * 2 * len(corpus.report.SUPPLEMENTS)
    for mode in retention.MODES:
        for rule in variants.ARMS.keys() - {"on"}:
            result = corpus.report.evaluate(rows, rule, mode)
            assert len(result.pairs) == 500 and result.excluded == ["exp"] and not result.problems
            if rule == "call-eval":
                assert {r[2] for r in result.changed} == calls.ORIGINAL.keys()
                assert corpus.report.general_pass(result.unix)
            else:
                assert not result.changed
            assert not corpus.report.evaluate(apps, rule, mode).changed
    check_changed_inputs("call_inputs.csv", calls.ORIGINAL)


def test_all_changed_calls_in_1000_have_fixed_and_runtime_controls():
    with gzip.open(check_presets.SAVED, "rt", newline="") as f:
        rows = check_presets.read(csv.DictReader(f), retention.SPEED_CONTROLS)
    for mode in retention.MODES:
        result = corpus.report.evaluate(rows, "call-eval", mode)
        assert {r[2] for r in result.changed} == calls.NAMES.keys()
    check_changed_inputs("call_inputs_1000.csv", calls.NAMES)


def check_changed_inputs(archive, names):
    golden = json.loads(corpus.GOLDEN.read_text()) | corpus.expansion.references()
    inputs = records(archive)
    index = {(r["program"], r["preset"], r["arm"], r["kind"], r["input"]): r for r in inputs}
    assert len(index) == len(inputs) == 12 * len(names)
    for mode in retention.MODES:
        for name in names:
            second = index[name, mode, "on", "fixed", "B"]["output"]
            assert second != golden[name]["output"].strip()
            metric = corpus.report.METRIC[mode]
            fixed = [int(index[name, mode, arm, "fixed", "B"][metric]) for arm in variants.PRODUCTION]
            assert fixed[0] < fixed[1]
            assert len({index[name, mode, arm, "runtime", "A"]["binary"]
                        for arm in variants.PRODUCTION}) == 1
            for arm in variants.PRODUCTION:
                a = index[name, mode, arm, "runtime", "A"]
                b = index[name, mode, arm, "runtime", "B"]
                assert a["binary"] == b["binary"]
                assert a["output"] == golden[name]["output"].strip()
                assert b["output"] == index[name, mode, arm, "fixed", "B"]["output"] == second


def test_a_valid_archive_can_fail_retention(monkeypatch):
    args = ["check_z80_variants.py", "--saved", str(BENCH / "results/z80_controls.csv.gz")]
    monkeypatch.setattr(sys, "argv", args)
    assert variants.main() == 0
    monkeypatch.setattr(sys, "argv", [*args, "--check"])
    assert variants.main() == 1


@pytest.mark.parametrize("study", ["preset", "1000"])
def test_default_spellings_match_the_unmodified_run(study):
    rows = records(f"z80_{study}_spellings.csv")
    replay = {(r["program"], r["preset"]): r for r in records(f"z80_{study}_replay.csv")}
    assert len(replay) == 118
    assert all(r["status"] == "ok" for r in replay.values())
    index = {(r["program"], r["preset"], r["spelling"]): r for r in rows}
    assert len(index) == len(rows) == 86
    for name, mode, key in index:
        r = index[name, mode, key]
        original = index[name, mode, "original"]
        baseline = replay[name, "speed" if mode == "speed" else "minsize"]
        assert original["cycles"] == baseline["cycles"]
        assert original["image"] == baseline["image"]
        assert r["revision"] == baseline["revision"]
        assert r["result"] == original["result"]
        assert min(int(r["cycles"]), int(r["image"])) > 0 and len(r["sha256"]) == 64
    assert index["zx0", "speed", "copy-positive"]["cycles"] == index["zx0", "speed", "original"]["cycles"]
    off = records("z80_preset_crc8_off.csv")
    assert len(off) == 7
    for r in off:
        original = index["crc8", "speed", r["spelling"]]
        assert r["result"] == original["result"]
        assert r["revision"] == original["revision"]
        assert (r["sha256"] == original["sha256"]) == (r["spelling"] == "save-high")
