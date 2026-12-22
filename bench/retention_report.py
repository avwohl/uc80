"""Validate paired builds and apply the retention thresholds. See docs/optimization_policy.md."""

import argparse
import csv
import gzip
import io
import json
import re
from dataclasses import dataclass
from statistics import geometric_mean

import check_loop_ir
import early
import early_report
from early_markdown import table
from retention import (
    CONTROLS,
    FIELDS,
    LIVE_CONTROLS,
    LIVE_SPECS,
    MODES,
    PASS_CONTROLS,
    PEER_CONTROLS,
    RELEASE_CONTROLS,
    WORK,
    checksum,
    latest_compiler_change,
)
from retention_policy import general_pass

SAVED = early.BENCH / "results/retention.csv.gz"
LOOP_SAVED = early.BENCH / "results/loop_ir.csv.gz"
PEER_SAVED = early.BENCH / "results/peer_improvements.csv.gz"
REPORT = early.BENCH.parent / "docs/early_unix/retention.md"
PEER_REPORT = REPORT.with_name("peer_improvements.md")
PASS_SAVED = SAVED.with_name("peer_passes.csv.gz")
PASS_REPORT = REPORT.with_name("peer_passes.md")
SNAPSHOTS = ((PEER_CONTROLS, PEER_SAVED, PEER_REPORT),
             (PASS_CONTROLS, PASS_SAVED, PASS_REPORT))
METRIC = {"speed": "cycles", "size": "image"}
MODBUS_SOURCE = "5c70a43b71db582b5c98554dbb531ba9d4a8c2c626dd8d718244a5ae5f06281f"

# Record reviewed independent implementations here if a specialized control
# reaches the numerical threshold on at least three candidates. Never count
# variants of the same code as independent programs.
INDEPENDENT = {
    ("loop-ir", "speed"): tuple("ir-" + n for n in check_loop_ir.INDEPENDENT),
    ("crc-tables", "speed"): tuple("ir-" + n for n in check_loop_ir.INDEPENDENT),
    # Sensor CRC8, flight CRC16-CCITT and the reflected Modbus update.
    ("loop-ir-regs", "speed"): ("ir-sensor", "ir-flight", "modbus"),
    # Count just one of the three BSD libc routines with related drivers.
    ("byte-transfer", "speed"): ("colcrt", "s_cat", "memcpy"),
    # V7 terminator, BSD bounded forward search and musl reverse search.
    # Embedded Artistry's strrchr uses the same reverse search as memrchr.
    ("scan-loops", "speed"): ("index", "memchr", "lib-memrchr"),
    # Count one path algorithm and one matrix generator.
    ("row-reuse", "speed"): ("algo-62", "ex-knapsack", "uri-1478", "lc-410"),
    ("array-sum", "speed"): ("algo-2256", "lc-467", "rc-equilibrium-index"),
    # Roman numerals, a phone number, a substitution cipher and nucleotide counts.
    ("string-length", "speed"): ("algo-13", "ex-phone-number", "ex-atbash-cipher",
                                 "ex-nucleotide-count"),
    # A square test, divisor sums, prime factors and enumeration of triangles.
    ("square-step", "speed"): ("algo-367", "lc-507", "rc-semiprime", "rc-law-of-cosines-triples"),
    # Frequencies, seats, boats, sign changes and the largest product.
    ("qsort-wr", "speed"): ("algo-1207", "lc-2037", "lc-881", "lc-1005", "lc-628"),
    ("qsort-wr", "size"): ("algo-1207", "lc-2037", "lc-881", "lc-1005", "lc-628"),
}
SUPPLEMENTS = {"modbus", *("ir-" + n for n in check_loop_ir.REFERENCES)}


def references():
    refs = json.loads(early.GOLDEN.read_text())
    inventory = {case.name: case.kind for case in early.cases()}
    if inventory.keys() != refs.keys():
        raise ValueError("Unix inventory differs from reference programs")
    refs["modbus"] = {"sha256": MODBUS_SOURCE, "output": "ecfe\n"}
    inventory["modbus"] = "library"
    return {name: (inventory[name], r["sha256"], early.digest(r["output"]))
            for name, r in refs.items()}


