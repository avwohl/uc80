"""Check the comparison direction and both proposed thresholds."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
try:
    import reconsider as study
    import reconsider_trials as trials
    import retention
    import retention_policy
finally:
    sys.path.pop(0)


def test_ten_small_wins_pass_only_the_reach_test():
    pairs = [(999, 1000)] * 10 + [(1001, 1000)] + [(10, 10)] * 989
    result = study.compare(pairs)
    assert (result.wins, result.losses) == (10, 1)
    assert result.reach_pass and not result.mean_pass
    assert not study.compare(pairs[1:] + [(1, 1)]).reach_pass


def test_nine_large_wins_can_pass_only_the_mean_test():
    result = study.compare([(1, 10)] * 9 + [(10, 10)] * 991)
    assert result.mean_pass and not result.reach_pass
    assert study.compare([(99, 100)] * 1000).mean_pass
    assert not study.compare([(99, 100)] * 999 + [(100, 100)]).mean_pass


def test_flag_large_gains_only_when_they_exceed_the_program_mean():
    isolated = [(95, 100)] + [(10, 10)] * 12
    assert study.benchmark_advantage(isolated, [(1, 1)])
    assert not study.benchmark_advantage(isolated, [(95, 100)] * 1000)
    assert not study.benchmark_advantage([(96, 100), *isolated[1:]], [(1, 1)])
    group = [(99, 100)] * 13
    assert study.benchmark_advantage(group, [(1, 1)])
    assert not study.benchmark_advantage(group, [(99, 100)] * 1000)


def test_cannot_drop_or_duplicate_a_benchmark():
    rows = [
        {
            "trial": "on",
            "program": k,
            "tier": "core" if k in study.CORE else "extended",
            "mode": "speed",
            "status": "ok",
            "cycles": "14",
            "image": "3",
            "adjusted": "1",
        }
        for k in study.CORE + retention_policy.EXTRA
    ]
    expected = [("on", "speed")]
    assert len(study.read_z80(rows, expected)) == 17
    with pytest.raises(ValueError, match="missing"):
        study.read_z80(rows[:-1], expected)
    with pytest.raises(ValueError, match="invalid"):
        study.read_z80(rows + rows[:1], expected)


@pytest.mark.parametrize("mode", retention.MODES)
def test_private_compiler(tmp_path, mode):
    trials.build(tmp_path, "small", mode)
    text = (tmp_path / "uc80" / "main.py").read_text()
    compile(text, "main.py", "exec")
    assert "--byte-extract" in text
    with pytest.raises(ValueError):
        trials.restore.install(retention.SOURCE, ("byte-extract",), mode)


def test_install_old_loop_trials_together(tmp_path):
    retention.variant(tmp_path, None)
    package = tmp_path / "uc80"
    trials.restore.install(package, ("induction", "rows", "stride", "mask", "cursor", "countdown"), "speed")
    text = (package / "licm.py").read_text()
    assert "may_jump" in text.split("class _Fn(")[0]
    assert "study_cursor.run" in text
    compile(text, "licm.py", "exec")
