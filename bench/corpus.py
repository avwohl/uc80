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
from early_markdown import table
from early_unix.ports import Case
import modern
import retention
import retention_report as report

WORK = early.ROOT / "expanded"
GOLDEN = early.BENCH / "modern/golden.json"
SAVED = early.BENCH / "results/corpus.csv.gz"


def references():
    old = report.references()
    del old["modbus"]
    for name, ref in json.loads(GOLDEN.read_text()).items():
        family = name.partition("-")[0]
        if name in old or family not in modern.ARCHIVES or not ref["output"].strip():
            raise ValueError(f"invalid reference {name}")
        old[name] = (family, ref["sha256"], early.digest(ref["output"]))
    return old


def programs():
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


def verified():
    expected = references()
    inputs = list(programs())
    for case, code, output in inputs:
        if expected.pop(case.name, None) != (case.kind, early.digest(code), early.digest(output)):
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
    if early.host(src) != want:
        raise ValueError(f"host output changed for {case.name}")


class Compiler(early.LocalUc80):
    # Some Exercism test runners exceed half a billion emulated T-states.
    # Give ticks time on busy hosts. The cycle counter is unchanged.
    run_timeout = 60

    def __init__(self, control):
        self.control = control

    def _flags(self, mode):
        return super()._flags(mode) + ([] if self.control == "on" else ["--no-" + self.control])

    def build(self, sources, defines, includes, work, mode):
        # The assertion handler embeds __FILE__. Neither the length of a
        # control name nor the checkout path should change measured bytes.
        names = [source.relative_to(work) for source in sources]
        return super().build(names, defines, includes, work, mode)


def measure(inputs, controls, workers, *, label="corpus"):
    prefix = label + "-" + ("-".join(controls) + "-" if len(controls) > 1 else "")
    jobs = [(case, src, Compiler(key), mode, prefix + key, output)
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


def read(records, controls):
    rows = report.read_rows(records, controls, inventory=references())
    for (control, mode, name), row in rows.items():
        if row["status"] == "PASS":
            continue
        if not (name == "exp" and row["status"] == "WRONG"
                and row["output"] == retention.checksum(early.KNOWN / "exp.txt")):
            raise ValueError(f"unexpected failure {name}/{control}/{mode} {row['status']}")
    return rows


def load(path, controls):
    with gzip.open(path, "rt", newline="") as f:
        return read(csv.DictReader(f), controls)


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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    action = ap.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true", help="build and run both presets")
    action.add_argument("--host", action="store_true", help="check native outputs without updating")
    action.add_argument("--saved", type=Path, nargs="?", const=SAVED,
                        help="validate an archive offline (default: pre-trial baseline)")
    action.add_argument("--prepare", action="store_true", help="reconstruct C without running it")
    ap.add_argument("--disable", help="pair with --no-NAME, leaving all other settings fixed")
    ap.add_argument("-j", type=int, default=6)
    ap.add_argument("-o", type=Path, help="fresh compressed measurement archive")
    args = ap.parse_args()
    if args.j < 1:
        ap.error("worker count must be positive")
    if (args.disable and (args.host or args.prepare)) or (args.o and not args.check):
        ap.error("--disable requires --check or --saved, -o requires --check")
    controls = {"on": retention.MODES}
    if args.disable:
        if args.disable == "on" or not re.fullmatch("[a-z0-9-]+", args.disable):
            ap.error("expected an optimization name without the --no- prefix")
        controls[args.disable] = retention.MODES
    if args.saved:
        rows = load(args.saved, controls)
    else:
        inputs = verified()
        if args.prepare:
            dest = WORK / "sources"
            dest.mkdir(parents=True, exist_ok=True)
            for case, code, _ in inputs:
                (dest / (case.name + ".c")).write_text(code)
            print(f"{len(inputs)} verified sources in {dest}")
            return
        if args.host:
            with ThreadPoolExecutor(args.j) as pool:
                list(pool.map(host, inputs))
            print(f"{len(inputs)} verified host outputs")
            return
        if os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().exists():
            ap.error("check ticks path and unset UC80_BENCH_FLAGS")
        rows = read(measure(inputs, controls, args.j), controls)
        dest = args.o or WORK / ("run-" + (args.disable or "on") + ".csv.gz")
        dest.parent.mkdir(parents=True, exist_ok=True)
        temp = dest.with_suffix(".tmp")
        report.save(rows, temp)
        temp.replace(dest)
    print(f"{sum(r['status'] == 'PASS' for r in rows.values())}/{len(rows)} correct,"
          " known V7 exp differences excluded from scoring")
    if args.disable:
        print(table(["Off control", "Mode", "Pairs", "Wins", "Losses", "Cycles saved",
                     "Bytes saved", "≥1%", "≥5% cases", "Reviewed ≥5%"],
                    [compare(rows, args.disable, mode) for mode in retention.MODES],
                    (2, 3, 4, 5, 6, 8, 9)))


if __name__ == "__main__":
    main()
