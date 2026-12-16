"""Render the checked historical comparison as linked Markdown reports."""

import csv
from math import comb
from statistics import geometric_mean, median

from early import BENCH, PEERS, cases
from early_report import HISTORY, METRICS, SAVED, common, metric, read_matrix, read_rows

OUTPUT = BENCH.parent / "docs/early_unix"
CONTROLS = SAVED.with_name("early_unix_controls.csv")
CRC = SAVED.with_name("early_z80_bench.csv")
BASELINES = ("default", "O0", "0.8.0")
GROUPS = {"command": "Commands and games", "extract": "Extracts", "library": "Library drivers"}


def table(headers, body, numeric=()):
    def line(values):
        return "| " + " | ".join(map(str, values)) + " |"

    return "\n".join([line(headers), line("---:" if i in numeric else "---"
                                          for i in range(len(headers))), *map(line, body)])


def page(title, sections):
    return "\n\n".join([f"# {title}", "[Early Unix comparison](../early_unix.md)", *sections]) + "\n"


def program_link(name):
    return f"[{name}](builds.md#{name})"


def groups(inventory, names):
    for kind, title in GROUPS.items():
        selected = [c.name for c in inventory if c.name in names and
                    (c.kind if c.kind in GROUPS else "library") == kind]
        yield title, selected


def peer_results(rows, inventory, shared):
    sections = [
        "Each row compares the revised uc80 with the best of five peers. "
        "Lower is better. Speed and size use separate builds. "
        "Follow a program name for its source and all measurements."
    ]
    for title, names in groups(inventory, shared):
        body = []
        for n in names:
            line = [program_link(n)]
            for mode in ("speed", "size"):
                ours = metric(rows, n, "uc80", mode)
                rivals = {cc: metric(rows, n, cc, mode) for cc in PEERS}
                best = min(rivals.values())
                winners = ", ".join(cc for cc in PEERS if rivals[cc] == best)
                a, b = f"{ours:,}", f"{best:,}"
                line.extend([f"**{a}**" if ours < best else a,
                             f"**{b}**" if best < ours else b, winners])
            body.append(line)
        sections.extend([f"## {title} ({len(names)})",
                         table(["Program", "uc80 cycles", "Peer cycles", "Fastest peer",
                                "uc80 bytes", "Peer bytes", "Smallest peer"], body, (1, 2, 4, 5))])
    excluded = []
    for c in inventory:
        if c.name not in shared:
            failures = [f"{cc} {mode} {r['status']}" for (n, cc, mode), r in sorted(rows.items())
                        if c.name == n and r["status"] != "PASS"]
            excluded.append([program_link(c.name), "<br>".join(failures)])
    sections.extend([f"## Excluded programs ({len(excluded)})",
                     table(["Program", "Failed builds or checks"], excluded)])
    return page(f"Best peer on each of {len(shared)} programs", sections)


def builds(rows, inventory):
    sections = [
        f"The {len(rows):,} results include two additional uc80 controls "
        "per source. `uc80` means compiler revision `796edf9`. "
        "Cycles include startup and output. Image bytes exclude BSS, the space for "
        "zero-initialized data. A dash means no measurement was available or scored.",
        "[By program](programs.md) · [Preset gains](optimizations.md)"
    ]
    by_name = {c.name: [] for c in inventory}
    for (n, cc, mode), r in sorted(rows.items()):
        values = [f"{int(r[k]):,}" if r[k] else "—" for k in ("image", "bss", "cycles")]
        by_name[n].append([cc, "-O0" if mode == "O0" else mode, r["status"], *values])
    for c in inventory:
        sections.extend([f"## {c.name}", f"{c.kind} · `{c.path}`",
                         table(["Compiler", "Mode", "Status", "Image bytes", "BSS bytes", "Cycles"],
                               by_name[c.name], (3, 4, 5))])
    return page("All early Unix builds", sections)


def gains(rows, names, baseline):
    """Keep integer measurements for threshold comparisons near a boundary."""
    pairs = {}
    for n in names:
        pairs[n] = []
        for mode in ("speed", "size"):
            old = (metric(rows, n, HISTORY[0], mode) if baseline == "0.8.0"
                   else int(rows[n, "uc80", baseline][METRICS[mode]]))
            pairs[n].append((metric(rows, n, "uc80", mode), old))
    return pairs


def reached(pair, percent):
    current, old = pair
    return current < old and 100 * current <= (100 - percent) * old


def sign_test(wins, losses):
    """Exact two-sided binomial sign test, discarding ties."""
    n = wins + losses
    tail = sum(comb(n, k) for k in range(min(wins, losses) + 1))
    return min(1.0, 2 * tail / 2**n)


