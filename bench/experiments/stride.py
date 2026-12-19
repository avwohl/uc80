"""Experimental strength reduction of a loop-invariant stride times a counter.

Installed in the isolated study compiler only. Keep an integer offset so
a zero step, a wrapping product and an empty loop need no pointer special case.
"""
import copy

from uc_core import ast, ast_legacy as lt
from uc_core.ast_optimizer import _binop
from uc_core.volatility import children

from uc_core.ast_ops import _ident, _int, _tok
from .byte_loops import _binary, _identifier, _integer, _op


def walk(node):
    if node is not None:
        yield node
        for child in children(node):
            yield from walk(child)


def reduce_index(fn, loop):
    if not isinstance(loop, ast.ForStmt) or _op(loop.update) != "++":
        return
    index = _identifier(getattr(loop.update, "operand", None))
    var = fn.vars.get(index)
    if not (var and var.auto and isinstance(var.type, lt.BasicType)
            and var.type.name in ("int", "short") and index not in fn.addr_taken
            and index not in fn.vol_names):
        return
    init = getattr(loop.init, "expr", loop.init)
    if isinstance(init, ast.Declaration):
        from .codegen import iter_var_decls
        decl = list(iter_var_decls(init))
        if len(decl) != 1 or decl[0][0] != index or _integer(decl[0][2]) != 0:
            return
    elif not (_binary(init, "=") and _identifier(init.left) == index and _integer(init.right) == 0):
        return
    nodes = [*walk(loop.body), *walk(loop.condition)]
    if any(isinstance(n, (ast.ForStmt, ast.WhileStmt, ast.DoWhileStmt)) for n in nodes):
        return
    for n in nodes:
        if isinstance(n, ast.BinaryOp) and _op(n) in (
                "=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", ">>=", "<<="):
            if _identifier(n.left) == index:
                return
        if _op(n) in ("++", "--") and _identifier(n.operand) == index:
            return
    group, step, sites = None, None, []
    for n in nodes:
        if not isinstance(n, ast.Index) or not _binary(n.index, "*"):
            continue
        a, b = n.index.left, n.index.right
        if _identifier(a) != index:
            a, b = b, a
        if _identifier(a) != index:
            continue
        num, symbol = _integer(b), _identifier(b)
        if num is not None:
            if not 3 <= num <= 32767:
                continue
        elif not (symbol and fn.leaf_ok(symbol) and fn.g._type_size(fn.vars[symbol].type) == 2):
            continue
        key = num, symbol
        if group is None:
            group, step = key, b
        if group == key:
            sites.append(n)
    if not sites:
        return
    fn.stats["n"] += 1
    name = f"__stride{fn.stats['n']}"
    if name in fn.vars or name in fn.declared:
        return
    from . import codegen as cg
    spec = ast.TypeofUnqualExpr(operand=_int(0))
    spec._resolved = cg._from_legacy(lt.BasicType(name="int", is_signed=False))
    decl = ast.Declaration(decl_specs=[spec], declarators=[ast.InitDeclaratorWithInit(
        declarator=ast.Declarator(name=_tok(name)), init=_int(0))])
    for node in sites:
        node.index = _ident(name)
    loop.update = _binop(",", _binop("+=", _ident(name), copy.deepcopy(step)), loop.update)
    return [decl]
