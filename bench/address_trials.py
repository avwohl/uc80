"""Measure row hoisting, induction and library call selection separately."""

import os
from pathlib import Path

import corpus
import corpus_peers
from early_markdown import table
from experiments import addresses
import general_trials
import retention

SAVED = corpus.SAVED.with_name("address_trials.csv.gz")
REPORT = SAVED.parents[2] / "docs/address_results.md"
OUTPUT = "literal-output"
ACTIVE = {"on": retention.MODES, OUTPUT: retention.MODES}
EXPERIMENTS = {name: ("speed",) for name in addresses.TRIALS}
CONTROLS = {**ACTIVE, **EXPERIMENTS}
# These source families currently share the same line terminator.
DRIVERS = {"algo", "dsp", "lib", "ray"}


def measure(workers):
    inputs = corpus.verified()
    with retention.isolated(None):
        yield from corpus.measure(inputs, ACTIVE, workers)
    for trial, modes in EXPERIMENTS.items():
        with retention.isolated(None):
            addresses.install(Path(os.environ["PYTHONPATH"]) / "uc80", trial)
            for row in corpus.measure(inputs, {OUTPUT: modes}, workers, label=trial):
                yield dict(row, compiler="policy-" + trial)


def paired(rows, name, mode):
    enabled = "on" if name == OUTPUT else name
    return {("on" if c == enabled else name, m, n): row
            for (c, m, n), row in rows.items() if m == mode and c in (enabled, OUTPUT)}


def impact(rows):
    matrix = corpus_peers.load()
    peers, groups = [], []
    for mode in retention.MODES:
        names = [n for c, m, n in rows if c == "on" and m == mode]
        for key in (OUTPUT, "on"):
            for n in names:
                row = rows[key, mode, n]
                if matrix["uc80", mode, n]["source"] != row["source"]:
                    raise ValueError(f"changed source for {n}")
                matrix["uc80", mode, n] = row
            peers.append([mode, "On" if key == "on" else "Off",
                          *corpus_peers.counts(matrix, mode, names)])
        for shared in (True, False):
            pairs = [(rows["on", mode, n], rows[OUTPUT, mode, n]) for n in names
                     if (general_trials.family(n) in DRIVERS) == shared
                     and rows["on", mode, n]["status"] == "PASS"]
            groups.append([mode, "Shared" if shared else "Other", len(pairs),
                           sum(x["binary"] != y["binary"] for x, y in pairs),
                           *[general_trials.saving([(int(x[k]), int(y[k])) for x, y in pairs])
                             for k in ("cycles", "image")]])
    return "\n\n".join([
        "## Sensitivity to the output driver",
        "The algorithm, DSP, embedded library and raymath ports use the same line ending. "
        "The other group contains all correct Unix and Exercism programs.",
        table(["Preset", "Driver", "Programs", "Changed", "Cycles saved", "Bytes saved"],
              groups, range(2, 6)),
        "## Best passing peer per program",
        "Only uc80 changes in the [archived six-compiler comparison](corpus_peers.md). "
        "Peer wins have no bearing on the 1% rule.",
        table(["Preset", "Literal output", "Wins", "Ties", "Losses", "No peer", "uc80 failed"],
              peers, range(2, 7))])


def render(rows):
    text = general_trials.comparison_tables(
        rows, {**EXPERIMENTS, OUTPUT: retention.MODES}, paired,
        "address_optimization", "address_trials",
        "Each trial uses the same control with all three changes disabled.")
    heading = "## Results by source family"
    return text.replace(heading, impact(rows) + "\n\n" + heading)


if __name__ == "__main__":
    general_trials.run_study(__doc__, SAVED, CONTROLS, measure, render)
