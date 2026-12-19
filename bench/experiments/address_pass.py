"""Study loop address generation without changing the production optimizer."""
from copy import deepcopy

from uc_core import ast, ast_legacy as lt
from uc_core.volatility import children
from uc_core.ast_ops import _ident, _int, _tok
from uc_core.address_reuse import _unsafe
from .byte_loops import _identifier, _integer, _op
from uc_core.licm import _SKIP
from .licm import _Fn


def walk(node):
    if node is not None and not isinstance(node, _SKIP):
        yield node
        for child in children(node):
            yield from walk(child)


def temporary(name, typ, init):
    from . import codegen as cg
    spec = ast.TypeofUnqualExpr(operand=_int(0))
    spec._resolved = cg._from_legacy(typ)
    return ast.Declaration(decl_specs=[spec], declarators=[ast.InitDeclaratorWithInit(
        declarator=ast.Declarator(name=_tok(name)), init=init)])


def run(g, unit, stats, trial, skip):
    from . import codegen as cg
    for item in unit.items:
        if not isinstance(item, ast.FunctionDef) or not item.body:
            continue
        name = cg.function_name(item)
        if (not name or name in skip or name in g.naked or name in (g.vector_funcs or ())
                or (trial == "rows" and not getattr(item, "_has_vla", False))
                or _unsafe(item.body)):
            continue
        saved, scope = g.ctx.locals, g._type_scope_snapshot()
        g.ctx.locals = {}
        try:
            g._register_body_types(item.body)
            fn = Addresses(g, item, stats)
            fn.trial = trial
            fn.used = {_identifier(n) for n in walk(item.body)}
            fn.run()
        finally:
            g.ctx.locals = saved
            g._type_scope_restore(scope)


class Addresses(_Fn):
    def fresh(self):
        self.stats["n"] += 1
        name = f"__uc80_offset{self.stats['n']}"
        if name not in self.used and name not in self.vars and name not in self.declared:
            return name

    def hoist(self, loop):
        self.assigned, self.declared, ok = self.scan(loop)
        if not ok:
            return
        if self.trial == "rows":
            return self.rows(loop)
        return self.induction(loop)

    def rows(self, loop):
        # Only the address moves. The saved VLA extent, array base and
        # local index yield pure target-word arithmetic, even for zero trips.
        # Leave every memory access (including stores) at the original site.
        groups = {}
        for site in walk(loop.body):
            if not isinstance(site, ast.Index) or not isinstance(site.array, ast.Index):
                continue
            row = site.array
            base = _identifier(row.array)
            var = self.vars.get(base)
            if not (var and var.auto and base not in self.declared
                    and isinstance(var.type, lt.ArrayType)):
                continue
            typ = var.type.base_type
            if not (isinstance(typ, lt.ArrayType) and getattr(typ.size, "_vla_bound", False)
                    and self.int_type(typ.base_type)):
                continue
            index = row.index
            if isinstance(index, ast.BinaryOp) and _op(index) in ("+", "-") and (
                    _integer(index.right) is not None):
                index = index.left
            if not self.leaf_ok(_identifier(index)):
                continue
            key = self.idx_key(row.index, False)
            if key is not None:
                groups.setdefault((base, key[0]), []).append(site)
        decls = []
        for (base, _), sites in groups.items():
            name = self.fresh()
            if name:
                elem = self.vars[base].type.base_type.base_type
                decls.append(temporary(name, lt.PointerType(base_type=elem),
                                       deepcopy(sites[0].array)))
                for site in sites:
                    site.array = _ident(name)
        return decls

    def induction(self, loop):
        """Maintain a target word, so even the final advance cannot form
        an out-of-bounds pointer. Keep the original counter and its update.
        """
        from uc_core.ast_optimizer import _binop
        from .codegen import iter_var_decls

        if not isinstance(loop, ast.ForStmt) or _op(loop.update) not in ("++", "--"):
            return
        i = _identifier(loop.update.operand)
        var = self.vars.get(i)
        if not (var and var.auto and isinstance(var.type, lt.BasicType)
                and var.type.name in ("int", "short") and self.g._type_size(var.type) == 2
                and i not in self.vol_names and i not in self.addr_taken):
            return
        init = getattr(loop.init, "expr", loop.init)
        if isinstance(init, ast.Declaration):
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
        for part in (loop.condition, loop.body):
            assigned, declared, ok = self.scan(part)
            if not ok or i in assigned or i in declared:
                return

        word = lt.BasicType(name="int", is_signed=False)
        advance = "+=" if _op(loop.update) == "++" else "-="
        decls, offsets = [], {}

        def counter(key, step, initial):
            if key not in offsets:
                name = self.fresh()
                if not name:
                    return
                decls.append(temporary(name, word, initial))
                loop.update = _binop(",", _binop(advance, _ident(name),
                                                deepcopy(step)), loop.update)
                offsets[key] = name
            return _ident(offsets[key])

        def product(e):
            if not isinstance(e, ast.BinaryOp):
                return e
            if _op(e) in ("+", "-"):
                e.left, e.right = product(e.left), product(e.right)
            if _op(e) != "*":
                return e
            a, b = e.left, e.right
            if _identifier(b) == i:
                a, b = b, a
            if _identifier(a) != i:
                return e
            k, name = _integer(b), _identifier(b)
            if k is not None:
                if not 3 <= k <= 32767:
                    return e
            elif not (name and self.leaf_ok(name)
                      and self.g._type_size(self.vars[name].type) == 2):
                return e
            t = self.g._get_expr_type(e)
            if not self.int_type(t) or self.g._type_size(t) != 2:
                return e
            initial = (_binop("*", ast.Cast(target_type=word, expr=_int(start)), deepcopy(b))
                       if start else _int(0))
            offset = counter(("product", k, name), b, initial)
            return ast.Cast(target_type=t, expr=offset) if offset else e

        for site in list(walk(loop.body)):
            if not isinstance(site, ast.Index):
                continue
            site.index = product(site.index)
            row = site.array
            if not isinstance(row, ast.Index):
                continue
            base = _identifier(row.array)
            v = self.vars.get(base)
            if not (v and v.auto and base not in self.declared
                    and isinstance(v.type, lt.ArrayType)):
                continue
            typ = v.type.base_type
            if not (isinstance(typ, lt.ArrayType) and self.int_type(typ.base_type)
                    and getattr(typ.size, "_vla_bound", False)):
                continue
            x, delta = row.index, 0
            if isinstance(x, ast.BinaryOp) and _op(x) in ("+", "-"):
                k = _integer(x.right)
                if k is None:
                    continue
                delta = k if _op(x) == "+" else -k
                x = x.left
            if _identifier(x) != i:
                continue
            step = ast.SizeofExpr(operand=ast.Index(array=_ident(base), index=_int(0)))
            initial = ast.Cast(target_type=word, expr=_ident(base))
            first = (start + delta) & 65535
            if first:
                initial = _binop("+", initial, _binop("*", _int(first), deepcopy(step)))
            offset = counter(("row", base, delta), step, initial)
            if offset:
                site.array = ast.Cast(target_type=lt.PointerType(base_type=typ.base_type),
                                      expr=offset)
        return decls
