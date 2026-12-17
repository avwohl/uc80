"""Compare unmodified interactive C programs under the two CP/M libraries."""
import csv
from pathlib import Path

from bdos_trial import FinalStage, WORK, archive
import corpus
import early
import modern
from run import normalize


def cases():
    files = modern.sources(corpus.WORK / "archives", "algo")
    for path, code in sorted(files.items()):
        if path.startswith("conversions/") and code.count("scanf(") == 1 and 'scanf("%d"' in code:
            # octal_to_binary multiplies an int by ten for every output
            # bit, including the last. Four or more bits overflow on CP/M.
            inputs = (1, 2, 7) if path == "conversions/octal_to_binary.c" else (1, 10, 101)
            yield path, code, inputs
    path = "misc/tower_of_hanoi.c"
    yield path, files[path], (1, 3, 6)


def check(path, source, inputs):
    name = Path(path).stem
    host = WORK / "native" / name / "unix.c"
    host.parent.mkdir(exist_ok=True, parents=True)
    host.write_text(source)
    refs = {n: early.host(host, stdin=f"{n}\n") for n in inputs}
    base = WORK / "programs"
    for mode in ("speed", "size"):
        work = base / name / mode
        work.mkdir(exist_ok=True, parents=True)
        src = work / "unix.c"
        src.write_text(source)
        control = early.LocalUc80().build([Path("unix.c")], [], [], work, mode)
        if not control.ok:
            raise RuntimeError(control.log)
        dest = WORK / "checked" / name / "bdos-library" / mode
        dest.mkdir(exist_ok=True, parents=True)
        trial = FinalStage("on", "bdos-library", base).build([src], [], [], dest, mode)
        for n, want in refs.items():
            times = []
            for build in (control, trial):
                out, cycles = early.run_ticks(build.com, stdin=f"{n}\r\n", expect=want, timeout=30)
                if not cycles or normalize(out) != normalize(want):
                    raise ValueError((name, mode, n, build.com, out[:160], want[:160]))
                times.append(cycles)
            yield path, mode, n, control.image, trial.image, *times


def main():
    archive()
    results = WORK / "checked.csv"
    with results.open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["program", "preset", "stdin", "control_bytes", "trial_bytes",
                         "control_cycles", "trial_cycles"])
        for case in cases():
            rows = list(check(*case))
            writer.writerows(rows)
            print(case[0], len(rows), "pairs", flush=True)
    print(results)


if __name__ == "__main__":
    main()