def optimization_results(rows, inventory, shared):
    sections = [
        "The speed preset is compared on cycles and the size preset on image bytes. "
        "Each baseline is one binary per program. The current default already optimizes. "
        "`-O0` disables several passes, including peephole optimization. "
        "The comparison with 0.8.0 also includes changes to the runtime and libraries.",
        "## How many programs benefited?",
        "The 5% and 10% cutoffs illustrate practical gains. Counts use exact measurements "
        "before rounding. A program in the last column qualifies if either preset reached "
        "the threshold. It counts once even when both did."
    ]
    counts, effects = [], []
    for baseline in BASELINES:
        label = "-O0" if baseline == "O0" else baseline
        pairs = gains(rows, sorted(shared), baseline)
        for t in (0, 5, 10):
            hits = [{n for n in pairs if reached(pairs[n][i], t)} for i in range(2)]
            counts.append([label, f"≥{t}%" if t else "Any gain", len(hits[0]), len(hits[1]),
                           len(hits[0] & hits[1]), len(hits[0] | hits[1])])
        for i, measure in enumerate(("Cycles", "Bytes")):
            ratios = [x / y for x, y in (v[i] for v in pairs.values())]
            wins, losses = sum(r < 1 for r in ratios), sum(r > 1 for r in ratios)
            effects.append([label, measure, wins, ratios.count(1), losses,
                            f"{1-median(ratios):.2%}", f"{1-geometric_mean(ratios):.2%}",
                            f"{sign_test(wins, losses):.2g}"])
    pairs = gains(rows, shared, "default")
    group_counts = []
    for title, names in groups(inventory, shared):
        hits = [sum(any(reached(x, t) for x in pairs[n]) for n in names) for t in (0, 5, 10)]
        group_counts.append([title, len(names), *hits])
    sections += [
        table(["Baseline", "Reduction", "Cycles", "Bytes", "Both", "Either"], counts, range(2, 6)),
        "## Where did the gains occur?",
        "Programs reaching each threshold in either metric compared with the current default.",
        table(["Group", "Programs", "Any gain", "≥5%", "≥10%"], group_counts, range(1, 5)),
        "## How large were the gains?",
        "Median and geometric mean savings give each program equal weight. The last column "
        "is a two-sided sign test under an independent 50/50 model, ignoring ties. "
        "It measures consistency of direction. These programs share code and libraries "
        "and were chosen for portability, so the p-values cannot establish the odds of "
        "a gain on an arbitrary new program.",
        table(["Baseline", "Metric", "Better", "Tied", "Worse", "Median saved",
               "Geometric mean saved", "Sign test p"], effects, range(2, 8)),
        "## Current presets compared with current defaults",
        "Positive savings mean fewer cycles or bytes. Negative values show regressions. "
        "Follow a program name for both control builds and the historical releases."
    ]
    for title, names in groups(inventory, shared):
        body = []
        for n in names:
            line = [program_link(n)]
            for new, old in pairs[n]:
                line.extend([f"{old:,}", f"{new:,}", f"{(old-new)/old:.2%}"])
            body.append(line)
        sections.extend([f"### {title} ({len(names)})",
                         table(["Program", "Default cycles", "Speed cycles", "Cycles saved",
                                "Default bytes", "Size bytes", "Bytes saved"], body, range(1, 7))])
    return page(f"Optimization gains on {len(shared)} early Unix programs", sections)


def crc_report():
    with CRC.open() as f:
        data = list(csv.DictReader(f))
    sections = [
        "The control disables both CRC lowering functions in uc80 0.9.0. "
        "The revised compiler is `796edf9`. These Z80 Bench measurements time the "
        "marked region and subtract an empty program from image size."
    ]
    for preset, label in (("speed", "Speed"), ("minsize", "Minimum size")):
        body = []
        for r in data:
            if r["preset"] == preset:
                values = [f"{int(r[cc+'_'+k]):,}" for k in ("cycles", "size")
                          for cc in ("uc80_0.9.0", "no_crc", "uc80_796edf9")]
                body.append([r["workload"], r["tier"], *values])
        sections.extend([f"## {label}",
                         table(["Workload", "Tier", "0.9.0 cycles", "Control cycles", "Revised cycles",
                                "0.9.0 bytes", "Control bytes", "Revised bytes"], body, range(2, 8))])
    return page("CRC optimizations on Z80 Bench", sections)


def render():
    inventory = sorted(cases(), key=lambda c: c.name)
    rows = read_rows([SAVED])
    shared = common(rows)
    controls = read_matrix([CONTROLS], {(c.name, "uc80", m) for c in inventory
                                         for m in ("default", "O0")})
    if not shared <= common(controls):
        raise ValueError("missing passing controls for the shared set")
    combined = rows | controls
    return {"programs.md": peer_results(rows, inventory, shared),
            "builds.md": builds(combined, inventory),
            "optimizations.md": optimization_results(combined, inventory, shared),
            "crc.md": crc_report()}


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    for name, text in render().items():
        (OUTPUT / name).write_text(text)
