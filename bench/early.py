"""Build and run the separate historical Unix comparison. See docs/early_unix.md."""

import argparse
import csv
import hashlib
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import shutil
import subprocess
import sys

from compilers import BENCH, Sdcc, Uc80, Z88dk
from cc_llvmz80 import LlvmZ80
from cc_z88dk80cc import Z88dk80cc
from run import cell_lock, image_end, run_ticks, ticks_path
from early_unix.ports import sources
from early_unix.library import library
from early_unix.numeric import numeric
from early_unix.commands import commands, additional

ROOT = BENCH / "_work/early"
PEERS = ("llvm-z80", "z88dk-80cc", "z88dk-zsdcc", "sdcc", "z88dk-sccz80")
GOLDEN = BENCH / "early_unix/golden.json"
KNOWN = BENCH / "early_unix/known"
NOTICES = ("LICENSE", "ALU-USA-statement.pdf", "Caldera-license.pdf")
LIMIT = 0xc9fe - 2048  # SP at CP/M entry, with 2 KiB reserved for the stack
FIELDS = ("name", "kind", "compiler", "mode", "status", "image", "bss", "cycles", "source")


# Match the upstream minsize and speed presets for this experiment, leaving
# historical CP/M adapters and previously published runs unchanged.
class LocalUc80(Uc80):
    @staticmethod
    def _flags(mode):
        return ["-O0"] if mode == "O0" else Uc80._flags(mode)


class LLVM(LlvmZ80):
    def _flags(self, defines, includes, mode):
        return ["-Oz" if x == "-Os" else x for x in super()._flags(defines, includes, mode)]


class Classic(Z88dk):
    def _flags(self, mode):
        if self.backend == "zsdcc":
            opt = "-SO3" if mode == "size" else "-SO2"
            return ["-compiler=sdcc", opt, "--max-allocs-per-node200000", "--opt-code-" + mode]
        return ["-compiler=sccz80"] + (["-O3"] if mode == "size" else ["-O2", "--opt-code-speed"])


class Eighty(Z88dk80cc):
    def _flags(self, mode):
        return ["-compiler=80cc", "-O2", "--opt-code-size" if mode == "size" else "-fframe-pointer"]


def cases():
    yield from library()
    yield from numeric()
    yield from commands()
    yield from additional()


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def input_digest(case, code):
    """Bind external input bytes to the source without exposing them at compile time."""
    return digest(code + ("\0" + case.stdin if case.stdin else ""))


def host(src, *, stdin=""):
    build = subprocess.run(["cc", "-std=c99", "-O0", "-fno-builtin", src.name,
                            "-lm", "-o", "host"], cwd=src.parent, capture_output=True)
    (src.parent / "log").write_bytes(build.stdout + build.stderr)
    if build.returncode:
        raise ValueError(build.stderr.decode(errors="replace"))
    p = subprocess.run(["./host"], cwd=src.parent, input=stdin.encode("ascii"),
                       capture_output=True, timeout=3, check=True)
    if not p.stdout:
        raise ValueError(f"empty output from {src}")
    return p.stdout.decode("ascii")


def measure(task, *, stdin=""):
    case, code, comp, mode, name, want = task
    work = ROOT / "builds" / case.name / name / mode
    with cell_lock(work):
        return run_case(case, code, comp, mode, name, want, work, stdin=stdin or case.stdin)


def run_case(case, code, comp, mode, name, want, work, *, stdin=""):
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    src = work / "unix.c"
    src.write_text(code)
    row = dict(name=case.name, kind=case.kind, compiler=name, mode=mode,
               status="BUILD", source=input_digest(case, code))
    build = comp.build([src], [], [], work, mode)
    (work / "log").write_text(build.command + "\n" + build.log)
    if not build.ok:
        if re.search(r"^timeout after \d+s", build.log, re.M):
            row["status"] = "BUILD-TIMEOUT"
        return row
    if build.bss is None or build.image is None:
        row["status"] = "NO-MAP"
        return row
    row.update(image=build.image, bss=build.bss)
    if image_end(build.image, build.bss, build.com.stat().st_size) > LIMIT:
        row["status"] = "TOO-BIG"
        return row
    out, total = run_ticks(build.com, stdin=stdin, timeout=getattr(comp, "run_timeout", 6))
    (work / "output").write_text(out)
    if not total:
        row["status"] = "TIMEOUT"
    elif out.replace("\r", "").expandtabs() != want.expandtabs():
        row["status"] = "WRONG"
    else:
        row.update(status="PASS", cycles=total)
    return row


def prepare(destination, programs, files):
    """Keep originals with their notices and the exact compiler inputs separately."""
    for path, text in files.items():
        original = destination / "original" / path
        original.parent.mkdir(parents=True, exist_ok=True)
        original.write_bytes(text.encode("latin1"))
    patched = destination / "ported"
    patched.mkdir(parents=True, exist_ok=True)
    for case, code, _ in programs:
        (patched / (case.name + ".c")).write_bytes(code.encode())


