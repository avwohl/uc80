"""Measure four general changes against the same compiler with all four off."""

import argparse
from pathlib import Path
import os
from statistics import geometric_mean

import corpus
from early_markdown import table
from experiments import general
import retention
import retention_report as report

SAVED = corpus.SAVED.with_name("general_trials.csv.gz")
REPORT = SAVED.parents[2] / "docs/general_results.md"
ACTIVE = {"on": retention.MODES, "call-eval": retention.MODES}
EXPERIMENTS = {name: (mode,) for name, mode in general.TRIALS.items()}
CONTROLS = {**ACTIVE, **EXPERIMENTS}


def prototypes(inputs, workers):
    for name, modes in EXPERIMENTS.items():
        with retention.isolated(None, historical=True):
            general.install(Path(os.environ["PYTHONPATH"]) / "uc80", name)
            for row in corpus.measure(inputs, {"call-eval": modes}, workers, label=name):
                yield dict(row, compiler="policy-" + name)


def measure(workers):
    inputs = corpus.verified()
    with retention.isolated(None, historical=True):
        yield from corpus.measure(inputs, ACTIVE, workers)
    yield from prototypes(inputs, workers)


def paired(rows, name, mode):
    # For an experiment, relabel the all-off build as the denominator.
    enabled = name if name in EXPERIMENTS else "on"
    return {("on" if c == enabled else name, m, n): r
            for (c, m, n), r in rows.items() if m == mode and c in (enabled, "call-eval")}


def family(name):
    group = name.partition("-")[0]
    return group if group in corpus.modern.ARCHIVES else "unix"


def saving(pairs):
    return f"{1 - geometric_mean(x / y for x, y in pairs):.5%}"


def render(rows):
    return comparison_tables(rows, {**EXPERIMENTS, "call-eval": retention.MODES}, paired,
                             "optimization_followup", "general_trials")


def comparison_tables(rows, experiments, select, decisions, archive,
                      intro="All changes are compared separately to the same control."):
    summary, details, sensitivity = [], [], []
    for key, modes in experiments.items():
        for mode in modes:
            pair = select(rows, key, mode)
            result = report.evaluate(pair, key, mode)
            if result.problems:
                raise ValueError(result.problems)
            pairs = result.pairs
            ratios = sorted(pairs.values(), key=lambda p: p[0]/p[1])
            neutral = [(1, 1) if i < 2 and a < b else (a, b)
                       for i, (a, b) in enumerate(ratios)]
            cycles = [(int(pair["on", mode, n]["cycles"]), int(pair[key, mode, n]["cycles"]))
                      for n in pairs]
            images = [(int(pair["on", mode, n]["image"]), int(pair[key, mode, n]["image"]))
                      for n in pairs]
            summary.append([key, mode, len(pairs), sum(a < b for a, b in ratios),
                            sum(a > b for a, b in ratios), saving(cycles), saving(images),
                            saving(neutral), "Yes" if report.general_pass(ratios) else "No"])
            for f in ["unix", *corpus.modern.ARCHIVES]:
                inside = [p for n, p in pairs.items() if family(n) == f]
                outside = [p for n, p in pairs.items() if family(n) != f]
                sensitivity.append([key, mode, f, len(inside), saving(inside), saving(outside)])
            for tag, preset, n, a, b, x, y in result.changed:
                details.append([tag, preset, n, b, a, y, x, saving([pairs[n]])])
    return "\n\n".join([
        "# Individual optimization results",
        f"[Decisions]({decisions}.md) · [Measurements](../bench/results/{archive}.csv.gz)",
        f"{intro} Positive savings are "
        "improvements. Wins and the 1% rule use speed cycles or size image bytes. "
        "The sensitivity column replaces the two biggest wins with ties. "
        "Only the full result determines whether the threshold is met.",
        table(["Trial", "Preset", "Pairs", "Wins", "Losses", "Cycles saved", "Bytes saved",
               "Without top two gains", "≥1%"], summary, range(2, 8)),
        "## Results by source family",
        table(["Trial", "Preset", "Family", "Programs", "Family saving", "Rest of suite"],
              sensitivity, (3, 4, 5)),
        "## All changed executables",
        "V7 `exp` produced the known mismatch throughout and has no score. "
        "Every other omitted pair had identical executable hashes.",
        table(["Trial", "Preset", "Program", "Cycles off", "Cycles on",
               "Bytes off", "Bytes on", "Saved"], details, range(3, 8)),
    ]) + "\n"


def run_study(description, saved, controls, measure, render, *, output=None):
    parser = argparse.ArgumentParser(description=description)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--saved", nargs="?", type=Path, const=saved)
    parser.add_argument("-j", type=int, default=6)
    parser.add_argument("-o", type=Path, default=corpus.WORK / (output or saved.name))
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args()
    if args.check:
        if os.environ.get("UC80_BENCH_FLAGS") or not corpus.early.ticks_path().is_file():
            parser.error("check ticks and unset UC80_BENCH_FLAGS")
        rows = corpus.read(measure(args.j), controls)
        args.o.parent.mkdir(parents=True, exist_ok=True)
        report.save(rows, args.o)
    else:
        rows = corpus.load(args.saved, controls)
    text = render(rows)
    print(text.partition("## Results by source family")[0])
    if args.markdown:
        args.markdown.write_text(text)


def main():
    run_study(__doc__, SAVED, CONTROLS, measure, render, output="general.csv.gz")


if __name__ == "__main__":
    main()
