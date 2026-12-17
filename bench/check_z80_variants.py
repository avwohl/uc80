"""Measure sensitivity to equivalent C spellings with the Z80 Bench harness.

Each spelling must give the original host result with and without the
selected rule. These are diagnostics, outside the retention score. Use
--corpus to measure the same controls on the scored CP/M programs instead.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import replace
import gzip
import hashlib
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile

import corpus
from early_markdown import table
from import_suites import import_suite, source_option
import retention


WORK = retention.early.BENCH / "_work/z80-variants"
RULES = {"crc-stream": ("crc8", "crc16", "crc32"),
         "byte-shift-xor": ("aes256",), "byte-stores": ("sieve",)}
# Exercise the opt-in rules even when none is in the current presets.
ENABLE = ["--" + name for name in RULES]
PRODUCTION = {"on": retention.MODES, "call-eval": retention.MODES}
ARMS = {**PRODUCTION, **dict.fromkeys(RULES, retention.MODES)}


def edit(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"review upstream change to {old!r}")
    return text.replace(old, new)


def spellings(name, text):
    yield "original", text
    if name.startswith("crc"):
        yield "renamed", re.sub(r"\b(len|crc|p|i)\b", r"local_\1", text)
        # len is unsigned. Both loops leave it at UINT16_MAX.
        yield "positive", edit(text, "while (len--)", "while (len-- > 0)")
        yield "reversed", edit(text, "i < 8", "8 > i")
        branch, = re.finditer(r"if \((crc & \w+)\)\s+(crc = [^;]+;)\s+else\s+(crc <<= 1;)", text)
        test, yes, no = branch.groups()
        yield "swapped", edit(text, branch[0], f"if (!({test})) {no} else {yes}")
    elif name == "aes256":
        expr = "return ((x<<1) ^ (((x>>7) & 1) * 0x1b));"
        yield "renamed", re.sub(r"\bxtime\b", "reduce_byte", text)
        yield "commuted", edit(text, expr, "return (0x1b * ((x>>7) & 1)) ^ (x<<1);")
        # x is uint8_t, so the right shift already gives zero or one.
        yield "no-mask", edit(text, expr, "return (x<<1) ^ ((x>>7) * 0x1b);")
        yield "split", edit(text, expr, """uint8_t high = (x >> 7) & 1;
  uint8_t twice = x << 1;
  return twice ^ (high * 0x1b);""")
    elif name == "sieve":
        yield "renamed", re.sub(r"\bflags\b", "marks", text)
        # Change only the fill. Leave the strided stores alone.
        loop = "for (i = 0; i < size; i++)\n\t\tflags[i] = 1;"
        for key, old, new in (("prefix", "i++", "++i"), ("until", "i < size", "i != size"),
                              ("pointer", "flags[i]", "*(flags + i)")):
            yield key, edit(text, loop, edit(loop, old, new))
    else:
        raise ValueError(name)


def cases(suite, name, work):
    bench = suite["Benchmark"].load(suite["BENCHMARKS"] / name)
    # Always execute the host build, even if a future fixture sets expect.
    bench = replace(bench, expect=None)
    expected = suite["expected_result"](bench)
    source, = (p for p in bench.sources if p.name == ("aes.c" if name == "aes256" else "main.c"))
    seen = set()
    for key, text in spellings(name, source.read_text()):
        if text in seen:
            raise ValueError(f"unchanged or duplicate spelling {name}/{key}")
        seen.add(text)
        path = work / "sources" / name / key / source.name
        path.parent.mkdir(parents=True)
        path.write_text(text)
        changed = replace(bench, name=f"{name}-{key}",
                          sources=[path if p == source else p for p in bench.sources])
        if suite["expected_result"](changed) != expected:
            raise ValueError(f"changed host result {name}/{key}")
        for mode in retention.MODES:
            yield (name, key, mode), changed, expected


def measure(suite, tools, jobs, control, work, workers):
    def build(job):
        (name, key, mode), bench, expected = job
        out = work / ("off" if control else "on") / name / key / mode
        out.mkdir(parents=True)
        flags = ["--opt-code-" + mode, *ENABLE]
        if control:
            flags.append("--no-" + control)
        prog = tools.build(bench, "z80", flags, out)
        cycles, result = suite["measure"](prog, "z80", out)
        if result != expected or cycles <= 0:
            raise ValueError(f"{out}: got {result}, expected {expected}, cycles {cycles}")
        return cycles, prog.size, hashlib.sha256(prog.image.read_bytes()).hexdigest()

    # All children in a batch use the same private compiler and shared libraries.
    with retention.isolated(None), ThreadPoolExecutor(workers) as pool:
        return list(pool.map(build, jobs))


def run(root, work, workers):
    # Keep upstream timing markers, host checks and link commands. Its host
    # build writes below the harness root, so run from a disposable copy.
    local = work / "suite"
    shutil.copytree(root, local, ignore=shutil.ignore_patterns(".cache", "build"))
    (root / ".cache").mkdir(exist_ok=True)
    (local / ".cache").symlink_to(root / ".cache", target_is_directory=True)
    subprocess.run([local / "tools/build-ticks.sh"], check=True)
    suite = runpy.run_path(str(local / "bench.py"))
    bindir = work / "bin"
    bindir.mkdir()
    for tool in ("uc80", "um80", "ul80"):
        path = shutil.which(tool)
        if not path:
            raise ValueError(f"{tool} not on PATH")
        (bindir / tool).symlink_to(Path(path).absolute())
    tools = suite["Uc80"](bindir)
    for rule, names in RULES.items():
        jobs = [job for name in names for job in cases(suite, name, work)]
        on = measure(suite, tools, jobs, None, work, workers)
        off = measure(suite, tools, jobs, rule, work, workers)
        for (labels, _, expected), a, b in zip(jobs, on, off, strict=True):
            yield (root.name, rule, *labels, expected, *a, *b)
        print(f"{rule}: {len(jobs)} verified pairs", flush=True)


def paired_programs(workers):
    inputs = corpus.verified()
    inputs.extend(job for job in retention.programs() if job[0].name in corpus.report.SUPPLEMENTS)
    previous = os.environ.get("UC80_BENCH_FLAGS")
    try:
        os.environ["UC80_BENCH_FLAGS"] = " ".join(ENABLE)
        with retention.isolated(None):
            yield from corpus.measure(inputs, ARMS, workers, label="review")
    finally:
        if previous is None:
            del os.environ["UC80_BENCH_FLAGS"]
        else:
            os.environ["UC80_BENCH_FLAGS"] = previous


def validate(records):
    # Check the extra applications against their own references and never
    # include them in the 500-pair means, even when they improve.
    scored, extra = [], []
    for row in records:
        (extra if row["name"] in corpus.report.SUPPLEMENTS else scored).append(row)
    apps = corpus.report.read_rows(extra, ARMS, supplements=True,
                                   inventory={"modbus": corpus.report.references()["modbus"]})
    if any(row["status"] != "PASS" for row in apps.values()):
        raise ValueError("failed application check")
    return corpus.read(scored, ARMS), apps


def load(path):
    with gzip.open(path, "rt", newline="") as f:
        return validate(csv.DictReader(f))


def decisions(rows, apps):
    for name, modes in ARMS.items():
        if name == "on":
            continue
        for mode in modes:
            result = corpus.report.evaluate(rows, name, mode)
            extra = corpus.report.evaluate(apps, name, mode)
            if result.problems or extra.problems:
                raise ValueError(result.problems + extra.problems)
            if name == "call-eval":
                meets = corpus.report.general_pass(result.unix)
            else:
                meets = len(result.independent | extra.independent) >= 3
            yield [*corpus.compare(rows, name, mode), len(extra.qualifying),
                   "Meets" if meets else "Below"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source_option(parser)
    parser.add_argument("-j", type=int, default=3)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--corpus", action="store_true", help="run the paired CP/M study")
    action.add_argument("--saved", type=Path, help="validate a saved CP/M study offline")
    parser.add_argument("--check", action="store_true",
                        help="fail if any CP/M control misses its retention threshold")
    parser.add_argument("-o", type=Path)
    args = parser.parse_args()
    if args.j < 1:
        parser.error("worker count must be positive")
    if args.check and not (args.corpus or args.saved):
        parser.error("--check requires --corpus or --saved")
    if not args.saved:
        WORK.mkdir(parents=True, exist_ok=True)
    if args.corpus:
        if os.environ.get("UC80_BENCH_FLAGS") or not corpus.early.ticks_path().exists():
            parser.error("check ticks path and unset UC80_BENCH_FLAGS")
        rows, apps = validate(paired_programs(args.j))
        corpus.report.save(rows | apps, args.o or WORK / "corpus.csv.gz")
    elif args.saved:
        rows, apps = load(args.saved)
    if args.corpus or args.saved:
        results = list(decisions(rows, apps))
        print(table(["Disabled", "Preset", "Pairs", "Wins", "Losses", "Cycles saved",
                     "Bytes saved", "≥1%", "≥5% cases", "Reviewed ≥5%", "Extra ≥5%", "Rule"],
                    results, (2, 3, 4, 5, 6, 8, 9, 10)))
        return int(args.check and any(row[-1] != "Meets" for row in results))
    root = import_suite("z80-bench", args.source)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        rows = list(run(root, Path(tmp), args.j))
    output = args.o or WORK / "variants.csv"
    with output.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("revision rule program spelling preset result cycles_on image_on sha256_on "
                        "cycles_off image_off sha256_off".split())
        writer.writerows(rows)
    print(output)


if __name__ == "__main__":
    sys.exit(main())
