"""Register allocation for byte searches with an early exit on equality.

HL walks the input, E holds the target byte and BC the remaining count.
Only the iterator and count are modified. Materialize them on both exits
before generating the original return expression or falling through.
"""
from uc_core import ast, ast_legacy as lt
from uc_core.volatility import children

from .byte_loops import (_binary, _body, _byte, _identifier, _integer, _load_pair,
                         _local, _offsets_fit, _op, _postfix, _store_pair)


def has_atomic(unit):
    # Legacy symbol types lose the atomic qualifier. Inspect declarations
    # before lowering, including typedefs that can hide it from a loop.
    pending = [unit]
    while pending:
        node = pending.pop()
        if isinstance(node, ast.TypeQualifier) and node.kw.text == "_Atomic":
            return True
        pending.extend(children(node))
    return False


def _read(expr):
    if isinstance(expr, ast.UnaryOp) and _op(expr) == "*":
        return expr.operand


def _match(gen, stmt):
    items = _body(stmt.body)
    if len(items) != 1 or not isinstance(items[0], ast.IfStmt) or getattr(items[0], "else_branch", None):
        return
    arm = _body(items[0].then_branch)
    if len(arm) != 1 or not isinstance(arm[0], (ast.ReturnStmt, ast.ReturnStmtValue, ast.BreakStmt)):
        return
    eq = items[0].condition
    if not _binary(eq, "=="):
        return
    value, target = eq.left, eq.right
    if _identifier(value):
        value, target = target, value
    test = stmt.condition
    count = None
    reverse = isinstance(value, ast.Index)
    if isinstance(stmt, ast.DoWhileStmt):
        ptr = _postfix(_read(test), "++")
        if _identifier(_read(value)) != ptr:
            return
    elif not isinstance(stmt, ast.WhileStmt):
        return
    else:
        count = _postfix(test, "--")
        if not count:
            if not (_binary(test, ">=") and _integer(test.right) == 0
                    and isinstance(test.left, ast.UnaryOp) and _op(test.left) == "--"
                    and not set(test.right.value.text.lower()) & {"u", "w"}):
                return
            count = _identifier(test.left.operand)
        if not count:
            return
        if reverse:
            if _identifier(value.index) != count:
                return
            ptr = _identifier(value.array)
        else:
            ptr = _postfix(_read(value), "++")

    names = [ptr, _identifier(target)] + ([count] if count else [])
    if len(set(names)) != len(names) or any(not n or n in gen._vol_names
            or n in gen._byte_loop_address_taken for n in names):
        return
    slots = [_local(gen, n) for n in names]
    if (any(not s or s.is_static or s.is_vla for s in slots)
            or not _offsets_fit(*slots)):
        return
    pointer, needle = slots[:2]
    t, u = pointer.sym_type, needle.sym_type
    if not (isinstance(t, lt.PointerType) and (reverse or not t.is_const)
            and isinstance(t.base_type, lt.BasicType) and t.base_type.name == "char"
            and not gen._is_volatile_type(t.base_type)
            and isinstance(u, lt.BasicType) and u.name in ("char", "int", "short")):
        return
    signed = gen._is_signed_type(t.base_type)
    if u.name == "char" and signed != gen._is_signed_type(u):
        return
    if not count:
        if u.name != "char":
            return
        return pointer, needle, None, False, arm[0]
    n = slots[2].sym_type
    if (not isinstance(n, lt.BasicType) or n.name not in ("int", "short") or n.is_const
            or (not _postfix(test, "--") and not gen._is_signed_type(n))):
        return
    return pointer, needle, slots[2], reverse, arm[0]


def try_emit(gen, stmt):
    if (not gen.scan_loops or gen._byte_loop_address_taken is None or gen._has_vla
            or gen.isr_safe or gen._optnone_now or gen.type_config.int_size != 2):
        return False
    match = _match(gen, stmt)
    if not match:
        return False
    pointer, needle, count, reverse, action = match
    op, label, fresh = gen.ctx.emit_instr, gen.ctx.emit_label, gen.ctx.new_label
    hit, miss, done = fresh("SCANHIT"), fresh("SCANMISS"), fresh("SCANEND")
    _load_pair(op, "HL", pointer)
    narrow = gen._type_size(needle.sym_type) == 1
    if narrow:
        op("ld", f"A,{_byte(needle)}")
        op("ld", "E,A")
    else:
        _load_pair(op, "DE", needle)
    if count:
        _load_pair(op, "BC", count)
        # CPIR and CPDR interpret BC=0 as 65536. Also guard signed --n>=0.
        op("ld", "A,B")
        op("or", "C")
        op("jr", "Z," + miss)
        if not _postfix(stmt.condition, "--"):
            op("bit", "7,B")
            op("jr", "NZ," + miss)
        if not narrow:
            # Check the full promoted value once. A truncated comparison
            # alone would match 256 with 0 or a signed -1 with 255.
            ready = fresh("SCANBYTE")
            if gen._is_signed_type(pointer.sym_type.base_type):
                op("ld", "A,E")
                op("rlca")
                op("sbc", "A,A")
            else:
                op("xor", "A")
            op("cp", "D")
            op("jr", "Z," + ready)
            if not reverse:
                op("add", "HL,BC")
            op("ld", "BC,0")
            op("jr", miss)
            label(ready)
        if reverse:
            op("add", "HL,BC")
            op("dec", "HL")
        op("ld", "A,E")
        op("cpdr" if reverse else "cpir")
        op("jr", "Z," + hit)
        label(miss)
        op("dec", "BC")
    else:
        # In a do/while scan the comparison precedes the terminator test.
        # A zero needle therefore matches the terminator, without advancing.
        top = fresh("SCAN")
        label(top)
        op("ld", "A,(HL)")
        op("cp", "E")
        op("jr", "Z," + hit)
        op("inc", "HL")
        op("or", "A")
        op("jr", "NZ," + top)

    def write_back():
        if not reverse:
            _store_pair(op, "HL", pointer)
        if count:
            _store_pair(op, "BC", count)

    write_back()
    op("jp", done)
    label(hit)
    write_back()
    if not isinstance(action, ast.BreakStmt):
        gen.gen_statement(action)
    label(done)
    return True
