"""Rebuild the pre-trial Markdown inventory from verified results, offline."""
import json
import re

import corpus
import modern
from modern import algo
from early_markdown import table
from retention import MODES

OUTPUT = corpus.SAVED.parents[2] / "docs/corpus_results.md"
GROUPS = {
    "unix": "Early Unix", "algo": "TheAlgorithms/C", "dsp": "CMSIS-DSP",
    "ray": "raymath", "ex": "Exercism C", "lib": "Embedded Artistry libc",
}


def program_link(name, refs):
    if name not in refs:
        return f"[{name}](early_unix/builds.md#{name})"
    family, key = name.split("-", 1)
    repo, rev, _, _ = modern.ARCHIVES[family]
    label = name
    if family == "algo":
        expression = (algo.SCALARS | algo.OTHERS)[int(key)]
        api = next(f for f in re.findall(r"\b(\w+)\(", expression)
                   if f not in {"walk", "tree", "puts", "show_word"})
        label += " " + api
    return f"[{label}](https://github.com/{repo}/blob/{rev}/{refs[name]['path']})"


def render(rows):
    sections = [
        "# Baseline measurements for 500 CP/M programs",
        "[Method and source recipes](corpus.md) · [Compressed CSV](../bench/results/corpus.csv.gz)",
        "These are complete runs with uc80 `7557374` before the new optimization trials. "
        "Each program links to its upstream source or historical build record. "
        "Cycles are Z80 T-states. Image and BSS are bytes. The V7 `exp` output differs "
        "from the reference in both presets and receives no score.",
    ]
    refs = json.loads(corpus.GOLDEN.read_text())
    groups = {k: [] for k in GROUPS}
    for c, m, n in rows:
        if c == "on" and m == "speed":
            groups[n.split("-")[0] if n in refs else "unix"].append(n)
    for key, title in GROUPS.items():
        body = []
        names = groups[key]
        for n in sorted(names, key=lambda s: int(s.split("-")[1]) if key == "algo" else s):
            line = [program_link(n, refs)]
            for mode in ("speed", "size"):
                r = rows["on", mode, n]
                line.extend(f"{int(r[f]):,}" if r[f] else "WRONG" for f in ("cycles", "image", "bss"))
            body.append(line)
        sections.extend([f"## {title} ({len(body)})",
                         table(["Program", "Speed cycles", "Image", "BSS", "Size cycles",
                                "Image", "BSS"], body, range(1, 7))])
    return "\n\n".join(sections) + "\n"


if __name__ == "__main__":
    OUTPUT.write_text(render(corpus.load(corpus.SAVED, {"on": MODES})))
