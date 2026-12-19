"""Select a type for an ordinary integer literal on the current target."""

from uc_core import ast
from uc_core._const import int_value
from uc_core.integer_types import classify

from . import bitint


def with_sign(expr, config):
    """Apply unary signs using the type of the literal before conversion."""
    negative = False
    while isinstance(expr, ast.UnaryOp) and expr.op.text in ("+", "-"):
        if expr.op.text == "-":
            negative = not negative
        expr = expr.operand
    if not isinstance(expr, ast.IntLiteral):
        return None
    precise = bitint.literal_type(expr)
    if precise is not None:
        if precise.bit_width > bitint.MAX_WIDTH:
            return None
        value = int_value(expr)
        bits, signed = precise.bit_width, precise.is_signed
    else:
        literal = classify(expr, config)
        if literal is None:
            return None
        value, name, signed = literal
        bits = 8 * config.sizeof_basic(name)
    if not negative:
        return value
    return -value if signed else -value % (1 << bits)
