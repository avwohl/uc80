"""Measure register allocation across loop back edges in a disposable uc80."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

import corpus
import general_trials
import retention


SAVED = corpus.SAVED.with_name("loop_state.csv.gz")
CONTROLS = {"on": retention.MODES, "loop-state": retention.MODES}
REPORT = SAVED.parents[2] / "docs/loop_state_results.md"


def install(package):
    """Keep the existing allocator and both presets intact on the control arm."""
    if package.resolve() == retention.SOURCE.resolve() or any(
            (package / f"{module}.py").exists() for module in ("loop_state", "joint_ir")):
        raise ValueError("loop-state requires a fresh compiler copy")

    def edit(module, before, after):
        path = package / (module + ".py")
        path.write_text(retention.Control(module, before, after).edit(path.read_text()))

    for module in ("loop_state.py", "joint_ir.py"):
        shutil.copyfile(Path(__file__).with_name("experiments") / module, package / module)
    line = '        "--no-resident-loops", action="store_true",'
    edit("main", line, '''        "--no-loop-state", action="store_true",
        help="Disable trial register allocation at loop back edges"
    )
    parser.add_argument(
''' + line)
    line = "        gen.loop_ir = gen.optimize_code_speed and not args.no_loop_ir"
    edit("main", line, line + """
        gen.state_slots = {} if (
            (gen.optimize_code_speed or gen.optimize_code_size)
            and not args.no_loop_state and not args.no_optimize and not args.debug_info
            and not uses_atomic and not uses_bitint and not roots.isrs
            and not sdcc_found.stack_calls and not mac_files and not rom
            and args.asm_syntax != "sdas" and type_config == Z80_CPM) else None""")
    # Collect ordinary candidates before the earlier register allocator
    # consumes them. Include stack arguments without changing that allocator.
    line = "        self._rl_vars = []"
    edit("reglocals_gen", line, line + "\n        self._stack_slots = []")
    line = "def _rl_note(self, sym, loc=None, hint: bool = False)"
    edit("reglocals_gen", line, line[:-1] + ", stack_only=False)")
    line = "        self._rl_vars.append(reglocals.Var("
    edit("reglocals_gen", line, """        dest = self._stack_slots if stack_only else self._rl_vars
        dest.append(reglocals.Var(""")
    line = "                if size == 4 and self.optimize_code_speed:\n                    self._rl_note(self.ctx.locals[p_name])"
    edit("codegen", line, line + """
                elif getattr(self, "state_slots", None) is not None and not fn_type.is_variadic:
                    self._rl_note(self.ctx.locals[p_name], stack_only=True)""")
    line = "        if not self._rl_fn_ok or not self._rl_vars or self._stmt_expr_seen:"
    edit("reglocals_gen", line, """        if (getattr(self, "state_slots", None) is not None and self._rl_fn_ok
                and not self._has_vla and not self._stmt_expr_seen
                and self._byte_loop_address_taken is not None
                and not any(_SETJMP.search(s) for s in self.ctx.lines[region_start:])):
            self.state_slots[name] = (self._rl_vars + self._stack_slots, self._rl_exit_live())
""" + line)
    line = "        # The volatile markers and fence labels are for the passes above only."
    edit("main", line, """        if gen.state_slots:
            from . import joint_ir
            for skip in joint_ir.excluded(code):
                gen.state_slots.pop(skip, None)
""" + line)
    line = "        # Drop EXTRNs nothing uses: ul80 links the library module for each"
    edit("main", line, """        if gen.state_slots:
            from . import loop_state
            code = optnone_module.guard(
                lambda c: loop_state.optimize(c, gen.state_slots, gen.optimize_code_size), code)

""" + line)


def render(rows):
    return general_trials.comparison_tables(
        rows, {"loop-state": retention.MODES}, lambda data, key, mode: data,
        "loop_state", "loop_state",
        "Both arms use the same isolated compiler. Only the control adds `--no-loop-state`.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saved", action="store_true", help="refresh the report only")
    parser.add_argument("-j", type=int, default=4)
    args = parser.parse_args()
    if not args.saved:
        with retention.isolated(None):
            install(Path(os.environ["PYTHONPATH"]) / "uc80")
            subprocess.run([sys.executable, str(Path(corpus.__file__)), "--check",
                            "--disable", "loop-state", "-j", str(args.j), "-o", str(SAVED)],
                           check=True)
    REPORT.write_text(render(corpus.load(SAVED, CONTROLS)))


if __name__ == "__main__":
    main()
