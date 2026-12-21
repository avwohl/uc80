"""Reproduce four discarded optimization trials in temporary source trees.

These patches test opportunities on one fixed inventory. They lack the
proofs and negative tests needed for use as compiler optimizations.
"""
from pathlib import Path
from shutil import copyfile

TRIALS = {"stride": "speed", "paths": "size", "invariants": "speed", "divpair": "speed"}


def local_invariants(package):
    """Override the shared method only in the temporary Z80 subclass."""
    from inspect import getsource
    from uc_core.licm import LoopMotion
    from retention import Control

    file = package / "licm.py"
    text = file.read_text()
    if "    def _invariants(self, loop):" in text:
        return
    method = getsource(LoopMotion._invariants)
    method = method.replace("from . import", "from uc_core import").replace("from .", "from uc_core.")
    line = "class _Fn(LoopMotion):"
    override = ("import copy, sys\nfrom uc_core import ast_legacy as lt\n"
                "from uc_core.licm import _Cand, _Var, _op, _SKIP, may_jump\n"
                "from uc_core.ast_ops import _ident, _tok\n\n" + line + "\n" + method)
    file.write_text(Control("licm", line, override).edit(text))


def install(package, trial):
    """Apply one trial in an isolated compiler. Fail on changed patch sites."""
    from retention import Control

    def change(module, before, after):
        path = package / (module + ".py")
        path.write_text(Control(module, before, after).edit(path.read_text()))

    if trial not in TRIALS or (package / "trial.py").exists():
        raise ValueError(f"invalid or repeated trial {trial}")
    if trial == "divpair":
        _divpair(change)
        return
    copyfile(Path(__file__).with_name(trial + ".py"), package / "trial.py")
    if trial in ("stride", "invariants"):
        local_invariants(package)
    start = "        self.declared = declared"
    if trial == "stride":
        change("licm", start, start + '''
        from .trial import reduce_index
        items = reduce_index(self, loop)
        if items:
            return items''')
    elif trial == "invariants":
        change("licm", start, start + '''
        from .trial import expose
        expose(self, loop)''')
    elif trial == "paths":
        args = "merged_ast, set(roots.keep) | set(roots.public) | set(roots.regcall or ())"
        # Keep the same safety checks if the test disables known arguments.
        change("main", "and args.known_args and not args.no_optimize", "and not args.no_optimize")
        call_args = (args + ",\n                           type_config, "
                     'external=lambda n: "_" + n.lower() in regcc.lib_asm_names()')
        before = f"            from uc_core import known_args\n            specialized = known_args.run({call_args})"
        change("main", before, f"""            if args.known_args:
                from uc_core import known_args
                specialized = known_args.run({call_args})
            from . import trial
            trial.run({args}, type_config)""")


def _divpair(change):
    # A long division also produces a remainder. Capture it in a private
    # frame slot before the next call can overwrite the runtime scratch.
    change("codegen", "params_of=function_params, skip=self.optnone)",
           "params_of=function_params, skip=self.optnone, wide=self.fast_embedded_runtime)")
    kinds = "    a = fx.kind(op.left)\n    b = fx.kind(op.right)"
    change("divmod_pair", kinds, '''    if fx.wide and isinstance(op.left, ast.Identifier):
        name = _tok(op.left.name)
        key = _norm(fx.types.get(name))
        other = fx.kind(op.right)
        if (key in ("long", "int long", "long signed", "int long signed", "long unsigned",
                    "int long unsigned") and name not in fx.addr and name not in fx.static_names
                and other is not None and other[2] is not True):
            return dict(names={name} | other[1], glob=False,
                        u="ul" if "unsigned" in key else "l", sig=(_sig(op.left), _sig(op.right)))
    a = fx.kind(op.left)
    b = fx.kind(op.right)''')
    change("divmod_pair", 'if info is None or (info["names"] & changed):',
           'if (info is None or (info["names"] & changed) or '
           'info["u"] in ("ul", "l") and _opt(op) != "/"):')
    change("divmod_pair", 'if unsigned in ("u", "ull")', 'if unsigned in ("u", "ull", "ul")')
    change("divmod_pair", '"KW_UNSIGNED" if unsigned == "u"',
           '"KW_UNSIGNED" if unsigned in ("u", "ul")')
    change("divmod_pair", '    if unsigned in ("ll", "ull"):',
           '''    if unsigned in ("l", "ul"):
        specs.append(ast.BasicTypeSpec(kw=_make_synthetic_token("KW_LONG", "long")))
    if unsigned in ("ll", "ull"):''')
    change('codegen', '''                    self._call_runtime("__div32" if is_unsigned
                                       else "__sdiv32")''',
           '''                    cap = self._dm_capture
                    pair = cap is not None and cap["node"] is expr and not cap["done"]
                    op32 = self.ctx.emit_instr
                    if pair and not is_unsigned:
                        op32("ld", "A,D")
                        op32("or", "A")
                        op32("push", "AF")
                    self._call_runtime("__div32" if is_unsigned else "__sdiv32")
                    if pair:
                        self.ctx.runtime_used.add("__rem32")
                        if not is_unsigned:
                            op32("pop", "AF")
                        op32("push", "DE")
                        op32("push", "HL")
                        op32("ld", "HL,(__rem32)")
                        op32("ld", "DE,(__rem32+2)")
                        if not is_unsigned:
                            nonneg = self.ctx.new_label("REMSIGN")
                            op32("jp", "P," + nonneg)
                            self._call_runtime("__neg32")
                            self.ctx.emit_label(nonneg)
                        self._store_local_32(cap["sym"])
                        op32("pop", "HL")
                        op32("pop", "DE")
                        cap["done"] = True''')
