"""Shared byte loop primitives and opt-in CRC stream and store lowering."""

from uc_core import ast, ast_legacy as lt
from uc_core._const import int_value
from uc_core.volatility import children
from .reglocals_gen import address_taken_names


def _op(node):
    op = getattr(node, "op", None)
    return getattr(op, "text", op)


def _identifier(node):
    return node.name.text if isinstance(node, ast.Identifier) else None


def _integer(node):
    return int_value(node) if isinstance(node, ast.IntLiteral) else None


def _binary(node, op):
    return isinstance(node, ast.BinaryOp) and _op(node) == op


def _body(node):
    return node.items if isinstance(node, ast.CompoundStmt) else [node]


def _expression(node):
    if isinstance(node, ast.ExpressionStmt):
        return node.expr
    return node


def _postfix(node, op):
    if isinstance(node, ast.PostfixOp) and _op(node) == op:
        return _identifier(node.operand)
    return None


def address_exposure(body):
    """Reject raw assembly and take note of objects a pointer may alias."""
    pending = [body]
    while pending:
        node = pending.pop()
        if isinstance(node, ast.AsmDeclaration):
            return None
        pending.extend(children(node))
    return address_taken_names(body)


def _local(gen, name):
    sym = gen.ctx.lookup(name)
    if (sym is None or sym.is_global or gen._is_volatile_type(sym.sym_type)
            or (not sym.uses_shared_storage and sym.offset == 0)):
        return None
    return sym


def _unsigned_width(gen, t):
    if (isinstance(t, lt.BasicType) and t.is_signed is False
            and t.name not in ("bool", "_Bool")):
        return gen._type_size(t)
    return 0


def _strip_cast(gen, expr, size):
    if isinstance(expr, ast.Cast):
        if _unsigned_width(gen, gen._resolve_typename(expr.target_type)) != size:
            return None
        return expr.expr
    return expr


def _round_counter(loop):
    """Return the counter of a loop that performs exactly eight updates."""
    if not isinstance(loop, ast.ForStmt):
        return None
    init = _expression(loop.init)
    if not _binary(init, "=") or _integer(init.right) != 0:
        return None
    index = _identifier(init.left)
    cond, update = loop.condition, loop.update
    if (not index or not isinstance(cond, ast.BinaryOp)
            or _identifier(cond.left) != index
            or (_op(cond), _integer(cond.right)) not in (("<", 8), ("!=", 8), ("<=", 7))
            or not isinstance(update, (ast.UnaryOp, ast.PostfixOp))
            or _op(update) != "++" or _identifier(update.operand) != index):
        return None
    return index


def _feedback_step(gen, stmt):
    """Recognize a one-bit shift, conditionally XORing constant feedback.

    The only inputs must be the old unsigned state and literals. Returning
    the complemented polynomial denotes right shifts, as in emit_tables.
    """
    update = _expression(stmt)
    compound = False
    if isinstance(stmt, ast.IfStmtElse):
        then, otherwise = _body(stmt.then_branch), _body(stmt.else_branch)
        if len(then) != 1 or len(otherwise) != 1:
            return None
        update, plain = _expression(then[0]), _expression(otherwise[0])
        if not _binary(update, "=") or not isinstance(plain, ast.BinaryOp):
            return None
        if _identifier(plain.left) != _identifier(update.left):
            return None
        test, feedback = stmt.condition, update.right
        if _op(plain) == "=":
            plain = plain.right
        elif _op(plain) in ("<<=", ">>="):
            compound = True
        else:
            return None
    elif _binary(update, "=") and isinstance(update.right, ast.TernaryOp):
        test = update.right.condition
        feedback, plain = update.right.true_expr, update.right.false_expr
    else:
        return None
    name = _identifier(update.left)
    sym = _local(gen, name) if name else None
    if sym is None or not _binary(test, "&"):
        return None
    width = _unsigned_width(gen, sym.sym_type)
    if width not in (1, 2, 4) or sym.sym_type.name not in ("char", "short", "int", "long"):
        return None
    if _identifier(test.left) == name:
        bit = _integer(test.right)
    elif _identifier(test.right) == name:
        bit = _integer(test.left)
    else:
        return None
    if bit not in (1, 1 << (8 * width - 1)):
        return None
    shift = ">>" if bit == 1 else "<<"
    feedback = _strip_cast(gen, feedback, width)
    if not _binary(feedback, "^"):
        return None
    rotate, taps = feedback.left, feedback.right
    if _integer(rotate) is not None:
        rotate, taps = taps, rotate
    poly = _integer(taps)
    if poly is None or not 0 <= poly < 1 << (8 * width):
        return None
    for expr, op in ((rotate, shift), (plain, shift + "=" if compound else shift)):
        expr = _strip_cast(gen, expr, width)
        if (not _binary(expr, op)
                or _identifier(expr.left) != name or _integer(expr.right) != 1):
            return None
    return sym, width, ~poly if bit == 1 else poly


