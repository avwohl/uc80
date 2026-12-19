"""Find array reads that the first iteration must evaluate."""

from uc_core import ast, ast_legacy as lt

from .byte_loops import _identifier, _integer, _op
from .licm import _ANY, _ARITH, _ASSIGN, _NOTHING
from .row_reuse import _nodes, _start


def _first_expression(loop):
    body = loop.body
    while isinstance(body, ast.CompoundStmt) and body.items:
        body = body.items[0]
    if isinstance(body, (ast.IfStmt, ast.IfStmtElse)):
        return body.condition
    if isinstance(body, ast.ExpressionStmt):
        expr = body.expr
        return expr.right if _op(expr) in _ASSIGN else expr
    if isinstance(body, ast.ReturnStmtValue):
        return body.value


def _reads(expr):
    """Only visit operands that the expression always evaluates."""
    if isinstance(expr, ast.Index):
        yield expr
    elif isinstance(expr, ast.BinaryOp):
        op = _op(expr)
        if op in _ARITH or op in ("==", "!=", "<", ">", "<=", ">="):
            yield from _reads(expr.left)
            yield from _reads(expr.right)
        elif op in ("&&", "||"):
            yield from _reads(expr.left)
    elif isinstance(expr, ast.Cast):
        yield from _reads(expr.expr)
    elif isinstance(expr, ast.UnaryOp) and _op(expr) in ("-", "~", "+", "!"):
        yield from _reads(expr.operand)


def candidates(fn, loop, stores):
    """Return the key and cost for each safe load in an integer expression."""
    if (not isinstance(loop, ast.ForStmt) or fn.mem_call
            or _op(loop.update) not in ("++", "--")
            or _op(loop.condition) not in ("<", "<=", ">", ">=")):
        return {}
    index = _identifier(loop.condition.left)
    var = fn.vars.get(index)
    if (not var or not var.auto or index != _identifier(loop.update.operand)
            or index in fn.vol_names or index in fn.addr_taken
            or not isinstance(var.type, lt.BasicType) or var.type.name != "int"
            or not fn.int_type(var.type)):
        return {}
    # Constants in the positive signed range compare the same way for
    # both signed and unsigned counters. Do not speculate on an empty loop.
    start, end = _start(loop.init, index), _integer(loop.condition.right)
    if start is None or end is None or not (0 <= start <= 32767 and 0 <= end <= 32767):
        return {}
    if not {"<": start < end, "<=": start <= end, ">": start > end,
            ">=": start >= end}[_op(loop.condition)]:
        return {}
    reads = list(_reads(_first_expression(loop)))
    if not reads:
        return {}
    if any(isinstance(n, (ast.GenericSelection, ast.EnumDef, ast.EnumAnon, ast.AsmStmt))
           for n in _nodes(fn.func.body)):
        return {}
    # A counter declared in the for clause is local to the loop. Its
    # update cannot write the array. Check all other destinations.
    written = set()
    for dest in stores:
        if dest is loop.update.operand:
            continue
        try:
            root = fn.store_root(dest, fn.declared)
        except Exception:
            return {}
        if root is _ANY:
            return {}
        if root is not _NOTHING:
            written.add(root)
    safe = {}
    for read in reads:
        name, subscript = _identifier(read.array), _identifier(read.index)
        if (not name or not fn.leaf_ok(subscript) or name in written
                or name in fn.vol_names or name in fn.isr_names or name in fn.declared):
            continue
        base = fn.bkey(read.array, False)
        typ = fn.g._get_expr_type(read.array)
        if not base or not isinstance(typ, lt.ArrayType) or not fn.int_type(typ.base_type):
            continue
        cost = 16 + fn.scale_cost(typ.base_type) + 21 + 7 * min(fn.g._type_size(typ.base_type), 2)
        if cost >= fn.load_cost:
            safe[id(read)] = (f"load:{base[0]}[{subscript}]", cost)
    return safe
