"""Check byte extraction with runtime inputs outside the scored corpus."""
import csv
import os
import tarfile

from check_call_eval import SQLITE, source
import corpus
import early
import modern
import retention


WORK = early.ROOT / "byte-extract"
# Historical comparison, using the revisions from the call, register and
# raymath studies. Update the source digest when refreshing the inputs.
UTF8 = ("sheredom/utf8.h/470c80dabf32bbb92ec98aa8efe423f72c2d877e/utf8.h",
        "1fa257a3bdb2a4b106c72597e91098fedb24dd3ad3ebd24399b812c3c9716cdf")


class ExtractCompiler(corpus.Compiler):
    def _flags(self, mode):
        flags = super()._flags(mode)
        return flags + ["--byte-extract"] if self.control == "on" else flags


def sdefl():
    root = corpus.WORK / "archives"
    modern.sources(root, "ray")  # fetch if needed and verify the entire archive
    with tarfile.open(root / "ray.tar.gz") as tar:
        entry, = (e for e in tar if e.name.endswith("/src/external/sdefl.h"))
        return tar.extractfile(entry).read().decode()


def function(text, start):
    if text.count(start) != 1:
        raise ValueError(f"review upstream definition {start}")
    i = text.index(start)
    return text[i:text.index("\n}", i) + 2]


def examples():
    yield ("sqlite", "typedef uint32_t u32; typedef uint8_t u8;\n#define SQLITE_BYTEORDER 0",
           function(source(*SQLITE), "void sqlite3Put4byte("),
           "sqlite3Put4byte(buf, value); end = buf + 4;")
    yield ("sdefl", "", function(sdefl(), "static void\nsdefl_put16("),
           "end = buf; sdefl_put16(&end, (uint16_t)value);")
    yield ("utf8", "typedef char utf8_int8_t; typedef int32_t utf8_int32_t;\n#define utf8_null 0",
           function(source(*UTF8), "utf8_int8_t *utf8catcodepoint("),
           "end = (unsigned char *)utf8catcodepoint((char *)buf, "
           "(int32_t)(0x1000UL + (value & 0x7fffUL)), 4);")


def check():
    if os.environ.get("UC80_BENCH_FLAGS"):
        raise ValueError("unset UC80_BENCH_FLAGS")
    for name, decl, body, call in examples():
        # Print every output byte using byte arithmetic. No extraction from
        # a wide integer in the output driver.
        code = f"""#include <stdint.h>
#include <stdio.h>
{decl}
{body}
int main(void) {{
    uint32_t value = 0x76543210UL + (unsigned)getchar();
    for (unsigned i = 0; i < 64; ++i) {{
        unsigned char buf[4], *end;
        {call}
        for (unsigned char *p = buf; p != end; ++p) {{
            putchar('A' + *p / 16);
            putchar('A' + *p % 16);
        }}
        value += 0x9e3779b9UL;
    }}
    putchar(10);
    return 0;
}}
"""
        folder = WORK / name
        folder.mkdir(parents=True, exist_ok=True)
        src = folder / "unix.c"
        src.write_text(code)
        wants = {s: early.host(src, stdin=s) for s in ("0", "A", "z")}
        if len(set(wants.values())) != len(wants):
            raise ValueError(f"indistinguishable inputs for {name}")
        for mode in retention.MODES:
            for arm in ("on", "byte-extract"):
                out = folder / mode / arm
                out.mkdir(parents=True, exist_ok=True)
                path = out / src.name
                path.write_text(code)
                build = ExtractCompiler(arm).build([path], [], [], out, mode)
                if not build.ok:
                    raise ValueError(build.log)
                if early.image_end(build.image, build.bss, build.com.stat().st_size) > early.LIMIT:
                    raise ValueError(f"image too large in {out}")
                for key, want in wants.items():
                    result, cycles = early.run_ticks(build.com, stdin=key, timeout=60)
                    if not cycles or result.replace("\r", "") != want:
                        raise ValueError(f"unexpected output in {out} for {key}")
                    yield (name, mode, arm, key, cycles, build.image, early.digest(code),
                           early.digest(want), retention.checksum(build.com))


if __name__ == "__main__":
    rows = list(check())
    with (WORK / "inputs.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("name preset arm input cycles image source output binary".split())
        writer.writerows(rows)
    print(f"{len(rows)} runs matched native output")
