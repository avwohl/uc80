"""Install a single runtime optimization into a private compiler copy."""

from pathlib import Path
from shutil import copyfile

from retention import Control

TRIALS = ("reload", "split", "bounds")


def install(package, trial):
    def change(module, before, after):
        path = package / (module + ".py")
        path.write_text(Control(module, before, after).edit(path.read_text()))

    if trial not in TRIALS or (package / "trial.py").exists():
        raise ValueError(f"invalid or repeated trial {trial}")
    source = "bounds.py" if trial == "bounds" else "locals_trial.py"
    copyfile(Path(__file__).with_name(source), package / "trial.py")
    gate = "        gen.optimize_code_speed = args.opt_code_speed and not args.no_optimize"
    change("main", gate, gate + """
        gen.runtime_trial = (gen.optimize_code_speed and not uses_atomic
                             and type_config.int_size == type_config.ptr_size == 2)""")
    if trial == "bounds":
        line = "        self.rangediv_stats = self._rangediv_run(unit)"
        change("codegen", line, line + """
        if getattr(self, 'runtime_trial', False):
            from . import trial
            trial.run(self, unit)""")
    else:
        change("reglocals_gen", """        elif res is None:
            return
        if self._rl_long_slots:""", f"""        elif res is None and not getattr(self, 'runtime_trial', False):
            return
        if getattr(self, 'runtime_trial', False) and not self.debug_info:
            from . import trial
            free = [v for v in self._rl_vars if v not in assigned]
            base_lines = trial.promote(base_lines, free, env, trial.{trial})
        if (res is not None or iy is not None) and self._rl_long_slots:""")
