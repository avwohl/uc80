"""Test narrowing of provably nonnegative 32-bit calculations to 16 bits."""

from collections import Counter

from uc_core import ast
from uc_core.codegen_helpers import function_name, function_param_names, iter_var_decls, decl_storage_class

from . import rangediv
from uc_core.address_reuse import _unsafe
from .byte_loops import _identifier, _op
from uc_core.known_args import walk
from .narrow import _U16
from uc_core.ranges import _stores_to
from .reglocals_gen import address_taken_names


class Analysis(rangediv._Fn):
    def ty(self, expr):
        from .codegen import _to_legacy
        return _to_legacy(super().ty(expr))

    def run(self):
        body = self.func.body
        self.facts = {}
        self.blocked = address_taken_names(body)
        volatile = self.g._vol.names_for(self.func)
        names = Counter(function_param_names(self.func))
        for n in walk(body):
            if isinstance(n, (ast.CaseStmt, ast.DefaultStmt, ast.LabelStmt, ast.GotoStmt,
                              ast.AsmStmt, ast.StmtExpr)):
                return
            if isinstance(n, ast.Declaration):
                for key, _, _, _ in iter_var_decls(n):
                    names[key] += 1
                    if decl_storage_class(n.decl_specs):
                        self.blocked.add(key)
        self.blocked.update(key for key, count in names.items() if count != 1 or key in volatile)
        super().run()

    def assume(self, test, yes, region):
        if not isinstance(test, ast.BinaryOp):
            return
        op = _op(test)
        if (op == "&&" and yes) or (op == "||" and not yes):
            # A second comparison could write the first operand.
            for part in (test.left, test.right):
                self.assume(part, yes, [test, region])
            return
        if op not in ("<", "<=", ">", ">=", "==", "!="):
            return
        key = _identifier(test.left)
        if (key in self.blocked or key not in self.g.ctx.locals
                or _stores_to(region, key) or not isinstance(test.right, ast.IntLiteral)):
            return
        limits = self.bounds(self.ty(test.left))
        k = self.const_of(test.right)
        if not limits or k is None or k < 0 or k > limits[1]:
            return
        if limits[0] < 0 and self.ty(test.right).is_signed is False:
            return
        if not yes:
            op = {"<": ">=", "<=": ">", ">": "<=", ">=": "<", "==": "!=", "!=": "=="}[op]
        lo, hi = self.facts.get(key, limits)
        if op in ("<", "<=", "=="):
            hi = min(hi, k - (op == "<"))
        if op in (">", ">=", "=="):
            lo = max(lo, k + (op == ">"))
        if lo <= hi:
            self.facts[key] = lo, hi

    def children(self, n):
        if isinstance(n, ast.CompoundStmt):
            saved = self.facts.copy()
            for i, stmt in enumerate(n.items):
                self.visit(stmt, n.items, i)
                if isinstance(stmt, ast.IfStmt) and isinstance(
                        stmt.then_branch, (ast.ReturnStmt, ast.ReturnStmtValue)):
                    self.assume(stmt.condition, False, n.items[i+1:])
            self.facts = saved
        elif isinstance(n, (ast.IfStmt, ast.IfStmtElse, ast.WhileStmt, ast.ForStmt)):
            if isinstance(n, ast.ForStmt):
                self.visit(n.init, n, "init")
                self.visit(n.update, n, "update")
            self.visit(n.condition, n, "condition")
            for attr in ("then_branch", "else_branch", "body"):
                arm = getattr(n, attr, None)
                if arm is not None:
                    saved = self.facts.copy()
                    self.assume(n.condition, attr != "else_branch", arm)
                    self.visit(arm, n, attr)
                    self.facts = saved
        else:
            super().children(n)

    def limits(self, expr):
        full = self.bounds(self.ty(expr))
        if not full:
            return None
        if isinstance(expr, ast.Identifier):
            return self.facts.get(_identifier(expr), full)
        if isinstance(expr, ast.Cast):
            inner = self.limits(expr.expr)
            if inner and full[0] <= inner[0] <= inner[1] <= full[1]:
                return inner
        if isinstance(expr, ast.IntLiteral):
            value = self.const_of(expr)
            if value is not None and full[0] <= value <= full[1]:
                return value, value
        return full

    def fold(self, n):
        kind = self.ty(n)
        if not self.bounds(kind) or self.g._type_size(kind) != 4:
            return
        left, right = self.limits(n.left), self.limits(n.right)
        if not left or not right or min(left[0], right[0]) < 0 or max(left[1], right[1]) > 65535:
            return
        op = _op(n)
        if ((op == "*" and left[1] * right[1] > 65535)
                or (op == "+" and left[1] + right[1] > 65535)
                or (op == "-" and left[0] < right[1])
                or (op in ("/", "%") and right[0] == 0)
                or (op in (">>", "<<") and right[1] >= 16)
                or (op == "<<" and left[1] << right[1] > 65535)):
            return
        # Restore the original result type before any enclosing promotion.
        a, b = (ast.Cast(target_type=_U16, expr=x, pos=n.pos) for x in (n.left, n.right))
        narrow = ast.BinaryOp(left=a, op=n.op, right=b, pos=n.pos)
        return ast.Cast(target_type=kind, expr=narrow, pos=n.pos)

    def visit(self, n, cont, slot):
        if isinstance(n, ast.BinaryOp) and _op(n) in (
                "+", "-", "*", "/", "%", "&", "|", "^", ">>", "<<"):
            self.children(n)
            if cont is not None and (new := self.fold(n)) is not None:
                if isinstance(cont, list):
                    cont[slot] = new
                else:
                    setattr(cont, slot, new)
            return
        super().visit(n, cont, slot)


def run(gen, unit):
    for fn in unit.items:
        if not isinstance(fn, ast.FunctionDef) or not fn.body or _unsafe(fn.body):
            continue
        name = function_name(fn)
        if not name or name in gen.naked or name in gen.optnone:
            continue
        scope, saved = gen._type_scope_snapshot(), gen.ctx.locals
        try:
            gen.ctx.locals = {}
            gen._register_body_types(fn.body)
            Analysis(gen, fn, {}).run()
        finally:
            gen.ctx.locals = saved
            gen._type_scope_restore(scope)
