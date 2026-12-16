"""Lower a counted forward byte assignment to Z80 block operations."""

from uc_core import ast, ast_legacy as lt
from .byte_loops import (_binary, _body, _byte, _expression, _identifier, _integer,
                         _load_pair, _local, _offsets_fit, _op, _postfix, _store_pair)


def _cursor(expr):
    if isinstance(expr, ast.UnaryOp) and _op(expr) == "*":
        return _postfix(expr.operand, "++")


def _counter(stmt):
    """A signed pre-test counts down through zero. A post-test ends at zero."""
    test = stmt.condition
    if isinstance(stmt, ast.WhileStmt):
        if _binary(test, ">=") and _integer(test.right) == 0:
            test, zero = test.left, test.right
        elif _binary(test, "<=") and _integer(test.left) == 0:
            test, zero = test.right, test.left
        else:
            return None
        # --n >= 0u does an unsigned comparison and cannot be shortened.
        if set(zero.value.text.lower()) & {"w", "u"}:
            return None
    elif _binary(test, "!=") and _integer(test.right) == 0:
        test = test.left
    if isinstance(test, ast.UnaryOp) and _op(test) == "--":
        return _identifier(test.operand)


def try_emit(gen, stmt):
    if not gen.byte_transfer or not gen.enable_blockops or gen.type_config.int_size != 2:
        return False
    count = _counter(stmt)
    body = _body(stmt.body)
    if not count or len(body) != 1:
        return False
    store = _expression(body[0])
    if not _binary(store, "="):
        return False
    dest, source = _cursor(store.left), _cursor(store.right)
    if not dest or not (source or gen.enable_fill_idiom):
        return False
    names = [count, dest]
    constant = None
    if source:
        names.append(source)
    elif _identifier(store.right):
        names.append(_identifier(store.right))
    else:
        constant = gen._const_int_operand(store.right)
        if constant is None:
            return False
    if len(set(names)) != len(names) or set(names) & gen._byte_loop_address_taken:
        return False
    syms = [_local(gen, name) for name in names]
    if not all(syms) or not _offsets_fit(*syms):
        return False
    length, dst = syms[:2]
    counter = length.sym_type
    pretest = isinstance(stmt, ast.WhileStmt)
    if (not isinstance(counter, lt.BasicType) or counter.name not in ("short", "int")
            or gen._type_size(counter) != 2 or counter.is_const
            or (pretest and not gen._is_signed_type(counter))):
        return False
    for sym in syms[1:3 if source else 2]:
        t = sym.sym_type
        if (not isinstance(t, lt.PointerType) or gen._type_size(t) != 2 or t.is_const
                or not isinstance(t.base_type, lt.BasicType) or t.base_type.name != "char"
                or gen._is_volatile_type(t.base_type)):
            return False
    if dst.sym_type.base_type.is_const:
        return False
    if source:
        if gen._is_signed_type(dst.sym_type.base_type) != gen._is_signed_type(syms[2].sym_type.base_type):
            return False
    elif constant is None:
        value = syms[2].sym_type
        if not isinstance(value, lt.BasicType) or value.name not in ("int", "short", "char"):
            return False

    emit, mark = gen.ctx.emit_instr, gen.ctx.emit_label
    done = gen.ctx.new_label("BYTEDONE")
    _load_pair(emit, "BC", length)
    if pretest:
        # Preserve the first decrement even on the zero-trip path.
        emit("dec", "BC")
        emit("bit", "7,B")
        emit("jr", f"NZ,{done}")
        emit("inc", "BC")
    if source:
        # LDIR reads and writes in ascending order, even for overlapping ranges.
        _load_pair(emit, "HL", syms[2])
        _load_pair(emit, "DE", dst)
        emit("ldir")
        _store_pair(emit, "HL", syms[2])
    else:
        # Seed the first byte and propagate it forwards. BC=0 would repeat
        # 65536 times, so a single-byte fill must skip LDIR.
        single = gen.ctx.new_label("FILLONE")
        _load_pair(emit, "HL", dst)
        if constant is not None:
            emit("ld", f"(HL),{constant & 255}")
        else:
            emit("ld", f"A,{_byte(syms[2])}")
            emit("ld", "(HL),A")
        emit("ld", "D,H")
        emit("ld", "E,L")
        emit("inc", "DE")
        emit("dec", "BC")
        emit("ld", "A,B")
        emit("or", "C")
        emit("jr", f"Z,{single}")
        emit("ldir")
        mark(single)
    _store_pair(emit, "DE", dst)
    if pretest:
        emit("dec", "BC")
    mark(done)
    _store_pair(emit, "BC", length)
    return True
