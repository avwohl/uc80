"""Compare the mean reduction and the fraction of programs that improve."""

import argparse
import csv
import gzip
import sys
from pathlib import Path

import corpus
import retention
from retention_policy import (
    CORE,
    METRICS,
    benchmark_advantage,
    compare,
    pairs,
    read_z80,
)

RESULTS = Path(__file__).parent / "results"


def summary(rows, z80, trial, mode, *, current=False):
    """Current controls disable a pass. Restored trials enable one or more."""
    on, off = ("on", trial) if current else (trial, "on")
    names = sorted(corpus.references().keys() - {"exp"})
    if len(names) != 1000:
        raise ValueError("review the size of the published study")
    programs = {k: pairs(rows, on, off, mode, names, k) for k in METRICS.values()}
    real = {k: compare(v) for k, v in programs.items()}
    metric = METRICS[mode]
    measured = real[metric]
    z_on, z_off = ("on", "off-" + trial) if current else (trial, "on")
    scored = pairs(z80, z_on, z_off, mode, CORE, metric)
    best = max(range(len(CORE)), key=lambda i: 1 - scored[i][0] / scored[i][1])
    peak = 1 - scored[best][0] / scored[best][1]
    return [
        trial,
        mode,
        measured.wins,
        measured.losses,
        *(f"{real[k].saving:.5%}" for k in METRICS.values()),
        measured.mean_pass,
        measured.reach_pass,
        f"{compare(scored).saving:.5%}",
        CORE[best] if peak > 0 else "",
        f"{peak:.5%}",
        benchmark_advantage(scored, programs[metric]),
    ]


def archived_controls(controls):
    """Pair each default with the baseline from its own study."""
    files = {
        "dead-slot-loads": "slot_controls",
        "loop-ir-regs": "slot_controls",
        "libc-regs": "libc_registers",
    }
    studies = {}
    for name, modes in controls.items():
        file = (
            "speed_presets" if name in retention.SPEED_CONTROLS else files.get(name, name.replace("-", "_"))
        )
        studies.setdefault(file, {})[name] = modes
    names = corpus.references()
    for file, group in studies.items():
        with gzip.open(RESULTS / (file + ".csv.gz"), "rt") as stream:
            # Exclude the supplementary applications and unused presets.
            data = (
                r
                for r in csv.DictReader(stream)
                if r["name"] in names
                and (
                    r["compiler"] == "policy-on" or r["mode"] in group[r["compiler"].removeprefix("policy-")]
                )
            )
            rows = corpus.read(data, {"on": retention.MODES, **group})
        yield "active", rows, group


def report(out):
    from reconsider_trials import ACTIVE, BUNDLES, TRIALS

    controls = {"on": retention.MODES, **TRIALS}
    rows = corpus.load(RESULTS / "reconsider.csv.gz", controls)
    expected = {(key, mode) for key, modes in controls.items() for mode in modes}
    expected.update(("off-" + key, mode) for key, modes in ACTIVE.items() for mode in modes)
    with gzip.open(RESULTS / "z80_reconsider.csv.gz", "rt") as stream:
        z80 = read_z80(csv.DictReader(stream), expected)
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "group",
            "trial",
            "mode",
            "wins",
            "losses",
            "cycles_saved",
            "image_saved",
            "mean_pass",
            "reach_pass",
            "z80_saved",
            "peak_program",
            "peak_saved",
            "flag",
        ]
    )
    for group, data, trials in (("restored", rows, TRIALS), *archived_controls(ACTIVE)):
        for trial, modes in sorted(trials.items()):
            for mode in modes:
                label = "bundle" if trial in BUNDLES else group
                row = summary(data, z80, trial, mode, current=group == "active")
                if label == "restored":
                    # First compare the complete policy choices. Later reviews
                    # can remove costly passes without changing those results.
                    mean, reach, *_, flagged = row[6:]
                    for rule, passed in (("mean", mean), ("reach", reach)):
                        if (trial in BUNDLES[rule][mode]) != (not flagged or passed):
                            raise ValueError(f"review {rule} membership for {trial}/{mode}")
                writer.writerow([label, *row])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--saved",
        action="store_true",
        required=True,
        help="validate the saved results and write CSV to standard output",
    )
    parser.parse_args()
    report(sys.stdout)


if __name__ == "__main__":
    main()
