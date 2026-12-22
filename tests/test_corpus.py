"""Offline coverage and provenance checks for the expanded CP/M inventory."""
import csv
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import corpus
    import corpus_report
    from retention import MODES
finally:
    sys.path.pop(0)


@pytest.fixture(scope="module")
def baseline():
    return corpus.load(corpus.SAVED, {"on": MODES})


def test_inventory_and_report(baseline):
    refs = json.loads(corpus.GOLDEN.read_text())
    assert Counter(n.partition("-")[0] for n in refs) == {
        "algo": 136, "dsp": 82, "ray": 63, "ex": 52, "lib": 29,
    }
    assert len(baseline) == 1002
    for mode in MODES:
        rows = [r for (_, m, n), r in baseline.items() if m == mode and n != "exp"]
        assert len(rows) == 500
        assert len({r["binary"] for r in rows}) == len({r["source"] for r in rows}) == 500
        assert all(r["status"] == "PASS" for r in rows)
        assert baseline["on", mode, "exp"]["status"] == "WRONG"
    assert corpus_report.render(baseline) == corpus_report.OUTPUT.read_text()


def test_unix_baseline_still_matches_survey(baseline):
    with gzip.open(BENCH / "results/optimization_survey.csv.gz", "rt") as f:
        old = {("on", r["mode"], r["name"]): r for r in csv.DictReader(f)
               if r["compiler"] == "policy-on" and r["name"] not in corpus.report.SUPPLEMENTS}
    assert len(old) == 278
    assert {k: baseline[k] for k in old} == old


def test_measuring_all_inputs_is_mandatory(baseline):
    rows = list(baseline.values())
    for broken in (rows[1:], rows + [rows[0]], [dict(rows[0], source=""), *rows[1:]],
                   [dict(rows[0], status="TIMEOUT", cycles=""), *rows[1:]],
                   [dict(rows[0], image="65536"), *rows[1:]],
                   [dict(r, output="") if r["name"] == "exp" else r for r in rows]):
        with pytest.raises(ValueError):
            corpus.read(broken, {"on": MODES}, original=True)


def test_assertions_cannot_embed_control_or_checkout_paths(monkeypatch, tmp_path):
    def record(self, sources, defines, includes, work, mode):
        return sources

    monkeypatch.setattr(corpus.early.LocalUc80, "build", record)
    for key in ("on", "scan-loops"):
        folder = tmp_path / key
        names = corpus.Compiler(key).build([folder / "unix.c"], [], [], folder, "speed")
        assert names == [Path("unix.c")]


def test_optional_crc_controls_share_the_same_enabled_build(monkeypatch):
    monkeypatch.delenv("UC80_BENCH_FLAGS", raising=False)
    for mode in MODES:
        preset = ["--opt-code-" + mode]
        assert corpus.Compiler("on")._flags(mode) == preset
        assert corpus.Compiler("on", crc_tables=True)._flags(mode) == [*preset, "--crc-tables"]
        for name in ("crc-tables", "loop-ir", "loop-ir-regs"):
            assert corpus.Compiler(name, crc_tables=True)._flags(mode) == [
                *preset, "--crc-tables", "--no-" + name]
            monkeypatch.setattr(sys, "argv", ["corpus.py", "--check", "--disable", name])
            with pytest.raises(SystemExit) as exc:
                corpus.main()
            assert exc.value.code == 2


def test_multiple_controls_are_independent(monkeypatch, capsys):
    controls = ["dead-slot-loads", "loop-ir-regs"]
    monkeypatch.delenv("UC80_BENCH_FLAGS", raising=False)
    for name in controls:
        for mode in MODES:
            assert corpus.Compiler(name)._flags(mode) == ["--opt-code-" + mode, "--no-" + name]

    def load(path, expected):
        assert expected == dict.fromkeys(["on", *controls], MODES)
        return {(name, mode, "abs"): dict(status="PASS", cycles="100", image="10", bss="2", binary="same")
                for name in expected for mode in MODES}

    monkeypatch.setattr(corpus, "load", load)
    args = ["corpus.py", "--saved", "--disable", controls[0], "--disable", controls[1]]
    monkeypatch.setattr(sys, "argv", args)
    corpus.main()
    text = capsys.readouterr().out
    for name in controls:
        for mode in MODES:
            assert f"| {name} | {mode} | 1 |" in text
    monkeypatch.setattr(sys, "argv", [*args, "--disable", controls[0]])
    with pytest.raises(SystemExit) as exc:
        corpus.main()
    assert exc.value.code == 2
