"""Check direct-call evaluation on independent sources with fixed and runtime inputs."""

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


# Held out until the size change and speed trials were frozen. Keep these
# observations outside the corpus. Use a fresh selection for any retuning.
FREETYPE = ("freetype/freetype/VER-2-15-0/src/base/ftcalc.c",
            "be7cd3f338e384a9b1608f117fddba6b80e6bd1df07f3e31e92de59cb566e831")
ZLIB = ("madler/zlib/v1.4/compress.c",
        "5366b48da2beadd0bde7f476ed3b0adcf31a3b7f8ad6b616b32d5212cdca0980")
OPENBSD = ("openbsd/src/0d943ef019900239de431dfc98899a9f48f183de/lib/libc/stdlib/abs.c",
           "d03cde3aba01fec78d33cec5d7dfee23ab356b923615b547be0a7b42d9053b07")
GSL = ("ampl/gsl/cf180cd7fbd06039a577f9c9ff0b428784765ac1/statistics/minmax_source.c",
       "14628d0efacf12d09da56b0217d2e025cc616e8ff75b0d4dbc473c45e384bd95")

# Definition, entry, parameter type, two input/output pairs.
FRESH = (
    (FREETYPE, "  FT_BASE_DEF( FT_Int )\n  FT_MSB(", "FT_MSB", "unsigned long",
     (("70001UL", 16), ("14UL", 3))),
    (ZLIB, "z_size_t ZEXPORT compressBound_z(", "compressBound_z", "unsigned long",
     (("0UL", 13), ("57UL", 70))),
    (OPENBSD, "int\nabs(int j)", "bsd_abs", "int", (("-42", 42), ("8", 8))),
    (GSL, "BASE\nFUNCTION (gsl_stats,max)", "gsl_stats_int_max", "unsigned int",
     (("1u", 52), ("2u", 28))),
)


def inputs(examples=EXAMPLES + FRESH):
    for spec, start, name, kind, cases in examples:
        text = source(*spec)
        i = text.index(start)
        end = "\n  }" if spec == FREETYPE else "\n}"
        fn = text[i:text.index(end, i) + len(end)]
        # Expand the public type and export macros. Rename abs to avoid an
        # implementation's builtin. Instantiate GSL's integer template.
        fn = fn.replace("GLOBAL(long)", "long").replace("av_always_inline av_const ", "")
        fn = fn.replace("ogg_uint32_t", "unsigned long")
        fn = fn.replace("FT_BASE_DEF( FT_Int )", "int").replace("FT_Int", "int")
        fn = fn.replace("FT_UInt32", "unsigned long")
        fn = fn.replace("ZEXPORT ", "").replace("z_size_t", "unsigned long")
        fn = fn.replace("abs(int j)", "bsd_abs(int j)")
        if spec == GSL:
            fn = fn.replace("FUNCTION (gsl_stats,max)", name).replace("BASE", "int")
            fn = fn.replace("size_t", "unsigned int")
        variants = [("fixed", 0, ""), ("changed", 1, ""), ("volatile", 0, "")]
        if any(spec == x[0] for x in FRESH):
            variants.extend([("stdin-a", 0, "A"), ("stdin-b", 1, "B")])
        for variant, j, stdin in variants:
            arg, expected = cases[j]
            decl = ""
            if stdin:
                arg = f"(getchar() == 'A' ? {cases[0][0]} : {cases[1][0]})"
            elif variant == "volatile":
                first, sep, rest = arg.partition(",")
                decl = f"volatile {kind} input = {first};"
                arg = "input" + sep + rest
            if spec == GSL:
                decl += " int data[] = {4,52,15,63,28};"
                arg = f"data, {arg}, 3u"
            code = f"""#include <stdio.h>
{fn}
int main(void) {{
    {decl}
    int result = {name}({arg});
    putchar(33 + result);
    putchar(10);
    return 0;
}}
"""
            case = Case("verify-" + name + "-" + variant, "extract", spec[0], "")
            yield case, code, chr(33 + expected) + "\n", stdin


def measure(job):
    *task, stdin = job
    return retention.measure(task, stdin=stdin)


def check(workers, *, with_trials=False):
    jobs = []
    for case, code, want, stdin in inputs():
        folder = early.ROOT / "host" / case.name
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "unix.c"
        path.write_text(code)
        if early.host(path, stdin=stdin) != want:
            raise ValueError(f"unexpected native result for {case.name}")
        for preset in retention.MODES:
            for control in ("on", "call-eval"):
                jobs.append((case, code, corpus.Compiler(control), preset,
                             "verify-" + control, want, stdin))
    with ThreadPoolExecutor(workers) as pool:
        rows = list(pool.map(measure, jobs))
    runtime = {}
    for a, b in zip(rows[::2], rows[1::2]):
        if a["status"] != "PASS" or b["status"] != "PASS":
            raise ValueError(f"{a['name']} {a['mode']} failed: {a['status']} / {b['status']}")
        if a["binary"] != b["binary"] and a["name"].endswith(("-volatile", "-stdin-a", "-stdin-b")):
            raise ValueError(f"unexpected change for {a['name']} {a['mode']}")
        if "-stdin-" in a["name"]:
            key = a["name"][:-1], a["mode"]
            if runtime.setdefault(key, a["binary"]) != a["binary"]:
                raise ValueError(f"expected a single binary for both runtime inputs for {key}")
        print(a["name"], a["mode"], b["cycles"], a["cycles"], b["image"], a["image"])
    if with_trials:
        from experiments import runtime
        # Same sources, inputs and native reference results as above.
        fresh = list(inputs(FRESH))
        for name in runtime.TRIALS:
            with retention.isolated(None):
                runtime.install(Path(os.environ["PYTHONPATH"]) / "uc80", name)
                jobs = [(case, code, corpus.Compiler("on"), "speed", "verify-" + name, want, stdin)
                        for case, code, want, stdin in fresh]
                with ThreadPoolExecutor(workers) as pool:
                    for row in pool.map(measure, jobs):
                        if row["status"] != "PASS":
                            raise ValueError(f"{row['name']} {name} failed with {row['status']}")
                        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--with-trials", action="store_true",
                    help="also test the three isolated speed trials on the fresh inputs")
    ap.add_argument("-o", type=Path, default=early.ROOT / "call-eval.csv")
    args = ap.parse_args()
    if os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file():
        ap.error("check ticks and unset UC80_BENCH_FLAGS")
    rows = check(args.j, with_trials=args.with_trials)
    with args.o.open("w", newline="") as out:
        writer = csv.DictWriter(out, retention.FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified {len(rows)} CP/M builds against native execution")


if __name__ == "__main__":
    main()
