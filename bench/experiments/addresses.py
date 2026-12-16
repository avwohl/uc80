"""Run one address pass in an isolated compiler, leaving existing passes intact."""
from pathlib import Path
from shutil import copyfile

from retention import Control

TRIALS = ("rows", "induction")


def install(package, trial):
    def change(module, before, after):
        path = package / (module + ".py")
        path.write_text(Control(module, before, after).edit(path.read_text()))

    if trial not in TRIALS or (package / "trial.py").exists():
        raise ValueError(f"invalid or repeated trial {trial}")
    copyfile(Path(__file__).with_name("address_pass.py"), package / "trial.py")
    # Separate user requests from the automatic VLA exclusion. The ordinary
    # passes still see the full exclusion list.
    line = "        optnone_names.update(function_name(item) for item in merged_ast.items\n                             if getattr(item, \"_has_vla\", False))"
    change("main", line, "        explicit_skip = set(optnone_names)\n" + line)
    gate = "        gen.optimize_code_speed = args.opt_code_speed and not args.no_optimize"
    change("main", gate, gate + f"""
        if (gen.optimize_code_speed and not uses_atomic and not uses_bitint
                and not optnone_all and not args.no_licm_load and not roots.isrs
                and type_config.int_size == type_config.ptr_size == 2):
            gen.address_trial = ("{trial}", explicit_skip)""")
    line = '        only = os.environ.get("UC80_LICM_ONLY")'
    change("licm", line, """        if getattr(self, "address_trial", None):
            from . import trial
            trial.run(self, unit, stats, *self.address_trial)
""" + line)
