"""Rebuild independent, unedited output examples without the corpus driver."""
import argparse
from concurrent.futures import ThreadPoolExecutor

from check_call_eval import source
import corpus
from early_markdown import table
from early_unix.ports import Case
import retention

# Historical sample for the comparison, including its upstream expected output.
# To refresh, update the revision and both checksums after reviewing the diff.
ROOT = "c-testsuite/c-testsuite/5c7275656d751de0e68b2d340a95b5681858ed07/tests/single-exec/"
INPUTS = {
    "00190": ("81c9704a64902514cdbc4a93862c1a0d263b70a977bd2065e2a155e04426462f",
              "ebe95d10cc11e27bd8d4d1ce91bc725665ddbaa6ca2498ef38a88a58ad48cdb4"),
    "00193": ("b5ee395e0fbddc3e95750fd6a7e9ee240ef46334dc7f03f693a4e41b5242a56d",
              "2e879929c29989cdb00947624e409a126c27e7907d18eeb747cdfc13976b1852"),
    "00196": ("36fa4c77a0cbb5055d92def9affaba99d90611eefd135628fff16577a381bda2",
              "f99911fdd0044fa0a436b4d5f963110c20d47e80fb986c8823c72117ad4acb78"),
    "00199": ("f6bd6978742eccc62d87eab0458c2c47dfcc4cc5e7b411017d65961fc64c4185",
              "7902cbdf542d20091a404f2e6c8d64cc9d6df5977e6fd46515e2196175d087a5"),
}


def examples():
    for key, (src, out) in INPUTS.items():
        path = ROOT + key + ".c"
        yield Case("ct-" + key, "external", path, ""), source(path, src), source(path + ".expected", out)


def check(workers):
    inputs = list(examples())
    jobs = [(case, code, corpus.Compiler(key), mode, "output-" + key, want)
            for case, code, want in inputs for mode in retention.MODES
            for key in ("literal-output", "on")]
    with ThreadPoolExecutor(workers) as pool:
        rows = list(pool.map(retention.measure, jobs))
    failures = [(r["name"], r["mode"], r["compiler"], r["status"])
                for r in rows if r["status"] != "PASS"]
    if failures:
        raise ValueError(failures)
    return table(["C test", "Preset", "Cycles off", "Cycles on", "Bytes off", "Bytes on"],
                 [[x["name"], x["mode"], x["cycles"], y["cycles"], x["image"], y["image"]]
                  for x, y in zip(rows[::2], rows[1::2])], range(2, 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-j", type=int, default=4)
    args = parser.parse_args()
    print(check(args.j))
