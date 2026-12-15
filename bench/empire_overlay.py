"""Build and check the pinned Empire port using two CP/M disk overlays."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

import run


def split(source):
    """Keep the game state, combat and I/O resident, split at turn boundaries."""
    preamble, rest = source.split("char *Z[7][7]", 1)
    state, rest = rest.split("void CLS(void)", 1)
    common, rest = rest.split("void print_revenue_report(void)", 1)
    human, rest = rest.split("void player_computer(void)", 1)
    computer, tail = rest.split("#ifdef INSTR", 1)
    declarations = ["extern char *Z[7][7];", "extern double_t A[7][20];"]
    for line in state[state.index("char buf["):].splitlines():
        if line.strip():
            declarations.append("extern " + re.split(r"[;=]", line)[0].strip() + ";")
    common = "void CLS(void)" + common
    for signature in re.findall(r"^(?:void|double_t) \w+\([^)]*\)", common, re.M):
        declarations.append(signature + ";")
    interface = preamble + "\n".join(declarations) + "\n"
    root = preamble + '#include <overlay.h>\nchar *Z[7][7]' + state + common
    call = "(K > NP) ? player_computer() : player_human();"
    if tail.count(call) != 1:
        raise ValueError("expected one turn dispatch in the Empire port")
    tail = tail.replace(call, '''if (ovl_call(K > NP ? "CPU.OVL" : "HUMAN.OVL", 0, NULL)) {
            puts("Unable to load turn"); exit(1);
         }''')
    return {
        "resident.c": root + "#ifdef INSTR" + tail,
        "human.c": interface + "void print_revenue_report(void)" + human +
                   "\nint overlay_main(int unused) { player_human(); return 0; }\n",
        "cpu.c": interface + "void player_computer(void)" + computer +
                 "\nint overlay_main(int unused) { player_computer(); return 0; }\n",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("work", type=Path)
    ap.add_argument("--mode", choices=["size", "speed", "default"], default="size")
    ap.add_argument("--window", type=lambda x: int(x, 0), default=0x4800)
    ap.add_argument("--emulator", type=Path, default=run.BENCH.parent.parent / "cpmemu/src/cpmemu")
    args = ap.parse_args()
    work = args.work.resolve()
    if work.exists() and any(work.iterdir()) and not (work / "EMPIRE.json").exists():
        ap.error("use a dedicated work directory for the generated game sources")
    manifest = run.load_manifest()
    game = next(p for p in manifest["program"] if p["name"] == "empire-trefonas")
    run.prepare_sources(game, manifest["repo"], work)
    # The CP/M console delivers Enter as CR. The ticks adapter normally
    # discards it because ticks supplies LF separately.
    console = work / "sglue.c"
    old = r"if (c == '\r')" + "\n            continue;"
    if console.read_text().count(old) != 1:
        ap.error("unexpected console adapter, check the Enter key conversion")
    console.write_text(console.read_text().replace(old, r"if (c == '\r') return '\n';"))
    for name, text in split((work / "empire.c").read_text(encoding="latin-1")).items():
        (work / name).write_text(text, encoding="latin-1")
    subprocess.run([sys.executable, "-m", "uc80.images", "cpm", "resident.c",
                    "posix_shim.c", "sglue.c", "-I", str(run.BENCH), "-m", "CPU=cpu.c",
                    "-m", "HUMAN=human.c", "--mode", args.mode, "--window", str(args.window),
                    "-o", "EMPIRE.COM"], check=True, cwd=work)
    info = json.loads((work / "EMPIRE.json").read_text())
    print("Resident end including window and BSS", hex(info["resident"]["__END__"]))
    result = subprocess.run([args.emulator.resolve(), "EMPIRE.COM"], cwd=work, timeout=120,
                            input=run.get_stdin(game) + "\x1a", capture_output=True,
                            text=True, errors="replace")
    (work / "stderr.txt").write_text(result.stderr)
    actual = run.normalize(result.stdout)
    (work / "output.txt").write_text(actual)
    if result.returncode or actual != run.normalize(run.golden_path(game).read_text()):
        sys.exit(f"Empire check failed. See {work}/output.txt and stderr.txt")
    print(f"Empire passed {len(actual.splitlines())} lines")


if __name__ == "__main__":
    main()
