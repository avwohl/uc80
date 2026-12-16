"""Recheck affected programs with the word-output routine compiled separately."""

from concurrent.futures import ThreadPoolExecutor
import argparse
import csv
import os
from pathlib import Path
import subprocess
import tempfile

import corpus
import early
from experiments import general
import general_trials
import retention
from run import run_ticks

SINK = """#include <stdio.h>
void show_word(unsigned v) {
    for (int n=12; n>=0; n-=4) putchar(65 + ((v>>n)&15));
}
"""
SIGNATURE = "static void show_word(uint16_t v) {"


def external(code):
    if code.count(SIGNATURE) != 1:
        raise ValueError("review changed word-output routine")
    i = code.index(SIGNATURE)
    return code[:i] + "extern void show_word(uint16_t v);" + code[code.index("\n}", i)+2:]


def affected(rows, key, mode):
    pair = general_trials.paired(rows, key, mode)
    return {n for c, m, n in pair if c == "on" and pair[c, m, n]["status"] == "PASS"
            and pair[c, m, n]["binary"] != pair[key, m, n]["binary"]}


def measure(job):
    root, case, code, want, mode, side, trial = job
    folder = root / case.name / mode / side
    folder.mkdir(parents=True)
    (folder / "unix.c").write_text(code)
    lib = retention.SOURCE / "lib"
    # The historical size trial measures upper-byte removal alone.
    flags = ["--no-call-eval"] if side == "off" or trial == "upper" else []
    for cmd in (["uc80", "unix.c", "--opt-code-" + mode, *flags, "-o", "prog.mac"],
                ["um80", "prog.mac", "-o", "prog.rel"],
                ["ul80", "prog.rel", root / "show.rel", lib / "libc.lib", lib / "runtime.lib",
                 "-o", "prog.com", "-S", "prog.sym"]):
        subprocess.run(cmd, cwd=folder, stdout=subprocess.DEVNULL, check=True)
    symbols = {n: int(x, 16) for x, n in (line.split() for line in
               (folder / "prog.sym").read_text().splitlines())}
    binary = folder / "prog.com"
    if max(symbols["__BSS_END"], binary.stat().st_size + 256) > early.LIMIT:
        raise ValueError(f"{case.name} does not fit")
    out, cycles = run_ticks(binary, timeout=60)
    if not cycles or out.replace("\r", "").expandtabs() != want.expandtabs():
        raise ValueError(f"unexpected result from {case.name} {mode} {side}")
    return [case.name, mode, side, cycles, symbols["__BSS_START"] - 256,
            early.digest(code), retention.checksum(binary)]


def check(inputs, names, workers, *, size_trial="upper"):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "show.c").write_text(SINK)
        subprocess.run(["uc80", "--no-whole-program", "--no-embed-runtime", "--no-embed-startup",
                        "show.c", "-o", "show.mac"], cwd=root, check=True)
        subprocess.run(["um80", "show.mac", "-o", "show.rel"], cwd=root, check=True)
        for mode in names:
            trial = size_trial if mode == "size" else "call-eval"
            cases = [(c, external(code), want) for c, code, want in inputs
                     if c.name in names[mode] and SIGNATURE in code]
            if trial == "call-eval" and len(cases) != len(names[mode]):
                raise ValueError("review changed drivers before comparing calls")
            for side in ("off", "on"):
                with retention.isolated(None):
                    if side == "on" and trial == "upper":
                        general.install(Path(os.environ["PYTHONPATH"]) / "uc80", "upper")
                    jobs = [(root, *row, mode, side, trial) for row in cases]
                    with ThreadPoolExecutor(workers) as pool:
                        yield from pool.map(measure, jobs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size-calls", action="store_true",
                        help="check size-mode call evaluation instead of the earlier trials")
    parser.add_argument("-j", type=int, default=4)
    parser.add_argument("-o", type=Path, default=corpus.WORK / "other_drivers.csv")
    args = parser.parse_args()
    if args.size_calls:
        import runtime_trials
        data = corpus.load(runtime_trials.SAVED, runtime_trials.CONTROLS)
        names = {"size": affected(data, "call-eval", "size")}
    else:
        data = corpus.load(general_trials.SAVED, general_trials.CONTROLS)
        names = {m: affected(data, k, m) for k, m in (("call-eval", "speed"), ("upper", "size"))}
    rows = list(check(corpus.verified(), names, args.j,
                      size_trial="call-eval" if args.size_calls else "upper"))
    with args.o.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("name", "mode", "side", "cycles", "image", "source", "binary"))
        writer.writerows(rows)
    print(f"{len(rows)} correct builds using a separate output module")


if __name__ == "__main__":
    main()
