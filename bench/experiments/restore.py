"""Restore experimental optimizations in an isolated copy of the compiler."""

import shutil
import subprocess
from functools import cache
from pathlib import Path

import bank_saves_trial
import joint_trial
import loop_state_trial
import partial_trial
import retention

import experiments
from experiments import addresses, general, peer_prototypes, runtime


def install(package, names, mode):
    if (
        package.resolve() == retention.SOURCE.resolve()
        or mode not in retention.MODES
        or len(set(names)) != len(names)
    ):
        raise ValueError("the experiment requires a private package")

    def edit(module, before, after):
        path = package / (module + ".py")
        path.write_text(retention.Control(module, before, after).edit(path.read_text()))

    def main(before, after):
        edit("main", before, after)

    def add(installer, trial, module):
        installer(package, trial)
        (package / "trial.py").rename(package / f"study_{trial}.py")
        edit(module, "from . import trial\n", f"from . import study_{trial} as trial\n")

    def before(module, anchor, text):
        edit(module, anchor, text + anchor)

    # Use the last implementation before the preset cleanup.
    @cache
    def old(module):
        return subprocess.check_output(
            ["git", "show", f"4f16ec706fd0bc927b2649899af88d0441bdcf4b:src/uc80/{module}.py"],
            cwd=retention.SOURCE,
            text=True,
        )

    def lines(module, first, last):
        return "".join(old(module).splitlines(keepends=True)[first - 1 : last])

    def runtime_file(stem):
        before(
            "runtime",
            "        if fast_arithmetic and fast_div16:",
            f'        alternatives.append("rt_{stem}.mac")\n',
        )

    args = []
    registers = []
    address = [n for n in ("induction", "rows", "cursor", "countdown") if n in names]
    for name in names:
        if name in (
            "byte-extract",
            "resident-loops",
            "loop-eval",
            "size-helpers",
            "crc-stream",
            "byte-stores",
            "byte-shift-xor",
        ):
            args.append("--" + name)
        elif name == "fast-startup":
            args.append("--fast-bss-clear")
        elif name == "literal-output":
            main(
                "gen.enable_literal_output = (\n            gen.optimize_code_size",
                "gen.enable_literal_output = (\n            (gen.optimize_code_size or gen.optimize_code_speed)",
            )
        elif name == "rotate-speed":
            main(
                "optnone_module.guard(looprot.rotate, code)",
                "optnone_module.guard(lambda c: looprot.rotate(c, speed=gen.optimize_code_speed and not args.runtime_lib), code)",
            )
        elif name == "avoid-rotation":
            main(
                "if not args.no_loop_rotate and not args.no_optimize:",
                "if not args.no_loop_rotate and not args.no_optimize and not optimize_code_size:",
            )
        elif name == "fast-div16":
            main("fast_div16=False)", "fast_div16=not args.no_div16_compact)")
        elif name.startswith("compact-") or name == "fast-unpack":
            runtime_file("funpack" if name == "fast-unpack" else name.split("-")[1])
        elif name in ("fast-pairs", "carry-pointer"):
            shutil.copyfile(
                Path(experiments.__file__).parent / "speed_pairs.py", package / "restored_pairs.py"
            )
            method = "_" + name.replace("-", "_")
            line = "        any_change = any_change or c or d or p or k or m or q or v"
            edit(
                "peep_flow",
                line,
                f"""        if SPEED_ANALYSIS:
            from .restored_pairs import {method}
            if {method}(rs):
                v = True
                rs = _parse(_text(_drop(rs)))
"""
                + line,
            )
        elif name in ("index", "mask", "range", "tested"):
            peer_prototypes.install(package, (name,))
            if name == "tested" and mode == "speed":
                edit(
                    "codegen",
                    "            self.optimize_code_size\n            and isinstance(stmt.then_branch, ast.ReturnStmtValue)",
                    "            self.optimize_code_speed\n            and isinstance(stmt.then_branch, ast.ReturnStmtValue)",
                )
        elif name == "typed":
            general.install(package, name)
            (package / "trial.py").rename(package / "study_typed.py")
            path = package / "ast_opt.py"
            path.write_text(
                path.read_text().replace("from . import trial\n", "from . import study_typed as trial\n")
            )
        elif name == "upper":
            add(general.install, name, "peep_flow")
        elif name in ("regions", "reload", "split"):
            # All three prototypes replace the same early return. Each
            # pass checks the new code again before allocating registers.
            if not registers:
                first = general if name == "regions" else runtime
                add(first.install, name, "reglocals_gen")
            else:
                anchor = "        if self.debug_info:\n            self._rl_final = {(v.kind, v.base): v.reg for v in assigned"
                if name == "regions":
                    raise ValueError("install regions before the other register trials")
                if registers == ["regions"]:
                    gate = "        gen.region_regs = gen.optimize_code_speed and not uses_atomic"
                    main(
                        gate,
                        gate
                        + """
        gen.runtime_trial = (gen.region_regs and type_config.int_size == type_config.ptr_size == 2)""",
                    )
                source = Path(experiments.__file__).parent / "locals_trial.py"
                shutil.copyfile(source, package / f"study_{name}.py")
                before(
                    "reglocals_gen",
                    anchor,
                    f"""        if getattr(self, 'runtime_trial', False) and not self.debug_info:
            from . import study_{name} as trial
            free = [v for v in self._rl_vars if v not in assigned]
            base_lines = trial.promote(base_lines, free, env, trial.{name})
""",
                )
            registers.append(name)
        elif name in address:
            if name != address[0]:
                continue
            original = name if name in ("induction", "rows") else "induction"
            add(addresses.install, original, "licm")
            call = "            trial.run(self, unit, stats, *self.address_trial)"
            if "rows" in names and "induction" in names:
                edit(
                    "licm",
                    call,
                    call + '\n            trial.run(self, unit, stats, "rows", self.address_trial[1])',
                )
            cursor = "-".join(n for n in ("cursor", "countdown") if n in names)
            if cursor:
                module = "study_induction" if name in ("cursor", "countdown") else "study_cursor"
                shutil.copyfile(Path(experiments.__file__).parent / "cursor.py", package / (module + ".py"))
                if module == "study_induction":
                    main('("induction", explicit_skip)', f'("{cursor}", explicit_skip)')
                else:
                    before(
                        "licm",
                        '        only = os.environ.get("UC80_LICM_ONLY")',
                        f'            from . import study_cursor\n            study_cursor.run(self, unit, stats, "{cursor}", self.address_trial[1])\n',
                    )
        elif name == "divpair":
            experiments.install(package, name)
        elif name == "stride":
            experiments.install(package, name)
            (package / "trial.py").rename(package / "study_stride.py")
            edit("licm", "from .trial import reduce_index", "from .study_stride import reduce_index")
        elif name == "partial-ir":
            # Both allocators collect the same stack parameters. Restore
            # their common patch sites and keep both candidate lists.
            state = (package / "loop_state.py").exists()
            if state:
                edit("reglocals_gen", "hint: bool = False, stack_only=False)", "hint: bool = False)")
                edit(
                    "reglocals_gen",
                    """        dest = self._stack_slots if stack_only else self._rl_vars
        dest.append(reglocals.Var(""",
                    "        self._rl_vars.append(reglocals.Var(",
                )
            if registers:
                gate = "region_regs" if registers[0] == "regions" else "runtime_trial"
                old_return = f"        elif res is None and not getattr(self, '{gate}', False):"
                edit("reglocals_gen", old_return, "        elif res is None:")
            partial_trial.install(package)
            if state:
                edit(
                    "reglocals_gen",
                    'if getattr(self, "partial_ir", False) and size in (4, 8):',
                    'if not stack_only and getattr(self, "partial_ir", False) and size in (4, 8):',
                )
                edit(
                    "reglocals_gen",
                    "hint: bool = False, partial_only=False)",
                    "hint: bool = False, partial_only=False, stack_only=False)",
                )
                edit(
                    "reglocals_gen",
                    "dest = self._partial_vars if partial_only else self._rl_vars",
                    "dest = self._partial_vars if partial_only else self._stack_slots if stack_only else self._rl_vars",
                )
                edit(
                    "codegen",
                    'elif getattr(self, "state_slots", None) is not None and not fn_type.is_variadic:',
                    'if not (size == 4 and self.optimize_code_speed) and getattr(self, "state_slots", None) is not None and not fn_type.is_variadic:',
                )
            if registers:
                edit(
                    "reglocals_gen",
                    '        elif res is None and not getattr(self, "partial_ir", False):',
                    old_return[:-1] + ' and not getattr(self, "partial_ir", False):',
                )
        elif name == "joint-ir":
            if (package / "loop_state.py").exists():
                (package / "joint_ir.py").unlink()
            joint_trial.install(package)
        elif name == "bank-saves":
            bank_saves_trial.install(package)
        elif name == "loop-state":
            loop_state_trial.install(package)
        elif name == "loop-parameters":
            before(
                "codegen",
                "    ast_types = _PASS_TYPES\n    call_graph:",
                lines("codegen", 3680, 3744).replace(
                    "from .ast_opt import _has_type_use", "from uc_core.ast_optimizer import _has_type_use"
                ),
            )
            before(
                "codegen",
                "        # Interprocedural constant propagation (after inlining, before dead elimination)",
                lines("codegen", 4989, 5000).replace(
                    "self.speed_specialization", "getattr(self, 'speed_specialization', False)"
                ),
            )
            before(
                "main",
                "        gen.resident_loops = gen.optimize_code_speed and args.resident_loops",
                lines("main", 2170, 2172),
            )
        elif name == "speed-unroll":
            anchor = "            ast_opt.loop_unroll = not args.no_loop_unroll"
            main(
                anchor,
                anchor + "\n            ast_opt.speed_unroll = args.opt_code_speed and not args.no_optimize",
            )
        elif name == "unroll-copy":
            src = old("peep_flow")
            body = src[src.index("def _unroll_copy(") : src.index("def optimize(code:")]
            anchor = "def optimize(code: str) -> str:"
            edit("peep_flow", anchor, body + anchor)
            anchor = '    if not any_change:\n        return "\\n".join(lines)'
            edit(
                "peep_flow",
                anchor,
                "    if SPEED_ANALYSIS and _unroll_copy(rs):\n        any_change = True\n" + anchor,
            )
        elif name == "outline-tails":
            (package / "old_tail.py").write_text(old("outline"))
            anchor = "    blocks = pick_blocks(lines[:end], frozen, merge=merge)\n    if not blocks:\n"
            edit(
                "outline",
                anchor,
                "    from . import old_tail\n"
                + lines("outline", 121, 124)
                .replace("tails = pick_blocks", "tails = old_tail.pick_blocks")
                .replace("frozen | taken)", "frozen | taken, merge=merge)"),
            )
            anchor = "    for instructions, occurrences in blocks:"
            edit("outline", anchor, lines("outline", 129, 139) + anchor)
            edit(
                "outline",
                '    lines[end:end] = helpers\n    return "\\n".join(line for line in lines if line is not None)\n',
                lines("outline", 152, 160),
            )
        elif name == "float-compare":
            before("codegen", "    def _normal_float_literal(self, expr):", lines("codegen", 14222, 14244))
            before(
                "codegen",
                "        # Float operations: right operand to __tmp32, left in DEHL, call float runtime",
                lines("codegen", 14149, 14151),
            )
            runtime_file("fcmp_constant")
        elif name == "fast-fsub":
            before(
                "codegen",
                "            self._call_runtime(runtime)\n        elif op in self._SWAP_CMP:",
                lines("codegen", 14178, 14179),
            )
            runtime_file("fsub_fast")
        elif name == "u8tof":
            anchor = '            self._call_runtime("__ulltof" if unsigned else "__lltof")\n'
            edit("codegen", anchor, anchor + lines("codegen", 24103, 24105))
            runtime_file("u8tof")
        elif name == "widen-word":
            before("codegen", "    def _gen_binary_op_32(self,", lines("codegen", 13499, 13524))
            before(
                "codegen",
                '        if op in ("+", "-", "&", "|", "^") and self._gen_alu32(expr, op):',
                lines("codegen", 13535, 13537),
            )
            runtime_file("smul16_32")
        elif name == "narrow-bitwise":
            before("codegen", "    def _emit_op16_hl_de(", lines("codegen", 13232, 13269))
            before(
                "codegen",
                "        if op in self._SWAP_CMP:\n            cc = self._gen_cmp16_flags(expr, op)",
                lines("codegen", 13127, 13132),
            )
        elif name == "stack-copies":
            for first, end in ((576, 601), (834, 850)):
                anchor = lines("peep_local", end + 1, end + 3)
                before("peep_local", anchor, lines("peep_local", first, end))
            before("peep_local", "CP_ZERO = True", "FAST_STACK_COPIES = False\n")
            before("main", "            peep_flow.ENABLED = not args.no_flow_opt", lines("main", 2955, 2955))
        elif name == "fast-mul64":
            before("runtime", '            fdiv = lib.get_function("__fdiv")', lines("runtime", 652, 664))
        else:
            raise ValueError(name)
    if args:
        line = "    args = parser.parse_args()"
        main(line, f"    args = parser.parse_args([*sys.argv[1:], *{args!r}])")
