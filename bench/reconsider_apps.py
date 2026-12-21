"""Measure one preset on the scripted applications and the extra console inputs."""

import argparse
import csv
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import check_local_values
import compilers
import corpus
import early
import retention
import run


def console(job):
    number, (files, sources, inputs), mode = job
    with tempfile.TemporaryDirectory(dir=corpus.WORK) as tmp:
        work = Path(tmp)
        expected = check_local_values.prepare(work, files, sources, inputs)
        build = corpus.Compiler("on").build([work / path for path in sources], [], ["."], work, mode)
        if not build.ok:
            raise ValueError(build.log)
        if early.image_end(build.image, build.bss, build.com.stat().st_size) > early.LIMIT:
            raise ValueError(f"image too large for {sources}")
        rows = []
        for name, stdin in inputs.items():
            out, cycles = early.run_ticks(build.com, stdin=stdin + "\0" if stdin else "", timeout=60)
            if not cycles or out != expected[name]:
                raise ValueError(f"wrong result for {name}/{mode}")
            rows.append(["console", number, name, mode, cycles, build.image, build.bss])
        return rows


def measure(mode, workers):
    manifest = run.load_manifest()
    apps = [p for p in manifest["program"] if p.get("tier") == 3 and p.get("kind") != "size-only"]
    inputs = list(check_local_values.programs())
    if (len(apps), len(inputs), sum(len(cases) for _, _, cases in inputs)) != (25, 18, 39):
        raise ValueError("review application inventory")

    def scripted(program):
        row = run.bench_one(program, compilers.Uc80(), mode, manifest.get("repo", {}), "uc80")
        if row["status"] != "OK":
            raise ValueError(f"{row['program']}/{mode} {row['status']}")
        return ["scripted", row["program"], row["program"], mode, row["cycles"], row["image"], row["bss"]]

    run.WORK = corpus.WORK / "reconsider-apps"
    with ThreadPoolExecutor(workers) as pool:
        for results in pool.map(console, [(i, group, mode) for i, group in enumerate(inputs, 1)]):
            yield from results
        yield from pool.map(scripted, apps)


def summarize(records, bundles, out):
    """Give each program one vote in each group."""
    from collections import defaultdict
    from statistics import geometric_mean

    runs = defaultdict(dict)
    for r in records:
        key = r["trial"], r["mode"]
        case = r["group"], r["program"], r["input"]
        cycles, image = int(r["cycles"]), int(r["image"])
        if case in runs[key] or min(cycles, image) <= 0:
            raise ValueError(f"invalid application result {key}/{case}")
        runs[key][case] = cycles, image
    expected = {(name, m) for name, modes in {"base": retention.MODES, **bundles}.items() for m in modes}
    inventory = set(runs.get(("base", "speed"), {}))
    if set(runs) != expected or any(data.keys() != inventory for data in runs.values()):
        raise ValueError("different application inventories")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["trial", "mode", "group", "programs", "wins", "losses", "cycles_saved", "image_saved"])
    for name, mode in sorted(expected):
        if name == "base":
            continue
        for group, count, total in (("scripted", 25, 25), ("console", 18, 39)):
            loads = defaultdict(list)
            images = {}
            for case in sorted(inventory):
                kind, program, _ = case
                if kind != group:
                    continue
                cycles, size = runs[name, mode][case]
                baseline, original = runs["base", mode][case]
                loads[program].append(cycles / baseline)
                if images.setdefault(program, (size, original)) != (size, original):
                    raise ValueError(f"different images for {program}")
            if len(inventory) != 64 or len(loads) != count or sum(map(len, loads.values())) != total:
                raise ValueError("incomplete application inventory")
            speed = [geometric_mean(values) for values in loads.values()]
            size = [a / b for a, b in images.values()]
            metric = speed if mode == "speed" else size
            writer.writerow(
                [
                    name,
                    mode,
                    group,
                    count,
                    sum(v < 1 for v in metric),
                    sum(v > 1 for v in metric),
                    f"{1 - geometric_mean(speed):.5%}",
                    f"{1 - geometric_mean(size):.5%}",
                ]
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", choices=retention.MODES)
    parser.add_argument("--saved", action="store_true", help="summarize the saved applications")
    parser.add_argument("-j", type=int, default=3)
    args = parser.parse_args()
    if args.saved:
        from reconsider_trials import BUNDLES

        with corpus.SAVED.with_name("reconsider_apps.csv").open(newline="") as stream:
            summarize(csv.DictReader(stream), BUNDLES, sys.stdout)
        sys.exit(0)
    if not args.mode:
        parser.error("select a mode or use --saved")
    if args.j < 1 or os.environ.get("UC80_BENCH_FLAGS"):
        parser.error("use a positive worker count and unset UC80_BENCH_FLAGS")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["group", "program", "input", "mode", "cycles", "image", "bss"])
    writer.writerows(measure(args.mode, args.j))