def read_rows(records, controls, *, supplements=False, inventory=None, prefix="policy-"):
    # Historical archives keep their original denominator. New studies may
    # supply a separately verified inventory of (kind, source, output).
    refs = references() if inventory is None else dict(inventory)
    if supplements:
        refs.update({"ir-" + name: ("extract", sha, early.digest(output))
                     for name, (sha, output) in check_loop_ir.REFERENCES.items()})
    expected = {(control, mode, case)
                for control, modes in controls.items() for mode in modes for case in refs}
    rows = {}
    for r in records:
        if not r["compiler"].startswith(prefix):
            raise ValueError("unknown compiler label")
        key = r["compiler"].removeprefix(prefix), r["mode"], r["name"]
        if key not in expected or key in rows:
            raise ValueError(f"duplicate or unexpected result {key}")
        kind, src, want = refs[key[-1]]
        if r["source"] != src or r["kind"] != kind:
            raise ValueError(f"source mismatch {key}")
        if r["status"] == "PASS":
            if (r["output"] != want or not re.fullmatch("[0-9a-f]{64}", r["binary"])
                    or min(int(r["image"]), int(r["cycles"])) <= 0 or int(r["bss"]) < 0
                    or early.image_end(int(r["image"]), int(r["bss"]), 0) > early.LIMIT):
                raise ValueError(f"invalid measurement {key}")
        elif r["cycles"] or r["status"] not in {
            "BUILD", "BUILD-TIMEOUT", "NO-MAP", "TOO-BIG", "WRONG", "TIMEOUT"
        }:
            raise ValueError(f"invalid failure {key}")
        rows[key] = r
    missing = expected - rows.keys()
    if missing:
        raise ValueError(f"missing {len(missing)} results including {min(missing)}")
    return rows


def load(names, saved=False):
    specs = CONTROLS if saved else LIVE_SPECS
    controls = {"on": MODES, **{n: specs[n].modes for n in names}}
    if saved:
        for group, path, _ in SNAPSHOTS:
            if not names or not set(names) <= group.keys():
                continue
            # Even when inspecting just one control, validate the complete snapshot.
            inventory = {"on": MODES, **{n: c.modes for n, c in group.items()}}
            with gzip.open(path, "rt", newline="") as f:
                rows = read_rows(csv.DictReader(f), inventory, supplements=True)
            return {k: row for k, row in rows.items() if k[0] in controls}
        current = tuple(names) == ("loop-ir",)
        with gzip.open(LOOP_SAVED if current else SAVED, "rt", newline="") as f:
            return read_rows(csv.DictReader(f), controls, supplements=current)
    rows = {}
    modified = latest_compiler_change()
    for name, modes in controls.items():
        path = WORK / (name + ".csv")
        if path.with_suffix(".tmp").exists():
            raise ValueError(f"unfinished control {name}")
        if path.stat().st_mtime_ns < modified:
            raise ValueError(f"stale control {name}, rerun against the current compiler")
        with path.open(newline="") as f:
            rows.update(read_rows(csv.DictReader(f), {name: modes}, supplements=True))
    return rows


def save(rows, path):
    buf = io.StringIO()
    out = csv.DictWriter(buf, FIELDS, lineterminator="\n")
    out.writeheader()
    # Group a program's builds together so repeated measurements compress well.
    out.writerows(rows[k] for k in sorted(rows, key=lambda k: (k[2], k[1], k[0])))
    path.write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))


