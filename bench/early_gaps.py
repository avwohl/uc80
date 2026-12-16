"""Summarize verified six-compiler runs and per-instruction profiles offline."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import re
from statistics import geometric_mean

from early import BENCH, PEERS, cases
from early_markdown import table, program_link
from early_profile import FIELDS, GROUPS
from early_report import METRICS, common, compare, metric, read_rows

MATRIX = BENCH / "results/early_current.csv"
PROFILES = BENCH / "results/early_profile.csv"
REPORT = BENCH.parent / "docs/early_unix/current.md"
TOOLS = ("uc80", *PEERS)


def check_profiles(rows, records):
    """One profile per successful speed image. The VM column overlaps opcode groups."""
    expected = {(n, cc) for (n, cc, m), row in rows.items()
                if m == "speed" and row["status"] == "PASS"}
    profiles = {}
    for r in records:
        key = r["name"], r["compiler"]
        if key not in expected or key in profiles or set(r) != set(FIELDS):
            raise ValueError(f"unexpected or duplicate profile {key}")
        total = int(rows[r["name"], r["compiler"], "speed"]["cycles"])
        costs = {k: int(r[k]) for k in GROUPS}
        if (not re.fullmatch("[0-9a-f]{64}", r["binary"]) or int(r["cycles"]) != total
                or min(costs.values()) < 0 or sum(costs.values()) != total):
            raise ValueError(f"invalid profile {key}")
        if r["compiler"] == "uc80":
            costs["math_vm"] = int(r["math_vm"])
            if not 0 <= costs["math_vm"] <= total:
                raise ValueError(f"invalid math interpreter profile {key}")
        elif r["math_vm"]:
            raise ValueError(f"unexpected uc80 runtime profile {key}")
        profiles[key] = costs
    if expected != profiles.keys():
        raise ValueError(f"missing {len(expected - profiles.keys())} profiles")
    return profiles


def best(rows, name, mode):
    peers = [(metric(rows, name, cc, mode), cc) for cc in PEERS
             if rows[name, cc, mode]["status"] == "PASS"]
    if not peers:
        return None, []
    score = min(value for value, _ in peers)
    return score, [cc for value, cc in peers if value == score]


def against_best(rows, names, mode):
    """Any passing peer. Require uc80 to pass too, and keep all ties."""
    ratios = []
    for name in sorted(names):
        score, _ = best(rows, name, mode)
        if score and rows[name, "uc80", mode]["status"] == "PASS":
            ratios.append(metric(rows, name, "uc80", mode) / score)
    return [len(ratios), sum(r < 1 for r in ratios), ratios.count(1), sum(r > 1 for r in ratios),
            f"{geometric_mean(ratios):.3f}" if ratios else "—"]


def gap_table(rows, shared, names, profiles, mode):
    speed = mode == "speed"
    heading = ["Program", "All pass", "uc80", "Best peer", "Peer", "Ratio", "Cut needed"]
    if speed:
        heading += ["Indexed uc80", "Indexed peer", "Math VM"]
    gaps = []
    for n in names:
        if rows[n, "uc80", mode]["status"] != "PASS":
            continue
        own = metric(rows, n, "uc80", mode)
        target, peers = best(rows, n, mode)
        if target is None or own < target:
            continue
        line = [program_link(n), "yes" if n in shared else "no", own, " / ".join(peers),
                target, f"{own / target:.3f}", f"{1-target/own:.2%}"]
        if speed:
            line += [profiles[n, "uc80"]["indexed"],
                     " / ".join(str(profiles[n, cc]["indexed"]) for cc in peers),
                     profiles[n, "uc80"]["math_vm"]]
        gaps.append((own / target, n, line))
    return table(heading, [line for _, _, line in sorted(gaps, reverse=True)],
                 [2, *range(4, len(heading))])


def render(rows, profiles):
    shared = common(rows)
    if not shared:
        raise ValueError("no programs passed all builds")
    inventory = list(cases())
    names = {c.name for c in inventory}
    sections = [
        "# Six Z80 compilers on the early Unix programs",
        "[Analysis and reproduction](../peer_gaps.md) · [All builds](../../bench/results/early_current.csv) · "
        "[Cycle profiles](../../bench/results/early_profile.csv)",
        f"{len(names)} programs × {len(TOOLS)} compilers × two presets gave **{len(rows):,} builds**. "
        f"All twelve builds passed for **{len(shared)} programs**. The common set uses only the current "
        "matrix. Program links point to source paths and the earlier build history. "
        "The two tables at the end of this page give the new results for every input.",
        "The speed preset competes on cycles and the size preset on image bytes without BSS. "
        "Wins are strict. Ratios are geometric means of uc80 divided by the best passing peer on "
        "each input. Lower is better. The last two rows include every input where uc80 and at "
        "least one peer passed in the indicated preset.",
    ]
    groups = [("All twelve pass", shared)]
    for label, kind in (("Commands and games", "command"), ("Extracts", "extract"),
                        ("Library drivers", "library")):
        group = {c.name for c in inventory
                 if (c.kind if c.kind in ("command", "extract") else "library") == kind}
        groups.append((label, shared & group))
    groups.append(("Any passing peer", names))
    sections.append(table(["Set", "Metric", "Pairs", "Won", "Tied", "Lost", "Ratio"],
                          [[label, field, *against_best(rows, group, mode)]
                           for label, group in groups for mode, field in METRICS.items()],
                          (2, 3, 4, 5, 6)))
    sections += ["## Results by compiler",
                 "Pass counts cover the entire inventory. The last two columns count each compiler’s "
                 "outright first places on the common set. Equal leaders share no outright win."]
    def count(cc, mode):
        return sum(rows[n, cc, mode]["status"] == "PASS" for n in names)

    def wins(cc, mode):
        return sum(all(metric(rows, n, cc, mode) < metric(rows, n, rival, mode)
                       for rival in TOOLS if rival != cc) for n in shared)

    sections.append(table(["Compiler", "Speed passes", "Size passes", "Fastest", "Smallest"],
                          [[cc, count(cc, "speed"), count(cc, "size"), wins(cc, "speed"),
                            wins(cc, "size")] for cc in TOOLS], (1, 2, 3, 4)))
    pairs = []
    for cc in PEERS:
        for mode, field in METRICS.items():
            w, t, loss, ratio = compare(rows, shared, "uc80", (cc,), mode)
            pairs.append([cc, field, w, t, loss, f"{ratio:.3f}"])
    sections += ["### Head to head on the common set",
                 table(["Peer", "Metric", "uc80 won", "Tied", "uc80 lost", "uc80 / peer"],
                       pairs, (2, 3, 4, 5))]
    sections += ["## Where a peer matched or beat uc80",
                 "Each row uses the best correct peer for that metric. The ratio divides uc80’s "
                 "measurement by the peer’s. The cut needed to tie divides the gap by uc80’s "
                 "measurement. ‘All pass’ means the program belongs to the twelve-build common set.",
                 "### Speed",
                 f"All {len(profiles)} successful speed builds reproduced their exact output and "
                 "cycle counts under profiling. Indexed columns count cycles spent on memory operands "
                 "through IX or IY with displacement. Math VM counts cycles inside uc80’s math "
                 "interpreter, excluding external callees. The two categories overlap. Neither is "
                 "an estimate of savings.",
                 gap_table(rows, shared, names, profiles, "speed"),
                 "### Size", gap_table(rows, shared, names, profiles, "size")]
    failures = []
    for n in sorted(names - shared):
        groups = {}
        for cc in TOOLS:
            for mode in METRICS:
                status = rows[n, cc, mode]["status"]
                if status != "PASS":
                    groups.setdefault((cc, status), []).append(mode)
        failures.append([program_link(n), ", ".join(
            f"{cc} ({'both' if len(modes) == 2 else modes[0]}) {status}"
            for (cc, status), modes in groups.items())])
    problems = Counter(r["status"] for r in rows.values() if r["status"] != "PASS")
    sections += ["## Unscored builds",
                 f"**{sum(problems.values())}** builds received no timing. "
                 + ", ".join(f"{k} {v}" for k, v in sorted(problems.items())) + ".",
                 table(["Program", "Compiler, preset and outcome"], failures)]
    for mode, field in METRICS.items():
        sections += [f"## All {field} results", "Failures show the recorded outcome in place of a score."]
        values = []
        for n in sorted(names):
            row = [program_link(n)]
            for cc in TOOLS:
                item = rows[n, cc, mode]
                row.append(item[field] if item["status"] == "PASS" else item["status"])
            values.append(row)
        sections.append(table(["Program", *TOOLS], values, range(1, len(TOOLS)+1)))
    return "\n\n".join(sections) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--matrix", type=Path, default=MATRIX)
    ap.add_argument("--profiles", type=Path, default=PROFILES)
    ap.add_argument("--check", action="store_true", help="compare with the committed Markdown")
    args = ap.parse_args()
    rows = read_rows([args.matrix], history=False)
    with args.profiles.open(newline="") as f:
        profiles = check_profiles(rows, csv.DictReader(f))
    text = render(rows, profiles)
    if args.check:
        if text != REPORT.read_text():
            ap.error("the six-compiler report differs from the measured results")
        print(f"Verified {len(rows)} builds, {len(profiles)} profiles and the Markdown report")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