def _match(gen, stmt):
    length = _postfix(stmt.condition, "--")
    body = _body(stmt.body)
    if not length or len(body) != 2:
        return None
    mix = _expression(body[0])
    if not _binary(mix, "^="):
        return None
    crc = _identifier(mix.left)
    crc_sym = _local(gen, crc)
    if crc_sym is None:
        return None
    width = _unsigned_width(gen, crc_sym.sym_type)
    if width not in (1, 2, 4):
        return None
    incoming = mix.right
    if width != 1:
        if (not _binary(incoming, "<<") or _integer(incoming.right) != 8 * (width - 1)
                or not isinstance(incoming.left, ast.Cast)):
            return None
        incoming = _strip_cast(gen, incoming.left, width)
    if not isinstance(incoming, ast.UnaryOp) or _op(incoming) != "*":
        return None
    pointer = _postfix(incoming.operand, "++")
    index = _round_counter(body[1])
    if not pointer or not index or len(_body(body[1].body)) != 1:
        return None
    step = _feedback_step(gen, _body(body[1].body)[0])
    if step is None or step[0] is not crc_sym or step[2] < 0:
        return None
    polynomial = step[2]
    names = {crc, pointer, length, index}
    if len(names) != 4:
        return None
    ptr_sym, len_sym, index_sym = (_local(gen, n) for n in (pointer, length, index))
    if any(sym is None for sym in (ptr_sym, len_sym, index_sym)):
        return None
    t = ptr_sym.sym_type
    if (not isinstance(t, lt.PointerType) or gen._type_size(t) != 2
            or _unsigned_width(gen, t.base_type) != 1
            or gen._is_volatile_type(t.base_type)
            or _unsigned_width(gen, len_sym.sym_type) != 2
            or _unsigned_width(gen, index_sym.sym_type) != 1):
        return None
    taken = gen._byte_loop_address_taken
    if taken is None and not gen.optimize_code_speed:
        taken = address_exposure(gen._byte_loop_body)
    if taken is None or names & taken:
        return None
    return width, polynomial, crc_sym, ptr_sym, len_sym, index_sym


def _byte(sym, offset=0):
    if sym.uses_shared_storage:
        return f"(??AUTO+{sym.shared_offset + offset})"
    return f"(IX{sym.offset + offset:+d})"


def _load_pair(emit, pair, sym):
    if sym.uses_shared_storage:
        emit("ld", f"{pair},{_byte(sym)}")
    else:
        emit("ld", f"{pair[1]},{_byte(sym)}")
        emit("ld", f"{pair[0]},{_byte(sym, 1)}")


def _store_pair(emit, pair, sym):
    if sym.uses_shared_storage:
        emit("ld", f"{_byte(sym)},{pair}")
    else:
        emit("ld", f"{_byte(sym)},{pair[1]}")
        emit("ld", f"{_byte(sym, 1)},{pair[0]}")


def _finish_length(emit, length):
    emit("ld", "A,255")
    emit("ld", f"{_byte(length)},A")
    emit("ld", f"{_byte(length, 1)},A")


def _offsets_fit(*syms):
    return all(sym.uses_shared_storage or -128 <= sym.offset <= 124
               for sym in syms)


def _following_return(gen, stmt):
    if gen._byte_loop_body is None:
        return None
    tail = gen._byte_loop_body.items[-2:]
    if len(tail) == 2 and tail[0] is stmt and isinstance(tail[1], (ast.ReturnStmt, ast.ReturnStmtValue)):
        return tail[1]
    return None


def _next_loop_resets_index(gen, stmt, index):
    if gen._byte_loop_body is None:
        return False
    for current, following in zip(gen._byte_loop_body.items, gen._byte_loop_body.items[1:]):
        if current is stmt and isinstance(following, ast.ForStmt):
            init = _expression(following.init)
            return (_binary(init, "=") and _identifier(init.left) == index
                    and gen._const_int_operand(init.right) is not None)
    return False


def _invariant_bound(gen, expr, index):
    """A fill bound may only read unaliased, nonvolatile local integers."""
    if isinstance(expr, ast.IntLiteral):
        return True
    name = _identifier(expr)
    if name is not None:
        sym = _local(gen, name)
        return (sym is not None and name != index
                and name not in gen._byte_loop_address_taken
                and _offsets_fit(sym) and _unsigned_width(gen, sym.sym_type) == 2)
    return (isinstance(expr, ast.BinaryOp) and _op(expr) in ("+", "-", "*", "/", "%", "<<", ">>", "&", "|", "^")
            and _invariant_bound(gen, expr.left, index)
            and _invariant_bound(gen, expr.right, index))


