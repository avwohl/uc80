"""Study-only extension of LICM through unique reaching integer definitions."""
from copy import deepcopy

from uc_core import ast
from uc_core.volatility import children
from .byte_loops import _op, _binary, _identifier
from uc_core.licm import _ASSIGN, _ARITH


def walk(expr):
    yield expr
    for c in children(expr):
        yield from walk(c)


def expand(expr, defs):
    if isinstance(expr, ast.Identifier):
        return deepcopy(defs.get(_identifier(expr), expr))
    if isinstance(expr, ast.BinaryOp) and _op(expr) in _ARITH:
        expr = deepcopy(expr)
        expr.left = expand(expr.left, defs)
        expr.right = expand(expr.right, defs)
    return expr


def expose(fn, loop):
    # Only analyze straight-line expressions and leading assignments.
    # Never move the assignment itself or introduce an unconditional load.
    if not isinstance(loop.body, ast.CompoundStmt):
        return
    writes = {}
    for x in walk(loop):
        if isinstance(x, ast.BinaryOp) and _op(x) in _ASSIGN:
            key = _identifier(x.left)
        elif isinstance(x, (ast.UnaryOp, ast.PostfixOp)) and _op(x) in ("++", "--"):
            key = _identifier(x.operand)
        else:
            continue
        writes[key] = writes.get(key, 0) + 1
    defs = {}
    for stmt in loop.body.items:
        if not isinstance(stmt, ast.ExpressionStmt):
            break
        e = stmt.expr
        if not isinstance(e, ast.BinaryOp) or _op(e) not in _ASSIGN:
            break
        if defs and isinstance(e.right, ast.BinaryOp):
            # LICM still checks the cost, type and side effects of every
            # newly exposed operation. No cost is assigned to an identifier.
            for node in walk(e.right):
                if (isinstance(node, ast.BinaryOp) and _op(node) in _ARITH
                        and fn.movable(node) is None
                        and any(_identifier(n) in defs for n in walk(node))):
                    replacement = expand(node, defs)
                    cost = fn.movable(replacement)
                    if cost is not None and cost >= fn.min_cost:
                        node.left, node.right = replacement.left, replacement.right
        key = _identifier(e.left)
        if (not key or not _binary(e, "=") or writes.get(key) != 1 or key not in fn.vars
                or not fn.vars[key].auto or key in fn.declared or key in fn.addr_taken
                or key in fn.vol_names or not fn.int_type(fn.vars[key].type)):
            continue
        rhs = expand(e.right, defs)
        if fn.movable(rhs) is None:
            continue
        t = fn.g._get_expr_type(rhs)
        var = fn.vars[key].type
        if (fn.int_type(t) and fn.g._type_size(t) == fn.g._type_size(var)
                and fn.g._is_signed_type(t) == fn.g._is_signed_type(var)):
            defs[key] = rhs