@dataclass
class Result:
    control: str
    mode: str
    pairs: dict
    changed: list
    problems: list
    excluded: list
    publication: str = ""

    @property
    def category(self):
        spec = CONTROLS.get(self.control) or LIVE_SPECS[self.control]
        return spec.category

    @property
    def unix(self):
        return [pair for name, pair in self.pairs.items() if name not in SUPPLEMENTS]

    @property
    def qualifying(self):
        return {name for name, (a, b) in self.pairs.items() if 100*a <= 95*b}

    @property
    def independent(self):
        return self.qualifying.intersection(INDEPENDENT.get((self.control, self.mode), ()))

    @property
    def decision(self):
        if self.problems or not self.unix:
            return "Invalid"
        if self.category == "general":
            if general_pass(self.unix):
                return "Meets"
            return "Published" if self.publication else "Below"
        if len(self.qualifying) < 3:
            return "Below"
        return "Meets" if len(self.independent) >= 3 else "Review"

    @property
    def accepted(self):
        return self.decision in ("Meets", "Published")

    def summary(self):
        pairs = self.unix
        reduction = 1 - geometric_mean(a/b for a, b in pairs) if pairs else None
        return [f"`{self.control}`", self.mode, self.category,
                len(pairs), sum(a < b for a, b in pairs), sum(a > b for a, b in pairs),
                f"{reduction:.3%}" if reduction is not None else "—",
                len(self.qualifying), self.decision]


def evaluate(rows, control, mode, *, controls=CONTROLS, enabled="on"):
    spec = controls.get(control)
    publication = spec.publication if spec and spec.category == "general" else ""
    result = Result(control, mode, {}, [], [], [], publication)
    for name in sorted(n for c, m, n in rows if c == enabled and m == mode):
        a, b = (rows[c, mode, name] for c in (enabled, control))
        if a["status"] != "PASS" or b["status"] != "PASS":
            if (name == "exp" and a["status"] == b["status"] == "WRONG"
                    and a["output"] == b["output"] == checksum(early.KNOWN / "exp.txt")):
                result.excluded.append(name)
            else:
                result.problems.append(f"{name} enabled {a['status']}, disabled {b['status']}")
            continue
        if a["binary"] == b["binary"] and any(a[k] != b[k] for k in ("cycles", "image", "bss")):
            raise ValueError(f"inconsistent results for identical binary {control}/{mode}/{name}")
        result.pairs[name] = tuple(int(r[METRIC[mode]]) for r in (a, b))
        if a["binary"] != b["binary"]:
            result.changed.append([f"`{control}`", mode, name, a["cycles"], b["cycles"],
                                   a["image"], b["image"]])
    return result


def results(rows, names, controls=CONTROLS):
    return [evaluate(rows, name, mode, controls=controls)
            for name in names for mode in controls[name].modes]


def peer_comparison(rows, *, rerun=False):
    """Compare the combined build with the unchanged historical peer matrix."""
    path = early_report.SAVED.with_name("early_current.csv") if rerun else early_report.SAVED
    version = "d385b78" if rerun else "0.10.4"
    baseline = early_report.read_rows([path], history=not rerun)
    shared = early_report.common(baseline)
    names = {c.name for c in early.cases()}
    totals, contest, comparisons = [], [], []
    for mode, field in METRIC.items():
        new, old = {}, {}
        for n in names:
            a, b = rows["on", mode, n], baseline[n, "uc80", mode]
            if a["source"] != b["source"] or a["status"] != b["status"]:
                raise ValueError(f"check the historical comparison for {n}/{mode}")
            if a["status"] == "PASS":
                new[n], old[n] = int(a[field]), int(b[field])
        pairs = [(new[n], old[n]) for n in sorted(new)]
        totals.append([field, len(pairs), sum(a < b for a, b in pairs),
                       sum(a > b for a, b in pairs),
                       f"{1 - geometric_mean(a/b for a, b in pairs):.3%}"])
        best = {n: min((early_report.metric(baseline, n, cc, mode), cc)
                       for cc in early.PEERS) for n in shared}
        for label, values in ((version, old), ("Combined", new)):
            ratios = [values[n] / best[n][0] for n in sorted(shared)]
            contest.append([field, label, len(ratios), sum(r < 1 for r in ratios),
                            f"{geometric_mean(ratios):.3f}"])
        lines = []
        for n, (score, cc) in best.items():
            if max(old[n], new[n]) >= score:
                lines.append((new[n] / score, [f"[{n}](builds.md#{n})", old[n], new[n],
                                               cc, score, f"{new[n]/score:.3f}"]))
        comparisons += ["### Speed comparisons" if mode == "speed" else "### Image size comparisons",
                        table(["Program", version, "Combined", "Best peer", "Peer result", "Ratio"],
                              [r for _, r in sorted(lines, reverse=True)], (1, 2, 4, 5))]
    sections = [f"## Combined changes compared with {version}",
                "All correct Unix pairs, with ties included in the geometric mean.",
                table(["Metric", "Pairs", "Improved", "Regressed", "Mean reduction"],
                      totals, (1, 2, 3, 4)),
                "## Comparison with the five peers",
                "Only the programs that passed every build in the [historical matrix]"
                f"(../../bench/results/{path.name}) enter this comparison. Wins are "
                "strict. The ratio is the geometric mean of uc80 divided by the best "
                "peer for each program. Lower is better. The detailed tables include every "
                "program where a peer matched or beat either uc80 build.",
                table(["Metric", "Build", "Programs", "Wins", "Ratio"],
                      contest, (2, 3, 4))]
    return sections + comparisons