def try_emit_store(gen, stmt):
    """Lower an indexed byte store with a local bound and invariant step."""
    init = _expression(stmt.init)
    cond = stmt.condition
    if not _binary(init, "=") or not _binary(cond, "<"):
        return False
    index = _identifier(init.left)
    if not index or _identifier(cond.left) != index:
        return False
    i = _local(gen, index)
    if (i is None or not _offsets_fit(i) or _unsigned_width(gen, i.sym_type) != 2
            or index in gen._byte_loop_address_taken):
        return False
    body = _body(stmt.body)
    if len(body) != 1:
        return False
    store = _expression(body[0])
    if (not _binary(store, "=") or not isinstance(store.left, ast.Index)
            or _identifier(store.left.index) != index):
        return False
    array = gen.ctx.lookup(_identifier(store.left.array))
    value = gen._const_int_operand(store.right)
    if (array is None or not array.is_global or not isinstance(array.sym_type, lt.ArrayType)
            or value is None):
        return False
    element = array.sym_type.base_type
    if (not isinstance(element, lt.BasicType) or element.name != "char"
            or gen._is_volatile_type(element)):
        return False

    upd = stmt.update
    step = None
    unit_step = (isinstance(upd, (ast.UnaryOp, ast.PostfixOp))
                 and _op(upd) == "++" and _identifier(upd.operand) == index)
    if not unit_step:
        if not gen.optimize_code_speed or not _binary(upd, "+=") or _identifier(upd.left) != index:
            return False
        name = _identifier(upd.right)
        if not name or name == index or name in gen._byte_loop_address_taken:
            return False
        step = _local(gen, name)
        if (step is None or not _offsets_fit(step)
                or _unsigned_width(gen, step.sym_type) != 2):
            return False
    elif (not gen.enable_fill_idiom or not gen.enable_blockops
          or gen._const_int_operand(init.right) != 0):
        return False
    if not _invariant_bound(gen, cond.right, index):
        return False
    n = _local(gen, _identifier(cond.right))
    if n is None and (not unit_step or _unsigned_width(gen, gen._get_expr_type(cond.right)) != 2):
        return False

    emit, mark = gen.ctx.emit_instr, gen.ctx.emit_label
    done = gen.ctx.new_label("STORE_DONE")
    base = array.label()
    if unit_step:
        if n is None:
            gen.gen_expr(cond.right)
            emit("ld", "B,H")
            emit("ld", "C,L")
        else:
            _load_pair(emit, "BC", n)
        if gen.optimize_code_size:
            if not _next_loop_resets_index(gen, stmt, index):
                _store_pair(emit, "BC", i)
            loop = gen.ctx.new_label("STORE_BYTE")
            emit("ld", f"HL,{base}")
            emit("jr", done)
            mark(loop)
            emit("ld", f"(HL),{value & 255}")
            emit("inc", "HL")
            emit("dec", "BC")
            mark(done)
            emit("ld", "A,B")
            emit("or", "C")
            emit("jr", f"NZ,{loop}")
            return True
        _store_pair(emit, "BC", i)
        emit("ld", "A,B")
        emit("or", "C")
        emit("jr", f"Z,{done}")
        emit("ld", f"HL,{base}")
        emit("ld", f"(HL),{value & 255}")
        emit("dec", "BC")
        emit("ld", "A,B")
        emit("or", "C")
        emit("jr", f"Z,{done}")
        emit("ld", f"DE,{base}+1")
        emit("ldir")
        mark(done)
        return True
    gen.gen_expr_discard(init)
    _load_pair(emit, "HL", i)
    _load_pair(emit, "DE", step)
    emit("ld", f"BC,{base}")
    test = gen.ctx.new_label("STORE_TEST")
    body = gen.ctx.new_label("STORE_BODY")
    mark(test)
    if n.uses_shared_storage:
        emit("ld", f"A,{_byte(n, 1)}")
        emit("cp", "H")
        emit("jr", f"C,{done}")
        emit("jr", f"NZ,{body}")
        emit("ld", f"A,{_byte(n)}")
        emit("cp", "L")
        emit("jr", f"C,{done}")
        emit("jr", f"Z,{done}")
    else:
        emit("ld", "A,H")
        emit("cp", _byte(n, 1))
        emit("jr", f"C,{body}")
        emit("jr", f"NZ,{done}")
        emit("ld", "A,L")
        emit("cp", _byte(n))
        emit("jr", f"NC,{done}")
    mark(body)
    emit("push", "HL")
    emit("add", "HL,BC")
    emit("ld", f"(HL),{value & 255}")
    emit("pop", "HL")
    emit("add", "HL,DE")
    emit("jr", test)
    mark(done)
    _store_pair(emit, "HL", i)
    return True


