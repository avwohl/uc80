"""Run independent compiler tests as CP/M programs under z88dk-ticks.

Use e.g. python3 bench/peer_tests.py z88dk fcc -m speed -c uc80 -c z88dk-80cc.
All compilers get identical C sources and output checks. The measurements
include startup, the test driver and exit. They are separate from Z80 Bench.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import math
import os
from pathlib import Path
import re
import sys
import tempfile

import run
from import_suites import import_suite, source_option


SUPPORT = run.BENCH / "support" / "peer"


def md5_source(src):
    """Adapt the RSA Data Security, Inc. MD5 Message-Digest Algorithm test.

    ticks' CP/M console has no Unix file descriptors. Supply the original
    input bytes from memory, preserving the block boundaries and digest.
    """
    data = (src.parent / "md5test.bin").read_bytes()
    array = ",\n".join(",".join(map(str, data[i:i+32])) for i in range(0, len(data), 32))
    return src.read_text().replace("int fin;", """
static const unsigned char fixture[] = {
""" + array + """
};
static unsigned offset;
static int read_block(unsigned char *buf, unsigned n) {
    if (n > sizeof fixture - offset) n = sizeof fixture - offset;
    memcpy(buf, fixture + offset, n);
    offset += n;
    return n;
}
#define open(file,mode,flags) 0
#define read(fd,buf,n) read_block(buf,n)
#define close(fd) ((void)0)
int fin;
""")


def z88dk(root):
    suites = root / "test/suites"
    # Every Z80 row of test/suites/BENCH_MATRIX.txt.
    paths = [*suites.glob("*bench/*.c"), *suites.glob("m4*/*.c"),
             suites / "sieve/sieve.c", suites / "rle/rle_encode.c", suites / "md5/md5sum.c"]
    for src in sorted(paths):
        if src.parent.name == "md5":
            yield "md5", md5_source(src), "Fname: md5test.bin\nPASS\n"
        else:
            yield src.parent.name, src.read_text(), "PASS\n"


def sccz80(root):
    """Standalone regression programs, including extension and ABI tests."""
    for src in sorted((root / "test/suites/sccz80").glob("*.c")):
        text = src.read_text()
        if "suite_run(" not in text:  # separate compile/diagnostic fixtures
            continue
        for header in ("array.h", "bitwise.h"):
            if f'#include "{header}"' in text:
                text = text.replace(f'#include "{header}"', (src.parent / header).read_text())
        prefix = "1 s 1 1\n" if src.stem == "stdarg" else ""
        yield src.stem, "#define PEER_SCCZ80\n#line 1\n" + text, prefix + "PASS\n"


def control(root):
    """Estimate the startup, console and assertion overhead of a small test."""
    yield "control", """#include "test.h"
static void check(void) { assertEqual(1, 1); }
int main(void) { suite_setup("control"); suite_add_test(check); return suite_run(); }
""", "PASS\n"


def games(root):
    """Also run the existing scripted CP/M programs, excluding size-only jobs."""
    manifest = run.load_manifest()
    for prog in manifest["program"]:
        if prog.get("tier") == 3 and prog.get("kind") != "size-only":
            yield prog["name"], dict(prog, timeout=45), manifest["repo"]


def result_program(source, args=""):
    # CP/M 2.2 discards main's result. Expose its full 16-bit bit pattern.
    return ("#define main test_main\n" + source + "\n#undef main\n#include <stdio.h>\n"
            f'int main(void) {{ printf("%u\\n", (unsigned)test_main({args})); return 0; }}\n')


def llvm_z80(root):
    for src in sorted(root.glob("*.c")):
        text = src.read_text()
        if src.name == "inline-asm-sm83.c":  # upstream UNSUPPORTED: z80
            continue
        expected, = re.findall(r"^// RUN: %run --expect-result=(0x[\dA-Fa-f]+) %t$", text, re.M)
        yield src.stem, result_program(text), f"{int(expected, 16)}\n"


def fcc(root):
    for src in sorted((root / "test/tests").glob("*.c")):
        text = src.read_text()
        args = "" if "main(void)" in text else "0, 0"
        yield src.stem, result_program(text, args), "0\n"


def dcc(root):
    tests = root / "tests"
    for pattern in ("tc89*.c", "tc99*.c"):
        for src in sorted(tests.glob(pattern)):
            if src.stem == "tc89fltb":  # marked ignore in _test_overrides.json, no baseline
                continue
            expected = (tests / "baselines" / (src.stem + ".txt")).read_text()
            yield src.stem, src.read_text(), expected


def trig_ok(output):
    """HI-TECH's table has 19 rows with five single-precision results."""
    rows = output.strip().splitlines()
    if len(rows) != 20 or rows[0].split() != ["n", "LN", "EXP", "SIN", "COS", "ATAN"]:
        return False
    for i, line in enumerate(rows[1:], 1):
        expected = [math.log(i), math.exp(i), math.sin(i), math.cos(i), math.atan(i)]
        try:
            values = list(map(float, line.split()))
        except ValueError:
            return False
        if len(values) != 6 or values[0] != i or not all(
                math.isclose(a, b, rel_tol=1e-5, abs_tol=1e-6)
                for a, b in zip(values[1:], expected)):
            return False
    return True


