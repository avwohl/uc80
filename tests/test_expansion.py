"""The second 500 must stay frozen across all arms, including stdin."""

import csv
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import check_presets
    import corpus
    import expansion
    from expansion import lc, rc, uri
finally:
    sys.path.pop(0)


def test_second_cohort_matches_reviewed_selection():
    assert sha256(expansion.GOLDEN.read_bytes()).hexdigest() == (
        "8437e942bee5dbd09efee76101ccbc2289694da56d924a3763028acfbefd3932"
    )
    refs = expansion.references()
    counts = Counter(n.partition("-")[0] for n in refs)
    assert counts == {
        "lc": 138,
        "rc": 134,
        "uri": 75,
        "tulip": 60,
        "gsl": 33,
        "alg": 26,
        "calg": 13,
        "fix": 13,
        "regex": 1,
        "vec": 1,
        "ht": 1,
        "npf": 1,
        "tcl": 1,
        "jsmn": 1,
        "inih": 1,
        "heatshrink": 1,
    }
    with (BENCH / "results/expansion_screen.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    assert len({row["name"] for row in rows}) == len(rows) == 746
    admitted = {row["name"]: row for row in rows if row["decision"] == "admit"}
    assert admitted.keys() == refs.keys()
    for name, ref in refs.items():
        row = admitted[name]
        assert row["native"] == "OK" and row["speed"] == row["size"] == "PASS"
        assert row["path"] == ref["path"]
        if not name.startswith("uri-"):
            assert row["source_sha256"] == ref["sha256"]
    old = json.loads(corpus.GOLDEN.read_text())
    assert not {f"algo-{number}" for number in lc.CALLS}.intersection(old)
    assert len({p.split("/")[1] for p, _, _ in rc.TASKS}) == counts["rc"]
    assert set(expansion.ARCHIVES) == counts.keys()
    assert all(r["output"].strip() for r in refs.values())


def test_runtime_input_has_identity_separate_from_expected_output():
    path = "1010/main.c"
    source = "int main(void){return 0;}"
    assert list(uri.cases({path: source})) == [("1010", path, source)]
    case = corpus.Case("uri-1010", "uri", path, "")
    assert corpus.early.input_digest(case, source) == corpus.early.digest(source)
    case.stdin = uri.INPUTS[1010] + "\n"
    first = corpus.early.input_digest(case, source)
    assert first == corpus.early.digest(source + "\0" + case.stdin)
    case.stdin += "1\n"
    assert first != corpus.early.input_digest(case, source)


def test_no_truncated_new_study_can_be_validated_as_old(tmp_path):
    archive = tmp_path / corpus.SAVED.name
    archive.write_bytes(corpus.SAVED.read_bytes())
    with pytest.raises(ValueError, match="missing 1000 results"):
        corpus.load(archive, {"on": corpus.retention.MODES})


def test_pooled_threshold_includes_ties_in_the_new_group():
    added = next(iter(expansion.references()))
    rows = {}
    for name, cycles in (("abs", 99), (added, 100), ("modbus", 1)):
        for tag in ("on", "small-printf"):
            rows[tag, "speed", name] = {
                "status": "PASS",
                "binary": tag,
                "cycles": str(cycles if tag == "on" else 100),
                "image": "9",
            }
    groups = dict(corpus.cohorts(rows))
    assert set(groups) == {"Combined", "Original", "Added"}
    assert not any(k[2] == "modbus" for k in groups["Combined"])
    assert corpus.compare(groups["Original"], "small-printf", "speed")[7] == "Yes"
    assert corpus.compare(groups["Added"], "small-printf", "speed")[7] == "No"
    assert corpus.compare(groups["Combined"], "small-printf", "speed")[7] == "No"


def test_saved_1000_have_distinct_programs_and_match_every_enabled_build():
    import gzip

    baseline = corpus.load(corpus.CURRENT, {"on": corpus.retention.MODES})
    with gzip.open(check_presets.SAVED, "rt", newline="") as f:
        audit = check_presets.read(csv.DictReader(f), corpus.retention.SPEED_CONTROLS)
    assert len(baseline) == 2002
    assert all(audit[key] == row for key, row in baseline.items())
    for mode in corpus.retention.MODES:
        for (label, group), count in zip(corpus.cohorts(baseline), (1000, 500, 500), strict=True):
            rows = [r for (_, m, n), r in group.items() if m == mode and r["status"] == "PASS"]
            assert len({r["source"] for r in rows}) == len(rows) == count, label
            assert len({r["binary"] for r in rows}) == count, label
        assert baseline["on", mode, "exp"]["status"] == "WRONG"


def test_invariant_array_trial_does_not_qualify():
    rows = corpus.load(BENCH / "results/invariant_trial.csv.gz",
                       {"on": ("speed",), "array": ("speed",)})
    result = corpus.report.evaluate(rows, "array", "speed")
    assert not result.problems and result.excluded == ["exp"]
    assert len(result.unix) == 1000 and not corpus.report.general_pass(result.unix)
    assert {r[2] for r in result.changed} == {"rc-law-of-cosines-triples"}
    assert result.pairs["rc-law-of-cosines-triples"] == (1322170, 3251170)


def test_first_preset_review_keeps_its_original_denominator():
    """Keep the published 500-program evidence checkable after defaults change."""
    import gzip

    report = corpus.report
    inventory = corpus.original_references()
    inventory["modbus"] = report.references()["modbus"]
    modes = corpus.retention.MODES
    controls = {
        "on": modes,
        "outline-blocks": ("size",),
        "compact-fmul": ("size",),
        "fast-fadd": ("speed",),
        "fast-fdiv": ("speed",),
        "int-to-float": ("speed",),
        "fast-fmul": ("speed",),
        "native-math": ("speed",),
        "small-printf": modes,
        "call-eval": modes,
        "literal-output": modes,
        "byte-extract": modes,
        "byte-transfer": ("speed",),
        "scan-loops": ("speed",),
        "loop-ir": ("speed",),
    }
    with gzip.open(BENCH / "results/preset_retention.csv.gz", "rt", newline="") as f:
        rows = report.read_rows(csv.DictReader(f), controls, inventory=inventory, supplements=True)
    assert len(rows) == 10120
    # Rebuilding the first cleanup with the static initializer fix reproduced
    # every field of the original baseline before the second round of cuts.
    trials = corpus.load(
        BENCH / "results/expansion_trials.csv.gz",
        {"on": modes, "literal-output": ("speed",), "byte-extract": modes},
    )
    original = dict(corpus.cohorts(trials))["Original"]
    assert {k: v for k, v in original.items() if k[0] == "on"} == {
        k: v for k, v in rows.items() if k[0] == "on" and k[2] not in report.SUPPLEMENTS
    }
    for name, presets in controls.items():
        if name == "on":
            continue
        for mode in presets:
            result = report.evaluate(rows, name, mode)
            assert result.decision == "Meets"
            assert result.excluded == ["exp"]
            assert len(result.unix) == 500
            assert set(result.pairs) >= report.SUPPLEMENTS


def test_retired_defaults_fell_short_only_after_pooling():
    modes = corpus.retention.MODES
    controls = {"on": modes, "literal-output": ("speed",), "byte-extract": modes}
    rows = corpus.load(BENCH / "results/expansion_trials.csv.gz", controls)
    assert len(rows) == 5005
    groups = dict(corpus.cohorts(rows))
    previous = check_presets.controls(corpus.retention.PREVIOUS_CONTROLS)
    for name in ("literal-output", "byte-extract"):
        for mode in controls[name]:
            assert mode not in previous.get(name, ())
            assert mode in check_presets.CONTROLS[name]
            for label, group in groups.items():
                result = corpus.report.evaluate(group, name, mode)
                assert result.excluded == ([] if label == "Added" else ["exp"])
                assert len(result.unix) == (1000 if label == "Combined" else 500)
                assert result.decision == ("Meets" if label == "Original" else "Below")


@pytest.mark.parametrize("archive,baseline,review,extra", [
    ("preset_1000", "full_corpus", "retention_1000", ()),
    ("strength_presets", "strength_corpus", "strength_reduction", ("row-reuse", "array-sum", "qsort-wr")),
])
def test_previous_1000_program_audit_remains_reproducible(
        monkeypatch, capsys, archive, baseline, review, extra):
    """Verify each earlier review with its own set of controls."""
    import gzip

    modes = corpus.retention.MODES
    names = ("outline-blocks", "compact-fmul", "fast-fadd", "fast-fdiv", "int-to-float",
             "fast-fmul", "native-math", "small-printf", "call-eval", "literal-output",
             "byte-transfer", "scan-loops", "loop-ir") + extra
    controls = {"on": modes, **{k: corpus.retention.CONTROLS[k].modes for k in names}}
    monkeypatch.setattr(check_presets, "CONTROLS", controls)
    monkeypatch.setattr(corpus.retention, "LIVE_CONTROLS", names)
    if "qsort-wr" in names:
        # Only these three callers had a source review at the time.
        for mode in modes:
            monkeypatch.setitem(corpus.report.INDEPENDENT, ("qsort-wr", mode),
                                ("algo-1207", "lc-2037", "lc-881"))
    with gzip.open(BENCH / f"results/{archive}.csv.gz", "rt", newline="") as f:
        audit = check_presets.read(csv.DictReader(f))
    original = corpus.load(BENCH / f"results/{baseline}.csv.gz", {"on": modes})
    assert all(audit[key] == row for key, row in original.items())
    assert check_presets.check(audit, names) == 0
    assert capsys.readouterr().out.strip() in (BENCH.parent / f"docs/{review}.md").read_text()