def render(rows, checks):
    passed = sum(r.decision == "Meets" for r in checks)
    published = sum(r.decision == "Published" for r in checks)
    failed = sum(r.decision == "Below" for r in checks)
    pending = len(checks) - passed - failed - published
    controls = {r.control for r in checks}
    peers = controls == PEER_CONTROLS.keys()
    passes = controls == PASS_CONTROLS.keys()
    inputs = len({n for c, _, n in rows if c == "on" and n not in SUPPLEMENTS})
    unchanged = sum(not (r.problems or r.changed) for r in checks)
    if any(name.startswith("ir-") for _, _, name in rows):
        compiler = "the working compiler"
        links = "[Loop IR](../loop_ir.md)"
        if peers:
            compiler = "the peer comparison"
            links = ("[Analysis](../peer_improvements.md) · "
                     "[Build records](../../bench/results/peer_improvements.csv.gz)")
        if passes:
            compiler = "the six-compiler follow-up"
            links = ("[Analysis](../peer_passes.md) · [Original comparison](current.md) · "
                     "[Build records](../../bench/results/peer_passes.csv.gz)")
        source = ""
        extra = "ModbusMaster driver and four loop extracts"
    else:
        compiler = "uc80 0.10.4"
        links = ("[Release comparison](audit.md) · "
                 "[Build records](../../bench/results/retention.csv.gz)")
        source = ("16 December 2026. The compiler source is [uc80 0.10.4](https://github.com/avwohl/uc80/"
                  "tree/3008722798167bd3c8538e660bd8e8c381ace2fc), with Python 3.15, uc_core 0.5.0, "
                  "upeepz80 0.2.8, um80 0.4.4 and z88dk-ticks 2.5. ")
        extra = "ModbusMaster driver"
    summary = (f"We tested {len(controls)} compiler decisions. Of {len(checks)} optimization and preset "
               f"combinations, **{passed} met the measured "
               "rule, " + (f"{published} qualified as published methods, " if published else "")
               + f"{failed} fell short and {pending} required further review**.")
    if unchanged:
        summary += f" In {unchanged} comparisons all correctly executing binaries were identical."
    if failed:
        summary += " A shortfall alone does not establish that a rule targets a benchmark."
    if passes:
        review = ("All three changes are general optimizations. Each must improve its "
                  "preset's geometric mean by at least 1% with no correctness regressions. "
                  "The [controls](../../bench/retention.py) keep the other passes enabled.")
    elif peers:
        review = ("The [source review](../peer_improvements.md#what-changed) explains "
                  "which inputs can be evaluated at compile time and which three byte "
                  "transfer examples count as independent. The [control list]"
                  "(../../bench/retention.py) shows how to disable each optimization.")
    else:
        review = ("The controls cover the loop recognizers and selected code generation, runtime "
                  "and preset decisions in [the control list](../../bench/retention.py). "
                  "The check does not cover every compiler transformation. Source review remains "
                  "necessary even for a measured pass. See the [source review and Z80 Bench checks]"
                  "(review.md) and the [multiply routine breakdown](multiply.md).")
    sections = [
        f"# Individual optimization checks for {compiler}",
        f"[Retention policy](../optimization_policy.md) · {links}",
        summary,
        f"{source}The experiment used {len(rows):,} builds. Each disabled build changes one "
        "decision in a temporary copy of the compiler. The enabled builds are shared.",
        f"Each row covers all {inputs} Unix inputs with the indicated preset. Wins and losses count "
        "Unix programs using fewer or more cycles for speed, or image bytes for size. "
        "Ties stay in the geometric mean. The ≥5% column also includes the separate "
        f"{extra}. Benchmark scores never enter either threshold.",
        review,
        table(["Control", "Preset", "Kind", "Unix pairs", "Wins", "Losses", "Mean reduction",
               "≥5%", "Decision"], [r.summary() for r in checks], (3, 4, 5, 6, 7)),
    ]
    excluded = sum(len(r.excluded) for r in checks)
    if excluded:
        sections.append(f"The same known V7 `exp` output mismatch occurred on both sides of "
                        f"{excluded} comparisons. It contributes no score. No other failure "
                        "is eligible for this exclusion.")
    problems = [f"- {r.control} ({r.mode}) {p}" for r in checks for p in r.problems]
    if problems:
        sections += ["## Invalid comparisons", "\n".join(problems)]
    else:
        sections.append("No new build, execution or output failure appeared in these comparisons.")
    if peers or passes:
        sections.extend(peer_comparison(rows, rerun=passes))
    sections += ["## Changed executables",
                 "All correctly executing pairs with different binary hashes are shown. "
                 "On means enabled, off means disabled. Both cycle counts and image sizes "
                 "are reported so that tradeoffs are visible.",
                 table(["Control", "Preset", "Program", "Cycles on", "Cycles off", "Bytes on",
                        "Bytes off"], [x for r in checks for x in r.changed], (3, 4, 5, 6))]
    return "\n\n".join(sections) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("controls", nargs="*", help="check selected controls from fresh builds")
    ap.add_argument("--check", action="store_true", help="fail if any measured rule is unmet")
    source = ap.add_mutually_exclusive_group()
    source.add_argument("--saved", action="store_true", help="read a recorded audit")
    source.add_argument("--write", action="store_true", help="save results and, for full runs, Markdown")
    args = ap.parse_args()
    if set(args.controls) - set(CONTROLS if args.saved else LIVE_CONTROLS):
        ap.error("unknown or retired control")
    if len(set(args.controls)) != len(args.controls):
        ap.error("duplicate control")
    snapshot = None
    if args.controls and (args.write or args.saved) and args.controls != ["loop-ir"]:
        snapshot = next((s for s in SNAPSHOTS if set(args.controls) <= s[0].keys()), None)
        if not snapshot:
            ap.error("choose controls from one snapshot, loop-ir, or omit names for the whole audit")
        if args.write and set(args.controls) != snapshot[0].keys():
            ap.error("include all controls in the snapshot when recording this audit")
        args.controls = [n for n in snapshot[0] if n in args.controls]
    names = args.controls or (RELEASE_CONTROLS if args.saved else list(LIVE_CONTROLS))
    rows = load(names, args.saved)
    # The historical peer trial measured known arguments in both presets.
    checks = (results(rows, names, snapshot[0]) if args.saved and snapshot
              else results(rows, names, CONTROLS if args.saved else LIVE_SPECS))
    if args.write:
        # Never overwrite the historical comparison with results for a different compiler.
        if snapshot:
            save(rows, snapshot[1])
            snapshot[2].write_text(render(rows, checks))
        elif args.controls:
            save(rows, LOOP_SAVED)
        else:
            save(rows, SAVED.with_name("retention_current.csv.gz"))
            REPORT.with_name("retention_current.md").write_text(render(rows, checks))
    for r in checks:
        print(*r.summary())
        for problem in r.problems:
            print(" ", problem)
    return int(any(r.problems or (args.check and not r.accepted) for r in checks))


if __name__ == "__main__":
    raise SystemExit(main())
