"""Check and summarize complete comparisons made with early.py."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import geometric_mean

from early import BENCH, FIELDS, GOLDEN, LIMIT, PEERS, cases
from run import image_end

HISTORY = ("uc80-0.8.0", "uc80-0.9.0", "uc80-0.10.3")
SAVED = BENCH / "results/early_unix.csv"
METRICS = {"size": "image", "speed": "cycles"}


def read_rows(paths, history=True):
    """Require a result (including failures) for every compiler on every input."""
    builds = ("uc80", *PEERS, *(HISTORY if history else ()))
    expected = {(case.name, cc, mode) for case in cases() for cc in builds
                for mode in (("default",) if cc == HISTORY[0] else METRICS)}
    return read_matrix(paths, expected)


def read_matrix(paths, expected):
    """Validate a specified set of (source, compiler, mode) measurements."""
    golden = json.loads(GOLDEN.read_text())
    kinds = {case.name: case.kind for case in cases()}
    if kinds.keys() != golden.keys():
        raise ValueError("reference inventory differs from source inventory")
    rows = {}
    for path in paths:
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                name = row["name"]
                key = name, row["compiler"], row["mode"]
                if key not in expected or key in rows:
                    raise ValueError(f"unexpected or duplicate result {key}")
                if row["source"] != golden[name]["sha256"] or row["kind"] != kinds[name]:
                    raise ValueError(f"input mismatch {key}")
                if row["status"] == "PASS":
                    image, bss, cycles = (int(row[k]) for k in ("image", "bss", "cycles"))
                    if min(image, cycles) <= 0 or bss < 0 or image_end(image, bss, 0) > LIMIT:
                        raise ValueError(f"invalid measurement {key}")
                elif row["cycles"] or row["status"] not in (
                        "BUILD", "BUILD-TIMEOUT", "NO-MAP", "TOO-BIG", "WRONG", "TIMEOUT"):
                    raise ValueError(f"invalid failure {key}")
                rows[key] = row
    missing = expected - rows.keys()
    if missing:
        raise ValueError(f"missing {len(missing)} results including {min(missing)}")
    return rows


def common(rows):
    names = {n for n, _, _ in rows}
    failed = {n for (n, _, _), r in rows.items() if r["status"] != "PASS"}
    return names - failed


def metric(rows, name, cc, mode):
    preset = "default" if cc == HISTORY[0] else mode
    return int(rows[name, cc, preset][METRICS[mode]])


def compare(rows, names, cc, peers, mode):
    """Lower is better. The fastest or smallest peer can change by program."""
    ratios = [metric(rows, n, cc, mode) / min(metric(rows, n, p, mode) for p in peers)
              for n in sorted(names)]
    wins = sum(x < 1 for x in ratios)
    ties = ratios.count(1)
    return wins, ties, len(names)-wins-ties, geometric_mean(ratios)


def summary(rows, target):
    """One line per historical source, with reasons for every exclusion."""
    writer = csv.writer(target, lineterminator="\n")
    writer.writerow(["program", "kind", "source", "included", "uc80_bytes", "peer_bytes",
                     "smallest_peer", "uc80_cycles", "peer_cycles", "fastest_peer", "failures"])
    shared = common(rows)
    for case in sorted(cases(), key=lambda c: c.name):
        name = case.name
        failures = [f"{cc} {mode} {r['status']}" for (n, cc, mode), r in rows.items()
                    if n == name and r["status"] != "PASS"]
        scores = []
        if name in shared:
            for mode in METRICS:
                best = min(metric(rows, name, cc, mode) for cc in PEERS)
                peers = [cc for cc in PEERS if metric(rows, name, cc, mode) == best]
                scores.extend([metric(rows, name, "uc80", mode), best, " / ".join(peers)])
        writer.writerow([name, case.kind, case.path, "yes" if name in shared else "no",
                         *(scores or [""] * 6), " | ".join(sorted(failures))])


def report(rows, history=True):
    shared = common(rows)
    groups = {c.name: c.kind if c.kind in ("command", "extract") else "library" for c in cases()}
    print("Common passes", len(shared), "of", len(groups))
    print("Excluded", " ".join(sorted(groups.keys()-shared)))
    print("Failures by compiler, preset and status")
    for key, n in sorted(Counter((c, m, r["status"]) for (_, c, m), r in rows.items()
                                 if r["status"] != "PASS").items()):
        print(*key, n)
    print("Group, programs, compiler, reference, mode, wins, ties, losses, geometric mean ratio")
    for kind in ("all", "command", "extract", "library"):
        names = {n for n in shared if kind == "all" or groups[n] == kind}
        if not names:
            continue
        comparisons = [("uc80", PEERS)]
        if kind == "all":
            comparisons.extend(("uc80", (peer,)) for peer in PEERS)
        if history:
            comparisons.extend((cc, (HISTORY[0],)) for cc in (*HISTORY[1:], "uc80"))
            if kind == "all":
                comparisons.extend((cc, PEERS) for cc in HISTORY)
        for cc, peers in comparisons:
            for mode in METRICS:
                w, t, l, gm = compare(rows, names, cc, peers, mode)
                print(kind, len(names), cc, "best" if peers == PEERS else peers[0],
                      mode, w, t, l, f"{gm:.5f}")
    for mode in METRICS:
        available = []
        for name in groups:
            if rows[name, "uc80", mode]["status"] != "PASS":
                continue
            peers = [metric(rows, name, cc, mode) for cc in PEERS
                     if rows[name, cc, mode]["status"] == "PASS"]
            if peers:
                available.append(metric(rows, name, "uc80", mode) / min(peers))
        if available:
            print("Any passing peer", mode, sum(r < 1 for r in available),
                  "wins in", len(available), "ratio", f"{geometric_mean(available):.5f}")
    if history:
        builds = (*HISTORY, "uc80")
        names = set(groups) - {n for (n, cc, _), r in rows.items()
                               if cc in builds and r["status"] != "PASS"}
        if names:
            for cc in builds[1:]:
                for mode in METRICS:
                    w, t, l, gm = compare(rows, names, cc, (HISTORY[0],), mode)
                    print("uc80-only", len(names), cc, HISTORY[0], mode, w, t, l, f"{gm:.5f}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="*", type=Path, default=[SAVED])
    p.add_argument("--current", action="store_true", help="compare six current compilers only")
    p.add_argument("-o", type=Path, help="write the checked, combined CSV")
    p.add_argument("--summary", type=Path, help="write one row per historical source")
    args = p.parse_args()
    rows = read_rows(args.paths, not args.current)
    if args.o:
        with args.o.open("w", newline="") as f:
            writer = csv.DictWriter(f, FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows[k] for k in sorted(rows))
    if args.summary:
        with args.summary.open("w", newline="") as f:
            summary(rows, f)
    report(rows, not args.current)


if __name__ == "__main__":
    main()
