"""Run the Z80 Bench harness with uc80's size and speed presets."""
import argparse
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib

from import_suites import import_suite, source_option


def check(data, *, snapshot=True):
    """Upstream reports failing programs in JSON but exits successfully."""
    workloads = {name for name, meta in data["benchmarks"].items() if meta["tier"] != "cstd"}
    probes = data["benchmarks"].keys() - workloads
    expected = {(name, preset) for name in workloads for preset in ("minsize", "speed")}
    expected.update((name, "speed") for name in probes)
    rows = data["results"]
    if (not workloads or not probes or (snapshot and (len(workloads), len(probes)) != (17, 85))
            or len(rows) != len(expected)
            or {(r["bench"], r["preset"]) for r in rows} != expected):
        sys.exit("Unexpected Z80 Bench inventory")
    failures = [r for r in rows if r["status"] != "ok"]
    for row in failures:
        print(row["bench"], row["preset"], row["status"], file=sys.stderr)
    return bool(failures)


def run_flags(path):
    config = tomllib.loads(path.read_text())["uc80"]["z80"]
    return config["minsize"], config["speed"]


def add_options(path, *, crc_tables=False, disable=None):
    """Apply the requested options to both uc80 presets in the temporary copy."""
    if disable is not None and not re.fullmatch("[a-z0-9-]+", disable):
        raise ValueError("expected an optimization name without the --no- prefix")
    if not crc_tables and disable in ("crc-tables", "loop-ir", "loop-ir-regs"):
        raise ValueError("use --crc-tables to measure a CRC table control")
    text = path.read_text()
    before = tomllib.loads(text)
    flags = before["uc80"]["z80"]
    for preset in ("minsize", "speed"):
        if crc_tables:
            flags[preset].append("--crc-tables")
        if disable is not None:
            flags[preset].append("--no-" + disable)
    # Check the complete result so a different compiler cannot change by accident.
    start = text.index("[uc80]")
    end = text.find("\n[", start)
    end = len(text) if end < 0 else end
    section = re.sub(r"(?m)^z80\.(minsize|speed)\s*=.*$",
                     lambda m: f"z80.{m[1]} = {json.dumps(flags[m[1]])}", text[start:end])
    changed = text[:start] + section + text[end:]
    if tomllib.loads(changed) != before:
        raise ValueError("review the upstream uc80 configuration")
    path.write_text(changed)


def python_launcher(bindir, executable):
    # The upstream version probe runs bin/python. A symlink here makes
    # Python look for pyvenv.cfg in the temporary benchmark directory.
    launcher = bindir / "python"
    launcher.write_text(f'#!/bin/sh\nexec {shlex.quote(str(executable))} "$@"\n')
    launcher.chmod(0o755)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("-o", "--output", type=Path, help="save the upstream JSON results")
    ap.add_argument("--disable", metavar="NAME", help="add --no-NAME to both uc80 presets")
    ap.add_argument("--crc-tables", action="store_true",
                    help="request CRC tables before applying the control")
    source_option(ap)
    args = ap.parse_args()
    root = import_suite("z80-bench", args.source)
    # Leave the imported sources intact.
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(root, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".cache"))
        cache = root / ".cache"
        cache.mkdir(exist_ok=True)
        (work / ".cache").symlink_to(cache, target_is_directory=True)
        patch = Path(__file__).resolve().parent / "support/peer/uc80-presets.patch"
        flags = run_flags(work / "compilers.toml")
        if flags == ([], []):
            subprocess.run(["git", "apply", patch], cwd=work, check=True)
            flags = run_flags(work / "compilers.toml")
        if flags != (["--opt-code-size"], ["--opt-code-speed"]):
            ap.error(f"review upstream uc80 preset flags {flags}")
        if args.crc_tables or args.disable is not None:
            try:
                add_options(work / "compilers.toml", crc_tables=args.crc_tables, disable=args.disable)
            except ValueError as exc:
                ap.error(str(exc))
        bindir = work / "bin"
        bindir.mkdir()
        python_launcher(bindir, sys.executable)
        for tool in ("uc80", "um80", "ul80"):
            path = shutil.which(tool)
            if not path:
                ap.error(f"{tool} not on PATH")
            (bindir / tool).symlink_to(Path(path).absolute())
        output = work / "results.json"
        subprocess.run([sys.executable, work / "bench.py", "--bin", f"uc80={bindir}",
                        "-c", "uc80", "-t", "z80", "-p", "minsize", "-p", "speed",
                        "-j", str(args.jobs), "-o", output], check=True)
        data = json.loads(output.read_text())
        # No Git metadata in a source archive. Record the exact harness revision.
        data["commit"] = root.name
        if args.output:
            args.output.write_text(json.dumps(data, indent=1) + "\n")
        return check(data, snapshot=args.source == "snapshot")


if __name__ == "__main__":
    sys.exit(main())
