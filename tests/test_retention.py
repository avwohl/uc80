"""Offline checks for optimization controls, complete pairs and inclusive cutoffs."""

import csv
import gzip
import os
import sys
from pathlib import Path

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import check_presets as presets
    import optimization_survey as survey
    import retention as run
    import retention_report as report
finally:
    sys.path.pop(0)


def test_general_boundary_uses_exact_products_and_keeps_ties_and_losses():
    # One loss and one win multiply to 0.99 squared. An extra tie drops
    # the geometric mean reduction below 1%.
    pairs = [(121, 100), (81, 100)]
    assert report.general_pass(pairs)
    assert not report.general_pass([*pairs, (1, 1)])
    assert not report.general_pass([(990001, 1000000)])
    assert report.general_pass([(99, 100)])
    assert not report.general_pass([])


def test_optimization_survey_reproduces_baseline_and_published_tables():
    with gzip.open(survey.SAVED, "rt", newline="") as f:
        rows = report.read_rows(csv.DictReader(f), survey.INVENTORY, supplements=True)
    assert len(rows) == 1872
    baseline = report.load(run.PASS_CONTROLS, saved=True)
    assert {k: v for k, v in rows.items() if k[0] == "on"} == {
        k: v for k, v in baseline.items() if k[0] == "on"}
    text = (BENCH.parent / "docs/early_unix/optimization_survey.md").read_text()
    assert survey.summarize(rows) in text
    with survey.PROFILE.open(newline="") as f:
        profiles = list(csv.DictReader(f))
    assert len(profiles) == 138
    assert survey.traffic(rows, profiles) in text
    with pytest.raises(ValueError, match="missing profiles"):
        survey.traffic(rows, profiles[1:])
    with pytest.raises(ValueError, match="duplicate profile"):
        survey.traffic(rows, profiles + profiles[:1])
    profiles[0]["binary"] = "0" * 64
    with pytest.raises(ValueError, match="invalid profile"):
        survey.traffic(rows, profiles)


def test_specialized_threshold_counts_distinct_reviewed_programs(monkeypatch):
    pairs = {"a": (95, 100), "b": (95001, 100000), "modbus": (92, 100)}
    control = ("crc-counted", "speed")
    result = report.Result(*control, pairs, [], [], [])
    assert len(result.unix) == 2  # independent supplement stays out of the Unix mean
    assert result.qualifying == {"a", "modbus"}
    assert result.decision == "Below"
    pairs["b"] = (95, 100)
    assert result.decision == "Review"
    monkeypatch.setitem(report.INDEPENDENT, control, ["a", "b", "a"])
    assert result.decision == "Review"
    monkeypatch.setitem(report.INDEPENDENT, control, ["a", "b", "modbus"])
    assert result.decision == "Meets"
    result.problems.append("timeout")
    assert result.decision == "Invalid"


def test_control_edits_are_unique_and_compile():
    assert len(run.LIVE_CONTROLS) == len(set(run.LIVE_CONTROLS))
    for name in run.LIVE_CONTROLS:
        c = run.LIVE_SPECS[name]
        assert c.category in ("general", "specialized")
        assert set(c.modes) <= set(run.MODES)
        text = (run.SOURCE / (c.module + ".py")).read_text()
        off = c.edit(text)
        assert off != text
        compile(off, name, "exec")
        with pytest.raises(ValueError):
            c.edit(text + text)


def test_crc_controls_only_appear_in_historical_preset_reviews():
    for name in ("loop-ir", "loop-ir-regs"):
        assert name in run.PREVIOUS_CONTROLS
        assert name not in run.LIVE_CONTROLS
        assert name not in run.LIVE_SPECS


def test_variants_do_not_modify_the_compiler(tmp_path):
    c = run.LIVE_SPECS["byte-transfer"]
    source = run.SOURCE / "main.py"
    before = source.read_bytes()
    run.variant(tmp_path, c)
    assert (tmp_path / "uc80/main.py").read_text() == c.edit(before.decode())
    assert (tmp_path / "uc80/lib").resolve() == (run.SOURCE / "lib").resolve()
    assert source.read_bytes() == before


@pytest.mark.parametrize("original", ["elsewhere", None])
def test_isolated_build_restores_path_even_on_wrong_compiler(monkeypatch, original):
    if original is not None:
        monkeypatch.setenv("PYTHONPATH", original)
    else:
        monkeypatch.delenv("PYTHONPATH", raising=False)
    monkeypatch.setattr(run.subprocess, "check_output", lambda *a, **kw: "/other/uc80/lib")
    with pytest.raises(RuntimeError, match="wrong package"):
        with run.isolated(None):
            pytest.fail("accepted wrong compiler")
    assert os.environ.get("PYTHONPATH") == original


