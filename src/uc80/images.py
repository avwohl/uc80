"""Link a resident CP/M program with disk overlays, or a banked Neo Geo ROM.

Each named module is a separate C translation unit. The linker resolves
its external references to resident addresses. See docs/images.md.
"""
import argparse
import binascii
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile


LIB = Path(__file__).resolve().parent / "lib"


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{args[0]} failed\n{result.stdout}{result.stderr}")


def labels(path):
    return {name.upper(): int(addr, 16)
            for addr, name in (line.split() for line in path.read_text().splitlines() if line.strip())}


def assemble(base, text):
    src = base.with_suffix(".mac")
    obj = base.with_suffix(".rel")
    src.write_text(text)
    run("um80", src, "-o", obj)
    return obj


def compile_unit(base, source, args):
    # Separate compilation keeps public functions reachable and prevents
    # calling-convention specialization across the resident boundary.
    flags = ["--no-whole-program", "--no-embed-runtime", "--no-embed-startup",
             "--no-shared-storage", "--no-register-cc", "--no-regcall"]
    if args.target == "neogeo":
        flags.append("--target=rom")
    if args.mode != "default":
        flags.append("--opt-code-" + args.mode)
    mac = base.with_suffix(".mac")
    run(sys.executable, "-m", "uc80.main", source, "-o", mac, *flags,
        *["-I" + d for d in args.include])
    text = mac.read_text()

    def names(directive):
        return {n.strip().upper() for line in re.findall(
            rf"^\s*{directive}\s+([^;\n]+)", text, re.I | re.M) for n in line.split(",")}
    return assemble(base, text), names("extrn") - names("public")


def bank_stub(name, number):
    # Publish the new bank *before* IN. An NMI between those instructions
    # restores the intended mapping, and the interrupted IN repeats it.
    # The previous bank lives on this invocation's stack, never in a global.
    return f"""
    PUBLIC _{name}
_{name}:
    LD HL,2
    ADD HL,SP
    LD E,(HL)
    INC HL
    LD D,(HL)
    LD A,(__mapped_bank)
    PUSH AF
    LD A,{number}
    LD (__mapped_bank),A
    LD B,A
    LD C,0BH
    IN A,(C)
    PUSH DE
    CALL 08000H
    POP DE
    POP AF
    LD (__mapped_bank),A
    LD B,A
    LD C,0BH
    IN A,(C)
    RET
"""


def link_root(work, args, modules, imports):
    rom = args.target == "neogeo"
    objects = [compile_unit(work / f"root{i}", path, args)[0]
               for i, path in enumerate(args.resident)]
    # Reference library calls made only from a module. All modules share
    # the resident libc, startup state, runtime and heap.
    refs = "".join(f"    EXTRN {s}\n    DW {s}\n" for s in sorted(imports))
    sym = work / "resident.sym"
    image = work / "resident.bin"
    flags = ["--fatal-mult-def", "-o", image, "-S", sym, "--min-stack", f"{args.stack:X}"]
    if rom:
        glue = "    .Z80\n    DSEG\n__mapped_bank: DB 2\n    CSEG\n"
        for i, name in enumerate(modules, 2):
            glue += bank_stub(name, i)
        # The installed wheel includes the vector source, not a .rel.
        objects.insert(0, assemble(work / "vectors", (LIB / "crt0_rom_vec.mac").read_text()))
        flags += ["--bin", "-p", "0", "-d", "F800", "--rom-data", "--rom-size", "8000",
                  "--ram-end", "10000"]
        libc = LIB / "libc_rom.lib"
    else:
        guard = assemble(work / "guard", f"""    .Z80
    CSEG
    EXTRN __END__,__start
    LD HL,(6)
    LD DE,__END__+{args.stack}
    OR A
    SBC HL,DE
    JP C,0
    JP __start
    END
""")
        objects[0:0] = [guard, LIB / "crt0.rel"]
        glue = f"""    .Z80
    COMMON /UCWINDOW/
    PUBLIC _ovl_window
_ovl_window: DS {args.window}
    CSEG
    PUBLIC _ovl_identity,_ovl_capacity
_ovl_identity: DB 0,0,0,0,0,0,0,0
_ovl_capacity: DW {args.window}
"""
        libc = LIB / "libc.lib"
        flags += ["--ram-end", f"{args.bdos:X}"]
    objects.append(assemble(work / "resident_glue", glue + refs + "    END\n"))
    run("ul80", *flags, *objects, libc, LIB / "runtime.lib")
    table = labels(sym)
    data = bytearray(image.read_bytes())
    if not rom:
        if max(table["__END__"], 256 + len(data)) + args.stack > args.bdos:
            raise ValueError("resident, window and stack exceed the configured CP/M memory")
        if table["_OVL_WINDOW"] + args.window > table["__END__"]:
            raise ValueError("overlay window overlaps the heap")
        offset = table["_OVL_IDENTITY"] - 256
        data[offset:offset+8] = hashlib.sha256(data).digest()[:8]
    return data, table


