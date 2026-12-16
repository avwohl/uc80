"""Bounded evaluation of direct calls with private integer arguments.

The caller supplies only literal values or values established by the
initial declarations. Never execute caller expressions with side effects.
The callee can modify its own scalar locals, but has no access to the
caller's frame or globals. Arrays are immutable throughout interpretation.
"""

from dataclasses import dataclass

from uc_core import ast
from uc_core._const import int_value, make_int_lit
from uc_core.ast_optimizer import _op
from uc_core.codegen_helpers import function_name

from .ast_opt import _FOLD_OPS, _INT
from .known_args import walk
from .loop_eval import Evaluator, LOOPS, Slot, Unknown, integer_type, require


@dataclass(frozen=True)
class Array:
    kind: tuple
    values: tuple


class Return(Exception):
    """Exit the entire interpreted call, including any nested loops."""


def number(value):
    require(isinstance(value, ast.IntLiteral))
    return int_value(value)


def scalar(specs, **kwargs):
    # A short return needs a cast to keep its type in unevaluated contexts.
    require(all(isinstance(s, (ast.BasicTypeSpec, ast.StorageClass))
                and s.kw.text != "short" for s in specs))
    return integer_type(specs, **kwargs)


def unqualified(specs):
    return [s for s in specs if not (
        isinstance(s, ast.TypeQualifier) and s.kw.text == "const")]


def literal(expr):
    # Adjacent string literals arrive as a list, even for a single token.
    return (isinstance(expr, (ast.IntLiteral, ast.StringLiteral))
            or isinstance(expr, list) and all(isinstance(x, ast.StringLiteral) for x in expr))


