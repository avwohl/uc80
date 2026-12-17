"""Build both sides of the pre-allocation trial in an isolated compiler."""
import os
from pathlib import Path
import shutil

import corpus
import general_trials
import retention

SAVED = corpus.SAVED.with_name("region_ir.csv.gz")
CONTROLS = {"on": retention.MODES, "region-ir": retention.MODES}
REPORT = SAVED.parents[2] / "docs/region_results.md"


def install(package):
    """Patch only a fresh, disposable copy of uc80."""
    if package.resolve() == retention.SOURCE.resolve() or (package / "region_ir.py").exists():
        raise ValueError("the region trial needs a fresh compiler copy")

    def edit(module, before, after):
        path = package / (module + ".py")
        path.write_text(retention.Control(module, before, after).edit(path.read_text()))

    shutil.copyfile(Path(__file__).with_name("experiments") / "region_ir.py",
                    package / "region_ir.py")
    line = '        "--no-resident-loops", action="store_true",'
    edit("main", line, '''        "--no-region-ir", action="store_true",
        help="Disable trial loop region allocation"
    )
    parser.add_argument(
''' + line)
    line = "        gen.loop_ir = gen.optimize_code_speed and not args.no_loop_ir"
    edit("main", line, line + """
        gen.region_ir = (
            (gen.optimize_code_speed or gen.optimize_code_size)
            and not args.no_region_ir and not uses_atomic and not uses_bitint
            and not roots.isrs and not sdcc_found.stack_calls and type_config == Z80_CPM)""")
    line = "from . import byte_loops, byte_transfer, ir_loops, resident, scan, small_printf, word_updates"
    edit("codegen", line, line + ", region_ir")
    for label in ("WHILE", "DO"):
        line = f'        start_label = self.ctx.new_label("{label}")'
        edit("codegen", line, """        if region_ir.try_emit(self, stmt):
            return
""" + line)
    line = "        # The range holds after the init clause has stored the counter, not"
    edit("codegen", line, """        elif region_ir.try_emit(self, stmt):
            self._loop_stmts.pop()
            self.ctx.break_labels.pop()
            self.ctx.continue_labels.pop()
            return

""" + line)


def render(rows):
    return general_trials.comparison_tables(
        rows, {"region-ir": retention.MODES}, lambda data, key, mode: data,
        "region_allocation", "region_ir",
        "Both builds use the same temporary compiler. The control adds `--no-region-ir`.")


def measure(workers):
    with retention.isolated(None):
        install(Path(os.environ["PYTHONPATH"]) / "uc80")
        yield from corpus.measure(corpus.verified(), CONTROLS, workers)


if __name__ == "__main__":
    general_trials.run_study(__doc__, SAVED, CONTROLS, measure, render)
