"""Check the fixed and volatile inputs of the historical random-number driver."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
from pathlib import Path

import early
from early_unix.ports import sources
from retention import checksum


class Experimental(early.LocalUc80):
    @classmethod
    def _flags(cls, mode):
        return [*super()._flags(mode), "--loop-eval"]


def inputs():
    case = next(c for c in early.cases() if c.name == "rand")
    ref = json.loads(early.GOLDEN.read_text())[case.name]
    code = case.render(sources(early.ROOT, {case.path}))
    call = "unix_srand(456);"
    if early.digest(code) != ref["sha256"] or code.count(call) != 1:
        raise ValueError("review the updated driver before changing its input")
    volatile = code.replace(call, "static volatile unsigned seed = 456;\nunix_srand(seed);")
    return case, code, volatile, ref["output"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--peers", action="store_true", help="also run LLVM-Z80 and SDCC")
    parser.add_argument("-o", type=Path, default=early.ROOT / "loop-eval.csv")
    args = parser.parse_args()
    tools = {"on": Experimental(), "off": early.LocalUc80()}
    if args.peers:
        tools.update({"llvm-z80": early.LLVM(), "sdcc": early.Sdcc()})
    if (os.environ.get("UC80_BENCH_FLAGS") or not early.ticks_path().is_file()
            or not all(c.available() for c in tools.values())):
        parser.error("check the tool paths and unset UC80_BENCH_FLAGS")
    case, fixed, volatile, want = inputs()
    jobs = []
    for variant, src in (("fixed", fixed), ("volatile", volatile)):
        path = early.ROOT / "host" / ("eval-" + variant) / "unix.c"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(src)
        if early.host(path) != want:
            raise ValueError(f"incorrect host output for {variant} input")
        for name, tool in tools.items():
            jobs.append((case, src, tool, "speed", f"eval-{variant}-{name}", want))
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(early.measure, jobs))
    hashes = {}
    for r in rows:
        label = r["compiler"]
        if r["status"] != "PASS":
            raise ValueError(f"{label} failed with {r['status']}")
        binary = early.ROOT / "builds" / case.name / label / "speed" / "prog.com"
        hashes[label] = r["binary"] = checksum(binary)
        print(label, r["cycles"], "cycles", r["image"], "bytes")
    if hashes["eval-volatile-on"] != hashes["eval-volatile-off"]:
        raise ValueError("volatile input changed with loop evaluation")
    with args.o.open("w", newline="") as out:
        writer = csv.DictWriter(out, (*early.FIELDS, "binary"), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
