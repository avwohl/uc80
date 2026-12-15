"""Simplify straight-line updates of an unsigned word from another word."""

from uc_core import ast
from uc_core._const import make_int_lit


def _op(expr):
    return getattr(expr.op, "text", expr.op)


def _assignment(item):
    if isinstance(item, ast.ExpressionStmt) and isinstance(item.expr, ast.BinaryOp):
        return item.expr
    return None


def simplify(items, start, word):
    """Return (replacement assignment, next index) or None.

    Follow a copy and subsequent compound updates of that local from the
    same unchanged local. The caller excludes volatile and non-word objects.
    No intervening operations, control transfers or pointer accesses qualify.
    """
    first = _assignment(items[start])
    if first is None or _op(first) != "=" or not isinstance(first.left, ast.Identifier):
        return None
    src = first.right
    inverted = isinstance(src, ast.UnaryOp) and _op(src) == "~"
    if inverted:
        src = src.operand
    if not isinstance(src, ast.Identifier) or src.name.text == first.left.name.text:
        return None
    if not word(first.left) or not word(src):
        return None

    # Each bit of a bitwise result depends only on the corresponding
    # input bit. Encode the two possible outputs as the low two bits.
    zero, complement, identity, ones = 0b00, 0b01, 0b10, 0b11
    value = complement if inverted else identity
    delta = 0  # outstanding additions of src in unsigned arithmetic
    best = None
    for i in range(start + 1, len(items)):
        expr = _assignment(items[i])
        if not (expr and isinstance(expr.left, ast.Identifier)
                and expr.left.name.text == first.left.name.text
                and isinstance(expr.right, ast.Identifier) and expr.right.name.text == src.name.text):
            break
        op = _op(expr)
        if op in ("+=", "-="):
            delta += 1 if op == "+=" else -1
            if delta == -1 and value == identity:
                value, delta = zero, 0
            elif delta == 1 and value == zero:
                value, delta = identity, 0
            if delta:
                continue
        elif delta:
            break
        elif value is None:
            # (src != 0) * src == src, including the zero input.
            if op != "*=":
                break
            value = identity
        elif op == "&=":
            value &= identity
        elif op == "|=":
            value |= identity
        elif op == "^=":
            value ^= identity
        elif op == "%=" and value == identity:
            value = zero
        elif op == "/=" and value == identity:
            # uc80 defines the helper result for 0/0 as zero. Do not
            # substitute a constant 1, even on the unsigned path.
            value = None
            continue
        else:
            break
        if value is None:
            continue
        if value == identity:
            result = src
        elif value == complement:
            result = ast.UnaryOp(op="~", operand=src)
        else:
            result = make_int_lit(65535 if value == ones else 0, unsigned=True)
        best = (ast.BinaryOp(op="=", left=first.left, right=result, pos=first.pos), i + 1)
    return best