def link_module(work, obj, refs, root, origin, limit, rom):
    missing = refs - root.keys()
    if missing:
        raise ValueError(f"missing resident symbols {sorted(missing)}")
    entry = "_bank_main" if rom else "_overlay_main"
    # Give the entry a fixed offset regardless of source definition order.
    glue = f"    .Z80\n    CSEG\n    EXTRN {entry}\n    JP {entry}\n"
    glue += "".join(f"    PUBLIC {s}\n{s} EQU 0{root[s]:04X}H\n" for s in sorted(refs))
    jump = assemble(work / "entry", glue + "    END\n")
    image = work / "module.bin"
    sym = work / "module.sym"
    flags = ["--bin", "--fill", "00", "--fatal-mult-def", "-p", f"{origin:X}",
             "--rom-size", f"{limit:X}", "--ram-end", f"{origin + limit:X}"]
    if rom:
        # Switchable banks cannot contain writable globals or COMMON.
        flags += ["-d", "C000", "--rom-data"]
    run("ul80", *flags, "-o", image, "-S", sym, jump, obj)
    symbols = labels(sym)
    if not origin <= symbols[entry.upper()] < origin + limit:
        raise ValueError("entry outside the module")
    if rom and (symbols["__DATA_LEN"] or symbols["__BSS_END"] != 0xC000):
        raise ValueError("move writable bank data to resident RAM")
    data = image.read_bytes()
    if not rom:
        used = symbols["__BSS_START"] - origin
        if not 3 <= used <= limit or symbols["__END__"] > origin + limit:
            raise ValueError("overlay code, data or BSS exceeds its window")
        data = data[:(used + 127) // 128 * 128]
    return data, symbols


def build(args, work):
    rom = args.target == "neogeo"
    modules = {}
    for i, spec in enumerate(args.module):
        name, sep, path = spec.partition("=")
        if not sep or not re.fullmatch(r"[A-Za-z_]\w*", name, re.ASCII):
            raise ValueError("expected NAME=source.c")
        if not rom and len(name) > 8:
            raise ValueError("CP/M filenames have at most eight characters before .OVL")
        if name.upper() in {key.upper() for key in modules}:
            raise ValueError(f"duplicate module {name}")
        modules[name] = compile_unit(work / f"unit{i}", path, args)
    if rom and len(modules) > 254:
        raise ValueError("too many banks")
    imports = set().union(*(refs for _, refs in modules.values()))
    if rom:
        imports -= {"_" + name.upper() for name in modules}
    data, root = link_root(work, args, modules, imports)
    origin = 0x8000 if rom else root["_OVL_WINDOW"]
    limit = 0x4000 if rom else args.window
    files = {}
    layout = {"target": args.target, "resident": root, "window": origin,
              "capacity": limit, "stack": args.stack, "modules": {}}
    for number, (name, (obj, refs)) in enumerate(modules.items(), 2):
        payload, symbols = link_module(work, obj, refs, root, origin, limit, rom)
        item = {"symbols": symbols, "bytes": len(payload), "imports": sorted(refs)}
        if rom:
            item["bank"] = number
            data.extend(payload)
        else:
            start = root["_OVL_IDENTITY"] - 256
            header = struct.pack("<4s8s11sHH", b"UC01", data[start:start+8],
                                 (name.upper().ljust(8) + "OVL").encode("ascii"),
                                 len(payload), binascii.crc_hqx(payload, 0xffff))
            files[name.upper() + ".OVL"] = header.ljust(128, b"\0") + payload
        layout["modules"][name] = item
    # Publish only after all modules have linked successfully.
    out = args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    for name, contents in files.items():
        (out.parent / name).write_bytes(contents)
    out.write_bytes(data)
    out.with_suffix(".json").write_text(json.dumps(layout, indent=2, sort_keys=True) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target", choices=("cpm", "neogeo"))
    ap.add_argument("resident", nargs="+", type=Path)
    ap.add_argument("-o", "--output", required=True, type=Path)
    ap.add_argument("-I", "--include", action="append", default=[])
    ap.add_argument("-m", "--module", action="append", required=True, metavar="NAME=FILE")
    ap.add_argument("--mode", choices=("default", "size", "speed"), default="size")
    def number(value):
        return int(value, 0)

    ap.add_argument("--window", type=number, default=0x4000, help="CP/M overlay bytes")
    ap.add_argument("--bdos", type=number, default=0xe400, help="CP/M BDOS base")
    ap.add_argument("--stack", type=number, default=512, help="minimum free stack bytes")
    args = ap.parse_args(argv)
    if not 1 <= args.stack <= 65535 or not 256 < args.bdos <= 65535:
        ap.error("invalid stack or BDOS boundary")
    if not 128 <= args.window <= 0xff00 or args.window % 128:
        ap.error("window must be a positive whole number of CP/M records")
    if args.output.suffix.lower() in (".ovl", ".json", ".c", ".h", ".mac"):
        ap.error("output name conflicts with the generated files")
    sources = [*args.resident, *(Path(spec.partition("=")[2]) for spec in args.module)]
    outputs = [args.output, args.output.with_suffix(".json")]
    if args.target == "cpm":
        outputs.extend(args.output.parent / (spec.partition("=")[0].upper() + ".OVL")
                       for spec in args.module)
    if {p.resolve() for p in sources} & {p.resolve() for p in outputs}:
        ap.error("output name conflicts with a source")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            build(args, Path(tmp))
    except (ValueError, OSError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
