"""Verify the first preset changes under the program reach rule."""

import argparse
import csv
import gzip
import sys

import corpus
import reconsider_apps
import retention
import retention_policy as policy
import retention_report as report

RESULTS = corpus.SAVED.parent
PROGRAMS = RESULTS / "adoption.csv.gz"
BENCHMARKS = RESULTS / "z80_adoption.csv.gz"
APPS = RESULTS / "adoption_apps.csv"
BOTH = retention.MODES
CONTROLS = {
    "before": BOTH,
    "byte-extract": BOTH,
    "index": BOTH,
    "joint-ir": BOTH,
    "partial-ir": BOTH,
    "avoid-rotation": ("size",),
    "compact-fcmp": ("size",),
    "size-helpers": ("size",),
    "fast-div16": ("speed",),
    "fast-fsub": ("speed",),
    "fast-pairs": ("speed",),
    "fast-unpack": ("speed",),
    "float-compare": ("speed",),
    "literal-output": ("speed",),
    "loop-eval": ("speed",),
    "resident-loops": ("speed",),
    "rotate-speed": ("speed",),
    "unroll-copy": ("speed",),
}
BUILDS = {"on": BOTH, "limited": ("speed",), **CONTROLS}


def comparisons():
    """The first group shares a reference. Test the new loop budget separately."""
    for name, modes in CONTROLS.items():
        for mode in modes:
            yield "on", name, mode
    yield "limited", "on", "speed"
    yield "limited", "before", "speed"


def load():
    rows = corpus.load(PROGRAMS, BUILDS)
    expected = [(key, mode) for key, modes in BUILDS.items() for mode in modes]
    with gzip.open(BENCHMARKS, "rt", newline="") as stream:
        scores = policy.read_z80(csv.DictReader(stream), expected)
    return rows, scores


def summary(rows, scores, out):
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        [
            "enabled",
            "disabled",
            "preset",
            "pairs",
            "wins",
            "losses",
            "cycles_saved",
            "image_saved",
            "mean_1pct",
            "reach_1pct",
            "z80_saved",
            "peak",
            "peak_saved",
            "advantage",
            "worst_loss",
            "increase",
            "decision",
        ]
    )
    rejected = []
    for enabled, name, mode in comparisons():
        result = report.evaluate(rows, name, mode, enabled=enabled)
        if result.problems or result.excluded != ["exp"]:
            raise ValueError(f"invalid comparison {name}/{mode}")
        metric = policy.METRICS[mode]
        programs = sorted(result.pairs)
        measured = policy.compare(result.unix)
        savings = [
            policy.compare(policy.pairs(rows, enabled, name, mode, programs, field)).saving
            for field in ("cycles", "image")
        ]
        scored = policy.pairs(scores, enabled, name, mode, policy.CORE, metric)
        verdict = "Combined" if name == "before" else policy.decision(result, scored)
        if name != "before" and verdict not in policy.ACCEPTED:
            rejected.append((name, mode, verdict))
        peak, example = max(((b - a) / b, n) for n, (a, b) in zip(policy.CORE, scored, strict=True))
        loss, worst = max(((a - b) / b, n) for n, (a, b) in result.pairs.items())
        writer.writerow(
            [
                enabled,
                name,
                mode,
                len(programs),
                measured.wins,
                measured.losses,
                *(f"{s:.5%}" for s in savings),
                measured.mean_pass,
                measured.reach_pass,
                f"{policy.compare(scored).saving:.5%}",
                example if peak > 0 else "",
                f"{peak:.5%}",
                policy.benchmark_advantage(scored, result.unix),
                worst if loss > 0 else "",
                f"{max(0, loss):.5%}",
                verdict,
            ]
        )
    if rejected:
        raise ValueError(f"review rejected comparisons {rejected}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apps", action="store_true", help="show the separate application results")
    args = parser.parse_args()
    if args.apps:
        with APPS.open(newline="") as stream:
            reconsider_apps.summarize(csv.DictReader(stream), {"on": BOTH, "limited": ("speed",)}, sys.stdout)
    else:
        summary(*load(), sys.stdout)
