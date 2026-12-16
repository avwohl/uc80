"""Attribute cycles of verified CP/M runs to executed Z80 instructions.

Build an instrumented *copy* of z88dk-ticks. Scoring always uses the original
emulator. Accept a profile only if output and cycle count both reproduce.
"""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import early
import early_report

# Z80 DD/FD prefixes take separate iterations in cpu_run. Start the count
# before the prefix and attribute the complete instruction to its first byte.
DECLARATIONS = """\
    static unsigned long long counts[65536], elapsed[65536];
    static unsigned int opcode[65536];
    static unsigned int address;
    static unsigned long long before;
"""
START = """\
    if (ih) {
        address = pc;
        before = st;
        unsigned int code = get_memory_inst(pc);
        if (code == 0xdd || code == 0xfd || code == 0xed)
            code = (code << 8) | get_memory_inst((uint16_t)(pc+1));
        if (counts[address] && opcode[address] != code) abort();
        opcode[address] = code;
    }
"""
END = """\
    if (ih) {
        counts[address]++;
        elapsed[address] += st - before;
    }
"""
DUMP = """\
  for (unsigned int n = 0; n < 65536; n++)
    if (counts[n]) fprintf(stderr, "PC %04x %x %llu %llu\\n", n, opcode[n], counts[n], elapsed[n]);
"""


def build(src, target):
    """Build in a fresh temporary tree. Never modify a user's z88dk checkout."""
    for path in ("src/ticks", "src/common", "ext/uthash", "ext/lua"):
        shutil.copytree(src / path, target / path, ignore=shutil.ignore_patterns("*.o", "*.d"))
    for name in ("Make.common", "config.h", "portability.h"):
        shutil.copyfile(src / "src" / name, target / "src" / name)
    code = target / "src/ticks/ticks.c"
    prefix, entry, text = code.read_text().partition("void cpu_run(")
    text, end, suffix = text.partition("  } while ( pc != end && st < counter  );")
    if not entry or not end:
        raise ValueError("cannot locate the emulator instruction loop")
    fetch = "    switch( (opc = get_memory_inst(pc++)) ){"
    for marker, replacement in [
        ("  uint8_t opc;\n\n  do{", "  uint8_t opc;\n" + DECLARATIONS + "\n  do{"),
        (fetch, START + fetch),
    ]:
        if text.count(marker) != 1:
            raise ValueError("review cpu_run in this z88dk release before profiling")
        text = text.replace(marker, replacement)
    code.write_text(prefix + entry + text + END + end + "\n" + DUMP + suffix)
    subprocess.run(["make", "-s", "-j", "3", "z88dk-ticks"], cwd=code.parent, check=True)
    return code.parent / "z88dk-ticks"


def group(op):
    """Disjoint cost buckets. Classify by addressing mode, never by symbol."""
    if op >> 8 in (0xdd, 0xfd):
        b = op & 255
        if (b in (0x34, 0x35, 0x36, 0xcb) or
                (b != 0x76 and (0x70 <= b <= 0x77 or 0x40 <= b < 0xc0 and b % 8 == 6))):
            return "indexed"
        if b in (0xe1, 0xe5):
            return "stack"
        if b in (0x22, 0x2a):
            return "direct"
    if op in (0x22, 0x2a, 0x32, 0x3a) or (op & 0xffc7) == 0xed43:
        return "direct"
    if op < 256 and (op & 0xcb) == 0xc1:
        return "stack"
    if op in (0xc9, 0xcd) or (op < 256 and (op & 0xc7) in (0xc0, 0xc4)):
        return "calls"
    return "other"


GROUPS = ("indexed", "direct", "stack", "calls", "other")
FIELDS = ("name", "compiler", "cycles", *GROUPS, "math_vm", "binary")


def math_vm(folder):
    """Use the linked range of lc_vm, which has one public symbol at its start."""
    symbols = {label: int(addr, 16) for addr, label in
               (line.split() for line in (folder / "prog.sym").read_text().splitlines())}
    start = symbols.get("__VM_RUN")
    if start is None:
        return range(0)
    end = min(address for address in symbols.values() if address > start)
    # Measured by assembling lc_vm.mac separately with um80 for this revision.
    if end - start != 756:
        raise ValueError("review the math interpreter boundaries in the link map")
    return range(start, end)


def measure(emulator, row, want, details):
    name, cc = row["name"], row["compiler"]
    folder = early.ROOT / "builds" / name / cc / "speed"
    if early.digest((folder / "unix.c").read_text()) != row["source"]:
        raise ValueError(f"source changed for {name}/{cc}")
    com = next(p for p in folder.iterdir() if p.name.lower() == "prog.com")
    result = subprocess.run([emulator, "-l", "100", "-pc", "100", "-counter", "999999999999",
                             com.name], cwd=folder, capture_output=True, timeout=10, check=True)
    output = result.stdout.decode("ascii").replace("\r", "").expandtabs()
    if output != want.expandtabs() + row["cycles"] + "\n":
        raise ValueError(f"output or cycles changed for {name}/{cc}")
    vm_range = math_vm(folder) if cc == "uc80" else range(0)
    vm_cycles = 0
    cost = Counter()
    records = []
    for line in result.stderr.decode().splitlines():
        if not line.startswith("PC "):
            continue
        _, addr, code, count, cycles = line.split()
        category = group(int(code, 16))
        cost[category] += int(cycles)
        if int(addr, 16) in vm_range:
            vm_cycles += int(cycles)
        records.append((addr, code, category, count, cycles))
    if sum(cost.values()) != int(row["cycles"]):
        raise ValueError(f"incomplete profile for {name}/{cc}")
    with (details / f"{name}-{cc}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("pc", "opcode", "group", "executions", "cycles"))
        writer.writerows(records)
    return (name, cc, row["cycles"], *(cost[k] for k in GROUPS),
            vm_cycles if cc == "uc80" else "", hashlib.sha256(com.read_bytes()).hexdigest())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("matrix", type=Path)
    ap.add_argument("-o", type=Path, default=early.ROOT / "profile.csv")
    ap.add_argument("--source", type=Path, default=early.ticks_path().parents[1])
    args = ap.parse_args()
    rows = early_report.read_rows([args.matrix], history=False)
    golden = json.loads(early.GOLDEN.read_text())
    details = early.ROOT / "profiles"
    details.mkdir(parents=True, exist_ok=True)
    profiles = []
    with tempfile.TemporaryDirectory() as tmp:
        emulator = build(args.source, Path(tmp))
        for (name, cc, mode), row in sorted(rows.items()):
            if mode == "speed" and row["status"] == "PASS":
                profiles.append(measure(emulator, row, golden[name]["output"], details))
    with args.o.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(profiles)
    print(f"{len(profiles)} speed runs matched the original output and total cycles")


if __name__ == "__main__":
    main()