def known_mismatch(row, root):
    """A known numerical difference stays WRONG and receives no timing."""
    expected = KNOWN / (row["name"] + ".txt")
    if row["status"] != "WRONG" or not expected.is_file():
        return False
    actual = root / "builds" / row["name"] / row["compiler"] / row["mode"] / "output"
    return actual.read_bytes() == expected.read_bytes()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("programs", nargs="*")
    action = p.add_mutually_exclusive_group()
    action.add_argument("--golden", action="store_true", help="compile and execute ported sources on host")
    action.add_argument("--prepare", action="store_true", help="save original and ported C without compiling")
    action.add_argument("--check", action="store_true", help="check all uc80 programs in both presets")
    p.add_argument("-j", type=int, default=6)
    p.add_argument("-c", choices=("uc80", *PEERS), action="append")
    p.add_argument("--label", default="uc80", help="uc80 build identifier")
    p.add_argument("-m", choices=("size", "speed", "default", "O0"), action="append")
    p.add_argument("-o", type=Path, default=ROOT / "run.csv")
    args = p.parse_args()
    if args.check:
        if args.programs or args.m or args.c or args.label != "uc80":
            p.error("--check runs the complete uc80 suite without filters")
        args.c = ["uc80"]
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", args.label):
        p.error("invalid uc80 build label")
    if args.label in PEERS:
        p.error("a uc80 label cannot be a peer name")
    if args.m and {"default", "O0"}.intersection(args.m) and args.c != ["uc80"]:
        p.error("use -c uc80 for default and O0 builds")
    for choices in (args.c, args.m):
        if choices and len(set(choices)) != len(choices):
            p.error("duplicate compiler or mode")
    inventory = list(cases())
    names = {c.name for c in inventory}
    if len(names) != len(inventory) or set(args.programs) - names:
        p.error("duplicate case or unknown program")
    todo = [c for c in inventory if not args.programs or c.name in args.programs]
    paths = {c.path for c in todo}
    if args.prepare:
        for tree in {c.path.split("/")[0] for c in todo}:
            paths.update(f"{tree}/{notice}" for notice in NOTICES)
    files = sources(ROOT, paths)
    golden = json.loads(GOLDEN.read_text()) if GOLDEN.exists() else {}
    if args.golden:
        errors = []
        for c in todo:
            d = ROOT / "host" / c.name
            d.mkdir(parents=True, exist_ok=True)
            src = d / "unix.c"
            try:
                code = c.render(files)
                src.write_text(code)
                golden[c.name] = {"sha256": digest(code), "output": host(src)}
            except Exception as e:
                print(c.name, e, file=sys.stderr)
                errors.append(c.name)
        if not errors:
            if not args.programs:
                golden = {name: golden[name] for name in names}
            GOLDEN.write_text(json.dumps(golden, indent=2, sort_keys=True) + "\n")
        print(len(todo), "host builds,", len(errors), "errors", errors)
        return int(bool(errors))
    programs = []
    for case in todo:
        code = case.render(files)
        ref = golden[case.name]
        if digest(code) != ref["sha256"]:
            p.error(case.name + " has changed since the host run")
        programs.append((case, code, ref["output"]))
    if args.prepare:
        destination = ROOT / "sources"
        prepare(destination, programs, files)
        print(f"Prepared {len(programs)} verified programs in {destination}")
        return 0
    if not ticks_path().exists() or os.environ.get("UC80_BENCH_FLAGS"):
        p.error("check ticks path and unset UC80_BENCH_FLAGS")
    tools = {c.name: c for c in (LocalUc80(), Sdcc(), LLVM(), Classic("sccz80"), Classic("zsdcc"), Eighty())}
    jobs = []
    for key in args.c or ("uc80", *PEERS):
        comp = tools[key]
        if not comp.available():
            p.error(key + " unavailable")
        label = args.label if key == "uc80" else key
        for mode in args.m or ("size", "speed"):
            for case, code, want in programs:
                jobs.append((case, code, comp, mode, label, want))
    passed = known = 0
    with args.o.open("w", newline="") as f, ThreadPoolExecutor(args.j) as pool:
        rows = csv.DictWriter(f, FIELDS, lineterminator="\n")
        rows.writeheader()
        for future in as_completed([pool.submit(measure, job) for job in jobs]):
            row = future.result()
            rows.writerow(row)
            f.flush()
            if row["status"] == "PASS":
                passed += 1
            else:
                print(*[row[k] for k in ("name", "compiler", "mode", "status")], flush=True)
                if args.check and known_mismatch(row, ROOT):
                    known += 1
    if args.check:
        total = 2 * len(inventory)
        print(f"{passed}/{total} passed, {known} known output differences, "
              f"{total - passed - known} unexpected failures")
        return int(passed + known != total)


if __name__ == "__main__":
    sys.exit(main())
