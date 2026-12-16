"""Verify or repeat the five optimization trials. No installed compiler is edited."""
import argparse
import os
from pathlib import Path

import corpus
from early_markdown import table
import experiments
import retention
import retention_report as report

SAVED = corpus.SAVED.with_name("corpus_trials.csv.gz")
OUTPUT = SAVED.parents[2] / "docs/corpus_changes.md"
PRODUCTION = {"on": retention.MODES, "scan-loops": retention.MODES}
CONTROLS = {**PRODUCTION, **{k: (v,) for k, v in experiments.TRIALS.items()}}
SPECIALIZED = {"scan-loops", "divpair"}


def measure(workers):
    inputs = corpus.verified()
    with retention.isolated(None):
        yield from corpus.measure(inputs, PRODUCTION, workers)
    for trial, mode in experiments.TRIALS.items():
        with retention.isolated(None):
            experiments.install(Path(os.environ["PYTHONPATH"]) / "uc80", trial)
            print(f"Checking {trial} in {mode} mode", flush=True)
            for row in corpus.measure(inputs, {"on": (mode,)}, workers, label=trial):
                yield dict(row, compiler="policy-" + trial)


def pairs(rows, name, mode):
    # The production optimization is disabled for its control. For the
    # four prototypes, production itself is the control. Put the enabled
    # trial in the numerator in either case.
    if name == "scan-loops":
        return rows
    return {("on" if key == name else name, m, n): row
            for (key, m, n), row in rows.items() if m == mode and key in (name, "on")}


def summarize(rows):
    totals, changes = [], []
    for name, modes in CONTROLS.items():
        if name == "on":
            continue
        for mode in modes:
            paired = pairs(rows, name, mode)
            result = report.evaluate(paired, name, mode)
            if name == "scan-loops" and mode == "size":
                verdict = "Inactive"
            elif name in SPECIALIZED:
                verdict = "Meets" if len(result.independent) >= 3 else (
                    "Review" if len(result.qualifying) >= 3 else "Below")
            else:
                verdict = "Meets" if report.general_pass(result.unix) else "Below"
            totals.append([*corpus.compare(paired, name, mode), verdict])
            for tag, preset, n, a, b, x, y in result.changed:
                gain = 1 - (int(a) / int(b) if mode == "speed" else int(x) / int(y))
                changes.append([tag, preset, n, b, a, y, x, f"{gain:.3%}"])
    return table(["Trial", "Preset", "Pairs", "Wins", "Losses", "Cycles saved",
                  "Image saved", "≥1% overall", "≥5% cases", "Reviewed ≥5%", "Rule"],
                 totals, (2, 3, 4, 5, 6, 8, 9)), changes


def render(rows):
    totals, changes = summarize(rows)
    return "\n\n".join([
        "# Results of five CP/M optimization trials",
        "[Decisions and method](corpus_trials.md) · [Baseline by program](corpus_results.md) · "
        "[All measurements](../bench/results/corpus_trials.csv.gz)",
        "Wins and losses use cycles for speed and image bytes for size. "
        "Both savings columns are geometric means across all correct pairs. "
        "A negative saving is a regression. The 5% count precedes independence review. "
        "Both builds of V7 `exp` produced the same known mismatch in each comparison.",
        totals, "## Every changed binary",
        "Off is the control. On adds just the indicated optimization. "
        "The final column uses the preset’s primary measure. All omitted correct pairs "
        "have identical COM files.",
        table(["Trial", "Preset", "Program", "Cycles off", "Cycles on",
               "Bytes off", "Bytes on", "Saved"], changes, range(3, 8)),
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--saved", nargs="?", const=SAVED, type=Path)
    group.add_argument("--check", action="store_true", help="repeat all trials in isolated copies")
    parser.add_argument("-j", type=int, default=4)
    parser.add_argument("-o", type=Path, default=corpus.WORK / "trials.csv.gz")
    parser.add_argument("--markdown", type=Path, help="write the detailed Markdown tables")
    args = parser.parse_args()
    if args.saved:
        rows = corpus.load(args.saved, CONTROLS)
    else:
        if os.environ.get("UC80_BENCH_FLAGS") or not corpus.early.ticks_path().exists():
            parser.error("check ticks path and unset UC80_BENCH_FLAGS")
        rows = corpus.read(measure(args.j), CONTROLS)
    totals, _ = summarize(rows)
    print(totals)
    if not args.saved:
        args.o.parent.mkdir(parents=True, exist_ok=True)
        report.save(rows, args.o)
    if args.markdown:
        args.markdown.write_text(render(rows))


if __name__ == "__main__":
    main()
