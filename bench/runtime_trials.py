"""Check direct calls in both presets and three separate speed experiments."""

import os
from pathlib import Path

import corpus
import corpus_peers
from early_markdown import table
from experiments import runtime
import general_trials
import retention

SAVED = corpus.SAVED.with_name("runtime_trials.csv.gz")
REPORT = SAVED.parents[2] / "docs/runtime_results.md"
EXPERIMENTS = {trial: ("speed",) for trial in runtime.TRIALS}
CONTROLS = {**general_trials.ACTIVE, **EXPERIMENTS}


def measure(workers):
    inputs = corpus.verified()
    with retention.isolated(None, historical=True):
        yield from corpus.measure(inputs, general_trials.ACTIVE, workers)
    for name, modes in EXPERIMENTS.items():
        with retention.isolated(None, historical=True):
            runtime.install(Path(os.environ["PYTHONPATH"]) / "uc80", name)
            for row in corpus.measure(inputs, {"on": modes}, workers, label=name):
                yield dict(row, compiler="policy-" + name)


def paired(rows, name, mode):
    enabled, disabled = ("on", name) if name == "call-eval" else (name, "on")
    return {("on" if c == enabled else name, m, n): row
            for (c, m, n), row in rows.items() if m == mode and c in (enabled, disabled)}


def peer_table(rows):
    matrix = corpus_peers.load()
    stats = []
    for mode in retention.MODES:
        for key in ("call-eval", "on"):
            names = []
            for (k, m, name), row in rows.items():
                if k == key and mode == m:
                    if matrix["uc80", m, name]["source"] != row["source"]:
                        raise ValueError(f"changed source for {name}")
                    matrix["uc80", m, name] = row
                    names.append(name)
            stats.append([mode, "Off" if key == "call-eval" else "On",
                          *corpus_peers.counts(matrix, mode, names)])
    return table(["Preset", "Call evaluation", "Wins", "Ties", "Losses", "No peer", "uc80 failed"],
                 stats, range(2, 7))


def render(rows):
    results = general_trials.comparison_tables(
        rows, {"call-eval": retention.MODES, **EXPERIMENTS}, paired,
        "optimization_next", "runtime_trials",
        "Each trial changes one decision. The three speed experiments keep call evaluation enabled.")
    return results + """
## Best correct peer per program

Replace only uc80 in the [archived comparison](../bench/results/corpus_peers.csv.gz).
A win here has no bearing on the retention rule.

""" + peer_table(rows) + "\n"


if __name__ == "__main__":
    general_trials.run_study(__doc__, SAVED, CONTROLS, measure, render)