def hitech(root):
    tests = root / "test"
    yield "hello", (tests / "TESTHELL.C").read_text(), "Hello\n"
    yield "trig", "#include <stdio.h>\n" + (tests / "TESTTRIG.C").read_text(), trig_ok


SUITES = {"z88dk": (z88dk, 41), "sccz80": (sccz80, 71), "control": (control, 1),
          "games": (games, 25),
          "fcc": (fcc, 35), "dcc": (dcc, 34),
          "hitech": (hitech, 2), "llvm-z80": (llvm_z80, 77)}


def execute(job):
    suite, case, compiler, mode = job
    name, source, expected = case
    row = dict(suite=suite, test=name, compiler=compiler.name, mode=mode)
    if suite == "games":
        # Reuse the manifest's source edits, scripted input and both golden
        # transcripts. Keep the results out of the regular benchmark tables.
        result = run.bench_one(source, compiler, mode, expected, compiler.version())
        row["status"] = result["status"]
        if row["status"] == "OK":
            row.update({k: result[k] for k in ("image", "bss", "cycles")})
        return row
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        src = work / "test.c"
        src.write_text(source)
        build = compiler.build([src], [], [SUPPORT], work, mode)
        if not build.ok:
            return dict(row, status="BUILD", detail=build.log[-600:])
        if not run.fits_address_space(build.com.stat().st_size):
            return dict(row, status="TOO BIG")
        output, cycles = run.run_ticks(build.com, timeout=30)
        if cycles is None:
            return dict(row, status="HANG")
        good = expected(output) if callable(expected) else run.normalize(output) == run.normalize(expected)
        if not good:
            want = expected.__name__ if callable(expected) else repr(expected[:200])
            return dict(row, status="WRONG", detail=f"expected {want}, got {output[:400]!r}")
        return dict(row, status="OK", image=build.image, bss=build.bss, cycles=cycles)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suites", nargs="+", choices=SUITES)
    parser.add_argument("-c", "--compiler", action="append")
    parser.add_argument("-m", "--mode", choices=("size", "speed", "default"), default="default")
    parser.add_argument("-j", "--jobs", type=int, default=4)
    parser.add_argument("-o", "--output", type=Path, help="write per-test results to CSV")
    source_option(parser)
    args = parser.parse_args()
    if not run.ticks_path().is_file():
        parser.error("set Z88DK to a directory containing bin/z88dk-ticks")
    available = {c.name: c for c in run.all_compilers() if c.available()}
    selected = args.compiler or ["uc80"]
    for name in selected:
        if name not in available:
            parser.error(f"{name} unavailable, found {sorted(available)}")
        if args.mode == "default" and name != "uc80":
            parser.error("choose --mode size or speed to compare compiler presets")
        print(available[name].version())
    # The existing uc80 adapter takes additional options through the environment.
    os.environ["UC80_BENCH_FLAGS"] = "" if args.mode == "default" else "--opt-code-" + args.mode
    results = []
    projects = {}
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(args.jobs) as pool:
        run.WORK = Path(tmp).resolve()
        for suite in args.suites:
            loader, count = SUITES[suite]
            project = "z88dk" if suite == "sccz80" else suite
            if project not in projects and suite not in ("control", "games"):
                projects[project] = import_suite(project, args.source)
                print(f"{project} revision {projects[project].name}", flush=True)
            cases = list(loader(projects.get(project)))
            if not cases or len({c[0] for c in cases}) != len(cases):
                parser.error(f"empty or duplicate {suite} tests")
            if len(cases) != count:
                message = f"{suite} has {len(cases)} tests, reference inventory has {count}"
                if args.source == "snapshot":
                    parser.error(message)
                print(message, file=sys.stderr)
                count = len(cases)
            for name in selected:
                jobs = [(suite, case, available[name], args.mode) for case in cases]
                rows = list(pool.map(execute, jobs))
                failures = [r for r in rows if r["status"] != "OK"]
                for row in failures:
                    print(suite, name, row["test"], row["status"], row.get("detail", ""), file=sys.stderr)
                print(f"{suite} {name} {args.mode} {count-len(failures)}/{count} passed", flush=True)
                results.extend(rows)
    if args.output:
        with args.output.open("w", newline="") as f:
            writer = csv.DictWriter(f, "suite test compiler mode status image bss cycles detail".split())
            writer.writeheader()
            writer.writerows(results)
    return int(any(r["status"] != "OK" for r in results))


if __name__ == "__main__":
    sys.exit(main())
