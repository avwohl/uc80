"""Run independent bit-loop extracts and equivalent ModbusMaster spellings.

See docs/loop_ir.md. Only the downloaded source and generated C in _work
contain third-party code. Keep revisions fixed to reproduce this comparison.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import os
from pathlib import Path
import urllib.request

import check_modbus
import early
from early_unix.ports import Case


SENSIRION = "Sensirion/embedded-common/f1766fefcb65b0724ae85d9cf75e6ae3eec69533/i2c/"
SOURCES = {
    "sensor": (SENSIRION + "sensirion_i2c.c",
               "d1f3c7ba82ea6f278c68849ef147e0fd8d258786bed80df417d8fecba15f4483"),
    "header": (SENSIRION + "sensirion_i2c.h",
               "402d6d1c104dd285fb4428c140b8604d8dd88ae1a18c2e0aea7548a158b180c1"),
    "flight": ("betaflight/betaflight/48cc1b605358b2dcc1f03dec1e244659bf247f54/src/main/common/crc.c",
               "b9b66a8e2688c3c3a0f8b3d1b3282bd7e9f600b5071070441ec8d1269b143fe4"),
    "report": ("PaulStoffregen/cores/27adf000f85619481a47233bb977b64ac41f71d8/teensy4/startup.c",
               "7175184535960e3d1579b5acbae755fc49613b0ed5eedc4e4d7bdb4d79f01376"),
    "boot": ("ferenc-nemeth/stm32-bootloader/8848449728ca38db6924e130c035f3b379671ba3/Src/xmodem.c",
             "0bd9e60728136b07197a1ec77a6a700f458009156f4918bae95b49e2b5bfb044"),
}
# The bootloader is a separate cross-check. Do not count two implementations
# of the same 16-bit update toward the independent minimum.
INDEPENDENT = ("sensor", "flight", "report")
REFERENCES = {
    "sensor": ("add343cf3ec2c2b27d828d2887f3fc553d04dcffdfec58b49c3145eaaf8bc130",
               "bc\nc1\n8\n5b\n45\nfd\n68\nf1\n7b\n"),
    "flight": ("0b77566ab1fb1215402e8667d217999584d033dca7a608c222f6b80bfe6f39bb",
               "1864\n3510\n565c\n2f2\n"),
    "report": ("19e6fe60aaa42a7147c19f39871ac1f3efbc4b816b533206efd581ea0f7e0440",
               "64c8ac14\n"),
    "boot": ("0105c28643a6b60334f040d7ab20740cb00ea283efbe43ca5a034b4c971346a5", "c51a\n"),
}


def fetch(name):
    url, sha = SOURCES[name]
    path = early.ROOT / "sources" / "loop-ir" / name / url.split("/")[2] / Path(url).name
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen("https://raw.githubusercontent.com/" + url, timeout=60) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"incorrect source for {name}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data.decode("utf-8").replace("\r\n", "\n")


def function(src, signature):
    start = src.index(signature)
    return src[start:src.index("\n}", start) + 2] + "\n"


def applications():
    headers = "#include <stdint.h>\n#include <stdio.h>\n"
    data = """
