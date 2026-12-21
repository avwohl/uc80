"""Reproduce the address and countdown experiments in a private compiler."""

from copy import deepcopy

from uc_core import ast
from uc_core import ast_legacy as lt
from uc_core.address_reuse import _unsafe
from uc_core.ast_ops import _ident, _int, _tok
from uc_core.ast_optimizer import _binop, _unop
from uc_core.licm import _SKIP
from uc_core.volatility import children

from .byte_loops import _expression, _identifier, _integer, _op
from .licm import _Fn


def walk(node, all_nodes=False):
    stack = [node]
    while stack:
        n = stack.pop()
        if n is not None and (all_nodes or not isinstance(n, _SKIP)):
            yield n
            stack.extend(children(n))


def temporary(name, word, init):
    from . import codegen as cg

    spec = ast.TypeofUnqualExpr(operand=_int(0))
    spec._resolved = cg._from_legacy(word)
    return ast.Declaration(
        decl_specs=[spec],
        declarators=[ast.InitDeclaratorWithInit(declarator=ast.Declarator(name=_tok(name)), init=init)],
    )


def run(g, unit, stats, trial, skip):
    from . import codegen as cg

    for item in unit.items:
        if not isinstance(item, ast.FunctionDef) or not item.body:
            continue
        name = cg.function_name(item)
        if (
            not name
            or name in skip
            or name in g.naked
            or name in (g.vector_funcs or ())
            or _unsafe(item.body)
        ):
            continue
        saved, scope = g.ctx.locals, g._type_scope_snapshot()
        g.ctx.locals = {}
        try:
            g._register_body_types(item.body)
            fn = Addresses(g, item, stats)
            fn.trial = trial
            fn.used = {_identifier(n) for n in walk(item.body, True)}
            fn.run()
        finally:
            g.ctx.locals = saved
            g._type_scope_restore(scope)


class Addresses(_Fn):
    def hoist(self, loop):
        from .codegen import iter_var_decls

        if not isinstance(loop, ast.ForStmt) or _op(loop.update) != "++":
            return
        i = _identifier(loop.update.operand)
        var = self.vars.get(i)
        if not (
            var
            and var.auto
            and isinstance(var.type, lt.BasicType)
            and var.type.name in ("int", "short")
            and self.g._type_size(var.type) == 2
            and i not in self.vol_names
            and i not in self.addr_taken
        ):
            return
        init = _expression(loop.init)
        local = isinstance(init, ast.Declaration)
        if local:
            decl = list(iter_var_decls(init))
            if len(decl) != 1 or decl[0][0] != i:
                return
            start = _integer(decl[0][2])
        elif _op(init) == "=" and _identifier(init.left) == i:
            start = _integer(init.right)
        else:
            return
        if start is None or not 0 <= start <= 32767:
            return
        self.assigned, self.declared, ok = self.scan([loop.condition, loop.body])
        if not ok or i in self.assigned or i in self.declared:
            return
        word = lt.BasicType(name="int", is_signed=False)
        upd = loop.update
        decls, offsets, updates = [], {}, []

        def counter(key, step, initial):
            if key not in offsets:
                self.stats["n"] += 1
                name = f"__uc80_cur{self.stats['n']}"
                if name in self.used or name in self.vars or name in self.declared:
                    return
                decls.append(temporary(name, word, initial))
                updates.append(_binop("+=", _ident(name), step))
                offsets[key] = name
            return _ident(offsets[key])

        def cast(e):
            return ast.Cast(target_type=word, expr=e)

        for site in list(walk(loop.body)):
            if "cursor" not in self.trial or not isinstance(site, ast.Index):
                continue
            row = site.array
            matrix = isinstance(row, ast.Index)
            base = _identifier(row.array if matrix else row)
            if not base or base in self.vol_names or base in self.declared or base == i:
                continue
            v = self.vars.get(base)
            if v:
                t = v.type
                if not (isinstance(t, lt.ArrayType) or self.ptr_leaf_ok(base)):
                    continue
            else:
                sym = self.g.ctx.globals.get(base)
                if not sym or not isinstance(sym.sym_type, lt.ArrayType):
                    continue
                t = sym.sym_type
            elem = t.base_type
            delta = 0
            k = 1
            if matrix:
                if not isinstance(elem, lt.ArrayType):
                    continue
                elem = elem.base_type
                x = row.index
                if isinstance(x, ast.BinaryOp) and _op(x) in ("+", "-"):
                    c = _integer(x.right)
                    if c is None:
                        continue
                    delta = c if _op(x) == "+" else -c
                    x = x.left
                if _identifier(x) != i:
                    continue
                step = ast.SizeofExpr(operand=ast.Index(array=_ident(base), index=_int(0)))
            else:
                x = site.index
                if isinstance(x, ast.BinaryOp) and _op(x) == "*":
                    a, b = x.left, x.right
                    if _identifier(b) == i:
                        a, b = b, a
                    if _identifier(a) != i:
                        continue
                    k = _integer(b)
                    if k is None:
                        k = _identifier(b)
                        if k == i or not self.leaf_ok(k) or self.g._type_size(self.vars[k].type) > 2:
                            continue
                    if (
                        not self.int_type(self.g._get_expr_type(x))
                        or self.g._type_size(self.g._get_expr_type(x)) != 2
                    ):
                        continue
                elif _identifier(x) != i:
                    continue
                if not self.int_type(elem):
                    continue
                size = self.g._type_size(elem)
                if isinstance(k, int):
                    if k * size < 2:
                        continue
                    step = _int(k * size)
                else:
                    step = _ident(k) if size == 1 else _binop("*", _int(size), cast(_ident(k)))
            if not self.int_type(elem):
                continue
            initial = cast(_ident(base))
            first = (start + delta) & 65535
            if first:
                initial = _binop("+", initial, _binop("*", _int(first), deepcopy(step)))
            off = counter((base, k, delta), step, initial)
            if off:
                site.array = ast.Cast(target_type=lt.PointerType(base_type=elem), expr=off)
                if not matrix:
                    site.index = _int(0)
        cond = loop.condition
        if (
            "count" in self.trial
            and not start
            and _op(cond) == "<"
            and _identifier(cond.left) == i
            and not any(_identifier(n) == i for n in walk(loop.body, True))
            and (local or sum(_identifier(n) == i for n in walk(self.func.body, True)) == 3)
        ):
            n = _identifier(cond.right)
            bound = _integer(cond.right)
            if (bound is not None and 0 < bound <= 32767) or (
                not var.type.is_signed
                and n != i
                and self.leaf_ok(n)
                and self.g._type_size(self.vars[n].type) == 2
            ):
                if local:
                    init.declarators[0].init = cond.right
                else:
                    init.right = cond.right
                loop.condition = _ident(i)
                upd = _unop("--", _ident(i))
        for u in updates:
            upd = _binop(",", u, upd)
        loop.update = upd
        return decls
