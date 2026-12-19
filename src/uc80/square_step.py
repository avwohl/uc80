"""Update the square of an integer loop counter by addition."""

from uc_core import ast, ast_legacy as lt
from uc_core._const import make_int_lit
from uc_core.ast_optimizer import _binop

from .addrcse import _fields, _ident, _int, _is_node, _tok
from .byte_loops import _binary, _identifier, _op
from .licm import _SKIP
from .row_reuse import _nodes, _start


def _sites(loop, counter):
    """Collect products of the counter with itself in evaluated expressions."""
    pending = [loop]
    while pending:
        node = pending.pop()
        if isinstance(node, list):
            fields = enumerate(node)
        elif isinstance(node, tuple):
            pending.extend(node)
            continue
        elif _is_node(node) and not isinstance(node, _SKIP):
            fields = ((field, getattr(node, field, None)) for field in _fields(node))
        else:
            continue
        for field, child in fields:
            if (_binary(child, "*") and _identifier(child.left) == counter
                    and _identifier(child.right) == counter):
                yield node, field
            elif child is not None and not isinstance(child, (str, int)):
                pending.append(child)


def _declare(name, word, value):
    from .codegen import _from_legacy

    spec = ast.TypeofUnqualExpr(operand=_int(0))
    spec._resolved = _from_legacy(word)
    return ast.Declaration(decl_specs=[spec], declarators=[
        ast.InitDeclaratorWithInit(declarator=ast.Declarator(name=_tok(name)),
                                   init=make_int_lit(value, unsigned=True))])


def transform(fn, loop):
    """Return the initializers for a counter with a single unit step."""
    if not isinstance(loop, ast.ForStmt) or _op(loop.update) not in ("++", "--"):
        return
    index = _identifier(loop.update.operand)
    var = fn.vars.get(index)
    if (not var or not var.auto or not isinstance(var.type, lt.BasicType)
            or var.type.name not in ("int", "long") or index in fn.vol_names
            or index in fn.addr_taken or not fn.int_type(var.type)):
        return
    start = _start(loop.init, index)
    if start is None:
        return
    sites = list(_sites(loop, index))
    if not sites:
        return
    assigned, declared, ok = fn.scan([loop.condition, loop.body])
    if not ok or index in assigned or index in declared:
        return
    names = set(fn.vars)
    for node in _nodes(fn.func.body):
        if isinstance(node, (ast.EnumDef, ast.EnumAnon, ast.GenericSelection, ast.AsmStmt)):
            return
        if isinstance(node, (ast.Declarator, ast.Identifier)) and node.name is not None:
            names.add(node.name.text)

    serial = fn.stats.get("squares", 0) + 1
    square, delta = f"__sqv{serial}", f"__sqd{serial}"
    if square in names or delta in names:
        return
    # For step d = +1 or -1, (i+d)^2 - i^2 = 2*d*i + 1.
    # The difference increases by two in both directions. Use unsigned
    # arithmetic because the program can skip the next square.
    word = lt.BasicType(name=var.type.name, is_signed=False)
    width = fn.g._type_size(word)
    mask = (1 << (8 * width)) - 1
    step = 1 if _op(loop.update) == "++" else -1
    decls = [_declare(square, word, start * start & mask)]
    if width == 2:
        # Double a word with ADD HL,HL. This saves a second temporary.
        current = ast.Cast(target_type=word, expr=_ident(index))
        twice = _binop("<<", current, _int(1))
        adjust = _binop("+" if step == 1 else "-", twice, _int(1))
        advance = _binop("+=" if step == 1 else "-=", _ident(square), adjust)
    else:
        decls.append(_declare(delta, word, (2 * step * start + 1) & mask))
        advance = _binop(",", _binop("+=", _ident(square), _ident(delta)),
                         _binop("+=", _ident(delta), _int(2)))
    # Keep the counter update visible to range analysis. A continue
    # skips the end of the body, so use the update clause in that case.
    if any(isinstance(n, ast.ContinueStmt) for n in _nodes(loop.body)):
        loop.update = _binop(",", advance, loop.update)
    else:
        loop.body = ast.CompoundStmt(items=[loop.body, ast.ExpressionStmt(expr=advance)])
    for node, field in sites:
        value = ast.Cast(target_type=var.type, expr=_ident(square))
        if isinstance(node, list):
            node[field] = value
        else:
            setattr(node, field, value)
    fn.stats["squares"] = serial
    return decls
