"""Evaluate closed integer loops in the known straight-line prefix of a function.

Use the target's C literal arithmetic. Inputs start unknown, including file
statics, until a store proves a value. Only commit replacements after proving
every operation, the loop exit and all observable final stores.
"""

from dataclasses import dataclass

from uc_core import ast
from uc_core._const import int_value, make_int_lit
from uc_core.ast_optimizer import _binop, _op, make_identifier

from .ast_opt import _FOLD_OPS, _INT, _LONG

LOOPS = (ast.ForStmt, ast.WhileStmt)


class Unknown(Exception):
    """Stop interpreting this prefix, leaving the remaining code intact."""


def require(ok):
    if not ok:
        raise Unknown


def integer_type(specs, *, storage=None, allow_void=False):
    words = []
    for spec in specs:
        if isinstance(spec, ast.StorageClass) and spec.kw.text == storage:
            continue
        require(isinstance(spec, ast.BasicTypeSpec))
        words.append(spec.kw.text)
    if allow_void and words == ["void"]:
        return None
    require(words and set(words) <= {"int", "signed", "unsigned", "long", "short"}
            and words.count("long") <= 1)
    # The driver checks for 16-bit int (and hence 16-bit short).
    return (_LONG if "long" in words else _INT, "unsigned" in words)


@dataclass
class Slot:
    kind: tuple
    value: object = None