def test_fresh_audit_rejects_stale_or_partial_builds(tmp_path, monkeypatch):
    monkeypatch.setattr(report, "WORK", tmp_path)
    baseline = tmp_path / "on.csv"
    baseline.touch()
    monkeypatch.setattr(report, "latest_compiler_change", lambda: baseline.stat().st_mtime_ns + 1)
    with pytest.raises(ValueError, match="stale"):
        report.load([])
    baseline.with_suffix(".tmp").touch()
    with pytest.raises(ValueError, match="unfinished"):
        report.load([])


def row():
    return dict(compiler="policy-on", name="input", mode="speed", source="src",
                kind="command", output="out", binary="a"*64, status="PASS",
                image="128", bss="30", cycles="1000")


@pytest.mark.parametrize("change", [
    {"source": "other"}, {"kind": "other"}, {"compiler": "uc80"},
    {"output": "wrong"}, {"binary": ""}, {"mode": "size"}, {"bss": "60000"},
    {"cycles": "0"}, {"status": "WRONG"},
])
def test_inexact_or_missing_pairs_are_rejected(monkeypatch, change):
    monkeypatch.setattr(report, "references", lambda: {"input": ("command", "src", "out")})
    modes = {"on": ("speed",)}
    assert len(report.read_rows([row()], modes)) == 1
    for records in ([], [row(), row()], [dict(row(), **change)]):
        with pytest.raises(ValueError):
            report.read_rows(records, modes)


def test_identical_binary_cannot_have_different_counts():
    cases = {("on", "speed", "input"): row(),
             ("fast-fadd", "speed", "input"): dict(row(), cycles="1001")}
    with pytest.raises(ValueError, match="identical binary"):
        report.evaluate(cases, "fast-fadd", "speed")


def test_known_difference_is_not_a_win_and_cannot_mask_a_regression():
    known = run.checksum(run.early.KNOWN / "exp.txt")
    bad = dict(row(), name="exp", status="WRONG", cycles="", output=known)
    cases = {("on", "speed", "input"): row(),
             ("fast-fadd", "speed", "input"): dict(row(), binary="b"*64, cycles="1100"),
             ("on", "speed", "exp"): bad,
             ("fast-fadd", "speed", "exp"): bad}
    result = report.evaluate(cases, "fast-fadd", "speed")
    assert result.excluded == ["exp"] and len(result.pairs) == 1
    assert result.decision == "Meets"
    for other in (row(), dict(bad, status="BUILD"), dict(bad, output="unexpected")):
        cases["fast-fadd", "speed", "exp"] = other
        assert report.evaluate(cases, "fast-fadd", "speed").decision == "Invalid"


def test_check_exit_status(monkeypatch):
    monkeypatch.setattr(report, "load", lambda *args: {})
    monkeypatch.setattr(sys, "argv", ["retention_report.py", "--check", "fast-fadd"])
    result = report.Result("fast-fadd", "speed", {"input": (100, 100)}, [], [], [])
    monkeypatch.setattr(report, "results", lambda *args: [result])
    assert report.main() == 1
    result.pairs["input"] = (99, 100)
    assert report.main() == 0


def test_retired_controls_are_only_for_recorded_studies(monkeypatch):
    assert presets.CONTROLS["known-args"] == run.MODES
    assert presets.CONTROLS["invariant-load"] == ("speed",)
    assert {"loop-eval", "resident-loops", "fast-pairs"} <= presets.CONTROLS.keys()
    assert presets.CONTROLS["literal-output"] == run.MODES
    assert not {"early-return", "byte-copy", "reader-copy"} & presets.CONTROLS.keys()
    for module in (run, report):
        monkeypatch.setattr(sys, "argv", [module.__file__, "early-return"])
        with pytest.raises(SystemExit) as exc:
            module.main()
        assert exc.value.code == 2


def test_audited_presets_meet_policy_on_the_complete_inventory(capsys):
    with gzip.open(presets.SAVED, "rt", newline="") as f:
        rows = presets.read(csv.DictReader(f), run.SPEED_CONTROLS)
    assert presets.check(rows, run.SPEED_CONTROLS) == 0
    assert capsys.readouterr().out.strip() in (BENCH.parent / "docs/speed_review.md").read_text()
    for result in report.results(rows, run.SPEED_CONTROLS):
        assert result.excluded == ["exp"]
        assert len(result.unix) == len(presets.corpus.references()) - 1
        assert set(result.pairs) >= report.SUPPLEMENTS
        assert result.accepted
        if result.decision == "Published":
            assert result.publication and not report.general_pass(result.unix)


