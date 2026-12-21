"""Measure combinations of previously rejected passes in isolated copies of uc80."""
import os
from pathlib import Path

import corpus
import corpus_trials
import experiments
from experiments import addresses, general, peer_prototypes
import general_trials
import joint_trial
import retention


SAVED = corpus.SAVED.with_name("cumulative.csv.gz")
REPORT = SAVED.parents[2] / "docs/cumulative_results.md"
# The specialized division pass only applies to speed. Each size run is shared.
BUNDLES = {"strict": retention.MODES, "strict-div": ("speed",),
           "target": retention.MODES, "target-div": ("speed",),
           "full": retention.MODES, "full-plus": retention.MODES,
           "full-target": retention.MODES, "index": ("size",),
           "index-plus": ("size",)}
CONTROLS = {"on": retention.MODES, **BUNDLES}


def install(package, bundle):
    """Combine the original installers, preserving each trial's intended preset."""
    if bundle not in BUNDLES or package.resolve() == retention.SOURCE.resolve() or any(
            package.glob("study_*.py")):
        raise ValueError("expected a known bundle and a fresh compiler copy")

    if bundle in ("index", "index-plus"):
        # Recheck size without either path pass after the correctness probes.
        names = ("index",) if bundle == "index" else ("index", "tested")
        peer_prototypes.install(package, names)
        return

    def edit(module, before, after):
        path = package / (module + ".py")
        path.write_text(retention.Control(module, before, after).edit(path.read_text()))

    def add(installer, name, module):
        # Each original installer owns trial.py. Give its imports a private
        # name before adding another pass to the same temporary package.
        installer(package, name)
        (package / "trial.py").rename(package / f"study_{name}.py")
        path = package / (module + ".py")
        text = path.read_text()
        renamed = text.replace("from . import trial\n", f"from . import study_{name} as trial\n")
        if renamed == text:
            raise ValueError(f"missing import for {name}")
        path.write_text(renamed)

    target = bundle in ("target", "target-div", "full-target")
    specialized = bundle in ("strict-div", "target-div", "full-plus", "full-target")
    add(general.install, "typed", "ast_opt")
    add(addresses.install, "induction" if target else "rows", "licm")
    if target:
        # Address transformations can consume one another's opportunities.
        # Use induction first, then hoist any remaining invariant rows.
        call = "            trial.run(self, unit, stats, *self.address_trial)"
        edit("licm", call, call + '\n            trial.run(self, unit, stats, "rows", self.address_trial[1])')
        experiments.install(package, "stride")
        (package / "trial.py").rename(package / "study_stride.py")
        edit("licm", """        from .trial import reduce_index
        items = reduce_index(self, loop)""", """        from .study_stride import reduce_index
        items = reduce_index(self, loop) if self.g.optimize_code_speed else None""")
        add(general.install, "regions", "reglocals_gen")
    if specialized:
        experiments.install(package, "divpair")  # already gated on the speed runtime

    add(experiments.install, "paths", "main")
    edit("main", """            from . import study_paths as trial
            trial.run(""", """            if args.opt_code_size:
                from . import study_paths as trial
                trial.run(""")
    if target:
        joint_trial.install(package)
        edit("main", """        joint_enabled = (
            (gen.optimize_code_speed or gen.optimize_code_size)""", """        joint_enabled = (
            gen.optimize_code_size""")
    if bundle.startswith("full"):
        names = peer_prototypes.GENERAL
        if specialized:
            names += peer_prototypes.SPECIALIZED
        peer_prototypes.install(package, names)


def combined(inputs, bundle, workers):
    with retention.isolated(None, historical=True):
        install(Path(os.environ["PYTHONPATH"]) / "uc80", bundle)
        print(f"Checking {bundle}", flush=True)
        for row in corpus.measure(inputs, {"on": BUNDLES[bundle]}, workers,
                                  label="cumulative-" + bundle):
            yield dict(row, compiler="policy-" + bundle)


def measure(workers):
    inputs = corpus.verified()
    with retention.isolated(None, historical=True):
        yield from corpus.measure(inputs, {"on": retention.MODES}, workers, label="cumulative")
    for bundle in BUNDLES:
        yield from combined(inputs, bundle, workers)


def render(rows):
    return general_trials.comparison_tables(
        rows, BUNDLES, corpus_trials.pairs, "cumulative", "cumulative",
        "Each combination is compared with unchanged uc80. "
        "The threshold is shown for context only. No bundle qualifies an individual pass. "
        "Apart from `index` and `index-plus`, all size runs include at least one pass "
        "that failed the separate correctness probes."
    ).replace("# Individual optimization results", "# Combined optimization results", 1)


if __name__ == "__main__":
    general_trials.run_study(__doc__, SAVED, CONTROLS, measure, render)
