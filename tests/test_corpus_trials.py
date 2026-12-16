"""Check the direction, coverage and reproducibility of the five CP/M trials."""
from pathlib import Path
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import corpus
    import corpus_trials as trials
    import experiments
    import retention
    import retention_report as report
finally:
    sys.path.pop(0)


@pytest.fixture(scope="module")
def rows():
    return corpus.load(trials.SAVED, trials.CONTROLS)


def test_production_control_matches_pre_trial_baseline(rows):
    baseline = corpus.load(corpus.SAVED, {"on": retention.MODES})
    assert len(rows) == 4008
    for (_, m, n), r in baseline.items():
        assert rows["scan-loops", m, n] == dict(r, compiler="policy-scan-loops")
        if m == "size":
            assert rows["on", m, n] == r
    scan = report.evaluate(rows, "scan-loops", "speed")
    assert len(scan.pairs) == 500 and scan.excluded == ["exp"] and not scan.problems
    assert scan.independent == scan.qualifying == {"index", "memchr", "lib-memrchr"}
    assert all(a <= b for a, b in scan.pairs.values())
    assert not report.general_pass(scan.unix)
    for mode in retention.MODES:
        assert len({r["binary"] for (k, m, _), r in rows.items()
                    if k == "on" and m == mode and r["status"] == "PASS"}) == 500


def test_offline_trial_tables_and_polarity(rows):
    assert trials.OUTPUT.read_text() == trials.render(rows)
    expected = {"stride": ("ex-diamond", 308173, 323744),
                "paths": ("fortune", 2161, 2321),
                "divpair": ("od", 464504, 654061)}
    for trial, mode in experiments.TRIALS.items():
        paired = trials.pairs(rows, trial, mode)
        result = report.evaluate(paired, trial, mode)
        assert len(result.pairs) == 500 and result.excluded == ["exp"]
        assert not result.problems
        if trial in expected:
            name, on, off = expected[trial]
            assert result.pairs[name] == (on, off)
        if trial in trials.SPECIALIZED:
            assert len(result.qualifying) < 3
        else:
            assert not report.general_pass(result.unix)
        if trial == "invariants":
            assert not result.changed


@pytest.mark.parametrize("trial", experiments.TRIALS)
def test_study_patches_apply_only_to_isolated_compiler(tmp_path, trial):
    retention.variant(tmp_path, None)
    package = tmp_path / "uc80"
    experiments.install(package, trial)
    changed = set()
    for source in package.glob("*.py"):
        original = retention.SOURCE / source.name
        if not original.exists() or source.read_bytes() != original.read_bytes():
            changed.add(source.stem)
            compile(source.read_text(), str(source), "exec")
    assert changed == {
        "stride": {"trial", "licm"}, "invariants": {"trial", "licm"},
        "paths": {"trial", "main"}, "divpair": {"codegen", "divmod_pair"},
    }[trial]