class Evaluator:
    def __init__(self, optimizer, functions, statics):
        self.opt = optimizer
        self.functions = functions
        self.statics = statics
        self.budget = 16384  # total evaluated expressions per translation unit
        self.active = set()

    def convert(self, lit, kind):
        require(isinstance(lit, ast.IntLiteral))
        return self.opt._mint(self.opt._wrap(int_value(lit), *kind), *kind)

    def fold(self, op, a, b):
        require(op in _FOLD_OPS and isinstance(a, ast.IntLiteral) and isinstance(b, ast.IntLiteral))
        result = self.opt._fold_typed(op, a, b)
        require(result is not None)
        return result

    def declare(self, frame, declarator, kind, value):
        require(isinstance(declarator, ast.Declarator))
        name = declarator.name.text
        require(name not in frame and name not in self.functions)
        frame[name] = Slot(kind, None if value is None else self.convert(value, kind))

    def expression(self, frame, node):
        self.budget -= 1
        require(self.budget >= 0)
        if isinstance(node, ast.IntLiteral):
            require("w" not in node.value.text.lower())
            return node
        if isinstance(node, ast.Identifier):
            slot = frame.get(node.name.text)
            require(slot and slot.value is not None)
            return slot.value
        if isinstance(node, (ast.Call, ast.CallNoArgs)):
            require(isinstance(node.func, ast.Identifier))
            name = node.func.name.text
            require(name in self.functions and name not in self.active and len(self.active) < 8)
            args = [self.expression(frame, arg) for arg in node.args]
            self.active.add(name)
            try:
                return self.call(self.functions[name], args)
            finally:
                self.active.remove(name)
        if isinstance(node, (ast.UnaryOp, ast.PostfixOp)):
            op = _op(node)
            require(op in ("++", "--") and isinstance(node.operand, ast.Identifier))
            old = self.expression(frame, node.operand)
            slot = frame[node.operand.name.text]
            new = self.fold(op[0], old, make_int_lit(1))
            slot.value = self.convert(new, slot.kind)
            return old if isinstance(node, ast.PostfixOp) else slot.value
        require(isinstance(node, ast.BinaryOp))
        op = _op(node)
        if op in _FOLD_OPS:
            left = self.expression(frame, node.left)
            right = self.expression(frame, node.right)
            return self.fold(op, left, right)
        require(op in ("=", "+=", "-=", "*=", "/=", "%=", "^=", "|=", "&=", "<<=", ">>=")
                and isinstance(node.left, ast.Identifier))
        slot = frame.get(node.left.name.text)
        require(slot is not None)
        value = self.expression(frame, node.right)
        if op != "=":
            require(slot.value is not None)
            value = self.fold(op[:-1], slot.value, value)
        slot.value = self.convert(value, slot.kind)
        return slot.value

    def statement(self, frame, stmt):
        if isinstance(stmt, ast.ExpressionStmt):
            self.expression(frame, stmt.expr)
        elif isinstance(stmt, ast.CompoundStmt):
            # A nested scope inherits existing slots. New local names expire.
            local = frame.copy()
            for item in stmt.items:
                self.statement(local, item)
        elif isinstance(stmt, ast.Declaration):
            kind = integer_type(stmt.decl_specs)
            for d in stmt.declarators or ():
                require(isinstance(d, (ast.InitDeclarator, ast.InitDeclaratorWithInit)))
                value = (self.expression(frame, d.init)
                         if isinstance(d, ast.InitDeclaratorWithInit) else None)
                self.declare(frame, d.declarator, kind, value)
        else:
            raise Unknown

    def frame(self, fn, args=None):
        decl = fn.declarator
        require(isinstance(decl, (ast.FnDeclarator, ast.FnDeclaratorEmpty))
                and isinstance(decl.inner, ast.Declarator))
        params = getattr(decl, "params", ()) or ()
        require(not isinstance(params, ast.VariadicParams))
        if len(params) == 1 and isinstance(params[0], ast.ParamDeclTypeOnly):
            require(integer_type(params[0].decl_specs, allow_void=True) is None)
            params = ()
        require(args is None or len(args) == len(params))
        frame = self.globals.copy()
        for i, p in enumerate(params):
            require(isinstance(p, ast.ParamDecl))
            self.declare(frame, p.declarator, integer_type(p.decl_specs),
                         None if args is None else args[i])
        return frame

    def call(self, fn, args):
        result = integer_type(fn.decl_specs, storage="static", allow_void=True)
        frame = self.frame(fn, args)
        for item in fn.body.items:
            if isinstance(item, ast.ReturnStmtValue):
                require(result is not None)
                return self.convert(self.expression(frame, item.value), result)
            self.statement(frame, item)
        require(result is None)

    def loop(self, frame, loop):
        local = frame.copy()
        if isinstance(loop, ast.ForStmt):
            if isinstance(loop.init, ast.BinaryOp):
                self.expression(local, loop.init)
            else:
                self.statement(local, loop.init)
        while True:
            condition = self.expression(local, loop.condition)
            require(isinstance(condition, ast.IntLiteral))
            if not int_value(condition):
                break
            self.statement(local, loop.body)
            if isinstance(loop, ast.ForStmt):
                self.expression(local, loop.update)

    def prefix(self, name, fn):
        self.globals = {n: Slot(t) for n, t in self.statics.items()}
        self.active = {name}
        frame = self.frame(fn)
        for index, stmt in enumerate(fn.body.items or ()):
            if not isinstance(stmt, LOOPS):
                self.statement(frame, stmt)
                continue
            require(not self.opt._contains_flow_control(stmt.body))
            before = {n: s.value for n, s in frame.items()}
            self.loop(frame, stmt)
            stores = []
            for n, slot in frame.items():
                if slot.value is before[n]:
                    continue
                stores.append(ast.ExpressionStmt(
                    expr=_binop("=", make_identifier(n), slot.value), pos=stmt.pos))
            fn.body.items[index:index + 1] = stores
            self.opt._stat("evaluated_loop")
            return


def run(unit, optimizer, skip):
    from .codegen import function_name
    functions, statics = {}, {}
    for d in unit.items:
        if isinstance(d, ast.FunctionDef) and d.body:
            name = function_name(d)
            if name in functions:
                return
            if name and name not in skip:
                functions[name] = d
        elif isinstance(d, ast.Declaration) and any(
                isinstance(s, ast.StorageClass) and s.kw.text == "static" for s in d.decl_specs):
            try:
                kind = integer_type(d.decl_specs, storage="static")
            except Unknown:
                continue
            for obj in d.declarators or ():
                if isinstance(getattr(obj, "declarator", None), ast.Declarator):
                    statics[obj.declarator.name.text] = kind
    evaluator = Evaluator(optimizer, functions, statics)
    for name, fn in functions.items():
        if evaluator.budget <= 0:
            break
        if not any(isinstance(s, LOOPS) for s in (fn.body.items or ())):
            continue
        try:
            evaluator.prefix(name, fn)
        except Unknown:
            continue
