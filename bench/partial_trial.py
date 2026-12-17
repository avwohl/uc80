"""Measure partial register allocation in a disposable copy of uc80."""
import os
from pathlib import Path
import shutil

import corpus
import general_trials
import retention


SAVED = corpus.SAVED.with_name("partial_ir.csv.gz")
CONTROLS = {"on": retention.MODES, "partial-ir": retention.MODES}
REPORT = SAVED.parents[2] / "docs/partial_results.md"


def install(package):
    if package.resolve() == retention.SOURCE.resolve() or (package / "partial_ir.py").exists():
        raise ValueError("the partial allocation trial needs a fresh compiler copy")

    def edit(module, before, after):
        path = package / (module + ".py")
        path.write_text(retention.Control(module, before, after).edit(path.read_text()))

    shutil.copyfile(Path(__file__).with_name("experiments") / "partial_ir.py",
                    package / "partial_ir.py")
    line = '        "--no-resident-loops", action="store_true",'
    edit("main", line, '''        "--no-partial-ir", action="store_true",
        help="Disable trial partial register allocation"
    )
    parser.add_argument(
''' + line)
    line = "        gen.loop_ir = gen.optimize_code_speed and not args.no_loop_ir"
    edit("main", line, line + """
        gen.partial_ir = (
            (gen.optimize_code_speed or gen.optimize_code_size)
            and not args.no_partial_ir and not uses_atomic and not uses_bitint
            and not args.debug_info and not roots.isrs and not sdcc_found.stack_calls
            and not rom and args.asm_syntax != "sdas" and type_config == Z80_CPM)""")
    # Stack arguments and wider integers are normally skipped by the
    # whole-function allocator. Keep these candidates on a separate list.
    edit("reglocals_gen", "        self._rl_vars = []",
         "        self._rl_vars = []\n        self._partial_vars = []")
    edit("reglocals_gen", "def _rl_note(self, sym, loc=None, hint: bool = False)",
         "def _rl_note(self, sym, loc=None, hint: bool = False, partial_only=False)")
    edit("reglocals_gen", "        self._rl_vars.append(reglocals.Var(",
         """        dest = self._partial_vars if partial_only else self._rl_vars
        dest.append(reglocals.Var(""")
    before = "        if size not in (1, 2):\n            return"
    edit("reglocals_gen", before, """        if getattr(self, "partial_ir", False) and size in (4, 8):
            kind = "a" if sym.uses_shared_storage else "x"
            offset = sym.shared_offset if sym.uses_shared_storage else sym.offset
            self._partial_vars.append(reglocals.Var(sym.name, kind, offset, size, size))
""" + before)
    before = "                if size == 4 and self.optimize_code_speed:\n                    self._rl_note(self.ctx.locals[p_name])"
    edit("codegen", before, before + """
                elif getattr(self, "partial_ir", False) and not fn_type.is_variadic:
                    self._rl_note(self.ctx.locals[p_name], partial_only=True)""")
    before = "        if not self._rl_fn_ok or not self._rl_vars or self._stmt_expr_seen:"
    edit("reglocals_gen", before, """        if (not self._rl_fn_ok or self._stmt_expr_seen
                or not (self._rl_vars or self._partial_vars)):""")
    edit("reglocals_gen", """        elif res is None:
            return
        if self._rl_long_slots:""", """        elif res is None and not getattr(self, "partial_ir", False):
            return
        if (res is not None or iy is not None) and self._rl_long_slots:""")
    line = "            base_lines = promote(base_lines, self._rl_long_slots)"
    edit("reglocals_gen", line, line + """
        if (getattr(self, "partial_ir", False) and not self._has_vla
                and self._byte_loop_address_taken is not None):
            from . import partial_ir
            free = self._partial_vars + [v for v in self._rl_vars if v not in assigned]
            base_lines = partial_ir.allocate(base_lines, free, env, self.optimize_code_size)""")


def measure(workers):
    with retention.isolated(None):
        install(Path(os.environ["PYTHONPATH"]) / "uc80")
        yield from corpus.measure(corpus.verified(), CONTROLS, workers)


def render(rows):
    return general_trials.comparison_tables(
        rows, {"partial-ir": retention.MODES}, lambda data, key, mode: data,
        "partial_allocation", "partial_ir",
        "Both sides use the same isolated compiler. The control adds `--no-partial-ir`.")


if __name__ == "__main__":
    general_trials.run_study(__doc__, SAVED, CONTROLS, measure, render)
