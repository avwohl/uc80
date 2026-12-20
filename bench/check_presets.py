"""Enforce the retention policy for the audited speed and size defaults."""

import argparse
import csv
import gzip
import os
from pathlib import Path

import corpus
import early
import retention
import retention_report as report
from early_markdown import table

SAVED = early.BENCH / "results/speed_presets.csv.gz"


def controls(names):
    return {"on": retention.MODES, **{name: retention.CONTROLS[name].modes for name in names}}


CONTROLS = controls(retention.LIVE_CONTROLS)


def read(records, names=None):
    # Validate the same complete program inventory for every enabled and
    # disabled build, including the extra applications used for specializations.
    inventory = corpus.references()
    inventory["modbus"] = report.references()["modbus"]
    expected = CONTROLS if names is None else controls(names)
    return report.read_rows(records, expected, inventory=inventory, supplements=True)


def measure(workers):
    inputs = corpus.verified()
    inputs.extend(job for job in retention.programs() if job[0].name in report.SUPPLEMENTS)
    for name, modes in CONTROLS.items():
        # Use the same options on both sides, even for decisions with no
        # public --no- switch. Each control edits one site in a private copy.
        with retention.isolated(retention.CONTROLS.get(name)):
            for row in corpus.measure(inputs, {"on": modes}, workers, label="preset-" + name):
                yield dict(row, compiler="policy-" + name)


def check(rows, names=None):
    # Decide on the pooled pairs. Only specialized reviews may also cite
    # the separately checked non-benchmark applications.
    reviews = report.results(rows, retention.LIVE_CONTROLS if names is None else names)
    for result in reviews:
        if result.problems:
            raise ValueError(f"{result.control}/{result.mode}: {result.problems}")
    sections = []
    for group, data in corpus.cohorts(rows):
        headers = ["Off control", "Mode", "Pairs", "Wins", "Losses", "Cycles saved", "Bytes saved"]
        if group == "Combined":
            headers += ["Reviewed ≥5%", "Decision"]
        lines, published = [], []
        for result in reviews:
            measured = corpus.compare(data, result.control, result.mode)
            row = measured[:7]
            if result.publication:
                row[0] = f"[{result.control}]({result.publication})"
                published.append(row + [measured[7]])
                continue
            if group == "Combined":
                specialized = retention.CONTROLS[result.control].category == "specialized"
                row += [len(result.independent) if specialized else "—", result.decision]
            lines.append(row)
        sections.append(f"### {group} programs")
        if lines:
            sections.append(table(headers, lines, (2, 3, 4, 5, 6, 7)))
        if published:
            count = sum(row[-1] == "Yes" for row in published)
            sections.append(f"#### Published general methods\n\n"
                            f"{count} of {len(published)} comparisons reached 1%.")
            sections.append(table(headers[:7] + ["≥1%"], published, (2, 3, 4, 5, 6)))
    print("\n\n".join(sections))
    return int(any(not result.accepted for result in reviews))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--saved", type=Path, nargs="?", const=SAVED,
                        help="verify an existing complete comparison offline")
    action.add_argument("--check", action="store_true", help="compile and execute all pairs")
    parser.add_argument("-j", type=int, default=6)
    parser.add_argument("-o", type=Path, help="save validated measurements from a fresh run")
    args = parser.parse_args()
    if args.saved:
        if args.o:
            parser.error("-o requires --check")
        # The 0.12.0 archive predates the new controls. Never infer the
        # expected controls from the rows that happen to be present.
        names = retention.SPEED_CONTROLS if args.saved.resolve() == SAVED.resolve() else None
        with gzip.open(args.saved, "rt", newline="") as f:
            return check(read(csv.DictReader(f), names), names)
    if args.j < 1 or os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file():
        parser.error("use a positive worker count, check ticks and unset UC80_BENCH_FLAGS")
    before = retention.latest_compiler_change()
    rows = read(measure(args.j))
    if before != retention.latest_compiler_change():
        raise ValueError("compiler changed during the run")
    status = check(rows)
    if args.o:
        report.save(rows, args.o)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
