"""Regression cases and complete result checks for the cumulative experiment."""
from pathlib import Path
import shutil
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import corpus
    import corpus_trials
    import cumulative_trial as study
    import early
    import joint_trial
    import retention
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("name", study.BUNDLES)
def test_combined_installation(tmp_path, name):
    with pytest.raises(ValueError, match="fresh compiler"):
        study.install(retention.SOURCE, name)
    retention.variant(tmp_path, None, historical=True)
    package = tmp_path / "uc80"
    study.install(package, name)
    assert not (package / "trial.py").exists()
    for file in package.glob("*.py"):
        original = retention.SOURCE / file.name
        if not original.exists() or file.read_bytes() != original.read_bytes():
            compile(file.read_text(), str(file), "exec")


# These must stay correct if either discarded path analysis is revisited.
CASES = {
    "sequencing": "int x = 1; if ((x = 0) || x) putchar('A'); else putchar('B');",
    "copy": """
        struct P { int a, b; };
        struct P s, t;
        s.a = 1; s.b = 2; t.a = 3; t.b = 4;
        s = t;
        if (s.a == 1) putchar('A'); else putchar('B');
    """,
    "conversion": """
        struct P { unsigned char x; };
        struct P s;
        s.x = 257u;
        if (s.x == 1) putchar('B'); else putchar('A');
    """,
}


@pytest.mark.skipif(not (early.ticks_path().is_file() and
                        all(shutil.which(t) for t in ("cc", "uc80", "um80", "ul80"))),
                    reason="needs cc, uc80, um80, ul80 and z88dk-ticks")
@pytest.mark.parametrize("case", CASES)
def test_size_without_path_rewrites(tmp_path, monkeypatch, case):
    src = tmp_path / "unix.c"
    src.write_text("#include <stdio.h>\nint main(void) {\n" + CASES[case]
                   + "\nputchar(10); return 0; }\n")
    expected = early.host(src)
    assert expected == "B\n"
    monkeypatch.delenv("UC80_BENCH_FLAGS", raising=False)
    for name in ("on", "index", "index-plus"):
        work = tmp_path / name
        work.mkdir()
        retention.variant(work, None, historical=True)
        if name != "on":
            study.install(work / "uc80", name)
        monkeypatch.setenv("PYTHONPATH", str(work))
        build = early.LocalUc80().build([src], [], [], work, "size")
        assert build.ok, build.log
        output, cycles = early.run_ticks(build.com, timeout=30)
        assert cycles and output.replace("\r", "") == expected


def test_saved_combinations():
    rows = corpus.load(study.SAVED, study.CONTROLS)
    previous = corpus.load(joint_trial.SAVED, joint_trial.CONTROLS)
    for (key, mode, name), row in rows.items():
        if key == "on":
            assert row == dict(previous["joint-ir", mode, name], compiler="policy-on")
    for key, modes in study.BUNDLES.items():
        for mode in modes:
            pair = corpus_trials.pairs(rows, key, mode)
            result = corpus.report.evaluate(pair, key, mode)
            assert not result.problems and result.excluded == ["exp"]
            assert len(result.pairs) == 500
            for name, (enabled, control) in result.pairs.items():
                field = corpus.report.METRIC[mode]
                assert enabled == int(rows[key, mode, name][field])
                assert control == int(rows["on", mode, name][field])
    assert study.render(rows) == study.REPORT.read_text()
