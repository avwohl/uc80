"""Verify the full CP/M measurement suite. Historical reports retain their inventories."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import gzip
import importlib
import json
import os
from pathlib import Path
import re
from statistics import geometric_mean

import early
import expansion
from early_markdown import table
from early_unix.ports import Case
import modern
import retention
import retention_report as report

WORK = early.ROOT / "expanded"
GOLDEN = early.BENCH / "modern/golden.json"
SAVED = early.BENCH / "results/corpus.csv.gz"  # Original pre-trial baseline
CURRENT = SAVED.with_name("speed_corpus.csv.gz")


def original_references():
    old = report.references()
    del old["modbus"]
    for name, ref in json.loads(GOLDEN.read_text()).items():
        family = name.partition("-")[0]
        if name in old or family not in modern.ARCHIVES or not ref["output"].strip():
            raise ValueError(f"invalid reference {name}")
        old[name] = (family, ref["sha256"], early.digest(ref["output"]))
    return old


def references():
    refs = original_references()
    for name, ref in expansion.references().items():
        if name in refs or name in report.SUPPLEMENTS:
            raise ValueError(f"duplicate program {name}")
        refs[name] = (name.partition("-")[0], ref["sha256"], early.digest(ref["output"]))
    return refs


def programs(*, original=False):
    refs = json.loads(early.GOLDEN.read_text())
    cases = list(early.cases())
    files = early.sources(early.ROOT, {c.path for c in cases})
    for case in cases:
        yield case, case.render(files), refs[case.name]["output"]
    refs = json.loads(GOLDEN.read_text())
    for family in modern.ARCHIVES:
        module = importlib.import_module("modern." + family)
        files = modern.sources(WORK / "archives", family)
        for key, path, code in module.cases(files):
            name = family + "-" + key
            if name in refs:
                if refs[name]["path"] != path:
                    raise ValueError(f"changed origin for {name}")
                yield Case(name, family, path, ""), code, refs[name]["output"]

    if original:
        return
    refs = expansion.references()
    for name, path, code, stdin in expansion.inputs(WORK / "archives"):
        if name not in refs or refs[name]["path"] != path:
            raise ValueError(f"unregistered program or changed origin for {name}")
        case = Case(name, name.partition("-")[0], path, "", stdin=stdin)
        yield case, code, refs[name]["output"]


def verified(*, original=False):
    expected = original_references() if original else references()
    inputs = list(programs(original=original))
    for case, code, output in inputs:
        if expected.pop(case.name, None) != (case.kind, early.input_digest(case, code), early.digest(output)):
            raise ValueError(f"unexpected or changed input {case.name}")
    if expected:
        raise ValueError(f"missing inputs {sorted(expected)}")
    return inputs


def host(job):
    case, code, want = job
    folder = WORK / "host" / case.name
    folder.mkdir(parents=True, exist_ok=True)
    src = folder / "test.c"
    src.write_text(code)
    if early.host(src, stdin=case.stdin) != want:
        raise ValueError(f"host output changed for {case.name}")


class Compiler(early.LocalUc80):
    # Some Exercism test runners exceed half a billion emulated T-states.
    # Give ticks time on busy hosts. The cycle counter is unchanged.
    run_timeout = 60

    def __init__(self, control, *, crc_tables=False):
        self.control = control
        self.crc_tables = crc_tables

    def _flags(self, mode):
        flags = super()._flags(mode)
        if self.crc_tables:
            flags.append("--crc-tables")
        if self.control != "on":
            flags.append("--no-" + self.control)
        return flags

    def build(self, sources, defines, includes, work, mode):
        # The assertion handler embeds __FILE__. Neither the length of a
        # control name nor the checkout path should change measured bytes.
        names = [source.relative_to(work) for source in sources]
        return super().build(names, defines, includes, work, mode)


def measure(inputs, controls, workers, *, label="corpus", crc_tables=False):
    if crc_tables:
        label += "-crc-tables"
    prefix = label + "-" + ("-".join(controls) + "-" if len(controls) > 1 else "")
    jobs = [(case, src, Compiler(key, crc_tables=crc_tables), mode, prefix + key, output)
            for key, modes in controls.items() for mode in modes
            for case, src, output in inputs]
    # Use the compiler and its matching libraries on PATH, as in early.py.
    # The program CI job tests an installed wheel in a fresh checkout.
    with ThreadPoolExecutor(workers) as pool:
        tasks = [pool.submit(retention.measure, job) for job in jobs]
        for i, task in enumerate(as_completed(tasks), 1):
            row = task.result()
            if row["status"] != "PASS":
                print(row["name"], row["mode"], row["compiler"], row["status"], flush=True)
            row["compiler"] = "policy-" + row["compiler"].removeprefix(prefix)
            if i % 100 == 0 or i == len(tasks):
                print(f"{i}/{len(tasks)} builds", flush=True)
            yield {k: str(row.get(k, "")) for k in retention.FIELDS}


def read(records, controls, *, original=False):
    inventory = original_references() if original else references()
    rows = report.read_rows(records, controls, inventory=inventory)
    for (control, mode, name), row in rows.items():
        if row["status"] == "PASS":
            continue
        if not (name == "exp" and row["status"] == "WRONG"
                and row["output"] == retention.checksum(early.KNOWN / "exp.txt")):
            raise ValueError(f"unexpected failure {name}/{control}/{mode} {row['status']}")
    return rows


# These published studies predate the second cohort. Never infer a smaller
# inventory from the rows that happened to arrive in a measurement file.
ORIGINAL_ARCHIVES = {SAVED.with_name(name + ".csv.gz").resolve() for name in (
    "corpus", "corpus_trials", "general_trials", "runtime_trials", "address_trials",
    "bank_saves", "bdos-caller", "bdos-library", "cumulative", "joint_ir",
    "loop_state", "partial_ir", "region_ir", "byte_extract", "byte_extract_outline",
)}


def load(path, controls):
    with gzip.open(path, "rt", newline="") as f:
        return read(csv.DictReader(f), controls, original=Path(path).resolve() in ORIGINAL_ARCHIVES)


def compare(rows, control, mode):
    result = report.evaluate(rows, control, mode)
    if result.problems:
        raise ValueError(result.problems)
    pairs = result.unix
    savings = [1 - geometric_mean(int(rows["on", mode, name][field]) /
                                  int(rows[control, mode, name][field]) for name in result.pairs)
               for field in ("cycles", "image")]
    return [control, mode, len(pairs), sum(a < b for a, b in pairs),
            sum(a > b for a, b in pairs), *(f"{x:.5%}" if 0 < abs(x) < 0.000005
                                            else f"{x:.3%}" for x in savings),
            "Yes" if report.general_pass(pairs) else "No", len(result.qualifying),
            len(result.independent)]


def cohorts(rows):
    """Split scored measurements only. Supplements cannot move either mean."""
    new = expansion.references()
    scored = {k: v for k, v in rows.items() if k[2] not in report.SUPPLEMENTS}
    yield "Combined", scored
    for title, added in (("Original", False), ("Added", True)):
        group = {k: v for k, v in scored.items() if (k[2] in new) == added}
        if group and len(group) < len(scored):
            yield title, group


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    action = ap.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="build and run both presets")
    action.add_argument("--host", action="store_true", help="check native outputs without updating")
    action.add_argument("--saved", type=Path, nargs="?", const=CURRENT,
                        help="validate an archive offline (default: current inventory)")
    action.add_argument("--prepare", action="store_true", help="reconstruct C without running it")
    ap.add_argument("--disable", action="append", default=[], metavar="NAME",
                    help="compare each --no-NAME separately with the same enabled build")
    ap.add_argument("--crc-tables", action="store_true",
                    help="request CRC tables before applying each control")
    ap.add_argument("-j", type=int, default=6)
    ap.add_argument("-o", type=Path, help="fresh compressed measurement archive")
    args = ap.parse_args()
    if args.j < 1:
        ap.error("worker count must be positive")
    if (args.disable and (args.host or args.prepare)) or (args.o and not args.check):
        ap.error("--disable requires --check or --saved, -o requires --check")
    if args.crc_tables and not args.check:
        ap.error("--crc-tables requires --check")
    if args.check and not args.crc_tables and set(args.disable) & {"crc-tables", *retention.CRC_CONTROLS}:
        ap.error("use --crc-tables to measure a CRC table control")
    controls = {"on": retention.MODES}
    for name in args.disable:
        if name == "on" or not re.fullmatch("[a-z0-9-]+", name):
            ap.error("expected an optimization name without the --no- prefix")
        if name in controls:
            ap.error(f"duplicate control {name}")
        controls[name] = retention.MODES
    if args.saved:
        rows = load(args.saved, controls)
    else:
        inputs = verified()
        if args.prepare:
            dest = WORK / "sources"
            dest.mkdir(parents=True, exist_ok=True)
            for case, code, _ in inputs:
                (dest / (case.name + ".c")).write_text(code)
                if case.stdin:
                    (dest / (case.name + ".stdin")).write_text(case.stdin)
            print(f"{len(inputs)} verified sources in {dest}")
            return
        if args.host:
            with ThreadPoolExecutor(args.j) as pool:
                list(pool.map(host, inputs))
            print(f"{len(inputs)} verified host outputs")
            return
        if os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().exists():
            ap.error("check ticks path and unset UC80_BENCH_FLAGS")
        rows = read(measure(inputs, controls, args.j, crc_tables=args.crc_tables), controls)
        prefix = "run-crc-tables-" if args.crc_tables else "run-"
        dest = args.o or WORK / (prefix + ("-".join(args.disable) or "on") + ".csv.gz")
        dest.parent.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix(".tmp")
        report.save(rows, temp)
        temp.replace(dest)
    print(f"{sum(r['status'] == 'PASS' for r in rows.values())}/{len(rows)} correct,"
          " known V7 exp differences excluded from scoring")
    if args.disable:
        lines = []
        for group, data in cohorts(rows):
            for name in args.disable:
                for mode in retention.MODES:
                    row = compare(data, name, mode)
                    reach = "Yes" if row[3] * 100 >= row[2] else "No"
                    lines.append([group, *row[:8], reach, *row[8:]])
        print(table(["Group", "Off control", "Mode", "Pairs", "Wins", "Losses", "Cycles saved",
                     "Bytes saved", "Mean ≥1%", "Wins ≥1%", "≥5% cases", "Reviewed ≥5%"],
                    lines, (3, 4, 5, 6, 7, 10, 11)))


if __name__ == "__main__":
    main()
