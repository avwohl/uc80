"""Measure bank exchanges in place of register saves in a disposable uc80."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

import corpus
import general_trials
import retention


SAVED = corpus.SAVED.with_name("bank_saves.csv.gz")
CONTROLS = {"on": retention.MODES, "bank-saves": retention.MODES}
REPORT = SAVED.parents[2] / "docs/bank_saves_results.md"


def install(package):
    """Keep the existing allocator and both presets intact on the control arm."""
    if package.resolve() == retention.SOURCE.resolve() or (
            package / "bank_saves.py").exists():
        raise ValueError("bank-saves requires a fresh compiler copy")

    def edit(module, before, after):
        path = package / (module + ".py")
        path.write_text(retention.Control(module, before, after).edit(path.read_text()))

    shutil.copyfile(Path(__file__).with_name("experiments") / "bank_saves.py",
                    package / "bank_saves.py")
    line = '        "--no-resident-loops", action="store_true",'
    edit("main", line, '''        "--no-bank-saves", action="store_true",
        help="Disable trial Z80 bank exchanges for register saves"
    )
    parser.add_argument(
''' + line)
    line = "        # The volatile markers and fence labels are for the passes above only."
    edit("main", line, """        try_banks = (
            (gen.optimize_code_speed or gen.optimize_code_size)
            and not args.no_bank_saves and not args.no_optimize and not args.debug_info
            and not uses_atomic and not uses_bitint and not roots.isrs
            and not sdcc_found.stack_calls and not mac_files and not rom
            and whole_program and not args.with_nullsound and not args.isr_safe
            and "__UC80_ASM_BEGIN__" not in code
            and args.asm_syntax != "sdas" and type_config == Z80_CPM)
        if try_banks:
            from . import bank_saves
            blocked_banks = bank_saves.excluded(code)
""" + line)
    line = "        # Drop EXTRNs nothing uses: ul80 links the library module for each"
    edit("main", line, """        if try_banks:
            code = optnone_module.guard(
                lambda c: bank_saves.optimize(c, gen.optimize_code_size, blocked_banks), code)

""" + line)


def render(rows):
    return general_trials.comparison_tables(
        rows, {"bank-saves": retention.MODES}, lambda data, key, mode: data,
        "bank_saves", "bank_saves",
        "Both arms use the same isolated compiler. Only the control adds `--no-bank-saves`.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saved", action="store_true", help="refresh the report only")
    parser.add_argument("-j", type=int, default=4)
    args = parser.parse_args()
    if not args.saved:
        with retention.isolated(None):
            install(Path(os.environ["PYTHONPATH"]) / "uc80")
            subprocess.run([sys.executable, str(Path(corpus.__file__)), "--check",
                            "--disable", "bank-saves", "-j", str(args.j), "-o", str(SAVED)],
                           check=True)
    REPORT.write_text(render(corpus.load(SAVED, CONTROLS)))


if __name__ == "__main__":
    main()
