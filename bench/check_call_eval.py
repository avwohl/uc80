"""Check direct-call evaluation on independent sources with three input variants."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import os
from pathlib import Path
import urllib.request

import corpus
import early
from early_unix.ports import Case
import retention


# Fixed historical inputs for the comparison. To refresh, update the release
# path, verify the source and digest, then review the extracted function.
JPEG = ("libjpeg-turbo/libjpeg-turbo/3.2.1/src/jutils.c",
        "70c0ba2953ca8f4abd6858d8ed71aa3266f37d529313b8e0cdfa0d1a43e31b2e")
CLIP = ("FFmpeg/FFmpeg/n9.1/libavutil/common.h",
        "08f14cf0ea3fede141d3790b30df2ed6edfc5dd81eb3c8181c3a33c314c46bbb")
VORBIS = ("xiph/vorbis/v1.3.7/lib/sharedbook.c",
          "a883767bf16552f5cf8686b58b86e55819dcb63487c5307fee5d45820b836a40")
SQLITE = ("sqlite/sqlite/version-3.55.0/src/util.c",
          "a871a2ea2c4a4579ae1f16059ca1a2f3efea729b6bec918f3a1e67bf0b7dcc1d")
OGG = ("xiph/ogg/v1.3.6/src/bitwise.c",
       "753d2ace9337bcb8c9ef23f42d630186f55f75a0d962ee79b3e7d87a614c147c")

# Source, start of definition, name, first argument type, inputs and results.
EXAMPLES = (
    (JPEG, "GLOBAL(long)\njdiv_round_up", "jdiv_round_up", "long",
     (("47L,9L", 6), ("54L,9L", 6))),
    (JPEG, "GLOBAL(long)\njround_up", "jround_up", "long",
     (("29L,4L", 32), ("0L,3L", 0))),
    (CLIP, "static av_always_inline av_const int av_clip_c", "av_clip_c", "int",
     (("88,2,14", 14), ("7,1,20", 7))),
    (VORBIS, "int ov_ilog(", "ov_ilog", "unsigned long",
     (("99993UL", 17), ("0UL", 0))),
    (SQLITE, "int sqlite3AbsInt32(", "sqlite3AbsInt32", "int",
     (("-29", 29), ("17", 17))),
    # This routine is part of the upstream self-test. Keep it diagnostic.
    (OGG, "static int ilog(", "ilog", "unsigned int",
     (("40001u", 16), ("64u", 7))),
)


def source(path, digest):
    cache = early.ROOT / "sources" / "call-eval" / path
    if cache.is_file():
        data = cache.read_bytes()
    else:
        with urllib.request.urlopen("https://raw.githubusercontent.com/" + path, timeout=60) as r:
            data = r.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"changed upstream source {path}")
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
    return data.decode().replace("\r\n", "\n")


def inputs():
    for spec, start, name, kind, cases in EXAMPLES:
        text = source(*spec)
        i = text.index(start)
        fn = text[i:text.index("\n}", i) + 2]
        fn = fn.replace("GLOBAL(long)", "long").replace("av_always_inline av_const ", "")
        fn = fn.replace("ogg_uint32_t", "unsigned long")
        for variant, (args, expected) in zip(("fixed", "changed", "volatile"), (*cases, cases[0])):
            declare = ""
            if variant == "volatile":
                first, sep, rest = args.partition(",")
                declare = f"volatile {kind} input = {first};"
                args = "input" + sep + rest
            code = f"""#include <stdio.h>
{fn}
int main(void) {{
    {declare}
    int result = {name}({args});
    putchar(33 + result);
    putchar(10);
    return 0;
}}
"""
            case = Case("verify-" + name + "-" + variant, "extract", spec[0], "")
            yield case, code, chr(33 + expected) + "\n"


def check(workers):
    jobs = []
    for case, code, want in inputs():
        folder = early.ROOT / "host" / case.name
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "unix.c"
        path.write_text(code)
        if early.host(path) != want:
            raise ValueError(f"unexpected native result for {case.name}")
        for preset in retention.MODES:
            for control in ("on", "call-eval"):
                jobs.append((case, code, corpus.Compiler(control), preset, "verify-" + control, want))
    with ThreadPoolExecutor(workers) as pool:
        rows = list(pool.map(retention.measure, jobs))
    for a, b in zip(rows[::2], rows[1::2]):
        if a["status"] != "PASS" or b["status"] != "PASS":
            raise ValueError(f"{a['name']} {a['mode']} failed: {a['status']} / {b['status']}")
        if a["binary"] != b["binary"] and (a["name"].endswith("-volatile") or a["mode"] == "size"):
            raise ValueError(f"unexpected change for {a['name']} {a['mode']}")
        if a["mode"] == "speed":
            print(a["name"], b["cycles"], a["cycles"], b["image"], a["image"])
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("-o", type=Path, default=early.ROOT / "call-eval.csv")
    args = ap.parse_args()
    if os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file():
        ap.error("check ticks and unset UC80_BENCH_FLAGS")
    rows = check(args.j)
    with args.o.open("w", newline="") as out:
        writer = csv.DictWriter(out, retention.FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified {len(rows)} CP/M builds against native execution")


if __name__ == "__main__":
    main()
