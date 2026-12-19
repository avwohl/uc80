"""Reuse the common row when a loop advances through adjacent matrix rows."""

from uc_core import ast, ast_legacy as lt
from uc_core.ast_optimizer import _binop
from uc_core.volatility import children

from .addrcse import _ident, _int, _tok
from .byte_loops import _expression, _identifier, _integer, _op
from .licm import _Fn, _SKIP


def _nodes(root, skip=()):
    stack = [root]
    while stack:
        node = stack.pop()
        if not isinstance(node, skip):
            yield node
            stack.extend(children(node))


def _start(init, index):
    from .codegen import iter_var_decls

    init = _expression(init)
    if isinstance(init, ast.Declaration):
        decls = list(iter_var_decls(init))
        if len(decls) == 1 and decls[0][0] == index:
            return _integer(decls[0][2])
    elif _op(init) == "=" and _identifier(init.left) == index:
        return _integer(init.right)


def _offset(expr, index):
    if _identifier(expr) == index:
        return 0
    if isinstance(expr, ast.BinaryOp) and _op(expr) in ("+", "-"):
        a, b = expr.left, expr.right
        if _op(expr) == "+" and _identifier(b) == index:
            a, b = b, a
        k = _integer(b)
        if _identifier(a) == index and k is not None and 0 <= k <= 32767:
            return k if _op(expr) == "+" else -k


def _word(name, value):
    from .codegen import _from_legacy

    spec = ast.TypeofUnqualExpr(operand=_int(0))
    spec._resolved = _from_legacy(lt.BasicType(name="int", is_signed=False))
    return ast.Declaration(decl_specs=[spec], declarators=[
        ast.InitDeclaratorWithInit(declarator=ast.Declarator(name=_tok(name)), init=value)])


class RowReuse(_Fn):
    """Use the scope and loop checks from LICM without moving any loads."""

    def run(self):
        self.used = set()
        for node in _nodes(self.func.body):
            # A generic selection can hide an assignment to the counter.
            # A local enumeration can hide the counter or the array.
            if isinstance(node, (ast.GenericSelection, ast.EnumDef, ast.EnumAnon)):
                return
            if isinstance(node, (ast.Identifier, ast.Declarator)):
                self.used.add(node.name.text)
        super().run()

    def fresh(self):
        while True:
            self.stats["rows"] = self.stats.get("rows", 0) + 1
            name = f"__uc80_row{self.stats['rows']}"
            if name not in self.used and name not in self.vars:
                return name

    def hoist(self, loop):
        if not isinstance(loop, ast.ForStmt) or _op(loop.update) not in ("++", "--"):
            return
        index = _identifier(loop.update.operand)
        var = self.vars.get(index)
        if not (var and var.auto and isinstance(var.type, lt.BasicType)
                and var.type.name in ("int", "short") and self.g._type_size(var.type) == 2
                and index not in self.vol_names and index not in self.addr_taken):
            return
        start = _start(loop.init, index)
        if start is None or not 0 <= start <= 32767:
            return
        assigned, declared, ok = self.scan([loop.condition, loop.body])
        if not ok or index in assigned or index in declared:
            return

        groups = {}
        for site in _nodes(loop.body, _SKIP):
            if not isinstance(site, ast.Index) or not isinstance(site.array, ast.Index):
                continue
            row = site.array
            base = _identifier(row.array)
            matrix = self.vars.get(base)
            if not (matrix and matrix.auto and isinstance(matrix.type, lt.ArrayType)
                    and base not in declared and base not in self.vol_names):
                continue
            typ = matrix.type.base_type
            if not (isinstance(typ, lt.ArrayType) and getattr(typ.size, "_vla_bound", False)
                    and self.int_type(typ.base_type)):
                continue
            delta = _offset(row.index, index)
            if delta is not None:
                groups.setdefault(base, {}).setdefault(delta, []).append(site)

        direction = 1 if _op(loop.update) == "++" else -1
        decls = []
        for base, rows in groups.items():
            for first in sorted(rows, reverse=direction < 0):
                if first - direction in rows or first + direction not in rows:
                    continue
                decls.extend(self.window(loop, base, rows, first, direction, start))
        return decls

    def window(self, loop, base, rows, delta, direction, start):
        # Keep addresses as target words. The initial or final row can be
        # outside the array. Convert to a pointer only at the original use.
        word = lt.BasicType(name="int", is_signed=False)
        elem = self.vars[base].type.base_type.base_type
        step = "+" if direction > 0 else "-"

        def width():
            # sizeof uses the bound saved at the declaration of the array.
            return ast.SizeofExpr(operand=ast.Index(array=_ident(base), index=_int(0)))

        value = ast.Cast(target_type=word, expr=_ident(base))
        pos = start + delta
        if pos:
            size = width() if abs(pos) == 1 else _binop("*", _int(abs(pos)), width())
            value = _binop("+" if pos > 0 else "-", value, size)
        names, decls = [], []
        while delta in rows:
            name = self.fresh()
            names.append(name)
            decls.append(_word(name, value))
            for site in rows[delta]:
                site.array = ast.Cast(target_type=lt.PointerType(base_type=elem),
                                      expr=_ident(name))
            value = _binop(step, _ident(name), width())
            delta += direction

        # Copy each address before its source changes. A continue also
        # executes the update, but a break or return skips it.
        update = _binop(",", _binop(step + "=", _ident(names[-1]), width()), loop.update)
        for dst, src in reversed(list(zip(names, names[1:]))):
            update = _binop(",", _binop("=", _ident(dst), _ident(src)), update)
        loop.update = update
        return decls