class Interpreter(Evaluator):
    def convert(self, lit, kind):
        v = number(lit)
        require(kind and (kind[1] or self.opt._fits(v, *kind)))
        return super().convert(lit, kind)

    def fold(self, op, left, right):
        a, b = number(left), number(right)
        lt, rt = self.opt._literal_type(left), self.opt._literal_type(right)
        kind = lt[:2] if op in ("<<", ">>") else self.opt._common(lt, rt)
        if op in ("<<", ">>"):
            require(0 <= b < self.opt._bits(kind[0]))
        if not kind[1]:
            if op in ("/", "%"):
                require(b and not (b == -1 and not self.opt._fits(-a, *kind)))
            if op in ("+", "-", "*"):
                require(self.opt._fits({"+": a + b, "-": a - b, "*": a * b}[op], *kind))
            if op in ("<<", ">>"):
                require(a >= 0 and (op == ">>" or self.opt._fits(a << b, *kind)))
        return super().fold(op, left, right)

    def argument(self, frame, expr):
        """Read an input without executing a caller operation."""
        if isinstance(expr, ast.SizeofExpr):
            self.budget -= 1
            operand = expr.operand
            indexed = isinstance(operand, ast.Index)
            if indexed:
                require(isinstance(operand.index, ast.IntLiteral))
            obj = self.argument(frame, operand.array if indexed else operand)
            require(isinstance(obj, Array))
            return self.opt._mint((1 if indexed else len(obj.values)) *
                                  (self.opt._bits(obj.kind[0]) // 8), _INT, True)
        if isinstance(expr, ast.BinaryOp) and _op(expr) in _FOLD_OPS:
            self.budget -= 1
            return self.fold(_op(expr), self.argument(frame, expr.left),
                             self.argument(frame, expr.right))
        require(isinstance(expr, (ast.IntLiteral, ast.Identifier)))
        return self.expression(frame, expr)

    def expression(self, frame, node):
        if isinstance(node, ast.Index):
            self.budget -= 1
            obj = self.expression(frame, node.array)
            i = number(self.expression(frame, node.index))
            require(isinstance(obj, Array) and 0 <= i < len(obj.values))
            return obj.values[i]
        if isinstance(node, ast.BinaryOp) and _op(node) in ("&&", "||"):
            self.budget -= 1
            v = bool(number(self.expression(frame, node.left)))
            if v == (_op(node) == "&&"):
                v = bool(number(self.expression(frame, node.right)))
            return make_int_lit(int(v))
        if isinstance(node, ast.TernaryOp):
            self.budget -= 1
            cond = number(self.expression(frame, node.condition))
            # Only side-effect-free arms, both needed for the common type.
            require(all(isinstance(e, (ast.IntLiteral, ast.Identifier))
                        for e in (node.true_expr, node.false_expr)))
            a, b = (self.expression(frame, e) for e in (node.true_expr, node.false_expr))
            number(a)
            number(b)
            kind = self.opt._common(self.opt._literal_type(a), self.opt._literal_type(b))
            return self.convert(a if cond else b, kind)
        if isinstance(node, ast.CallNoArgs):
            raise Unknown
        if isinstance(node, ast.IntLiteral):
            require(self.opt._literal_type(node)[2] == int_value(node))
        return super().expression(frame, node)

    def statement(self, frame, stmt):
        if isinstance(stmt, ast.ReturnStmtValue):
            raise Return(self.expression(frame, stmt.value))
        if isinstance(stmt, (ast.IfStmt, ast.IfStmtElse)):
            if number(self.expression(frame, stmt.condition)):
                self.statement(frame, stmt.then_branch)
            elif isinstance(stmt, ast.IfStmtElse):
                self.statement(frame, stmt.else_branch)
        elif isinstance(stmt, LOOPS):
            self.loop(frame, stmt)
        else:
            super().statement(frame, stmt)

    def call(self, fn, args):
        result = scalar(fn.decl_specs, storage="static")
        decl = fn.declarator
        require(isinstance(decl, ast.FnDeclarator) and isinstance(decl.inner, ast.Declarator)
                and isinstance(decl.params, list) and len(decl.params) == len(args))
        local = {}
        for p, arg in zip(decl.params, args):
            require(isinstance(p, ast.ParamDecl))
            d = p.declarator
            if isinstance(arg, Array):
                require(isinstance(d, ast.PointerDeclarator)
                        and isinstance(d.pointer, ast.PointerOne) and not d.pointer.quals
                        and isinstance(d.inner, ast.Declarator))
                require(scalar(unqualified(p.decl_specs)) == arg.kind)
                local[d.inner.name.text] = Slot(None, arg)
            else:
                self.declare(local, d, scalar(p.decl_specs), arg)
        try:
            self.statement(local, fn.body)
        except Return as r:
            return self.convert(r.args[0], result)
        raise Unknown

    def inputs(self, frame, stmt):
        """Only automatic, nonvolatile, fully initialized objects."""
        kind = scalar(unqualified(stmt.decl_specs))
        for d in stmt.declarators:
            require(isinstance(d, ast.InitDeclaratorWithInit))
            decl = d.declarator
            if isinstance(decl, (ast.ArrayDeclarator, ast.ArrayDeclaratorUnsized)):
                require(isinstance(decl.inner, ast.Declarator) and not decl.quals
                        and isinstance(d.init, ast.InitializerList))
                values = d.init.values
                require(0 < len(values) <= self.elements_left)
                self.elements_left -= len(values)
                if isinstance(decl, ast.ArrayDeclarator):
                    require(number(decl.size) == len(values))
                data = tuple(self.convert(self.argument(frame, e), kind) for e in values)
                frame[decl.inner.name.text] = Slot(None, Array(kind, data))
            else:
                require(isinstance(decl, ast.Declarator) and decl.name.text not in frame)
                d.init = self.replace(frame, d.init)
                self.declare(frame, decl, kind, self.argument(frame, d.init))

    def replace(self, frame, expr):
        # Nested call results in casts and argument lists are common. Avoid
        # carrying facts into a sibling that could have modified an input.
        if isinstance(expr, ast.Cast):
            expr.expr = self.replace(frame, expr.expr)
        if not isinstance(expr, ast.Call) or not isinstance(expr.func, ast.Identifier):
            return expr
        name = expr.func.name.text
        if name in self.functions and name not in self.active:
            try:
                args = [self.argument(frame, a) for a in expr.args]
                self.active.add(name)
                try:
                    result = self.call(self.functions[name], args)
                finally:
                    self.active.remove(name)
                self.opt._stat("evaluated_call")
                return result
            except Unknown:
                pass
        others = [i for i, arg in enumerate(expr.args) if not literal(arg)]
        if len(others) == 1:
            i = others[0]
            expr.args[i] = self.replace(frame, expr.args[i])
        return expr

    def visit(self, name, fn):
        frame = {}
        self.elements_left = 1024
        self.active = {name}
        for stmt in fn.body.items:
            if isinstance(stmt, ast.Declaration):
                self.inputs(frame, stmt)
                continue
            if isinstance(stmt, ast.ReturnStmtValue):
                stmt.value = self.replace(frame, stmt.value)
            elif isinstance(stmt, ast.ExpressionStmt):
                stmt.expr = self.replace(frame, stmt.expr)
            return


def run(unit, optimizer, skip):
    functions = {}
    blocked = set(skip)
    for item in unit.items:
        if isinstance(item, ast.FunctionDef) and item.body:
            name = function_name(item)
            if not name or name in functions:
                return
            functions[name] = item
            # A parameter or local with the same name can hide a function.
            for n in walk(item):
                if (isinstance(n, ast.Declarator)
                        and n is not getattr(item.declarator, "inner", None)):
                    blocked.add(n.name.text)
    eligible = {k: f for k, f in functions.items() if k not in blocked}
    evaluator = Interpreter(optimizer, eligible, {})
    for name, fn in functions.items():
        if evaluator.budget <= 0:
            break
        if name not in skip:
            try:
                evaluator.visit(name, fn)
            except Unknown:
                pass
