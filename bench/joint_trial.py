"""Measure joint instruction selection and register allocation in a disposable copy of uc80."""
import os
from pathlib import Path
import shutil

import corpus
import general_trials
import retention


SAVED = corpus.SAVED.with_name("joint_ir.csv.gz")
CONTROLS = {"on": retention.MODES, "joint-ir": retention.MODES}
REPORT = SAVED.parents[2] / "docs/joint_results.md"


def install(package):
    if package.resolve() == retention.SOURCE.resolve() or (package / "joint_ir.py").exists():
        raise ValueError("the joint selection trial needs a fresh compiler copy")

    def edit(module, before, after):
        path = package / (module + ".py")
        path.write_text(retention.Control(module, before, after).edit(path.read_text()))

    shutil.copyfile(Path(__file__).with_name("experiments") / "joint_ir.py",
                    package / "joint_ir.py")
    line = '        "--no-resident-loops", action="store_true",'
    edit("main", line, '''        "--no-joint-ir", action="store_true",
        help="Disable trial joint instruction selection and register allocation"
    )
    parser.add_argument(
''' + line)
    line = "        # The volatile markers and fence labels are for the passes above only."
    edit("main", line, """        joint_enabled = (
            (gen.optimize_code_speed or gen.optimize_code_size)
            and not args.no_joint_ir and not args.no_optimize
            and not uses_atomic and not uses_bitint and not args.debug_info
            and not roots.isrs and not sdcc_found.stack_calls and not mac_files
            and not rom and args.asm_syntax != "sdas" and type_config == Z80_CPM)
        if joint_enabled:
            from . import joint_ir
            joint_skip = joint_ir.excluded(code)
""" + line)
    line = "        # Drop EXTRNs nothing uses: ul80 links the library module for each"
    edit("main", line, """        if joint_enabled:
            code = optnone_module.guard(
                lambda c: joint_ir.optimize(c, gen.optimize_code_size, joint_skip), code)

""" + line)


def measure(workers):
    with retention.isolated(None):
        install(Path(os.environ["PYTHONPATH"]) / "uc80")
        yield from corpus.measure(corpus.verified(), CONTROLS, workers)


def render(rows):
    return general_trials.comparison_tables(
        rows, {"joint-ir": retention.MODES}, lambda data, key, mode: data,
        "joint_selection", "joint_ir",
        "Both sides use the same isolated compiler. The control adds `--no-joint-ir`.")


if __name__ == "__main__":
    general_trials.run_study(__doc__, SAVED, CONTROLS, measure, render)
