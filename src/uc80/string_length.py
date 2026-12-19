"""Reuse the length of a string in a loop with an unchanged input."""

from collections import Counter

from uc_core import ast, ast_legacy as lt

from .byte_loops import _binary, _expression, _identifier, _integer, _op
from .deadstore import _walk
from .licm import _ASSIGN


def length_arg(node):
    if (isinstance(node, ast.Call) and _identifier(node.func) == "strlen"
            and len(node.args or []) == 1):
        return _identifier(node.args[0])


def bound(fn, loop):
    """Return the parameter name if the first test must read its length."""
    from .codegen import function_param_names, iter_var_decls

    if not isinstance(loop, (ast.ForStmt, ast.WhileStmt)):
        return
    condition = loop.condition
    while _binary(condition, "&&"):
        condition = condition.left
    if not isinstance(condition, ast.BinaryOp) or _op(condition) not in ("<", ">", "!=", "<=", ">="):
        return
    call, count = condition.right, condition.left
    if length_arg(call) is None:
        call, count = count, call
    name, index = length_arg(call), _identifier(count)
    if not name or not index or index == name or name not in function_param_names(fn.func):
        return
    gen = fn.g
    if (name in fn.declared
            or any(k in fn.addr_taken or k in fn.vol_names for k in (name, index))):
        return
    text, counter = fn.vars.get(name), fn.vars.get(index)
    if (not text or not text.auto or not isinstance(text.type, lt.PointerType)
            or not isinstance(text.type.base_type, lt.BasicType)
            or text.type.base_type.name != "char" or gen._is_volatile_type(text.type.base_type)
            or not counter or not counter.auto or not fn.int_type(counter.type)):
        return
    if isinstance(loop, ast.ForStmt) and loop.init is not None:
        init = _expression(loop.init)
        if isinstance(init, ast.Declaration):
            variables = list(iter_var_decls(init))
            if len(variables) != 1 or variables[0][0] != index or _integer(variables[0][2]) is None:
                return
        elif not (_binary(init, "=") and _identifier(init.left) == index
                  and _integer(init.right) is not None):
            return
    # The input pointer must keep its original value. Check the whole
    # function because an assignment before the loop can create an alias.
    names = Counter(function_param_names(fn.func))
    writes = set()
    allocated = {}
    for node in _walk(fn.func.body):
        if isinstance(node, (ast.EnumDef, ast.EnumAnon, ast.GenericSelection, ast.AsmStmt)):
            return
        if isinstance(node, ast.Declarator) and node.name is not None:
            names[node.name.text] += 1
        if isinstance(node, ast.Declaration):
            for key, _, value, _ in iter_var_decls(node):
                if isinstance(value, ast.Call) and _identifier(value.func) in ("malloc", "calloc"):
                    allocated[key] = _identifier(value.func)
        writes.add(_identifier(store(node)))
    if name in writes or names[name] != 1 or names[index] != 1:
        return

    def library(symbol):
        # A local pointer or a C definition can change the effects of a call.
        return (symbol and not names[symbol] and symbol not in gen._defined_function_names
                and isinstance(getattr(gen.ctx.globals.get(symbol), "sym_type", None), lt.FunctionType))

    def separate(key):
        # A new array or allocation in this call cannot contain the input.
        obj = fn.vars.get(key)
        if not obj or not obj.auto or key in fn.declared or names[key] != 1:
            return False
        if isinstance(obj.type, lt.ArrayType):
            return True
        return (isinstance(obj.type, lt.PointerType) and key not in fn.addr_taken
                and key not in writes and library(allocated.get(key)))

    if not library("strlen"):
        return
    for node in _walk(loop):
        if isinstance(node, (ast.Call, ast.CallNoArgs)):
            callee = _identifier(node.func)
            if not library(callee):
                return
            if callee in ("strcpy", "strncpy", "strcat", "strncat", "memcpy", "memmove", "memset"):
                if not node.args or not separate(_identifier(node.args[0])):
                    return
            elif callee not in ("strlen", "strchr", "strrchr", "strcmp", "strncmp",
                                "isdigit", "isalpha", "isalnum", "tolower", "toupper"):
                return
        dest = store(node)
        if dest is None:
            continue
        if isinstance(dest, ast.Index):
            if not separate(_identifier(dest.array)):
                return
        else:
            local = _identifier(dest)
            obj = fn.vars.get(local)
            if (not obj or not obj.auto or local in fn.addr_taken or local == name
                    or (local in fn.declared and local != index)):
                return
    return name


def store(node):
    if isinstance(node, ast.BinaryOp) and _op(node) in _ASSIGN:
        return node.left
    if isinstance(node, (ast.UnaryOp, ast.PostfixOp)) and _op(node) in ("++", "--"):
        return node.operand
