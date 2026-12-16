"""Price short literal output against the CP/M routines it can displace."""

from uc_core import ast
from uc_core._dcfast import fields, is_dataclass

# Code bytes assembled from lib/lc/lc_{puts_s,cputs}.mac. Both import
# __conout. We can always reuse it, so charge no new console module and
# take no credit for removing one. A literal may be pooled elsewhere.
_HELPER_BYTES = {"puts": 28, "cputs": 30}
_STRING_CALL = 3 + 1 + 3 + 1  # ld hl,label / push hl / call / pop de
_CHAR_CALL = 2 + 3            # ld e,n / call


def _text(call, decode):
    if len(call.args or ()) != 1:
        return None
    arg = call.args[0]
    parts = arg if isinstance(arg, list) else [arg]
    if not parts or not all(isinstance(p, ast.StringLiteral)
                            and getattr(p.value, "text", "").startswith('"') for p in parts):
        return None
    text = "".join(decode(p.value.text) for p in parts)
    if not text.isascii() or "\0" in text:
        return None
    return text + ("\n" if call.func.name.text == "puts" else "")


def plan(unit, decode, definitions, skip, name_of):
    """Only spend a routine's bytes once, and only if every use can go."""
    # MACRO-80 folds case. A user definition can also supply one of the
    # internal console entries even if the C spelling differs in case.
    definitions = {n.lower() for n in definitions if n}
    if definitions & {"putchar", "_putchar_v", "_conout", "_puts_s"}:
        return {}
    candidates = {name: [] for name in _HELPER_BYTES if name not in definitions}
    blocked = set()
    stack = [(item, False) for item in unit.items]
    while stack:
        node, excluded = stack.pop()
        if isinstance(node, (list, tuple)):
            stack.extend((x, excluded) for x in node)
            continue
        if not is_dataclass(node):
            continue
        if isinstance(node, ast.AsmDeclaration):
            return {}
        if isinstance(node, ast.FunctionDef):
            excluded = name_of(node) in skip
        if isinstance(node, ast.ExpressionStmt) and not excluded:
            call = node.expr
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Identifier):
                name = call.func.name.text
                if name in candidates:
                    text = _text(call, decode)
                    if text is not None:
                        candidates[name].append((id(call), text))
                        continue
        # Any other reference (dynamic argument, used result, escaped
        # address, excluded function) prevents credit for this helper.
        if isinstance(node, ast.Identifier) and node.name.text in candidates:
            blocked.add(node.name.text)
        stack.extend((getattr(node, f.name), excluded) for f in fields(node)
                     if f.name not in ("pos", "location"))

    result = {}
    for name, sites in candidates.items():
        # A profitable site can stand alone. Only charge growth against
        # a disappearing helper, even if some cheaper sites get inlined.
        extra = sum(max(0, len(text) * _CHAR_CALL - _STRING_CALL) for _, text in sites)
        remove = name not in blocked and extra < _HELPER_BYTES[name]
        for key, text in sites:
            if remove or len(text) * _CHAR_CALL < _STRING_CALL:
                result[key] = text
    return result


def emit(gen, call, text):
    """Recheck the actual binding in scope before replacing a call."""
    from .codegen import is_function_type
    name = call.func.name.text
    sym = gen.ctx.lookup(name)
    if (name in gen.ctx.locals or gen._optnone_now
            or (sym is not None and (not sym.is_global or sym.label_override
                                    or not is_function_type(sym.sym_type)))
            or (name == "puts" and not gen._puts_small_ok(call))):
        return False
    # Both use E and the same CR/LF state. Never introduce __putchar_v
    # just to print a literal. It costs a separate 40-byte library module.
    externs = gen.ctx.implicit_externs
    target = "__putchar_v" if "__putchar_v" in externs else "__conout"
    for ch in text:
        externs.add(target)
        gen.ctx.emit_instr("ld", f"E,{ord(ch)}")
        gen.ctx.emit_instr("call", target)
    return True
