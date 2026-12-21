"""Compare compiler optimizations on complete upstream programs."""

import argparse
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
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

# The hash table demo reads words with scanf("%100s") until EOF.
# On CP/M, use the same null byte as the other console programs.
WORD_READER = """
static int read_word(char *word) {
    static int done;
    int c, n = 0;
    if (done) return EOF;
    do {
        c = getchar();
    } while (c > 0 && isspace(c));
    while (c > 0 && !isspace(c)) {
        word[n++] = c;
        if (n == 100) break;
        c = getchar();
    }
    if (c <= 0) done = 1;
    word[n] = 0;
    return n ? 1 : EOF;
}
"""


def archive_input(root, project, path):
    # sources() has verified the complete archive, including its data files.
    with tarfile.open(root / (project + ".tar.gz")) as archive:
        member, = [m for m in archive if m.name.partition("/")[2] == path]
        return archive.extractfile(member).read().decode("ascii")


def unix_inputs():
    """Read the command argument at runtime. Keep the original command body."""
    inputs = {
        "bcd": {"bcd, short": "Z80\n", "bcd, mixed": "Hello, world! 2026\n",
                "bcd, full": "0123456789ABCDEF" * 3 + "\n"},
        "factor": {"factor, prime": "997\n", "factor, repeated": "28800\n",
                   "factor, mixed": "32767\n"},
    }
    cases = {case.name: case for case in early.cases() if case.name in inputs}
    files = early.sources(early.ROOT, {case.path for case in cases.values()})
    for name, samples in inputs.items():
        driver = 'static char arg0[]="' + name + '";\n' + r"""
static char arg1[49];
static char *arguments[] = {arg0, arg1, 0};
int main(void) {
    int c, n = 0;
    while (n < 48 && (c = getchar()) > 0 && c != '\n')
        arg1[n++] = c;
    unix_main(2, arguments);
    return 0;
}
"""
        src = replace(cases[name], stream=None, driver=driver).render(files)
        yield {"unix.c": src}, ["unix.c"], samples


def stream_inputs():
    """Run a Unix command and a library parser on console input."""
    names = ("tsort", "inet_addr")
    cases = {case.name: case for case in early.cases() if case.name in names}
    files = early.sources(early.ROOT, {case.path for case in cases.values()})
    # The tsort port reads pairs from an in-memory file. Fill it at runtime.
    driver = r"""
#undef getchar
static char text[512];
int main(void) {
    int c, n = 0;
    static char arg0[] = "tsort";
    static char *args[] = {arg0, 0};
    while (n < 511 && (c = getchar()) > 0)
        text[n++] = c;
    input_one.p = text;
    unix_main(1, args);
    return 0;
}
"""
    src = replace(cases["tsort"], stream="", driver=driver).render(files)
    yield {"unix.c": src}, ["unix.c"], {
        "tsort, chain": "build test\ntest install\n",
        "tsort, shared": "a b\na c\nb d\nc d\nd e\na b\n",
        "tsort, long": "".join(f"step{i} step{i+1}\n" for i in range(24)),
    }
    driver = r"""
int main(void) {
    int c, n = 0;
    char text[49];
    unsigned long value;
    while (n < 48 && (c = getchar()) > 0 && c != '\n')
        text[n++] = c;
    text[n] = 0;
    value = unix_inet_addr(text);
    printf("%u %u\n", (unsigned)(value >> 16) & 65535U, (unsigned)value & 65535U);
    return 0;
}
"""
    src = replace(cases["inet_addr"], driver=driver,
                  prefix="typedef unsigned long u_long;\n#define htonl(x) (x)\n").render(files)
    yield {"unix.c": src}, ["unix.c"], {
        "inet_addr, decimal": "192.0.2.37\n",
        "inet_addr, mixed": "0xc0.0.02.0x25\n",
        "inet_addr, short": "127.1\n",
        "inet_addr, invalid": "1.2.bad\n",
    }


def document_inputs():
    """Run Unix commands and a word counter on complete V7 files."""
    names = ("checkeq", "awk-fields", "expand", "head", "sum", "uniq")
    cases = {case.name: case for case in early.cases() if case.name in names}
    eqn = "v7/usr/doc/eqn/"
    makefile = "v7/usr/src/cmd/awk/makefile"
    manual = "v7/usr/man/man1/awk.1"
    paths = {eqn + "e0", eqn + "e1", makefile, manual}
    files = early.sources(early.ROOT, paths | {case.path for case in cases.values()})
    # The port reads an in-memory file. Fill it before the first read.
    reader = """
#undef getchar
static char text[6144];
int main(void) {
    int c, n = 0;
    while (n < 6143 && (c = getchar()) > 0)
        text[n++] = c;
    input_one.p = text;
"""
    for name in names:
        case = cases[name]
        if name == "checkeq":
            start = files[eqn + "e0"]
            inputs = {"eqn": start, "eqn-intro": start + files[eqn + "e1"]}
        else:
            inputs = {"makefile": files[makefile], "awk": files[manual]}
        entry = "int main(void) {"
        if case.driver.count(entry) != 1 or any(
                len(s) >= 6144 or "\0" in s or not s.isascii() for s in inputs.values()):
            raise ValueError(f"review the console input for {name}")
        driver = case.driver.replace(entry, reader)
        src = replace(case, stream="", driver=driver).render(files)
        yield {"unix.c": src}, ["unix.c"], {f"{name}, {k}": s for k, s in inputs.items()}

    ht = expansion.sources(corpus.WORK / "archives", "ht")
    yield ht, ["samples/demo.c", "ht.c"], {
        "ht-wordcount, sample": "foo bar the bar bar bar the\n",
        "ht-wordcount, makefile": files[makefile],
        "ht-wordcount, awk": files[manual],
    }


