"""Two isolated CP/M console trials assuming BDOS preserves alternate registers."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import contextlib
import io
from pathlib import Path
import re
import shutil
import subprocess
import sys
from unittest.mock import patch

from compilers import Build
import corpus
import early
import general_trials
import retention


LIB = retention.SOURCE / "lib"
WORK = early.ROOT / "bdos-trial"
TRIALS = ("bdos-library", "bdos-caller")
RESULTS = corpus.SAVED.parent


def console(source):
    """The library takes E and preserves BC, DE and HL. AF is scratch."""
    save = "\tPUSH\tBC\n\tPUSH\tDE\n\tPUSH\tHL\n\tLD\tA,E"
    restore = "\tPOP\tHL\n\tPOP\tDE\n\tPOP\tBC"
    if source.count(save) != 1 or source.count(restore) != 1:
        raise ValueError("unexpected console implementation")
    return source.replace(save, "\tLD\tA,E\n\tEXX\n\tLD\tE,A").replace(restore, "\tEXX")


def archive():
    """Verify the object collection before changing exactly one member."""
    dest = WORK / "objects"
    dest.mkdir(parents=True, exist_ok=True)
    members = []
    for obj in sorted((LIB / "lc").glob("*.rel")):
        members.append(dest / obj.name)
        shutil.copyfile(obj, members[-1])

    def make(name):
        lib = WORK / name
        lib.unlink(missing_ok=True)
        subprocess.run(["ulib80", "-c", lib, *members], capture_output=True, check=True)
        return lib

    if make("control.lib").read_bytes() != (LIB / "libc.lib").read_bytes():
        raise ValueError("rebuild the matching local libraries first")
    (dest / "lc_conout.mac").write_text(console((LIB / "lc/lc_conout.mac").read_text()))
    subprocess.run(["um80", "lc_conout.mac", "-o", "lc_conout.rel"],
                   cwd=dest, capture_output=True, check=True)
    make("exchange.lib")


def call_save(ops, call, small):
    """Collect a balanced run of saves, with at most one E argument load."""
    pairs = []
    end = call + 1
    while end < len(ops) and ops[end] in ("pop bc", "pop de", "pop hl"):
        pairs.append(ops[end][-2:])
        end += 1
    if not pairs or len(set(pairs)) != len(pairs):
        return
    start = call
    arg = None
    for index, pair in enumerate(pairs):
        if start and ops[start-1].startswith("ld e,") and arg is None:
            # A DE saved after this load must recover the new E.
            if "de" in pairs[:index]:
                return
            arg = ops[start-1][5:]
            start -= 1
        if not start or ops[start-1] != "push " + pair:
            return
        start -= 1
    if start and arg is None and "de" not in pairs and ops[start-1].startswith("ld e,"):
        arg = ops[start-1][5:]
        start -= 1
    before = []
    if arg is None:
        before = ["\tld\tA,E"]
        arg = "a"
    elif arg in {"b", "c", "d", "e", "h", "l"}:
        before = ["\tld\tA," + arg.upper()]
        arg = "a"
    elif arg != "a" and not re.fullmatch(r"-?\d+", arg):
        return
    repl = before + ["\texx", "\tld\tE," + arg.upper(), "\tcall\t__putchar_v", "\texx"]
    # The call and immediate widths are unchanged. Any added copies are
    # one byte. Never grow a sequence, require a strict saving for size.
    if len(repl) + int(small) > end - start:
        return
    return start, end, repl


def caller(code, small):
    """Only generated straight-line calls to the single-byte void helper."""
    lines = code.split("\n")
    ops = [" ".join(s.split(";")[0].lower().split()) for s in lines]
    edits = []
    first = None
    for i, line in enumerate(lines):
        if line.startswith("; Function "):
            first = i
            name = line.split()[2]
        elif first is not None and line.startswith("@" + name + "_ret:"):
            if not any("$" in s or "exx" == op or "af'" in op or "__UC80_" in s
                       for s, op in zip(lines[first:i], ops[first:i])):
                for k in range(first, i):
                    if ops[k] == "call __putchar_v":
                        change = call_save(ops, k, small)
                        if change and first < change[0] and change[1] <= i:
                            edits.append(change)
            first = None
    for start, end, repl in reversed(edits):
        lines[start:end] = repl
    return "\n".join(lines)


def tool(main, argv):
    # The assembler and linker use sys.argv. Each worker is a separate process.
    with patch.object(sys, "argv", list(map(str, argv))), contextlib.redirect_stdout(io.StringIO()):
        try:
            main()
        except SystemExit as exc:
            if exc.code:
                raise RuntimeError(argv) from exc


class FinalStage(corpus.Compiler):
    """Fork just before assembly or linking, with identical input objects."""
    def __init__(self, control, trial, base):
        super().__init__(control)
        self.trial = trial
        self.base = base

    def build(self, sources, defines, includes, work, mode):
        from um80 import ul80, um80
        name = work.parents[1].name
        original = (self.base / name if self.base else early.ROOT / "builds" / name / "corpus-on") / mode
        if (original / "unix.c").read_bytes() != sources[0].read_bytes():
            raise ValueError(f"source changed for {name}")
        flags = self._flags(mode)
        enabled = "--no-" + self.trial not in flags
        if self.control not in ("on", self.trial):
            raise ValueError(self.control)
        obj = original / "prog.rel"
        lib = LIB / "libc.lib"
        if self.trial == "bdos-library":
            lib = WORK / ("exchange.lib" if enabled else "control.lib")
        elif enabled:
            code = (original / "prog.mac").read_text()
            new = caller(code, mode == "size")
            if new != code:
                obj = work / "prog.rel"
                (work / "prog.mac").write_text(new)
                tool(um80.main, ["um80", work / "prog.mac", "-o", obj])
        image, syms = work / "prog.com", work / "prog.sym"
        tool(ul80.main, ["ul80", obj, lib, LIB / "runtime.lib", "-o", image, "-S", syms])
        if not enabled and image.read_bytes() != (original / "prog.com").read_bytes():
            raise ValueError(f"control changed for {name}/{mode}")
        labels = {s: int(p, 16) for p, s in (line.split() for line in syms.read_text().splitlines())}
        return Build(True, image, labels, command=" ".join([self.trial, *flags]),
                     image=labels["__BSS_START"]-256, bss=labels["__BSS_END"]-labels["__BSS_START"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, help="frozen input tree PROGRAM/PRESET")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--saved", action="store_true")
    mode.add_argument("--build-library", action="store_true",
                      help="only create the isolated CP/M archives in the work directory")
    parser.add_argument("-j", type=int, default=3)
    parser.add_argument("--only", choices=TRIALS)
    args = parser.parse_args()
    if args.build_library:
        archive()
        print(WORK / "exchange.lib")
        return
    for name in TRIALS:
        if args.only and name != args.only:
            continue
        path = RESULTS / (name + ".csv.gz")
        if not args.saved:
            if name == "bdos-library":
                archive()
            argv = ["corpus.py", "--check", "--disable", name, "-o", str(path), "-j", str(args.j)]
            with (patch.object(sys, "argv", argv),
                  patch.object(corpus, "ThreadPoolExecutor", ProcessPoolExecutor),
                  patch.object(corpus, "Compiler", lambda key: FinalStage(key, name, args.base))):
                corpus.main()
        rows = corpus.load(path, {"on": retention.MODES, name: retention.MODES})
        report = general_trials.comparison_tables(
            rows, {name: retention.MODES}, lambda data, key, mode: data, "bank_saves", name,
            f"Only the control adds `--no-{name}` at the final stage. BDOS preserves alternate registers.")
        (RESULTS.parents[1] / "docs" / (name + "_results.md")).write_text(report)


if __name__ == "__main__":
    main()