def emit_tables(gen):
    """Store byte columns on consecutive pages, sharing identical tables."""
    for (width, poly), label in gen._crc_tables.items():
        gen._emit_aligned_label(label, 256)
        top = 1 << (width * 8 - 1)
        mask = (top << 1) - 1
        table = []
        for value in range(256):
            if poly < 0:
                # Complemented keys designate reflected (low-bit-first) tables.
                state = value
                for _ in range(8):
                    state = (state >> 1) ^ (~poly if state & 1 else 0)
            else:
                state = value << (8 * (width - 1))
                for _ in range(8):
                    state = ((state << 1) ^ (poly if state & top else 0)) & mask
            table.append(state)
        for i in range(width):
            column = [(word >> (8 * i)) & 255 for word in table]
            for start in range(0, 256, 16):
                gen.ctx.emit_instr("db", ",".join(map(str, column[start:start + 16])))


def _crc_table(gen, width, poly):
    key = width, poly
    if key not in gen._crc_tables:
        gen._crc_tables[key] = gen.ctx.new_label("CRCREF" if poly < 0 else "CRCTAB")
    return gen._crc_tables[key]


def _lookup(emit, table, state, width, reflected):
    """L indexes one page per result byte. Read old bytes before overwriting."""
    for i in (range(width) if reflected else reversed(range(width))):
        emit("ld", f"H,HIGH({table}+{256 * i})")
        src = i + 1 if reflected else i - 1
        if 0 <= src < width:
            emit("ld", f"A,{_byte(state, src)}")
            emit("xor", "(HL)")
        else:
            emit("ld", "A,(HL)")
        emit("ld", f"{_byte(state, i)},A")


def _emit_rounds(gen, step):
    state, width, poly = step
    if state.name in gen._byte_loop_address_taken or not _offsets_fit(state):
        return False
    table = _crc_table(gen, width, poly)
    emit = gen.ctx.emit_instr
    emit("ld", f"A,{_byte(state, 0 if poly < 0 else width - 1)}")
    emit("ld", "L,A")
    _lookup(emit, table, state, width, poly < 0)
    return True


def _emit_table_crc(gen, width, poly, crc, ptr, length, index):
    table = _crc_table(gen, width, poly)
    emit = gen.ctx.emit_instr
    mark = gen.ctx.emit_label
    loop = gen.ctx.new_label("CRCLOOP")
    done = gen.ctx.new_label("CRCDONE")

    _load_pair(emit, "BC", length)
    emit("ld", "A,B")
    emit("or", "C")
    emit("jp", f"Z,{done}")
    _load_pair(emit, "HL", ptr)
    if width == 1:
        emit("ld", f"D,HIGH({table})")
        emit("ld", f"A,{_byte(crc)}")
    mark(loop)
    if width > 1:
        emit("ld", f"A,{_byte(crc, width - 1)}")
    emit("xor", "(HL)")
    emit("inc", "HL")
    emit("ld", "E,A")
    if width == 1:
        emit("ld", "A,(DE)")
        emit("ld", "E,A")
    else:
        # The input pointer moves into DE. Keep the table index in L so
        # changing H alone selects a byte of the table entry.
        emit("ex", "DE,HL")
        _lookup(emit, table, crc, width, False)
        emit("ex", "DE,HL")
    emit("dec", "BC")
    emit("ld", "A,B")
    emit("or", "C")
    if width == 1:
        emit("ld", "A,E")
    emit("jr", f"NZ,{loop}")
    if width == 1:
        emit("ld", f"{_byte(crc)},A")
    _store_pair(emit, "HL", ptr)
    emit("ld", "A,8")
    emit("ld", f"{_byte(index)},A")
    mark(done)
    _finish_length(emit, length)


