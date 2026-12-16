"""Install one experimental change in a temporary copy of the uc80 package."""

from pathlib import Path
from shutil import copyfile

from retention import Control

TRIALS = {"regions": "speed", "typed": "speed", "upper": "size"}


def install(package, trial):
    def change(module, before, after):
        path = package / (module + ".py")
        path.write_text(Control(module, before, after).edit(path.read_text()))

    if trial not in TRIALS or (package / "trial.py").exists():
        raise ValueError(f"invalid or repeated trial {trial}")
    copyfile(Path(__file__).with_name(trial + ".py"), package / "trial.py")
    if trial == "regions":
        gate = "        gen.optimize_code_speed = args.opt_code_speed and not args.no_optimize"
        change("main", gate, gate + """
        gen.region_regs = gen.optimize_code_speed and not uses_atomic""")
        change("reglocals_gen", """        elif res is None:
            return
        if self._rl_long_slots:""", """        elif res is None and not getattr(self, 'region_regs', False):
            return
        if getattr(self, 'region_regs', False):
            from . import trial
            free = [v for v in self._rl_vars if v not in assigned]
            base_lines = trial.promote(base_lines, free, env)
        if (res is not None or iy is not None) and self._rl_long_slots:""")

    elif trial == "typed":
        start = '    def _optimize_binary(self, expr):'
        change("ast_opt", start, '''    typed_arithmetic = False

    def _optimize_expr(self, expr):
        if self.typed_arithmetic and isinstance(expr, ast.SizeofType):
            from . import trial
            size = trial.size(self, expr)
            if size is not None:
                self._changed = True
                return size
        return super()._optimize_expr(expr)

''' + start)
        line = '        if (op in _FOLD_OPS and isinstance(expr.left, ast.IntLiteral)'
        change("ast_opt", line, '''        if self.typed_arithmetic:
            from . import trial
            result = trial.fold(self, expr, op)
            if result is not None:
                self._changed = True
                return result
''' + line)
        line = '            ast_opt.speed_unroll = args.opt_code_speed and not args.no_optimize'
        change("main", line, line + '''
            ast_opt.typed_arithmetic = (ast_opt.speed_unroll and
                                         type_config.ptr_size == type_config.int_size == 2)''')
    elif trial == "upper":
        line = '            peep_flow.ENABLED = not args.no_flow_opt'
        change("main", line, line + '''
            peep_flow.NARROW = gen.optimize_code_size and not args.runtime_lib''')
        line = '        c = _copy_prop(rs)'
        change("peep_flow", line, '''        if globals().get("NARROW"):
            from . import trial
            if trial.narrow(rs):
                rs = _parse(_text(_drop(rs)))
                any_change = True
''' + line)
    else:
        raise ValueError(trial)