def test_slot_controls_keep_applications_out_of_the_corpus_means():
    names = ("dead-slot-loads", "loop-ir-regs")
    controls = dict.fromkeys(("on", *names), run.MODES)
    rows = presets.corpus.load(BENCH / "results/slot_controls.csv.gz", controls)
    with gzip.open(BENCH / "results/slot_applications.csv.gz", "rt", newline="") as f:
        apps = report.read_rows(csv.DictReader(f), controls, supplements=True,
                                inventory={"modbus": report.references()["modbus"]})
    assert all(row["status"] == "PASS" for row in apps.values())
    assert presets.check(rows | apps, names) == 0
    for result in report.results(rows | apps, names):
        assert len(result.unix) == 1000
        assert result.excluded == ["exp"]
        if result.control == "dead-slot-loads":
            assert result.publication
        else:
            assert result.independent == {"ir-sensor", "ir-flight", "modbus"}
    for mode in run.MODES:
        assert not report.evaluate(rows, "loop-ir-regs", mode).changed


def test_publication_is_separate_from_the_threshold_and_never_excuses_errors(monkeypatch, capsys):
    monkeypatch.setattr(run, "LIVE_CONTROLS", ("invariant-load", "fast-fadd"))
    rows = {}
    for name, cost in (("on", 1000), ("invariant-load", 1005), ("fast-fadd", 1020)):
        rows[name, "speed", "input"] = dict(row(), cycles=str(cost), binary=name[0] * 64)
    assert presets.check(rows) == 0
    text = capsys.readouterr().out
    assert "0 of 1 comparisons reached 1%" in text
    ordinary, published = text.split("#### Published general methods")
    assert "invariant-load" not in ordinary and "fast-fadd" in ordinary
    assert "invariant-load" in published and "No" in published
    rows["fast-fadd", "speed", "input"]["cycles"] = "1005"
    assert presets.check(rows) == 0
    rows["fast-fadd", "speed", "input"]["cycles"] = "1000"
    assert presets.check(rows) == 1
    rows["invariant-load", "speed", "input"]["status"] = "WRONG"
    with pytest.raises(ValueError, match="WRONG"):
        presets.check(rows)


def test_preset_gate_uses_the_right_metric_and_excludes_supplements(monkeypatch):
    monkeypatch.setattr(run, "LIVE_CONTROLS", ("call-eval",))
    rows = {}
    for mode in run.MODES:
        for name in ("input", "modbus"):
            common = dict(row(), name=name, mode=mode, cycles="100", image="100")
            rows["call-eval", mode, name] = dict(common, binary="b"*64)
            # The supplement's large win must never rescue the size preset.
            rows["on", mode, name] = dict(common, cycles="99",
                                          image="1" if name == "modbus" else "100")
    assert presets.check(rows) == 1
    rows["on", "size", "input"]["image"] = "99"
    assert presets.check(rows) == 0
    rows["on", "speed", "input"]["cycles"] = "100"
    assert presets.check(rows) == 1
    rows["on", "speed", "modbus"]["status"] = "TIMEOUT"
    with pytest.raises(ValueError, match="TIMEOUT"):
        presets.check(rows)


def test_recorded_results_match_release_and_markdown():
    rows = report.load(run.RELEASE_CONTROLS, saved=True)
    checks = report.results(rows, run.RELEASE_CONTROLS)
    assert report.render(rows, checks) == report.REPORT.read_text()
    # The enabled compiler must reproduce each public 0.10.4 measurement,
    # including the recorded failures. Individual controls may fall short.
    with (BENCH / "results/early_unix.csv").open(newline="") as f:
        expected = {(r["mode"], r["name"]): r for r in csv.DictReader(f)
                    if r["compiler"] == "uc80"}
    actual = {(m, n): r for (c, m, n), r in rows.items() if c == "on" and n != "modbus"}
    assert expected.keys() == actual.keys()
    for key, row in actual.items():
        for field in run.early.FIELDS:
            if field != "compiler":
                assert row[field] == expected[key][field], (key, field)