def _emit_compact_crc(gen, width, poly, crc, ptr, length, index, live):
    """Run eight carry-driven shifts for each byte, without a lookup table."""
    emit, mark = gen.ctx.emit_instr, gen.ctx.emit_label
    loop = gen.ctx.new_label("CRC_BYTE")
    bit = gen.ctx.new_label("CRC_BIT")
    next_bit = gen.ctx.new_label("CRC_NEXT")
    done = gen.ctx.new_label("CRC_END")
    parts = [(i, poly >> (i * 8) & 255) for i in range(width)]
    locations = ("A",) if width == 1 else ("E", "D") if width == 2 else tuple(
        _byte(crc, i) for i in range(width))
    indirect = width == 4 and crc.uses_shared_storage

    _load_pair(emit, "BC", length)
    _load_pair(emit, "HL", ptr)
    if width == 2:
        _load_pair(emit, "DE", crc)
    emit("ld", "A,B")
    emit("or", "C")
    if width == 1:
        emit("ld", f"A,{_byte(crc)}")
    emit("jr", f"Z,{done}")
    mark(loop)
    if width == 2:
        emit("ld", "A,D")
    elif width == 4:
        emit("ld", f"A,{_byte(crc, 3)}")
    emit("xor", "(HL)")
    emit("inc", "HL")
    if width == 2:
        emit("ld", "D,A")
        emit("push", "BC")
        emit("ld", "B,8")
    elif width == 4:
        emit("ld", f"{_byte(crc, 3)},A")
        if indirect:
            emit("push", "BC")
            emit("ex", "DE,HL")
            emit("ld", "B,8")
        else:
            emit("ld", "D,8")
    else:
        emit("ld", "D,8")
    mark(bit)
    if width == 1:
        emit("add", "A,A")
    elif width == 2:
        emit("sla", "E")
        emit("rl", "D")
    elif indirect:
        emit("ld", f"HL,??AUTO+{crc.shared_offset}")
        emit("sla", "(HL)")
        for _ in range(3):
            emit("inc", "HL")
            emit("rl", "(HL)")
    else:
        for i, _ in parts:
            emit("ld", f"A,{_byte(crc, i)}")
            if i == 0:
                emit("add", "A,A")
            else:
                emit("rla")
            emit("ld", f"{_byte(crc, i)},A")
    if poly:
        emit("jr", f"NC,{next_bit}")
        if indirect:
            for i, mask in reversed(parts):
                if mask:
                    emit("ld", "A,(HL)")
                    emit("xor", str(mask))
                    emit("ld", "(HL),A")
                if i:
                    emit("dec", "HL")
        else:
            for i, mask in parts:
                if not mask:
                    continue
                location = locations[i]
                if location != "A":
                    emit("ld", f"A,{location}")
                emit("xor", str(mask))
                if location != "A":
                    emit("ld", f"{location},A")
        mark(next_bit)
    if width == 2 or indirect:
        emit("djnz", bit)
        if indirect:
            emit("ex", "DE,HL")
        emit("pop", "BC")
    else:
        emit("dec", "D")
        emit("jr", f"NZ,{bit}")
        if width == 1:
            emit("ld", "E,A")
    emit("dec", "BC")
    emit("ld", "A,B")
    emit("or", "C")
    if width == 1:
        emit("ld", "A,E")
    emit("jr", f"NZ,{loop}")
    if ptr.name in live:
        _store_pair(emit, "HL", ptr)
    if index.name in live:
        if width == 1:
            emit("ld", "E,A")
        emit("ld", "A,8")
        emit("ld", f"{_byte(index)},A")
        if width == 1:
            emit("ld", "A,E")
    mark(done)
    if gen._byte_loop_return is not None:
        if width == 2:
            emit("ex", "DE,HL")
        elif not gen._ret_in_a():
            if gen._ret_noext():
                emit("ld", "L,A")
            else:
                gen._emit_a_to_hl(False)
    elif width == 1:
        emit("ld", f"{_byte(crc)},A")
    elif width == 2:
        _store_pair(emit, "DE", crc)
    if length.name in live:
        _finish_length(emit, length)


def try_emit_crc(gen, stmt):
    match = _match(gen, stmt)
    if match is None or not _offsets_fit(*match[2:]):
        return False
    if gen.optimize_code_speed:
        _emit_table_crc(gen, *match)
    else:
        ret = _following_return(gen, stmt)
        if ret is not None:
            pending = [ret]
            live = set()
            while pending:
                node = pending.pop()
                if isinstance(node, ast.Identifier):
                    live.add(node.name.text)
                pending.extend(children(node))
            width, _, crc, *_ = match
            result_type = gen._expand_typedefs_deep(gen._resolve_typename(gen.ctx.current_return_type))
            if (width < 4 and isinstance(ret, ast.ReturnStmtValue)
                    and _identifier(ret.value) == crc.name
                    and _unsigned_width(gen, result_type) == width):
                gen._byte_loop_return = ret
        else:
            live = {sym.name for sym in match[2:]}
        _emit_compact_crc(gen, *match, live)
    return True
