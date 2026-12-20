"""Measure how reuse of register values affects complete upstream programs."""

import argparse
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tarfile
import tempfile

import corpus
import early
import expansion
import retention
from early_markdown import table


# The CP/M console does not return EOF. Partcl accepts a null byte.
# Give jsondump the same end marker for its input.
READER = """
static size_t read_input(char *buf, size_t count) {
    static int done;
    size_t n = 0;
    while (!done && n < count) {
        int c = fgetc(stdin);
        if (c <= 0) done = 1;
        else buf[n++] = c;
    }
    return n;
}
"""


def programs():
    root = corpus.WORK / "archives"
    js = expansion.sources(root, "jsmn")
    # sources() has verified the complete archive, including the manifest.
    with tarfile.open(root / "jsmn.tar.gz") as archive:
        member, = [m for m in archive if m.name.partition("/")[2] == "library.json"]
        manifest = archive.extractfile(member).read().decode("ascii")
    yield js, ["example/jsondump.c"], {
        "jsondump, manifest": manifest,
        "jsondump, nested array": "[[]]\n",
        "jsondump, order": ('{"id":184,"items":[{"sku":"A1","qty":5},{"sku":"B2","qty":0}],'
                            '"tax":null,"paid":true}\n'),
    }
    yield js, ["example/simple.c"], {"simple": ""}
    yield js, ["test/tests.c"], {"jsmn tests": ""}
    yield expansion.sources(root, "tcl"), ["tcl.c"], {
        "Partcl, product": "set price 35\nset count 12\nputs [* $price $count]\n",
        "Partcl, loop": ("set n 8\nset total 0\n"
                         "while {> $n 0} {set total [+ $total $n]; set n [- $n 1]}\n"
                         "puts [set total]\n"),
        "Partcl, procedure": "proc square {x} {return [* $x $x]}\nputs [square 9]\n",
    }
    yield expansion.sources(root, "regex"), ["re.c", "tests/test1.c"], {"tiny-regex-c": ""}


def prepare(work, files, sources, inputs):
    for path, text in files.items():
        dst = work / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text)
    subprocess.run(["cc", "-std=c99", "-I.", *sources, "-o", "host"], cwd=work,
                   check=True, capture_output=True)
    expected = {}
    for name, stdin in inputs.items():
        host = subprocess.run(["./host"], input=stdin, cwd=work, text=True,
                              capture_output=True, check=True, timeout=10)
        if not host.stdout or host.stderr or "?!" in host.stdout:
            raise ValueError(f"check native output for {name}")
        expected[name] = host.stdout
    if sources[0] == "example/jsondump.c":
        text = files[sources[0]].replace("#include <unistd.h>", READER)
        text = text.replace("fread(buf, 1, sizeof(buf), stdin)", "read_input(buf, sizeof(buf))")
        if "read_input(buf, sizeof(buf))" not in text or "#include <unistd.h>" in text:
            raise ValueError("review the console port of jsondump")
        (work / sources[0]).write_text(text)
    if sources[-1] == "tests/test1.c":
        # size_t is unsigned int on this target. The host uses unsigned long.
        (work / sources[-1]).write_text(files[sources[-1]].replace("%lu", "%u"))
    return expected


def check(program):
    files, sources, inputs = program
    rows = []
    with tempfile.TemporaryDirectory(dir=corpus.WORK) as tmp:
        work = Path(tmp)
        expected = prepare(work, files, sources, inputs)
        code = [work / path for path in sources]
        for mode in retention.MODES:
            data = {name: [] for name in inputs}
            for key in ("local-values", "on"):
                build = corpus.Compiler(key).build(code, [], ["."], work, mode)
                if not build.ok:
                    raise ValueError(build.log)
                if early.image_end(build.image, build.bss, build.com.stat().st_size) > early.LIMIT:
                    raise ValueError(f"image too large for {sources}")
                for name, stdin in inputs.items():
                    console = stdin + "\0" if stdin else ""
                    out, cycles = early.run_ticks(build.com, stdin=console, timeout=60)
                    if not cycles or out != expected[name]:
                        raise ValueError(f"{name}/{mode}/{key}: {out!r}, expected {expected[name]!r}")
                    data[name].append((cycles, build.image))
            for name, (off, on) in data.items():
                rows.append([name, mode, off[0], on[0], off[1], on[1]])
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-j", type=int, default=3)
    args = parser.parse_args()
    if args.j < 1 or os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file():
        parser.error("use a positive worker count, check ticks and unset UC80_BENCH_FLAGS")
    with ThreadPoolExecutor(args.j) as pool:
        rows = [row for group in pool.map(check, programs()) for row in group]
    print(table(["Program", "Preset", "Cycles off", "Cycles on", "Bytes off", "Bytes on"],
                rows, range(2, 6)))
