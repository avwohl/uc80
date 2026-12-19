"""Compare uc80 with five Z80 compilers on every verified CP/M input."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import gzip
import json
import os
from pathlib import Path

import corpus
import early
from early_markdown import table
import retention
import retention_report

SAVED = corpus.SAVED.with_name("corpus_peers.csv.gz")
FULL = SAVED.with_name("speed_peers.csv.gz")
REPORT = SAVED.parents[2] / "docs/corpus_peer_results.md"
TOOLS = ("uc80", *early.PEERS)
LABELS = dict(zip(TOOLS, ("uc80", "LLVM-Z80", "80cc", "zsdcc", "SDCC", "sccz80")))
METRIC = {"speed": "cycles", "size": "image"}


class Target:
    """Use the same filename in assertions and the same ticks limit for every compiler."""
    run_timeout = corpus.Compiler.run_timeout

    def __init__(self, tool):
        self.tool = tool

    def build(self, sources, defines, includes, work, mode):
        return self.tool.build([s.relative_to(work) for s in sources], defines, includes, work, mode)


def measure(workers, *, full=False):
    tools = (early.LocalUc80(), early.LLVM(), early.Eighty(), early.Classic("zsdcc"),
             early.Sdcc(), early.Classic("sccz80"))
    if os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file():
        raise ValueError("check ticks path and unset UC80_BENCH_FLAGS")
    for tool in tools:
        if not tool.available():
            raise ValueError(f"{tool.name} unavailable")
    inputs = corpus.verified(original=not full)
    # The two SDCC builds of cb can use the full build allowance.
    inputs.sort(key=lambda x: x[0].name != "cb")
    jobs = [(case, src, Target(tool), mode, "matrix-" + tool.name, want)
            for case, src, want in inputs for tool in tools for mode in METRIC]
    with ThreadPoolExecutor(workers) as pool:
        tasks = [pool.submit(retention.measure, job) for job in jobs]
        for i, task in enumerate(as_completed(tasks), 1):
            row = task.result()
            row["compiler"] = row["compiler"].removeprefix("matrix-")
            if i % 100 == 0 or i == len(tasks):
                print(f"{i}/{len(tasks)}", flush=True)
            yield {k: str(row.get(k, "")) for k in retention.FIELDS}


def validate(records, *, full=False):
    """Require a result for every compiler, preset and input, including failures."""
    inventory = corpus.references() if full else corpus.original_references()
    return retention_report.read_rows(records, {c: tuple(METRIC) for c in TOOLS},
                                      inventory=inventory, prefix="")


def load(path=None, *, full=False):
    if path is None:
        path = FULL if full else SAVED
    with gzip.open(path, "rt", newline="") as f:
        return validate(csv.DictReader(f), full=full)


def score(rows, mode, name, peers=early.PEERS):
    """Take the minimum *correct* peer measurement. Never credit an untested win."""
    field = METRIC[mode]
    own = rows["uc80", mode, name]
    values = {cc: int(rows[cc, mode, name][field]) for cc in peers
              if rows[cc, mode, name]["status"] == "PASS"}
    best = min(values.values(), default=None)
    ours = int(own[field]) if own["status"] == "PASS" else None
    if ours is None:
        outcome = "uc80 failed"
    elif best is None:
        outcome = "No peer"
    else:
        outcome = "Win" if ours < best else "Tie" if ours == best else "Loss"
    return outcome, ours, best, [LABELS[c] for c in values if values[c] == best]


def counts(rows, mode, names, peers=early.PEERS):
    result = Counter(score(rows, mode, n, peers)[0] for n in names)
    return [result[k] for k in ("Win", "Tie", "Loss", "No peer", "uc80 failed")]


def summary(rows):
    names = sorted(n for c, m, n in rows if c == "uc80" and m == "speed")
    shared = set(names) - {n for (_, _, n), r in rows.items() if r["status"] != "PASS"}
    modern = json.loads(corpus.GOLDEN.read_text())
    original = corpus.original_references().keys()
    groups = {"Early Unix": original - modern.keys(), "Modern C": set(modern)}
    added = set(names) - original
    if added:
        groups["Added"] = added
    totals, individual, coverage = [], [], []
    for mode in METRIC:
        complete = [n for n in names if all(rows[cc, mode, n]["status"] == "PASS" for cc in TOOLS)]
        for title, group in (("Best passing peer", names), *groups.items(),
                             ("All six pass this preset", complete),
                             ("All six pass both presets", shared)):
            totals.append([mode, title, len(group), *counts(rows, mode, group)])
        pairings = []
        for cc in TOOLS:
            statuses = Counter(rows[cc, mode, n]["status"] for n in names)
            coverage.append([mode, LABELS[cc], *(statuses[k] for k in (
                "PASS", "BUILD", "BUILD-TIMEOUT", "NO-MAP", "TOO-BIG", "TIMEOUT", "WRONG"))])
            if cc == "uc80":
                continue
            wins, ties, losses, missing, failed = counts(rows, mode, names, (cc,))
            record = [wins + ties + losses, wins, ties, losses, missing + failed]
            individual.append([mode, LABELS[cc], *record])
            pairings.append(record)
        individual.append([mode, "**All pairings**", *map(sum, zip(*pairings))])
    return "\n\n".join([
        "## Best peer on each program",
        table(["Preset", "Comparison", "Inputs", "Wins", "Ties", "Losses", "No peer", "uc80 failed"],
              totals, range(2, 8)),
        "## Head to head",
        "Each row uses all inputs on which both compilers returned the expected output. "
        "A program can contribute up to five comparisons to the aggregate.",
        table(["Preset", "Peer", "Pairs", "Wins", "Ties", "Losses", "Unscored"],
              individual, range(2, 7)),
        "## Coverage",
        "Build includes compile and link failures. Wrong means the program produced different "
        "output. A failure here can reflect the dialect, target data types, runtime library "
        "or driver. The measurements alone do not identify the cause.",
        table(["Preset", "Compiler", "Pass", "Build", "Build timeout", "No map", "Too big",
               "Run timeout", "Wrong"], coverage, range(2, 9)),
    ])


def gaps(rows, limit):
    """Rank losses by the fraction of cycles or bytes that uc80 must save to tie."""
    lines = []
    for mode in METRIC:
        losses = []
        for cc, preset, name in rows:
            if cc != "uc80" or preset != mode:
                continue
            outcome, ours, best, peers = score(rows, mode, name)
            if outcome == "Loss":
                losses.append((best / ours, name, ours, best, ", ".join(peers)))
        for ratio, name, ours, best, peers in sorted(losses)[:limit]:
            lines.append([mode, name, peers, ours, best, ours - best, f"{1 - ratio:.2%}"])
    return table(["Preset", "Program", "Best peer", "uc80", "Peer", "Gap", "Saving to tie"],
                 lines, (3, 4, 5, 6))


def render(rows, *, full=False):
    programs = []
    for name in sorted(n for c, m, n in rows if c == "uc80" and m == "speed"):
        line = [name]
        for mode in METRIC:
            outcome, ours, best, peers = score(rows, mode, name)
            line.extend([f"{ours:,}" if ours else "—", f"{best:,}" if best else "—",
                         ", ".join(peers) or "—", outcome])
        programs.append(line)
    source = "corpus.md" if full else "corpus_results.md"
    archive = FULL if full else SAVED
    return "\n\n".join([
        "# CP/M comparison with five Z80 compilers",
        f"[Method and interpretation](corpus_peers.md) · [Source inventory]({source}) · "
        f"[All builds and failures](../bench/results/{archive.name})",
        "All wins and losses are from uc80’s perspective. Speed compares whole-program Z80 "
        "cycles. Size compares linked image bytes. The first table counts each program once "
        "per preset. A valid score requires a correct uc80 run and a correct peer run.",
        summary(rows),
        "## Individual programs",
        table(["Program", "uc80 cycles", "Best cycles", "Fastest peer", "Speed",
               "uc80 bytes", "Best bytes", "Smallest peer", "Size"], programs, (1, 2, 5, 6)),
    ]) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--saved", nargs="?", type=Path, const=True)
    action.add_argument("--check", action="store_true", help="build and run all six compilers")
    parser.add_argument("--full", action="store_true", help="include the 500 additional programs")
    parser.add_argument("--gaps", type=int, default=0, metavar="N",
                        help="show the N largest relative losses in each preset")
    parser.add_argument("-j", type=int, default=6)
    parser.add_argument("-o", type=Path, default=corpus.WORK / "comparison.csv.gz")
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args()
    if args.saved:
        rows = load(None if args.saved is True else args.saved, full=args.full)
    else:
        rows = validate(measure(args.j, full=args.full), full=args.full)
        args.o.parent.mkdir(parents=True, exist_ok=True)
        retention_report.save(rows, args.o)
    print(summary(rows))
    if args.gaps:
        print(gaps(rows, args.gaps))
    if args.markdown:
        args.markdown.write_text(render(rows, full=args.full))


if __name__ == "__main__":
    main()