def programs():
    root = corpus.WORK / "archives"
    js = expansion.sources(root, "jsmn")
    yield js, ["example/jsondump.c"], {
        "jsondump, manifest": archive_input(root, "jsmn", "library.json"),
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
    ini = expansion.sources(root, "inih")
    yield ini, ["ini.c", "examples/ini_example.c"], {
        "inih, test.ini": archive_input(root, "inih", "examples/test.ini"),
    }
    yield ini, ["ini.c", "tests/unittest_string.c"], {"inih, strings": ""}
    yield from unix_inputs()
    yield from stream_inputs()
    yield from document_inputs()


def prepare(work, files, sources, inputs):
    for path, text in files.items():
        dst = work / path
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text)
    subprocess.run(["cc", "-std=c99", "-I.", *sources, "-o", "host"], cwd=work,
                   check=True, capture_output=True)
    expected = {}
    for name, stdin in inputs.items():
        if sources[-1] == "examples/ini_example.c":
            (work / "test.ini").write_text(stdin)
        host = subprocess.run(["./host"], input=stdin, cwd=work, text=True,
                              capture_output=True, check=True, timeout=10)
        if not host.stdout or host.stderr or "?!" in host.stdout:
            raise ValueError(f"check native output for {name}")
        expected[name] = host.stdout
    if sources == ["samples/demo.c", "ht.c"]:
        demo = files[sources[0]]
        scan = 'scanf("%100s", word)'
        entry = "int main(void) {"
        if demo.count(scan) != 1 or demo.count(entry) != 1:
            raise ValueError("review the console port of the hash table demo")
        text = demo.replace(entry, WORD_READER + "\n" + entry).replace(scan, "read_word(word)")
        (work / sources[0]).write_text(text)
        # Use 64-bit constants as in expansion.embedded.ht.
        text = files["ht.c"].replace("6037UL", "6037ULL").replace("8211UL", "8211ULL")
        (work / "ht.c").write_text(text)
    if sources[0] == "example/jsondump.c":
        text = files[sources[0]].replace("#include <unistd.h>", READER)
        text = text.replace("fread(buf, 1, sizeof(buf), stdin)", "read_input(buf, sizeof(buf))")
        if "read_input(buf, sizeof(buf))" not in text or "#include <unistd.h>" in text:
            raise ValueError("review the console port of jsondump")
        (work / sources[0]).write_text(text)
    if sources[-1] == "tests/test1.c":
        # size_t is unsigned int on this target. The host uses unsigned long.
        (work / sources[-1]).write_text(files[sources[-1]].replace("%lu", "%u"))
    if sources[0] == "ini.c":
        # The CP/M isspace macro can evaluate *--end more than once.
        # Use the function, as in the corpus driver.
        text = files["ini.c"].replace("#include <ctype.h>", "#include <ctype.h>\n#undef isspace")
        (work / "ini.c").write_text(text)
    if sources[-1] == "examples/ini_example.c":
        # Send the same file through the console to the string parser.
        text = files[sources[-1]].replace("int main(int argc, char* argv[])", READER + "\nint main(void)")
        text = text.replace("configuration config;", """configuration config;
    static char input[1024];
    read_input(input, sizeof(input)-1);""")
        text = text.replace('ini_parse("test.ini",', 'ini_parse_string(input,')
        if "ini_parse_string(input," not in text or any(len(s) >= 1024 for s in inputs.values()):
            raise ValueError("review the console port of ini_example")
        (work / sources[-1]).write_text(text)
    return expected


def check(program, control):
    files, sources, inputs = program
    rows = []
    with tempfile.TemporaryDirectory(dir=corpus.WORK) as tmp:
        work = Path(tmp)
        expected = prepare(work, files, sources, inputs)
        code = [work / path for path in sources]
        for mode in retention.MODES:
            data = {name: [] for name in inputs}
            for key in (control, "on"):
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
    parser.add_argument("--disable", choices=("local-values", "libc-regs", "stack-exchange",
                                             "outline-merge", "constant-reuse", "branch-fold",
                                             "pair-copy", "byte-forward"),
                        default="local-values")
    args = parser.parse_args()
    if args.j < 1 or os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file():
        parser.error("use a positive worker count, check ticks and unset UC80_BENCH_FLAGS")
    with ThreadPoolExecutor(args.j) as pool:
        groups = pool.map(lambda program: check(program, args.disable), programs())
        rows = [row for group in groups for row in group]
    print(table(["Program", "Preset", "Cycles off", "Cycles on", "Bytes off", "Bytes on"],
                rows, range(2, 6)))
