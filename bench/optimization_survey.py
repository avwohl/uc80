"""Reproduce the diagnostic tables in docs/early_unix/optimization_survey.md.

The default reads the archived pairs offline. --measure and --profile write
only into the ignored work tree. The examples never enter the corpus.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import json
import os
from pathlib import Path
from statistics import geometric_mean, median
import tempfile

import early
from early_markdown import table
import early_profile
import retention
import retention_report as report


SAVED = early.BENCH / "results" / "optimization_survey.csv.gz"
PROFILE = SAVED.with_name("optimization_profile.csv")
WORK = early.ROOT / "optimization_survey"
INVENTORY = {k: retention.MODES for k in (
    "on", "licm", "licm-load", "register-locals", "addr-cse", "narrow-index")}
INVENTORY["loop-rotate"] = ("speed",)  # Disabled already in the size preset.


class Compiler(early.LocalUc80):
    def __init__(self, control):
        self.control = control

    def _flags(self, mode):
        flags = super()._flags(mode)
        return flags if self.control == "on" else [*flags, "--no-" + self.control]


def measure(workers):
    if os.environ.get("UC80_BENCH_FLAGS"):
        raise ValueError("unset UC80_BENCH_FLAGS before measuring controls")
    programs = list(retention.programs())
    with retention.isolated(None), ThreadPoolExecutor(workers) as pool:
        for control, presets in INVENTORY.items():
            compiler = Compiler(control)
            for mode in presets:
                # Separate work directories keep the retention audit intact.
                jobs = [(c, src, compiler, mode, "survey-" + control, want)
                        for c, src, want in programs]
                for row in pool.map(retention.measure, jobs):
                    row["compiler"] = "policy-" + control
                    # Match DictReader for both numeric fields and absent
                    # measurements (e.g. cycles on an incorrect output).
                    yield {k: str(row.get(k, "")) for k in retention.FIELDS}


def summarize(rows):
    lines = []
    for control, presets in INVENTORY.items():
        if control == "on":
            continue
        for mode in presets:
            result = report.evaluate(rows, control, mode)
            if result.problems:
                raise ValueError((control, mode, result.problems))
            pairs = result.unix
            programs = result.pairs.keys() - report.SUPPLEMENTS
            reductions = []
            for metric in ("cycles", "image"):
                ratio = geometric_mean(int(rows["on", mode, n][metric])
                                       / int(rows[control, mode, n][metric]) for n in programs)
                reductions.append(f"{1 - ratio:.3%}")
            lines.append([f"`--no-{control}`", mode, len(pairs),
                          sum(a < b for a, b in pairs), sum(a > b for a, b in pairs),
                          *reductions, "Yes" if report.general_pass(pairs) else "No"])
    return table(["Control", "Preset", "Pairs", "Wins", "Losses", "Cycles saved",
                  "Bytes saved", "≥1%"], lines, (2, 3, 4, 5, 6))


def profile(rows, source):
    """Use the ordinary uc80 build directories from early.py --check."""
    refs = json.loads(early.GOLDEN.read_text())
    details = WORK / "instructions"
    details.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        ticks = early_profile.build(source, Path(tmp))
        for (control, mode, name), row in sorted(rows.items()):
            if (control == "on" and mode == "speed" and name not in report.SUPPLEMENTS
                    and row["status"] == "PASS"):
                yield early_profile.measure(ticks, dict(row, compiler="uc80"),
                                            refs[name]["output"], details)


def traffic(rows, records):
    expected = {n: row for (c, m, n), row in rows.items() if c == "on" and m == "speed"
                and n not in report.SUPPLEMENTS and row["status"] == "PASS"}
    samples = []
    for row in records:
        ref = expected.pop(row["name"], None)
        if ref is None:
            raise ValueError(f"unexpected or duplicate profile for {row['name']}")
        counts = [int(row[k]) for k in early_profile.GROUPS]
        if (row["compiler"] != "uc80" or row["binary"] != ref["binary"]
                or row["cycles"] != ref["cycles"] or sum(counts) != int(row["cycles"])
                or min(counts) < 0):
            raise ValueError(f"invalid profile for {row['name']}")
        samples.append((dict(zip(early_profile.GROUPS, counts)), int(row["cycles"])))
    if expected:
        raise ValueError(f"missing profiles for {sorted(expected)}")
    lines = []
    for group in ("indexed", "direct", "stack", "calls", "indexed + direct"):
        parts = group.split(" + ")
        pairs = [(sum(s[k] for k in parts), total) for s, total in samples]
        lines.append([group, f"{median(n / d for n, d in pairs):.2%}",
                      sum(10*n >= d for n, d in pairs), sum(5*n >= d for n, d in pairs)])
    return table(["Instruction group", "Median share", "At least 10%", "At least 20%"],
                 lines, (1, 2, 3))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--measure", action="store_true", help="rebuild all switch comparisons")
    ap.add_argument("--profile", action="store_true", help="profile the last early.py --check builds")
    ap.add_argument("--source", type=Path, help="path to the z88dk source tree")
    ap.add_argument("-j", type=int, default=4)
    args = ap.parse_args()
    if args.measure:
        rows = report.read_rows(measure(args.j), INVENTORY, supplements=True)
        WORK.mkdir(parents=True, exist_ok=True)
        report.save(rows, WORK / SAVED.name)
    else:
        with gzip.open(SAVED, "rt", newline="") as f:
            rows = report.read_rows(csv.DictReader(f), INVENTORY, supplements=True)
    print(summarize(rows))
    path = PROFILE
    if args.profile:
        path = WORK / PROFILE.name
        WORK.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(early_profile.FIELDS)
            writer.writerows(profile(rows, args.source or early.ticks_path().parents[1]))
    elif args.measure:
        return  # Never mix new compiler binaries with historical cycle profiles.
    with path.open(newline="") as f:
        print()
        print(traffic(rows, csv.DictReader(f)))


if __name__ == "__main__":
    main()
