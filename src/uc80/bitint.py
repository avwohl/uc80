"""Representation and conversions for C bit-precise integers."""

import re

from uc_core import ast
from uc_core import ast_legacy as lt
from uc_core._const import int_value


SPELLING = re.compile(r"\b_BitInt\b|(?<!\w)[0-9][\w']*(?:wb|WB)[uU]?\b")
_SUFFIX = re.compile(r"(?:[uU](?:wb|WB)|(?:wb|WB)[uU]?)$")
MAX_WIDTH = 64


def width(t):
    return getattr(t, "bit_width", None)


def storage_size(bits):
    return next(n for n in (1, 2, 4, 8) if bits <= n * 8)


def literal_type(expr):
    if isinstance(expr, ast.IntLiteral):
        suffix = _SUFFIX.search(expr.value.text)
        if suffix is not None:
            signed = "u" not in suffix[0].lower()
            bits = max(1, int_value(expr).bit_length()) + signed
            return lt.BasicType(name="_BitInt", is_signed=signed, bit_width=bits)
    return None


def convert(value, t):
    bits = width(t)
    value = int(value) & ((1 << bits) - 1)
    if t.is_signed and value >> (bits - 1):
        value -= 1 << bits
    return value
