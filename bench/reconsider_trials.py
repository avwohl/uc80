"""Rebuild individual trials and combinations with a private copy of uc80."""

import argparse
from pathlib import Path

import retention
from experiments import restore

ACTIVE = {name: retention.CONTROLS[name].modes for name in retention.PREVIOUS_CONTROLS}
SINGLES = {
    "speed": (
        "bank-saves",
        "byte-extract",
        "byte-shift-xor",
        "byte-stores",
        "carry-pointer",
        "countdown",
        "crc-stream",
        "cursor",
        "divpair",
        "fast-div16",
        "fast-fsub",
        "fast-mul64",
        "fast-pairs",
        "fast-startup",
        "fast-unpack",
        "float-compare",
        "index",
        "induction",
        "joint-ir",
        "literal-output",
        "loop-eval",
        "loop-parameters",
        "loop-state",
        "mask",
        "narrow-bitwise",
        "partial-ir",
        "range",
        "regions",
        "reload",
        "resident-loops",
        "rotate-speed",
        "rows",
        "speed-unroll",
        "split",
        "stack-copies",
        "stride",
        "tested",
        "typed",
        "u8tof",
        "unroll-copy",
        "widen-word",
    ),
    "size": (
        "avoid-rotation",
        "bank-saves",
        "byte-extract",
        "byte-shift-xor",
        "byte-stores",
        "compact-div32",
        "compact-div64",
        "compact-fcmp",
        "compact-mul32",
        "compact-mul64",
        "compact-sdivmod32",
        "crc-stream",
        "index",
        "joint-ir",
        "loop-state",
        "narrow-bitwise",
        "partial-ir",
        "outline-tails",
        "size-helpers",
        "tested",
        "u8tof",
        "upper",
    ),
}
# The order matters when two passes can change the same code.
MEAN = {
    "speed": (
        "byte-extract",
        "literal-output",
        "loop-eval",
        "resident-loops",
        "rotate-speed",
        "fast-startup",
        "fast-div16",
        "fast-unpack",
        "typed",
        "induction",
        "rows",
        "stride",
        "index",
        "mask",
        "range",
        "tested",
        "regions",
        "split",
        "divpair",
        "bank-saves",
        "unroll-copy",
        "float-compare",
        "fast-fsub",
        "u8tof",
        "stack-copies",
        "fast-mul64",
        "cursor",
        "countdown",
        "carry-pointer",
    ),
    "size": (
        "byte-extract",
        "size-helpers",
        "avoid-rotation",
        "compact-fcmp",
        "compact-sdivmod32",
        "compact-div64",
        "compact-mul64",
        "loop-state",
        "joint-ir",
        "bank-saves",
        "tested",
        "index",
        "upper",
        "outline-tails",
        "u8tof",
        "narrow-bitwise",
        "byte-shift-xor",
    ),
}
EXTRA = {
    "speed": ("reload", "fast-pairs", "loop-state", "joint-ir", "partial-ir", "speed-unroll"),
    "size": ("compact-div32", "compact-mul32", "partial-ir"),
}


def reach(mode):
    items = list(MEAN[mode])
    for trial in EXTRA[mode]:
        if trial == "reload":
            items.insert(items.index("split"), trial)
        else:
            items.append(trial)
    return tuple(items)


def trim(items):
    return tuple(n for n in items if n not in ("cursor", "u8tof"))


BUNDLES = {
    "small": {
        "speed": ("byte-extract", "literal-output", "loop-eval", "resident-loops"),
        "size": ("byte-extract", "size-helpers"),
    },
    "mean": MEAN,
    "trim": {mode: trim(items) for mode, items in MEAN.items()},
    "reach": {mode: reach(mode) for mode in MEAN},
    "trim-reach": {mode: trim(reach(mode)) for mode in MEAN},
    "standard": {
        "size": tuple(
            name
            for name in trim(reach("size"))
            if name
            not in ("compact-mul32", "compact-mul64", "compact-div32", "compact-div64", "compact-sdivmod32")
        )
    },
}
TRIALS = {
    name: tuple(mode for mode, trials in SINGLES.items() if name in trials)
    for name in sorted(set().union(*SINGLES.values()))
}
TRIALS.update({name: tuple(spec) for name, spec in BUNDLES.items()})


def build(root, name, mode):
    """Make a private compiler for one comparison. Leave the library unchanged."""
    if name.startswith("off-") and mode in ACTIVE.get(name[4:], ()):
        retention.variant(root, retention.CONTROLS[name[4:]], historical=True)
        return
    if mode not in TRIALS.get(name, ()):
        raise ValueError(f"unknown trial {name}/{mode}")
    changes = BUNDLES[name][mode] if name in BUNDLES else (name,)
    if set(changes).difference(SINGLES[mode]):
        raise ValueError(f"unmeasured component in {name}/{mode}")
    retention.variant(root, None, historical=True)
    restore.install(root / "uc80", changes, mode)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial")
    parser.add_argument("mode", choices=retention.MODES)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    build(args.directory, args.trial, args.mode)
