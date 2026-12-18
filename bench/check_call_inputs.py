"""Vary the inputs of the corpus programs helped by early call evaluation.

Keep the original function and output routine. Change only the driver data,
first at compile time and then via a runtime choice in a single executable.
These diagnostic executions never replace a scored input.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import os
import re
from pathlib import Path

import corpus
import early
from modern import algo
import retention


WORK = corpus.WORK / "call-inputs"
# Replace one literal in a call, or selected elements of an array. Preserve
# preconditions such as sorted keys, a distinct peak and a unique singleton.
ARGS = {7: (12031, 132), 29: (20473, 1029), 35: (12, 4), 201: (859, 500),
        476: (743, 1022), 704: (17, 5), 1137: (13, 9), 1184: (7, 5)}
ELEMENTS = {11: {0: 20}, 53: {3: 7}, 121: {13: 15}, 136: {5: 9}, 153: {4: 1},
            169: {i: 6 for i in (0, 2, 3, 5, 7, 8)}, 268: {3: 6}, 485: {7: 1},
            540: {5: 3}, 674: {12: 6}, 852: {7: 11}, 2270: {0: 50}}
ORIGINAL = {f"algo-{i}": i for i in ARGS.keys() | ELEMENTS.keys()}
# Each fragment locates the final decimal literal in the fragment. Include
# enough of the surrounding driver to distinguish repeated input values.
ADDED = {
    134: ("int a[]={1", 0),
    209: ("minSubArrayLen(7", 10),
    330: ("a,3,20", 2),
    376: ("1,7,4", 8),
    413: ("7,9", 10),
    441: ("arrangeCoins(728", 300),
    713: ("a,4,100", 25),
    724: ("1,7", 6),
    991: ("7,113", 49),
    1064: ("-5,0,3", 2),
    1099: ("a,8,60", 43),
    1248: ("a,5,3", 2),
    1608: ("0,4,3", 1),
    1863: ("5,1,6", 14),
    2073: ("int a[]={2", 1),
    2485: ("pivotInteger(49", 8),
    2540: ("int b[]={2", 1),
    2997: ("a,4,1", 4),
}
NAMES = ORIGINAL | {f"lc-{i}": i for i in ADDED}


def change(code, i, dynamic):
    def value(old, new):
        return f"(second ? {new} : {old})" if dynamic else str(new)

    prefix, marker, driver = code.rpartition("int main(void){\n")
    if not marker:
        raise ValueError(f"review main for {i}")
    if i in ADDED:
        before, new = ADDED[i]
        after = re.sub(r"[0-9]+$", lambda m: value(m[0], new), before)
    elif i in ARGS:
        old, new = ARGS[i]
        before = algo.SCALARS[i]
        if before.count(str(old)) != 1:
            raise ValueError(f"review arguments for {i}")
        after = before.replace(str(old), value(old, new))
    else:
        before = algo.DATA.get(i, algo.MIXED)
        items = before.split(",")
        for k, new in ELEMENTS[i].items():
            items[k] = value(items[k], new)
        after = ",".join(items)
    if driver.count(before) != 1 or before == after:
        raise ValueError(f"review driver for {i}")
    select = "int second = getchar() == 'B';\n" if dynamic else ""
    return prefix + marker + select + driver.replace(before, after)


def check(job):
    case, source, first = job
    root = WORK / case.name
    root.mkdir(parents=True, exist_ok=True)
    fixed, runtime = (change(source, NAMES[case.name], flag) for flag in (False, True))
    host = root / "test.c"
    host.write_text(fixed)
    second = early.host(host)
    if first == second:
        raise ValueError(f"inputs do not distinguish the results for {case.name}")
    host.write_text(runtime)
    inputs = [("A", first), ("B", second)]
    for key, want in inputs:
        if early.host(host, stdin=key) != want:
            raise ValueError(f"unexpected native output {case.name}/{key}")
    rows = []
    for kind, code, runs in [("fixed", fixed, [("", second)]), ("runtime", runtime, inputs)]:
        for mode in retention.MODES:
            for side in ("on", "call-eval"):
                folder = root / kind / mode / side
                folder.mkdir(parents=True, exist_ok=True)
                src = folder / "unix.c"
                src.write_text(code)
                build = corpus.Compiler(side).build([src], [], [], folder, mode)
                if not build.ok:
                    raise ValueError(build.log)
                if early.image_end(build.image, build.bss, build.com.stat().st_size) > early.LIMIT:
                    raise ValueError(f"image too large in {folder}")
                for key, want in runs:
                    out, cycles = early.run_ticks(build.com, stdin=key, timeout=60)
                    if not cycles or out != want:
                        raise ValueError(f"{folder}/{key}: got {out!r}, expected {want!r}")
                    rows.append([case.name, kind, key or "B", mode, side, build.image, cycles,
                                 out.strip(), early.digest(code), retention.checksum(build.com)])
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-j", type=int, default=3)
    parser.add_argument("-o", type=Path, default=WORK / "inputs.csv")
    args = parser.parse_args()
    if args.j < 1:
        parser.error("worker count must be positive")
    if os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().exists():
        parser.error("check ticks path and unset UC80_BENCH_FLAGS")
    jobs = [job for job in corpus.verified() if job[0].name in NAMES]
    if len(jobs) != len(NAMES):
        raise ValueError("review changed program inventory")
    with ThreadPoolExecutor(args.j) as pool:
        rows = [row for group in pool.map(check, jobs) for row in group]
    with args.o.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("program kind input preset arm image cycles output source binary".split())
        writer.writerows(rows)
    print(f"{len(rows)} runs on {len(jobs)} programs matched native output in {args.o}")


if __name__ == "__main__":
    main()
