"""Preserve integer promotions when folding casts in arithmetic."""

from uc_core import ast, ast_legacy as lt
from uc_core._const import int_value

from uc_core.ast_optimizer import _FOLD_OPS, _INT, _LONG, _LLONG


def scalar(opt, target):
    specs = getattr(target, "decl_specs", [])
    if isinstance(target, lt.BasicType):
        if target.bit_width or target.is_volatile:
            return
        key = opt._unroll_aliases.get("td:" + target.name, target.name)
        if not key:
            return
        words = key.split()
        if target.is_signed is False:
            words.append("unsigned")
        elif target.is_signed:
            words.append("signed")
    elif type(target) is not ast.TypeName:
        return
    elif len(specs) == 1 and isinstance(specs[0], ast.TypedefNameSpec):
        key = opt._unroll_aliases.get("td:" + specs[0].name.text)
        if not key:
            return
        words = key.split()
    elif specs and all(isinstance(s, ast.BasicTypeSpec) for s in specs):
        words = [s.kw.text for s in specs]
    else:
        return
    if set(words) - {"char", "int", "short", "long", "unsigned", "signed"}:
        return
    if "char" in words:
        if "unsigned" not in words and "signed" not in words:
            return
        return 8, "unsigned" in words, _INT
    rank = [_INT, _LONG, _LLONG][words.count("long")]
    bits = opt.type_config.short_size*8 if "short" in words else opt._bits(rank)
    return bits, "unsigned" in words, rank


def value(opt, expr):
    if isinstance(expr, ast.IntLiteral) and "w" not in expr.value.text.lower():
        return expr
    if not isinstance(expr, ast.Cast):
        return
    kind = scalar(opt, expr.target_type)
    if not kind:
        return
    inner = value(opt, expr.expr)
    if inner is None:
        return
    bits, unsigned, rank = kind
    v = int_value(inner)
    if unsigned:
        v &= (1 << bits) - 1
    elif not -(1 << (bits-1)) <= v < (1 << (bits-1)):
        return
    # Only in arithmetic contexts. A smaller unsigned type promotes to int.
    return opt._mint(v, rank, unsigned and bits >= opt._bits(_INT))


def fold(opt, expr, op):
    if op not in _FOLD_OPS or not (isinstance(expr.left, ast.Cast) or isinstance(expr.right, ast.Cast)):
        return
    left, right = value(opt, expr.left), value(opt, expr.right)
    if left is None or right is None:
        return
    return opt._fold_typed(op, left, right)


def size(opt, expr):
    if isinstance(expr, ast.SizeofType):
        kind = scalar(opt, expr.target_type)
        if kind:
            return opt._mint(kind[0] // 8, _INT, True)