static uint8_t data[256];
int main(void) {
    unsigned j;
    for (j = 0; j < 256; ++j) data[j] = (uint8_t)(j*73u + 19u);
"""
    end = "    return 0;\n}\n"
    macros = "".join(line + "\n" for line in fetch("header").splitlines()
                     if line.startswith(("#define CRC8_POLYNOMIAL ", "#define CRC8_INIT ")))
    yield "sensor", headers + macros + function(
        fetch("sensor"), "uint8_t sensirion_i2c_generate_crc(") + data + r"""
    for (j = 1; j <= 256; j *= 2)
        printf("%x\n", (unsigned)sensirion_i2c_generate_crc(data, j));
""" + end
    yield "flight", headers + function(fetch("flight"), "uint16_t crc16_ccitt(") + data + r"""
    uint16_t state = 0xffff;
    for (j = 0; j < 256; ++j) {
        state = crc16_ccitt(state, data[j]);
        if ((j & 63) == 63) printf("%x\n", (unsigned)state);
    }
""" + end
    source = fetch("report")
    loop = source[source.index("while (p < end)", source.index("// add CRC to crash report")):
                  source.index("info->crc = crc;")]
    yield "report", headers + r"""
static uint32_t words[64];
int main(void) {
    uint32_t i, crc = 0xffffffffUL;
    uint32_t *p = words, *end = words + 64;
    for (i = 0; i < 64; ++i) words[i] = i * 0x10203041UL;
""" + loop + r"""
    printf("%lx\n", (unsigned long)crc);
""" + end
    yield "boot", headers + function(fetch("boot"),
        "static uint16_t xmodem_calc_crc(uint8_t *data, uint16_t length)\n{") + data + r"""
    printf("%x\n", (unsigned)xmodem_calc_crc(data, 128));
""" + end


def variants():
    src = check_modbus.source()
    head = "for (i = 0; i < 8; ++i)"
    body = src.split(head, 1)[1].split("  return crc;", 1)[0]
    yield "original", src
    for name, before, after in (
        ("unequal", "i < 8", "i != 8"),
        ("reverse", "i < 8", "8 > i"),
        ("increment", "++i", "i += 1"),
        ("descending", head, "for (i = 8; i > 0; --i)"),
        ("while", head + body, "i = 0; while (i < 8)" + body.replace("\n  }", "\n    ++i;\n  }")),
        ("explicit", "if (crc & 1)", "if ((crc & 1) != 0)"),
        ("temporary", "if (crc & 1)", "unsigned bit = crc & 1; if (bit)"),
        ("conditional", body, "\n    crc = (crc & 1) ? ((crc >> 1) ^ 0xA001) : (crc >> 1);\n\n"),
    ):
        if src.count(before) != 1:
            raise ValueError(name)
        yield name, src.replace(before, after)


class WithTables(early.LocalUc80):
    def __init__(self, *, registers=True):
        self.registers = registers

    def _flags(self, mode):
        flags = [*super()._flags(mode), "--crc-tables"]
        if not self.registers:
            flags.append("--no-loop-ir-regs")
        return flags


def check(rows, *, registers=False):
    index = {(r["name"], r["compiler"], r["mode"]): r for r in rows}
    # These changes preserve even the local variables and their exit values.
    # The generated instruction stream should be identical.
    original = index["ir-original", "loop-on", "speed"]
    for form in ("reverse", "increment", "explicit"):
        if index["ir-" + form, "loop-on", "speed"]["binary"] != original["binary"]:
            raise ValueError(f"equivalent spelling changed the speed binary for {form}")
    for name in INDEPENDENT:
        on, off = (index["ir-" + name, "loop-" + side, "speed"] for side in ("on", "off"))
        if 100 * int(on["cycles"]) > 95 * int(off["cycles"]):
            raise ValueError(f"{name} missed the 5% threshold")
    if registers:
        for name in ("sensor", "flight", "original"):
            on = index["ir-" + name, "loop-on", "speed"]
            off = index["ir-" + name, "loop-no-regs", "speed"]
            if 100 * int(on["cycles"]) > 95 * int(off["cycles"]):
                raise ValueError(f"{name} missed the 5% register threshold")
    builds = ("loop-on", "loop-no-regs") if registers else ("loop-on",)
    for name in {r["name"] for r in rows}:
        standard = index[name, "loop-off", "size"]["binary"]
        for build in builds:
            if index[name, build, "size"]["binary"] != standard:
                raise ValueError(f"size preset changed for {name}/{build}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("-j", type=int, default=4)
    p.add_argument("--baseline", action="store_true", help="only test an older installed compiler")
    p.add_argument("-o", type=Path, default=early.ROOT / "loop-ir.csv")
    args = p.parse_args()
    if (not early.LocalUc80().available() or not early.ticks_path().is_file()
            or os.environ.get("UC80_BENCH_FLAGS")):
        p.error("check the uc80 tools and ticks path and unset UC80_BENCH_FLAGS")
    compilers = {"loop-baseline": early.LocalUc80()} if args.baseline else {
        "loop-on": WithTables(), "loop-off": early.LocalUc80(),
        "loop-no-regs": WithTables(registers=False)}
    jobs = []
    for name, source in [*applications(), *variants()]:
        case = Case("ir-" + name, "extract", name, "")
        folder = early.ROOT / "host" / case.name
        folder.mkdir(parents=True, exist_ok=True)
        src = folder / "unix.c"
        src.write_text(source)
        want = early.host(src)
        if name in REFERENCES and (early.digest(source), want) != REFERENCES[name]:
            raise ValueError(f"changed input or host result for {name}")
        if name not in SOURCES and want != "ecfe\n":
            raise ValueError(f"unexpected host checksum for {name}")
        for label, compiler in compilers.items():
            jobs.extend((case, source, compiler, mode, label, want) for mode in ("speed", "size"))
    with ThreadPoolExecutor(args.j) as pool:
        rows = list(pool.map(early.measure, jobs))
    for row in rows:
        path = early.ROOT / "builds" / row["name"] / row["compiler"] / row["mode"]
        print(*(row.get(k, "-") for k in ("name", "compiler", "mode", "status", "cycles", "image")))
        if row["status"] != "PASS":
            raise ValueError(f"failed build or output in {path}")
        row["binary"] = hashlib.sha256((path / "prog.com").read_bytes()).hexdigest()
    with args.o.open("w", newline="") as output:
        writer = csv.DictWriter(output, (*early.FIELDS, "binary"), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    if not args.baseline:
        check(rows, registers=True)


if __name__ == "__main__":
    main()
