"""Check uc80 against the manual C features in a Z80 Bench checkout.

Run with the Python that has uc80 installed (Python 3.11+ for tomllib).
Use the probe sources directly, independently of the marks in manual.toml.
"""

import argparse
from importlib.metadata import version
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib


# The first entry is the unmodified file, followed by -DCASE=1, 2, ...
# None requires a clean compile. For invalid code, check the reason too.
EXPECTED = {
    "c99/implicit-return": (None,),
    "c23/kr-definitions": ("unexpected token 'IDENT' 'a'",),
    "c23/array-qualifiers": (None,),
    "c23/empty-parameter-lists": ("function expects 0 argument(s), got 1",),
    "c2y/earthly-demons-1": (
        None, "has incomplete type", "block-scope function declaration",
        "has no definition", "missing its alignment specifier",
    ),
    "c2y/void-parameter": (None,) + ("void must be the only parameter",) * 3,
    "c2y/initializer-constraints": (
        None, "structure initializer has incompatible type",
        "requires an array of character type",
    ),
    "c2y/incomplete-tentative": (None, "tentative definition"),
    "c2y/linkage-conflicts": (None,) + ("both internal and external linkage",) * 2,
    "c2y/ucn-pasting": (None, "token pasting cannot form a universal character name"),
    "c2y/pp-integer-expressions": (None, "string literal in preprocessor integer expression"),
    "c2y/unterminated-comment": ("unterminated block comment",),
    "c2y/incomplete-lvalues": (None, "value of an incomplete structure or union"),
    "c2y/va-start-fixed": (None, "va_start requires a variadic function"),
    "c2y/static-assert-ice": (None, "static assertion requires an integer constant expression"),
    "c2y/incomplete-member-access": (None, "member access requires a complete structure or union"),
    "c2y/static-in-inline": (None,),
    "c2y/composite-types": (None,) + ("array bound in only one operand",) * 2,
    "c2y/atomic-members": (None,) + ("member access on an atomic structure or union",) * 2,
}


def check(source, flags, output, diagnostic):
    result = subprocess.run(
        [sys.executable, "-m", "uc80.main", *flags, source, "-o", output],
        text=True, capture_output=True, timeout=60,
    )
    if diagnostic is not None:
        if (result.returncode != 1 or diagnostic not in result.stderr
                or "internal error" in result.stderr):
            return f"expected {diagnostic!r}, got {result.stderr.strip()!r}"
    elif result.returncode or result.stderr or not output.is_file():
        return f"expected a clean compile, got {result.stderr.strip()!r}"
    elif source.stem == "implicit-return":
        # CP/M discards the exit status. Inspect the hosted main itself.
        if not re.search(r"(?im)^_main:\s+call\s+_value\s+ld\s+hl,\s*0\s+"
                         r"(?:@main_ret:\s+)?ret\b", output.read_text()):
            return "review hosted main: expected a call to value followed by a zero return in HL"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="path to zlfn/z80-bench")
    root = parser.parse_args().checkout
    cstd = root / "cstd"
    features = tomllib.loads((cstd / "features.toml").read_text())["feature"]
    manual = {f"{f['standard'].lower()}/{f['name']}" for f in features
              if f.get("check") == "manual"}
    if manual != EXPECTED.keys():
        parser.error(f"review changed manual features: {sorted(manual ^ EXPECTED.keys())}")
    config = tomllib.loads((root / "compilers.toml").read_text())["uc80"]
    flags = config["z80"]["speed"] + config.get("std", [])
    print(", ".join(f"{pkg} {version(pkg)}" for pkg in ("uc80", "uc_core", "upeepz80")))
    failures = set()
    passed = 0
    total = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name, expected in EXPECTED.items():
            source = cstd / f"{name}.c"
            cases = re.findall(r"^#(?:el)?if\s+CASE\s*==\s*(\d+)", source.read_text(), re.M)
            if sorted(map(int, cases)) != list(range(1, len(expected))):
                parser.error(f"review changed CASE values in {source}")
            for n, diagnostic in enumerate(expected):
                total += 1
                options = flags + ([f"-DCASE={n}"] if n else [])
                problem = check(source, options, Path(tmp) / f"{total}.mac", diagnostic)
                if problem:
                    failures.add(name)
                    print(source, *options, problem, file=sys.stderr)
                else:
                    passed += 1
    print(f"{len(manual - failures)}/{len(manual)} manual features passed "
          f"({passed}/{total} cases)")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
