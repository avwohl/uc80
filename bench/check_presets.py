"""Enforce the retention policy for the audited speed and size defaults."""

import argparse
import csv
import gzip
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import corpus
import early
import retention
import retention_policy as policy
import retention_report as report
from early_markdown import table

SAVED = early.BENCH / "results/speed_presets.csv.gz"


def controls(names, specs=retention.CONTROLS):
    return {"on": retention.MODES, **{name: specs[name].modes for name in names}}


CONTROLS = controls(retention.LIVE_CONTROLS, retention.LIVE_SPECS)


def read(records, names=None):
    # Validate the same complete program inventory for every enabled and
    # disabled build, including the extra applications used for specializations.
    inventory = corpus.references()
    inventory["modbus"] = report.references()["modbus"]
    expected = CONTROLS if names is None else controls(names)
    return report.read_rows(records, expected, inventory=inventory, supplements=True)


def benchmark_rows(trial, modes, workers):
    """Use the same isolated compiler as the program suite."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "scores.json"
        subprocess.run([sys.executable, early.BENCH / "check_z80_bench.py", "--source", "snapshot",
                        "-j", str(workers), "-o", path], check=True)
        data = json.loads(path.read_text())
    for row in data["results"]:
        name = row["bench"]
        tier = data["benchmarks"][name]["tier"]
        mode = "size" if row["preset"] == "minsize" else row["preset"]
        if mode in modes and tier != "cstd":
            yield {"trial": trial, "mode": mode, "program": name, "tier": tier, "status": row["status"],
                   "cycles": row["cycles"], "image": row["size_total"], "adjusted": row["size"]}


def validated_scores(records):
    trials = [(n, m) for n, modes in CONTROLS.items() for m in modes]
    return policy.read_z80(records, trials)


def companion(path):
    return path.with_name(path.name + ".z80.csv.gz")


def save_scores(path, records):
    """Bind the Z80 file to one complete archive of program measurements."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, [*records[0], "archive"], lineterminator="\n")
    writer.writeheader()
    digest = retention.checksum(path)
    writer.writerows(dict(row, archive=digest) for row in records)
    companion(path).write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))


def load_scores(path):
    with gzip.open(companion(path), "rt", newline="") as f:
        records = list(csv.DictReader(f))
    if {r["archive"] for r in records} != {retention.checksum(path)}:
        raise ValueError("Z80 measurements belong to a different program archive")
    return validated_scores(records)


def measure(workers, scores):
    inputs = corpus.verified()
    inputs.extend(job for job in retention.programs() if job[0].name in report.SUPPLEMENTS)
    for name, modes in CONTROLS.items():
        # Use the same options on both sides, even for decisions with no
        # public --no- switch. Each control edits one site in a private copy.
        with retention.isolated(retention.LIVE_SPECS.get(name)):
            scores.extend(benchmark_rows(name, modes, workers))
            for row in corpus.measure(inputs, {"on": modes}, workers, label="preset-" + name):
                yield dict(row, compiler="policy-" + name)


def check(rows, names=None, *, scores=None):
    # Decide on the pooled pairs. Only specialized reviews may also cite
    # the separately checked non-benchmark applications.
    historical = names is not None
    reviews = (report.results(rows, names) if historical else
               report.results(rows, retention.LIVE_CONTROLS, retention.LIVE_SPECS))
    decisions = {}
    for result in reviews:
        if result.problems:
            raise ValueError(f"{result.control}/{result.mode}: {result.problems}")
        if not historical:
            name, mode = result.control, result.mode
            scored = (policy.pairs(scores, "on", name, mode, policy.CORE, policy.METRICS[mode])
                      if scores is not None else None)
            decisions[name, mode] = policy.decision(result, scored)
    sections = []
    for group, data in corpus.cohorts(rows):
        headers = ["Off control", "Mode", "Pairs", "Wins", "Losses", "Cycles saved", "Bytes saved"]
        if group == "Combined":
            if not historical:
                headers += ["Mean ≥1%", "Wins ≥1%"]
            headers += ["Reviewed ≥5%", "Decision"]
        lines, published = [], []
        for result in reviews:
            measured = corpus.compare(data, result.control, result.mode)
            row = measured[:7]
            if result.publication:
                row[0] = f"[{result.control}]({result.publication})"
                row.append(measured[7])
                if not historical:
                    row.append("Yes" if 100 * measured[3] >= measured[2] else "No")
                published.append(row)
                continue
            if group == "Combined":
                if historical:
                    verdict = result.decision
                else:
                    group_stats = policy.compare(result.unix)
                    row += [measured[7], "Yes" if group_stats.reach_pass else "No"]
                    verdict = decisions[result.control, result.mode]
                row += [len(result.independent) if result.category == "specialized" else "—", verdict]
            lines.append(row)
        sections.append(f"### {group} programs")
        if lines:
            sections.append(table(headers, lines, (2, 3, 4, 5, 6, 7)))
        if published:
            count = sum(row[7] == "Yes" for row in published)
            sections.append(f"#### Published general methods\n\n"
                            f"{count} of {len(published)} comparisons reached 1%.")
            tests = ["≥1%"] if historical else ["Mean ≥1%", "Wins ≥1%"]
            sections.append(table(headers[:7] + tests, published, (2, 3, 4, 5, 6)))
    print("\n\n".join(sections))
    if historical:
        return int(any(not result.accepted for result in reviews))
    return int(any(d not in policy.ACCEPTED for d in decisions.values()))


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
            return check(read(csv.DictReader(f), names), names,
                         scores=None if names else load_scores(args.saved))
    if args.j < 1 or os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file():
        parser.error("use a positive worker count, check ticks and unset UC80_BENCH_FLAGS")
    before = retention.latest_compiler_change()
    records = []
    rows = read(measure(args.j, records))
    if before != retention.latest_compiler_change():
        raise ValueError("compiler changed during the run")
    status = check(rows, scores=validated_scores(records))
    if args.o:
        report.save(rows, args.o)
        save_scores(args.o, records)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