def test_loop_ir_snapshot_counts_only_reviewed_independent_examples():
    rows = report.load(["loop-ir"], saved=True)
    result, = report.results(rows, ["loop-ir"])
    assert len(result.unix) == 138 and result.excluded == ["exp"]
    assert all(a == b for a, b in result.unix)
    assert result.qualifying == {"ir-sensor", "ir-flight", "ir-report", "ir-boot"}
    assert result.decision == "Meets"
    # A second implementation of the same CRC16 does not replace CRC8.
    result.pairs.pop("ir-sensor")
    assert result.decision == "Review"


def test_recorded_loop_variants_match_the_isolated_controls():
    module = run.check_loop_ir
    with (BENCH / "results/loop_ir_variants.csv").open(newline="") as f:
        variants = list(csv.DictReader(f))
    rows = report.load(["loop-ir"], saved=True)
    seen = set()
    for r in variants:
        key = r["compiler"], r["mode"], r["name"]
        assert key not in seen and r["status"] == "PASS"
        seen.add(key)
        name = "modbus" if r["name"] == "ir-original" else r["name"]
        control = "on" if r["compiler"] == "loop-on" else "loop-ir"
        if name in report.SUPPLEMENTS and (control == "on" or r["mode"] == "speed"):
            paired = rows[control, r["mode"], name]
            for field in ("source", "cycles", "image", "bss", "binary"):
                assert r[field] == paired[field], (key, field)
    names = {*("ir-" + n for n in module.REFERENCES),
             "ir-original", "ir-reverse", "ir-increment", "ir-unequal",
             "ir-temporary", "ir-explicit", "ir-conditional", "ir-descending", "ir-while"}
    assert seen == {(c, m, n) for c in ("loop-on", "loop-off") for m in run.MODES for n in names}
    module.check(variants)
    next(r for r in variants if r["name"] == "ir-reverse" and r["mode"] == "speed"
         and r["compiler"] == "loop-on")["binary"] = "0" * 64
    with pytest.raises(ValueError, match="spelling"):
        module.check(variants)


def test_peer_controls_match_the_recorded_methods_and_results():
    rows = report.load(run.PEER_CONTROLS, saved=True)
    checks = report.results(rows, run.PEER_CONTROLS)
    assert len(rows) == 864 and len(checks) == 4
    assert all(r.decision == "Meets" and r.excluded == ["exp"] for r in checks)
    assert report.render(rows, checks) == report.PEER_REPORT.read_text()
    evaluation, transfers, printf_speed, printf_size = checks
    assert [c[2] for c in evaluation.changed] == ["rand"]
    assert transfers.qualifying == {"bzero", "colcrt", "memcpy", "memset", "s_cat"}
    # A second copy of a closely related libc driver cannot replace the screen filter.
    transfers.pairs.pop("colcrt")
    assert transfers.decision == "Review"
    assert len(printf_size.changed) == len(printf_speed.changed) == 78
    assert all(len(r.unix) == 138 for r in (evaluation, printf_speed, printf_size))


def test_six_compiler_followup_matches_the_recorded_decisions():
    rows = report.load(run.PASS_CONTROLS, saved=True)
    checks = report.results(rows, run.PASS_CONTROLS, run.PASS_CONTROLS)
    assert len(rows) == 864 and len(checks) == 4
    assert all(r.decision == "Meets" and r.excluded == ["exp"]
               and len(r.unix) == 138 for r in checks)
    assert report.render(rows, checks) == report.PASS_REPORT.read_text()
    assert report.load(["native-math"], saved=True) == {
        k: row for k, row in rows.items() if k[0] in {"on", "native-math"}}


def test_rejected_trials_compare_every_program_with_the_unchanged_compiler():
    inventory = {k: run.MODES for k in ("baseline", "dead", "bounds", "byte-reuse")}
    inventory.update(dict.fromkeys(("console", "invariant", "range", "across"), ("speed",)))
    with gzip.open(BENCH / "results/peer_trials.csv.gz", "rt", newline="") as f:
        rows = report.read_rows(csv.DictReader(f), inventory, supplements=True)
    original = report.early_report.read_rows([BENCH / "results/early_current.csv"], history=False)
    for (control, mode, name), row in rows.items():
        if control == "baseline" and name not in report.SUPPLEMENTS:
            peer_run = original[name, "uc80", mode]
            for field in ("source", "status", "image", "bss", "cycles"):
                assert row[field] == peer_run[field]
    for trial, modes in inventory.items():
        if trial == "baseline":
            continue
        # These are separate prototypes, each compared to the same baseline.
        paired = {("on" if c == trial else c, m, n): row for (c, m, n), row in rows.items()
                  if c in (trial, "baseline") and m in modes}
        for mode in modes:
            result = report.evaluate(paired, "baseline", mode)
            assert not result.problems and result.excluded == ["exp"] and len(result.unix) == 138
            if trial in ("dead", "bounds", "across"):
                assert not report.general_pass(result.unix)
            elif trial == "byte-reuse" and mode == "speed":
                # All 23 use the same take() implementation in early_unix/streams.py.
                assert result.qualifying == set(
                    "fgets gets rdwr wc rev sum tr cat comm cmp look split head expand fold "
                    "colrm unexpand what soelim uuencode uudecode fortune sort-lines".split())
            else:
                assert len(result.qualifying) < 3


