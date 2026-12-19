"""Select a type for an ordinary integer literal on the current target."""

from uc_core import ast
from uc_core._const import int_flags, int_value

from . import bitint


def classify(node, config) -> tuple[int, str, bool] | None:
    """Return the value, type name and signedness, or None if no type fits."""
    try:
        value = int_value(node)
    except ValueError:
        return None
    # C23 6.4.4.1. A suffix can exclude smaller types. Without U, only
    # a nondecimal literal can use an unsigned type.
    has_l, has_ll, unsigned, _ = int_flags(node)
    nondecimal = node.value.text.startswith("0")
    names = ("int", "long", "long long")
    first = 2 if has_ll else 1 if has_l else 0
    for name in names[first:]:
        bound = 1 << (8 * config.sizeof_basic(name) - 1)
        if not unsigned and -bound <= value < bound:
            return value, name, True
        # A folded unsigned expression can contain a negative value.
        if (unsigned or nondecimal) and -bound <= value < 2 * bound:
            return value, name, False
    return None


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
