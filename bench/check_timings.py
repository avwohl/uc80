"""Check the recorded comparisons, including missing and unsuccessful builds.

    python3 bench/check_timings.py
    python3 bench/check_timings.py --z80-bench local.json published.json

The latter also refreshes the Z80 Bench table from runs of the same harness.
The CP/M tables are produced separately by run.py and peer_tests.py.
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import check_z80_bench
import report
import run


def refresh_z80(local, published, destination):
    """Combine our two presets with all passing published Z80 peers."""
    if local["commit"] != published["commit"] or local["ticks"] != published["ticks"]:
        raise ValueError("Different harness or ticks revisions")
    if any(published["compilers"]["uc80"]["flags"]["z80"].values()):
        raise ValueError("Published uc80 flags changed. Review the default columns.")
    if check_z80_bench.check(local):
        raise ValueError("Local run failed its checks")
    own = {(r["bench"], r["preset"]): r for r in local["results"]
           if r["compiler"] == "uc80" and r["target"] == "z80"}
    accepted = defaultdict(list)
    for r in published["results"]:
        if r["target"] == "z80" and r["status"] == "ok":
            accepted[r["bench"]].append(r)
    rows = []
    for name, meta in sorted(local["benchmarks"].items()):
        if meta["tier"] == "cstd":
            continue
        row = dict(workload=name, tier=meta["tier"])
        for metric, preset in [("size", "minsize"), ("cycles", "speed")]:
            vals = accepted[name]
            baseline = {r[metric] for r in vals if r["compiler"] == "uc80"}
            if len(baseline) != 1:
                raise ValueError(f"{name} has no single published uc80 default for {metric}")
            peers = [r for r in vals if r["compiler"] != "uc80" and r.get(metric)]
            best = min(peers, key=lambda r: r[metric])
            row["uc80_default_" + metric] = baseline.pop()
            row["uc80_preset_" + metric] = own[name, preset][metric]
            row["best_peer_" + metric] = best[metric]
            row[metric + "_compiler"] = best["compiler"]
            row[metric + "_preset"] = best["preset"]
        rows.append(row)
    with destination.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def score(title, comparisons, expected, *, min_pairs=None):
    """Each entry contains the verified uc80 and best peer measurements."""
    wins = ties = losses = missing = 0
    for name in sorted(expected):
        actual, best = comparisons.get(name, (None, None))
        if not actual or actual < 0:
            print(f"{title} {name} has no valid uc80 result")
            missing += 1
        elif not best or best < 0:
            print(f"{title} {name} has no comparable peer")
        elif actual > best:
            print(f"{title} {name} used {actual:,} versus {best:,}")
            losses += 1
        elif actual == best:
            ties += 1
        else:
            wins += 1
    print(f"{title}    wins {wins}    ties {ties}    losses {losses}    missing uc80 results {missing}")
    needed = len(expected) if min_pairs is None else min_pairs
    return not losses and not missing and wins + ties >= needed


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def check(directory):
    z = read(directory / "z80_bench.csv")
    if len(z) != 17 or len({r["workload"] for r in z}) != 17:
        raise ValueError("Unexpected Z80 Bench workload count")
    ok = True
    for metric in ("cycles", "size"):
        pairs = {r["workload"]: (int(r["uc80_preset_" + metric]), int(r["best_peer_" + metric]))
                 for r in z}
        ok &= score("Z80 Bench " + metric, pairs, pairs)

    cases = defaultdict(dict)
    for r in read(directory / "peer_tests.csv"):
        if r["suite"] == "z88dk" and r["mode"] == "speed":
            cases[r["test"]][r["compiler"]] = int(r["cycles"]) if r["status"] == "OK" else None
    if len(cases) != 41:
        raise ValueError("Unexpected z88dk comparison count")
    pairs = {name: (vals.get("uc80"), min((v for c, v in vals.items() if c != "uc80" and v),
                                         default=None)) for name, vals in cases.items()}
    ok &= score("z88dk programs", pairs, cases)

    rows = {(r["program"], r["compiler"], r["mode"]): r
            for r in read(directory / "results.csv")}
    peers = {(name, timing): best for name, timing, _, best, *_ in report.fastest_peers(rows)}
    programs = run.load_manifest()["program"]
    for timing, tiers in (("region", (1, 2)), ("total", (3,))):
        expected = {p["name"] for p in programs if p["tier"] in tiers and p.get("kind") != "size-only"}
        pairs = {}
        for name in expected:
            r = rows.get((name, "uc80", "speed"))
            if r and r["status"] == "OK" and r["timing"] == timing:
                pairs[name] = int(r["cycles"]), peers.get((name, timing))
        # Two scripted applications have no successful reference execution
        # in the comparison snapshot. Still require both to pass locally.
        ok &= score("CP/M " + timing, pairs, expected, min_pairs=23 if timing == "total" else None)
    return ok


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=Path(__file__).resolve().parent / "results")
    parser.add_argument("--z80-bench", type=Path, nargs=2, metavar=("LOCAL", "PUBLISHED"))
    args = parser.parse_args()
    if args.z80_bench:
        local, published = [json.loads(p.read_text()) for p in args.z80_bench]
        refresh_z80(local, published, args.results / "z80_bench.csv")
    return 0 if check(args.results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