def test_recorded_seed_probe_keeps_volatile_input_dynamic():
    paired = report.load(["loop-eval"], saved=True)
    with (BENCH / "results/loop_eval.csv").open(newline="") as f:
        records = list(csv.DictReader(f))
    by_label = {r["compiler"]: r for r in records}
    assert len(records) == len(by_label) == 8
    assert all(r["status"] == "PASS" for r in records)
    for side, control in (("on", "on"), ("off", "loop-eval")):
        fixed = by_label["eval-fixed-" + side]
        for field in ("source", "cycles", "image", "bss", "binary"):
            assert fixed[field] == paired[control, "speed", "rand"][field]
    dynamic = by_label["eval-volatile-on"]
    assert dynamic["source"] != by_label["eval-fixed-on"]["source"]
    for field in ("source", "cycles", "image", "bss", "binary"):
        assert dynamic[field] == by_label["eval-volatile-off"][field]


def test_program_reach_matters_only_for_a_large_benchmark_advantage():
    policy = presets.policy
    scored = [(95, 100)] + [(100, 100)] * 12
    cases = {str(i): (999 if i < 9 else 1000, 1000) for i in range(1000)}
    result = report.Result("fast-div16", "speed", cases, [], [], [])
    assert policy.decision(result) == "Need Z80"
    assert policy.decision(result, scored) == "Below reach"
    assert policy.decision(result, [(99, 100)] * 13) == "Below reach"
    assert policy.decision(result, [(96, 100), *scored[1:]]) == "Meets"
    with pytest.raises(ValueError, match="incomplete"):
        policy.decision(result, scored[:-1])
    cases["9"] = (999, 1000)
    assert policy.decision(result, scored) == "Meets"
    cases["10"] = (1100, 1000)
    assert policy.decision(result, scored) == "No gain"
    result.publication = "reference"
    assert policy.decision(result, scored) == "Published"
    result.problems.append("wrong output")
    assert policy.decision(result, scored) == "Invalid"


def test_exact_positive_mean_and_reviewed_application_exception():
    policy = presets.policy
    cases = {"one": (1, 2), "two": (2, 1)}
    result = report.Result("loop-ir-regs", "speed", cases, [], [], [])
    assert policy.decision(result) == "No gain"
    cases["two"] = (2 * 10**18 - 1, 10**18)
    assert policy.decision(result) == "Meets"
    cases["two"] = (2, 1)
    for app in ("ir-sensor", "ir-flight", "modbus"):
        cases[app] = (95, 100)
    assert policy.decision(result) == "Need Z80"
    assert policy.decision(result, [(100, 100)] * 13) == "Applications"
    scored = [(95, 100)] + [(100, 100)] * 12
    assert policy.decision(result, scored) == "Opt-in"
    assert "Opt-in" not in policy.ACCEPTED
    cases.update({str(i): (100, 100) for i in range(998)})
    cases["two"] = (1999, 1000)
    assert policy.decision(result, scored) == "Opt-in"
    cases.update({str(i): (99, 100) for i in range(9)})
    assert policy.decision(result, scored) == "Meets"


def test_preset_archives_must_match(tmp_path, monkeypatch):
    policy = presets.policy
    monkeypatch.setattr(presets, "CONTROLS", {"on": ("speed",)})
    records = [dict(trial="on", mode="speed", program=name, status="ok", cycles=12, image=8,
                    tier="core" if name in policy.CORE else "extended", adjusted=5)
               for name in policy.CORE + policy.EXTRA]
    path = tmp_path / "programs.csv.gz"
    path.write_bytes(b"first")
    presets.save_scores(path, records)
    assert len(presets.load_scores(path)) == 17
    path.write_bytes(b"second")
    with pytest.raises(ValueError, match="different program archive"):
        presets.load_scores(path)
