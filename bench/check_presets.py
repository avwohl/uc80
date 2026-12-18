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

SAVED = early.BENCH / "results/preset_1000.csv.gz"
CONTROLS = {"on": retention.MODES, **{
    name: retention.CONTROLS[name].modes for name in retention.LIVE_CONTROLS
}}


def read(records):
    # Validate the same complete program inventory for every enabled and
    # disabled build, including the extra applications used for specializations.
    inventory = corpus.references()
    inventory["modbus"] = report.references()["modbus"]
    return report.read_rows(records, CONTROLS, inventory=inventory, supplements=True)


def measure(workers):
    inputs = corpus.verified()
    inputs.extend(job for job in retention.programs() if job[0].name in report.SUPPLEMENTS)
    for name, modes in CONTROLS.items():
        # Use the same options on both sides, even for decisions with no
        # public --no- switch. Each control edits one site in a private copy.
        with retention.isolated(retention.CONTROLS.get(name)):
            for row in corpus.measure(inputs, {"on": modes}, workers, label="preset-" + name):
                yield dict(row, compiler="policy-" + name)


def check(rows):
    # Decide on the pooled pairs. Only specialized reviews may also cite
    # the separately checked non-benchmark applications.
    reviews = report.results(rows, retention.LIVE_CONTROLS)
    for result in reviews:
        if result.problems:
            raise ValueError(f"{result.control}/{result.mode}: {result.problems}")
    sections = []
    for group, data in corpus.cohorts(rows):
        headers = ["Off control", "Mode", "Pairs", "Wins", "Losses", "Cycles saved", "Bytes saved"]
        if group == "Combined":
            headers += ["Reviewed ≥5%", "Decision"]
        lines = []
        for result in reviews:
            row = corpus.compare(data, result.control, result.mode)[:7]
            if group == "Combined":
                specialized = retention.CONTROLS[result.control].category == "specialized"
                row += [len(result.independent) if specialized else "—", result.decision]
            lines.append(row)
        sections.append(f"### {group} programs\n\n" +
                        table(headers, lines, (2, 3, 4, 5, 6, 7)))
    print("\n\n".join(sections))
    return int(any(result.decision != "Meets" for result in reviews))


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
        with gzip.open(args.saved, "rt", newline="") as f:
            return check(read(csv.DictReader(f)))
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
