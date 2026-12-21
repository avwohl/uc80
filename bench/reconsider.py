"""Compare the mean reduction and the fraction of programs that improve."""

import argparse
import csv
import gzip
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import geometric_mean

import corpus
import retention
import retention_report

RESULTS = Path(__file__).parent / "results"
CORE = [
    "aes256",
    "coremark",
    "crc16",
    "crc32",
    "crc8",
    "dhrystone",
    "fact32",
    "pi32",
    "puff",
    "sieve",
    "sieve-bit",
    "stdcbench",
    "zx0",
]
EXTRA = ["fact64", "linsolve", "mandel", "pi64"]
METRICS = {"speed": "cycles", "size": "image"}


@dataclass(frozen=True)
class Comparison:
    wins: int
    losses: int
    saving: float
    mean_pass: bool
    reach_pass: bool


def compare(pairs):
    """Each pair gives the measurement with the pass, then without it."""
    if not pairs or any(min(pair) <= 0 for pair in pairs):
        raise ValueError("expected positive measurements")
    wins = sum(a < b for a, b in pairs)
    return Comparison(
        wins,
        sum(a > b for a, b in pairs),
        1 - geometric_mean(a / b for a, b in pairs),
        retention_report.general_pass(pairs),
        wins * 100 >= len(pairs),
    )


def benchmark_advantage(pairs, corpus_saving):
    """Compare only the scored workloads, using the unrounded results."""
    group = compare(pairs)
    peak = max((b - a) / b for a, b in pairs)
    return (group.mean_pass and group.saving > corpus_saving) or (peak >= 0.05 and peak > corpus_saving)


def read_z80(records, trials):
    expected = {(key, mode, name) for key, mode in trials for name in CORE + EXTRA}
    rows = {}
    for row in records:
        key = row["trial"], row["mode"], row["program"]
        if (
            key in rows
            or key not in expected
            or row["status"] != "ok"
            or row["tier"] != ("core" if key[2] in CORE else "extended")
            or min(int(row[k]) for k in ("cycles", "image", "adjusted")) <= 0
        ):
            raise ValueError(f"invalid Z80 Bench result {key}")
        rows[key] = row
    if missing := expected - rows.keys():
        raise ValueError(f"missing Z80 Bench result {min(missing)}")
    return rows


def pairs(rows, enabled, disabled, mode, names, field):
    result = []
    for name in names:
        a, b = (rows[key, mode, name] for key in (enabled, disabled))
        if a["status"] != b["status"] or a["status"] not in ("PASS", "ok"):
            raise ValueError(f"failed comparison {name}/{mode}")
        result.append((int(a[field]), int(b[field])))
    return result


def summary(rows, z80, trial, mode, *, current=False):
    """Current controls disable a pass. Restored trials enable one or more."""
    on, off = ("on", trial) if current else (trial, "on")
    names = sorted(corpus.references().keys() - {"exp"})
    if len(names) != 1000:
        raise ValueError("review the size of the published study")
    real = {k: compare(pairs(rows, on, off, mode, names, k)) for k in METRICS.values()}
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
        benchmark_advantage(scored, measured.saving),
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
