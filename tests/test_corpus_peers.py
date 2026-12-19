"""Offline checks for the complete CP/M peer comparison."""
from pathlib import Path
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import corpus
    import corpus_peers as peers
    import corpus_trials
finally:
    sys.path.pop(0)


def test_only_correct_peers_can_win_or_tie():
    rows = {}
    for compiler, cycles, image in (("uc80", 10, 17), ("sdcc", 10, 18), ("llvm-z80", 11, 15)):
        for mode in peers.METRIC:
            rows[compiler, mode, "example"] = dict(status="PASS", cycles=cycles, image=image)
    choices = ("sdcc", "llvm-z80")

    def result(mode):
        return peers.score(rows, mode, "example", choices)

    assert result("speed") == ("Tie", 10, 10, ["SDCC"])
    assert result("size") == ("Loss", 17, 15, ["LLVM-Z80"])
    rows["llvm-z80", "size", "example"]["status"] = "WRONG"
    assert result("size") == ("Win", 17, 18, ["SDCC"])
    rows["sdcc", "size", "example"]["status"] = "BUILD"
    assert result("size") == ("No peer", 17, None, [])
    rows["uc80", "speed", "example"]["status"] = "WRONG"
    assert result("speed")[0] == "uc80 failed"


def test_best_peer_ties_count_once():
    rows = {(c, "speed", "program"): {"status": "PASS", "cycles": "600"}
            for c in peers.TOOLS}
    assert peers.counts(rows, "speed", ["program"]) == [0, 1, 0, 0, 0]
    rows["sdcc", "speed", "program"]["cycles"] = "599"
    assert peers.counts(rows, "speed", ["program"]) == [0, 0, 1, 0, 0]
    rows["sdcc", "speed", "program"]["status"] = "TIMEOUT"
    rows["uc80", "speed", "program"]["cycles"] = "599"
    assert peers.counts(rows, "speed", ["program"]) == [1, 0, 0, 0, 0]


def test_largest_relative_loss_per_preset():
    rows = {}
    for mode in peers.METRIC:
        for name, cycles, image in (("large", 1100, 300), ("small", 120, 250)):
            for tool in peers.TOOLS:
                own = tool == "uc80"
                rows[tool, mode, name] = dict(status="PASS",
                                              cycles=cycles if own else cycles - 100,
                                              image=image if own else 200)
    rows["uc80", "size", "small"]["status"] = "WRONG"
    rows["sdcc", "speed", "large"].update(status="WRONG", cycles=1)
    report = peers.gaps(rows, 1)
    assert "83.33%" in report and "33.33%" in report
    assert "9.09%" not in report and "20.00%" not in report


def test_full_comparison_matches_current_presets_and_original_peers():
    rows = peers.load(full=True)
    baseline = corpus.load(corpus.CURRENT, {"on": corpus.retention.MODES})
    assert len(rows) == len(baseline) * len(peers.TOOLS)
    for (_, mode, name), row in baseline.items():
        assert rows["uc80", mode, name] == dict(row, compiler="uc80")
    old = peers.load()
    assert all(rows[key] == row for key, row in old.items() if key[0] != "uc80")
    with pytest.raises(ValueError, match="missing"):
        peers.validate(old.values(), full=True)
    report = (BENCH.parent / "docs/speed_review.md").read_text()
    assert peers.summary(rows) in report
    assert peers.gaps(rows, 10) in report


def test_archive_matches_compiler_and_published_results():
    rows = peers.load()
    assert len(rows) == 501 * 6 * 2
    production = corpus.load(corpus_trials.SAVED, corpus_trials.CONTROLS)
    for (cc, mode, name), row in rows.items():
        if cc == "uc80":
            assert row == dict(production["on", mode, name], compiler=cc)
    assert peers.render(rows) == peers.REPORT.read_text()


def test_archive_rejects_changed_input_wrong_answer_and_missing_rows():
    records = list(peers.load().values())
    valid = next(r for r in records if r["compiler"] != "uc80" and r["status"] == "PASS")
    for broken in (records[1:], [*records, valid],
                   [dict(valid, output="") if r is valid else r for r in records],
                   [dict(valid, source="") if r is valid else r for r in records]):
        with pytest.raises(ValueError):
            peers.validate(broken)
