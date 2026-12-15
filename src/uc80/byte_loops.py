"""Lower byte CRC, indexed store and forward-copy loops to Z80 code."""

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


def _round(gen, loop, crc, size):
    if not isinstance(loop, ast.ForStmt):
        return None
    init = _expression(loop.init)
    if not _binary(init, "=") or _integer(init.right) != 0:
        return None
    index = _identifier(init.left)
    cond = loop.condition
    update = loop.update
    advance = (_identifier(update.operand)
               if isinstance(update, (ast.UnaryOp, ast.PostfixOp))
               and _op(update) == "++" else None)
    if (not index or not _binary(cond, "<") or _identifier(cond.left) != index
            or _integer(cond.right) != 8 or advance != index):
        return None
    body = _body(loop.body)
    if len(body) != 1 or not isinstance(body[0], ast.IfStmtElse):
        return None
    branch = body[0]
    cond = branch.condition
    if (not _binary(cond, "&") or _identifier(cond.left) != crc
            or _integer(cond.right) != 1 << (8 * size - 1)):
        return None
    then, otherwise = _body(branch.then_branch), _body(branch.else_branch)
    if len(then) != 1 or len(otherwise) != 1:
        return None
    update, shift = _expression(then[0]), _expression(otherwise[0])
    if (not _binary(update, "=") or _identifier(update.left) != crc
            or not _binary(update.right, "^") or not _binary(shift, "<<=")
            or _identifier(shift.left) != crc or _integer(shift.right) != 1):
        return None
    rotate = _strip_cast(gen, update.right.left, size)
    polynomial = _integer(update.right.right)
    if (not _binary(rotate, "<<") or _identifier(rotate.left) != crc
            or _integer(rotate.right) != 1 or polynomial is None
            or not 0 <= polynomial < 1 << (8 * size)):
        return None
    return index, polynomial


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
    step = _round(gen, body[1], crc, width)
    if not pointer or step is None:
        return None
    index, polynomial = step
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


def try_skip_equal_prefix(gen, stmt):
    """Skip the initial matching bytes of a counted verification loop.

    The normal loop handles the first mismatch and all later iterations.
    This preserves arbitrary error handling, including changes of the bound.
    """
    init, cond, step = _expression(stmt.init), stmt.condition, stmt.update
    items = _body(stmt.body)
    if (len(items) != 2 or not isinstance(items[0], ast.IfStmt) or getattr(items[0], "else_branch", None)
            or not _binary(init, "=") or _integer(init.right) != 0
            or not _binary(cond, "<") or not _binary(items[0].condition, "!=")):
        return False
    idx, bound = _identifier(init.left), _identifier(cond.right)
    check = items[0].condition
    read, expected = check.left, check.right
    if isinstance(read, ast.Identifier):
        read, expected = expected, read
    if (not idx or _identifier(cond.left) != idx or not isinstance(step, (ast.UnaryOp, ast.PostfixOp))
            or _op(step) != "++" or _identifier(step.operand) != idx
            or not isinstance(read, ast.UnaryOp) or _op(read) != "*"):
        return False
    ptr = _identifier(read.operand)
    value = _identifier(expected)
    names = idx, bound, ptr, value
    if (None in names or len(set(names)) != 4 or set(names) & gen._byte_loop_address_taken
            or _postfix(_expression(items[1]), "++") != ptr):
        return False
    syms = [_local(gen, name) for name in names]
    if None in syms or not _offsets_fit(*syms):
        return False
    counter, length, pointer, byte = syms
    t = pointer.sym_type
    if (not isinstance(t, lt.PointerType) or gen._type_size(t) != 2
            or gen._is_volatile_type(t.base_type)
            or _unsigned_width(gen, t.base_type) != 1
            or _unsigned_width(gen, byte.sym_type) != 1
            or _unsigned_width(gen, length.sym_type) != 2
            or _unsigned_width(gen, counter.sym_type) != 2):
        return False
    emit = gen.ctx.emit_instr
    loop, miss, save, done = (gen.ctx.new_label(k) for k in
                              ("SCAN", "SCANMISS", "SCANSAVE", "SCANDONE"))
    _load_pair(emit, "BC", length)
    emit("ld", "A,B")
    emit("or", "C")
    emit("jr", f"Z,{done}")
    emit("ld", "D,B")
    emit("ld", "E,C")
    _load_pair(emit, "HL", pointer)
    emit("ld", f"A,{_byte(byte)}")
    gen.ctx.emit_label(loop)
    emit("cpi")
    emit("jp", f"NZ,{miss}")
    emit("jp", f"PE,{loop}")
    emit("jr", save)
    gen.ctx.emit_label(miss)
    emit("dec", "HL")
    emit("inc", "BC")
    gen.ctx.emit_label(save)
    _store_pair(emit, "HL", pointer)
    emit("ex", "DE,HL")
    emit("or", "A")
    emit("sbc", "HL,BC")
    _store_pair(emit, "HL", counter)
    gen.ctx.emit_label(done)
    return True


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


def _word_type(gen, t):
    return (isinstance(t, lt.BasicType) and t.name in ("short", "int")
            and gen._type_size(t) == 2 and not gen._is_volatile_type(t))


def _array_element(gen, node, index):
    """A directly named global array of ordinary bytes or words."""
    if not isinstance(node, ast.Index) or _identifier(node.index) != index:
        return None
    name = _identifier(node.array)
    if not name or name in gen._vol_names:
        return None
    sym = gen.ctx.lookup(name)
    if (not sym or not sym.is_global or not isinstance(sym.sym_type, lt.ArrayType)
            or sym.label().startswith("___abs") or gen._is_volatile_type(sym.sym_type)):
        return None
    t = sym.sym_type.base_type
    if (not isinstance(t, lt.BasicType) or t.is_const or gen._is_volatile_type(t)
            or not (t.name == "char" or _word_type(gen, t))):
        return None
    return sym, (t.name, gen._is_signed_type(t), gen._type_size(t))


def _exchange(gen, body, index):
    """Recognize a local temporary used only to exchange two elements."""
    from .codegen import decl_storage_class, iter_var_decls
    decl, *address, store, back = body
    store, back = _expression(store), _expression(back)
    if (not isinstance(decl, ast.Declaration) or len(decl.declarators or []) != 1
            or decl_storage_class(decl.decl_specs) not in (None, "auto", "register")
            or not _binary(store, "=") or not _binary(back, "=")):
        return None
    temp, typ, first, fn = next(iter_var_decls(decl), (None, None, None, False))
    if not temp or fn or _identifier(back.right) != temp or gen.ctx.lookup(temp):
        return None
    dest = _array_element(gen, first, index)
    if not dest or dest != _array_element(gen, store.left, index):
        return None
    t = gen._to_legacy_type(typ)
    if (not isinstance(t, lt.BasicType) or gen._is_volatile_type(t)
            or (t.name, gen._is_signed_type(t), gen._type_size(t)) != dest[1]):
        return None
    # The second cursor walks backwards from a loop-invariant index.
    rhs, lhs = store.right, back.left
    if address:
        # Address CSE may already have shared the second subscript.
        alias = address[0]
        if not isinstance(alias, ast.Declaration) or len(alias.declarators or []) != 1:
            return None
        item = alias.declarators[0]
        if not isinstance(item, ast.InitDeclaratorWithInit) or not getattr(item.init, "_acse", False):
            return None
        if not all(isinstance(ref, ast.UnaryOp) and _op(ref) == "*"
                   and _identifier(ref.operand) == item.declarator.name.text for ref in (rhs, lhs)):
            return None
        rhs = lhs = item.init.operand
    if not isinstance(rhs, ast.Index) or not _binary(rhs.index, "-"):
        return None
    top = _identifier(rhs.index.left)
    if top:
        bound = _local(gen, top)
        if (not bound or top == index or top in gen._byte_loop_address_taken
                or top in gen._vol_names or not _word_type(gen, bound.sym_type)
                or not _offsets_fit(bound)):
            return None
    else:
        bound = gen._const_int_operand(rhs.index.left)
        if bound is None or not 0 <= bound <= 65535:
            return None
    for node in (rhs, lhs):
        if (not isinstance(node, ast.Index) or not _binary(node.index, "-")
                or _identifier(node.index.left) != top or _identifier(node.index.right) != index
                or top is None and gen._const_int_operand(node.index.left) != bound):
            return None
    # Check the array objects separately from their subscript expressions.
    src = _array_element(gen, rhs, None)
    if not src or src[1] != dest[1] or src != _array_element(gen, lhs, None):
        return None
    return dest[0], src[0], dest[1][2], bound


def try_emit_indexed_move(gen, stmt):
    """Use forward block moves or two cursors for array copies and swaps."""
    init, cond, step = _expression(stmt.init), stmt.condition, stmt.update
    if (not _binary(init, "=") or _integer(init.right) != 0 or not _binary(cond, "<")
            or gen._has_vla or gen.debug_info):
        return False
    index, length = _identifier(init.left), _identifier(cond.right)
    if (not index or not length or index == length or _identifier(cond.left) != index
            or {index, length} & gen._byte_loop_address_taken
            or index in gen._vol_names or length in gen._vol_names):
        return False
    if not ((isinstance(step, (ast.UnaryOp, ast.PostfixOp)) and _op(step) == "++"
             and _identifier(step.operand) == index)
            or (_binary(step, "+=") and _identifier(step.left) == index and _integer(step.right) == 1)):
        return False
    i, n = gen.ctx.lookup(index), _local(gen, length)
    if (not i or not n or (i.is_global and not i.is_static)
            or not _word_type(gen, i.sym_type) or not _word_type(gen, n.sym_type)
            or gen._is_signed_type(i.sym_type) != gen._is_signed_type(n.sym_type)
            or not _offsets_fit(n) or not i.is_global and not _offsets_fit(i)):
        return False
    body = _body(stmt.body)
    if len(body) == 1 and _binary(_expression(body[0]), "="):
        assign = _expression(body[0])
        left = _array_element(gen, assign.left, index)
        right = _array_element(gen, assign.right, index)
        if not left or not right or left[1] != right[1]:
            return False
        dest, src, size, top = left[0], right[0], left[1][2], None
    elif len(body) in (3, 4):
        swap = _exchange(gen, body, index)
        if not swap:
            return False
        dest, src, size, top = swap
    else:
        return False

    emit, mark = gen.ctx.emit_instr, gen.ctx.emit_label
    done = gen.ctx.new_label("MOVEDONE")
    _load_pair(emit, "HL", n)
    if gen._is_signed_type(n.sym_type):
        positive = gen.ctx.new_label("MOVECOUNT")
        emit("bit", "7,H")
        emit("jr", f"Z,{positive}")
        emit("ld", "HL,0")
        mark(positive)
    # No body access aliases the nonvolatile counter. Leave its final
    # value even on the zero-trip path, and never enter LDIR with BC=0.
    if i.is_global:
        emit("ld", f"({i.label()}),HL")
    else:
        _store_pair(emit, "HL", i)
    if top is None and size == 2:
        emit("add", "HL,HL")
    emit("ld", "A,H")
    emit("or", "L")
    emit("jr", f"Z,{done}")
    emit("ld", "B,H")
    emit("ld", "C,L")
    emit("ld", f"DE,{dest.label()}")
    if top is None:
        emit("ld", f"HL,{src.label()}")
        emit("ldir")
    else:
        if isinstance(top, int):
            emit("ld", f"HL,{src.label()}+{top * size}")
        else:
            _load_pair(emit, "HL", top)
            if size == 2:
                emit("add", "HL,HL")
            emit("push", "BC")
            emit("ld", f"BC,{src.label()}")
            emit("add", "HL,BC")
            emit("pop", "BC")
        loop = gen.ctx.new_label("SWAP")
        mark(loop)
        emit("push", "BC")
        for byte in range(size):
            if byte:
                emit("inc", "HL")
            emit("ld", "C,(HL)")
            emit("ld", "A,(DE)")
            emit("ld", "(HL),A")
            emit("ld", "A,C")
            emit("ld", "(DE),A")
            emit("inc", "DE")
        for _ in range(size * 2 - 1):
            emit("dec", "HL")
        emit("pop", "BC")
        emit("dec", "BC")
        emit("ld", "A,B")
        emit("or", "C")
        emit("jp", f"NZ,{loop}")
    mark(done)
    return True


def try_emit_copy(gen, stmt):
    """Lower a forward byte-copy loop, including overlapping ranges."""
    length_name = _postfix(stmt.condition, "--")
    items = _body(stmt.body)
    if length_name is None or len(items) != 1:
        return False
    copy = _expression(items[0])
    if not _binary(copy, "="):
        return False
    pointers = []
    for operand in (copy.left, copy.right):
        if not isinstance(operand, ast.UnaryOp) or _op(operand) != "*":
            return False
        pointers.append(_postfix(operand.operand, "++"))
    names = {length_name, *pointers}
    if None in names or len(names) != 3 or names & gen._byte_loop_address_taken:
        return False
    dest, src = (_local(gen, name) for name in pointers)
    length = _local(gen, length_name)
    if dest is None or src is None or length is None:
        return False
    if _unsigned_width(gen, length.sym_type) != 2 or not _offsets_fit(dest, src, length):
        return False
    for sym in (dest, src):
        t = sym.sym_type
        if (not isinstance(t, lt.PointerType) or not isinstance(t.base_type, lt.BasicType)
                or t.base_type.name != "char" or gen._type_size(t) != 2
                or gen._is_volatile_type(t.base_type)):
            return False
    if gen._is_signed_type(dest.sym_type.base_type) != gen._is_signed_type(src.sym_type.base_type):
        return False

    if gen.optimize_code_size or gen.optimize_code_speed:
        ret = _following_return(gen, stmt)
        target = gen._resolve_typename(gen.ctx.current_return_type)
        if (isinstance(ret, ast.ReturnStmtValue) and _identifier(ret.value) == dest.name
                and isinstance(target, lt.PointerType)):
            gen._byte_loop_return = ret
        elif gen.optimize_code_size:
            return False

    emit = gen.ctx.emit_instr
    done = gen.ctx.new_label("COPYDONE")
    _load_pair(emit, "BC", length)
    if gen._byte_loop_return is not None:
        _load_pair(emit, "DE", dest)
        _load_pair(emit, "HL", src)
    emit("ld", "A,B")
    emit("or", "C")
    emit("jr", f"Z,{done}")
    if gen._byte_loop_return is None:
        _load_pair(emit, "HL", src)
        _load_pair(emit, "DE", dest)
    emit("ldir")
    if gen._byte_loop_return is not None:
        gen.ctx.emit_label(done)
        emit("ex", "DE,HL")
        return True
    _store_pair(emit, "HL", src)
    _store_pair(emit, "DE", dest)
    gen.ctx.emit_label(done)
    _finish_length(emit, length)
    return True


def try_emit_reader_copy(gen, stmt):
    """Keep the cursor and countdown in register pairs across a byte call."""
    count = _postfix(stmt.condition, "--")
    body = _body(stmt.body)
    if not count or len(body) != 1:
        return False
    copy = _expression(body[0])
    if (not _binary(copy, "=") or not isinstance(copy.left, ast.UnaryOp)
            or _op(copy.left) != "*" or not isinstance(copy.right, ast.CallNoArgs)):
        return False
    cursor = _postfix(copy.left.operand, "++")
    if (not cursor or cursor == count
            or {cursor, count} & gen._byte_loop_address_taken):
        return False
    dst, length = _local(gen, cursor), _local(gen, count)
    if (dst is None or length is None or not _offsets_fit(dst, length)
            or _unsigned_width(gen, length.sym_type) != 2
            or not isinstance(dst.sym_type, lt.PointerType)
            or _unsigned_width(gen, dst.sym_type.base_type) != 1
            or gen._is_volatile_type(dst.sym_type.base_type)
            or gen._char_call_type(copy.right) is None):
        return False

    emit, mark = gen.ctx.emit_instr, gen.ctx.emit_label
    top = gen.ctx.new_label("BYTE_READER")
    test = gen.ctx.new_label("BYTE_READER_TEST")
    _load_pair(emit, "BC", length)
    _load_pair(emit, "DE", dst)
    emit("jr", test)
    mark(top)
    emit("push", "BC")
    emit("push", "DE")
    gen._gen_expr_a(copy.right)
    emit("pop", "DE")
    emit("pop", "BC")
    emit("ld", "(DE),A")
    emit("inc", "DE")
    mark(test)
    emit("ld", "A,B")
    emit("or", "C")
    emit("dec", "BC")
    emit("jr", f"NZ,{top}")
    _store_pair(emit, "DE", dst)
    _store_pair(emit, "BC", length)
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


def _constant_update(node, op, name, constant):
    node = _expression(node)
    return (_binary(node, op) and _identifier(node.left) == name
            and _integer(node.right) == constant)


def _low_bit(gen, expr):
    if not _binary(expr, "&") or _integer(expr.right) != 1:
        return None
    return _identifier(_strip_cast(gen, expr.left, 1))


def try_emit_reflected_crc(gen, stmt):
    """Fold a terminal, eight-round reflected CRC-16 into a byte lookup."""
    ret = _following_return(gen, stmt)
    if not isinstance(ret, ast.ReturnStmtValue):
        return False
    crc = _identifier(ret.value)
    result_type = gen._expand_typedefs_deep(gen._resolve_typename(gen.ctx.current_return_type))
    if not crc or _unsigned_width(gen, result_type) != 2:
        return False
    init = _expression(stmt.init)
    cond = stmt.condition
    if not _binary(init, "=") or _integer(init.right) != 0:
        return False
    index = _identifier(init.left)
    upd = stmt.update
    if (not index or not _constant_update(cond, "<", index, 8)
            or not isinstance(upd, (ast.PostfixOp, ast.UnaryOp))
            or _op(upd) != "++" or _identifier(upd.operand) != index):
        return False
    body = _body(stmt.body)
    if len(body) != 5:
        return False
    bit, step, branch, shift, insert = map(_expression, body)
    if (not _binary(bit, "=") or not isinstance(branch, ast.IfStmtElse)
            or not isinstance(insert, ast.IfStmtElse)):
        return False
    bit_name = _identifier(bit.left)
    data = _identifier(step.left) if _binary(step, ">>=") else None
    carry = _identifier(insert.condition)
    mix = _strip_cast(gen, bit.right, 1)
    if (not bit_name or not carry or not data or not _binary(mix, "^")
            or {_low_bit(gen, mix.left), _low_bit(gen, mix.right)} != {data, crc}
            or not _constant_update(step, ">>=", data, 1)
            or not _constant_update(shift, ">>=", crc, 1)
            or not _constant_update(branch.condition, "==", bit_name, 1)):
        return False
    on, off = _body(branch.then_branch), _body(branch.else_branch)
    high, low = _body(insert.then_branch), _body(insert.else_branch)
    if (len(on) != 2 or len(off) != 1 or len(high) != 1 or len(low) != 1
            or not _constant_update(on[1], "=", carry, 1)
            or not _constant_update(off[0], "=", carry, 0)
            or not _constant_update(high[0], "|=", crc, 0x8000)
            or not _constant_update(low[0], "&=", crc, 0x7fff)):
        return False
    toggle = _expression(on[0])
    if not _binary(toggle, "^=") or _identifier(toggle.left) != crc:
        return False
    taps = _integer(toggle.right)
    names = (crc, data, bit_name, carry, index)
    if taps is None or not 0 <= taps <= 65535 or len(set(names)) != len(names):
        return False
    if set(names) & gen._byte_loop_address_taken:
        return False
    syms = [_local(gen, name) for name in names]
    if (any(sym is None for sym in syms) or not _offsets_fit(*syms)
            or [_unsigned_width(gen, sym.sym_type) for sym in syms] != [2, 1, 1, 1, 1]):
        return False

    key = 2, ~(0x8000 | (taps >> 1))
    if key not in gen._crc_tables:
        gen._crc_tables[key] = gen.ctx.new_label("CRCREF")
    table = gen._crc_tables[key]
    emit = gen.ctx.emit_instr
    _load_pair(emit, "DE", syms[0])
    emit("ld", f"A,{_byte(syms[1])}")
    emit("xor", "E")
    emit("ld", "L,A")
    emit("ld", f"H,HIGH({table})")
    emit("ld", "A,D")
    emit("xor", "(HL)")
    emit("inc", "H")
    emit("ld", "H,(HL)")
    emit("ld", "L,A")
    gen._byte_loop_return = ret
    return True


def _emit_table_crc(gen, width, poly, crc, ptr, length, index):
    key = width, poly
    if key not in gen._crc_tables:
        gen._crc_tables[key] = gen.ctx.new_label("CRCTAB")
    table = gen._crc_tables[key]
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
        for i in reversed(range(width)):
            emit("ld", f"H,HIGH({table}+{256 * i})")
            if i:
                emit("ld", f"A,{_byte(crc, i - 1)}")
                emit("xor", "(HL)")
            else:
                emit("ld", "A,(HL)")
            emit("ld", f"{_byte(crc, i)},A")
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


def try_emit_unrolled_crc(gen, stmt):
    """Use the existing byte table for eight explicit shift/XOR rounds."""
    body, cond = _body(stmt.body), stmt.condition
    if len(body) != 9 or not _binary(cond, "<"):
        return False
    ptr, limit = _identifier(cond.left), _identifier(cond.right)
    mix = _expression(body[0])
    if not _binary(mix, "^=") or not isinstance(mix.right, ast.UnaryOp):
        return False
    crc = _identifier(mix.left)
    names = {ptr, limit, crc}
    if (None in names or len(names) != 3 or names & gen._byte_loop_address_taken
            or _op(mix.right) != "*" or _postfix(mix.right.operand, "++") != ptr):
        return False
    src, end, result = (_local(gen, n) for n in (ptr, limit, crc))
    if (not src or not end or not result or not _offsets_fit(src, end, result)
            or _unsigned_width(gen, result.sym_type) != 1):
        return False
    for t in (src.sym_type, end.sym_type):
        if (not isinstance(t, lt.PointerType) or gen._type_size(t) != 2
                or _unsigned_width(gen, t.base_type) != 1
                or gen._is_volatile_type(t.base_type)):
            return False
    poly = None
    for item in body[1:]:
        step = _expression(item)
        if (not _binary(step, "=") or _identifier(step.left) != crc
                or not isinstance(step.right, ast.TernaryOp)):
            return False
        test, then = step.right.condition, step.right.true_expr
        if (not _binary(test, "&") or _identifier(test.left) != crc
                or _integer(test.right) != 128 or not _binary(then, "^")):
            return False
        k = _integer(then.right)
        if k is None or not 0 <= k <= 255 or (poly is not None and k != poly):
            return False
        poly = k
        for val in (then.left, step.right.false_expr):
            shift = _strip_cast(gen, val, 1)
            if (not _binary(shift, "<<") or _identifier(shift.left) != crc
                    or _integer(shift.right) != 1):
                return False
    emit = gen.ctx.emit_instr
    loop, done = gen.ctx.new_label("CRCLOOP"), gen.ctx.new_label("CRCDONE")
    if (1, poly) not in gen._crc_tables:
        gen._crc_tables[1, poly] = gen.ctx.new_label("CRCTAB")
    _load_pair(emit, "BC", end)
    _load_pair(emit, "HL", src)
    emit("ld", "A,L")
    emit("sub", "C")
    emit("ld", "A,H")
    emit("sbc", "A,B")
    emit("jr", f"NC,{done}")
    emit("ld", f"D,HIGH({gen._crc_tables[1, poly]})")
    emit("ld", f"A,{_byte(result)}")
    gen.ctx.emit_label(loop)
    emit("xor", "(HL)")
    emit("inc", "HL")
    emit("ld", "E,A")
    emit("ld", "A,L")
    emit("xor", "C")
    emit("jr", f"NZ,{loop}L")
    emit("ld", "A,H")
    emit("xor", "B")
    gen.ctx.emit_label(loop + "L")
    emit("ld", "A,(DE)")
    emit("jr", f"NZ,{loop}")
    emit("ld", f"{_byte(result)},A")
    _store_pair(emit, "HL", src)
    gen.ctx.emit_label(done)
    return True


def try_emit_crc(gen, stmt):
    if (gen.optimize_code_speed and gen._byte_loop_address_taken is not None
            and try_emit_unrolled_crc(gen, stmt)):
        return True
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


def _private_uint(gen, name):
    if not name or name in gen._byte_loop_address_taken:
        return None
    sym = _local(gen, name)
    if (sym and _offsets_fit(sym) and _word_type(gen, sym.sym_type)
            and sym.sym_type.is_signed is False and not sym.sym_type.is_const):
        return sym


def _swap_difference(stmt):
    """The swap form leaves the smaller value in a and the difference in b."""
    from uc_core.ast_optimizer import _decl_type_key

    body = _body(stmt.body)
    if (len(body) != 2 or not isinstance(body[0], ast.IfStmt)
            or getattr(body[0], "else_branch", None)):
        return
    cmp, sub = body[0].condition, _expression(body[1])
    if not _binary(cmp, ">") or not _binary(sub, "-="):
        return
    a, b = _identifier(cmp.left), _identifier(cmp.right)
    if (not a or not b or a == b or _identifier(stmt.condition) != b
            or _identifier(sub.left) != b or _identifier(sub.right) != a):
        return
    swap = _body(body[0].then_branch)
    if len(swap) != 3 or not isinstance(swap[0], ast.Declaration):
        return
    decl = swap[0]
    if (len(decl.declarators or []) != 1
            or any(isinstance(s, ast.StorageClass) for s in decl.decl_specs)):
        return
    tmp = decl.declarators[0]
    if (_decl_type_key(decl.decl_specs, tmp.declarator) not in ("int unsigned", "unsigned")
            or _identifier(tmp.init) != a):
        return
    t = tmp.declarator.name.text
    if t in (a, b):
        return
    for item, x, y in ((swap[1], a, b), (swap[2], b, t)):
        move = _expression(item)
        if not (_binary(move, "=") and _identifier(move.left) == x and _identifier(move.right) == y):
            return
    return a, b


def _two_way_difference(stmt):
    cond = stmt.condition
    body = _body(stmt.body)
    if not _binary(cond, "!=") or len(body) != 1 or not isinstance(body[0], ast.IfStmtElse):
        return
    branch = body[0]
    cmp = branch.condition
    if not (_binary(cmp, ">") or _binary(cmp, "<")):
        return
    a, b = _identifier(cmp.left), _identifier(cmp.right)
    if not a or not b or a == b or {_identifier(cond.left), _identifier(cond.right)} != {a, b}:
        return
    if _op(cmp) == "<":
        a, b = b, a
    for arm, x, y in ((branch.then_branch, a, b), (branch.else_branch, b, a)):
        items = _body(arm)
        if len(items) != 1:
            return
        sub = _expression(items[0])
        if not (_binary(sub, "-=") and _identifier(sub.left) == x and _identifier(sub.right) == y):
            return
    return a, b


def try_emit_difference(gen, stmt):
    """Reuse an unsigned comparison for a two-way subtract-until-equal loop.

    At convergence DE holds the common value, HL holds zero. The swap
    form leaves the second variable zero. On borrow restore HL and
    exchange the operands before retrying the symmetric subtraction.
    """
    swap = _swap_difference(stmt)
    names = swap or _two_way_difference(stmt)
    if not names:
        return False
    a, b = names
    lhs, rhs = _private_uint(gen, a), _private_uint(gen, b)
    if not lhs or not rhs:
        return False
    e = gen.ctx.emit_instr
    loop, end = gen.ctx.new_label("DIFF"), gen.ctx.new_label("EQUAL")
    _load_pair(e, "HL", rhs)
    _load_pair(e, "DE", lhs)
    if swap:
        e("ld", "A,H")
        e("or", "L")
        e("jp", f"Z,{end}")
    gen.ctx.emit_label(loop)
    e("or", "A")
    e("sbc", "HL,DE")
    e("jp", f"Z,{end}")
    e("jp", f"NC,{loop}")
    e("add", "HL,DE")
    e("ex", "DE,HL")
    e("jp", loop)
    gen.ctx.emit_label(end)
    _store_pair(e, "DE", lhs)
    _store_pair(e, "HL" if swap else "DE", rhs)
    return True


def try_emit_byte_range(gen, stmt):
    """Inclusive constant-start byte fills and sums over a local array.

    At each defined access the counter is a valid subscript of this
    fixed array. The inclusive trip count therefore fits a word. Keep
    the end index separately so the final value of the iterator is exact,
    including the zero-trip case.
    """
    init, cond, inc = _expression(stmt.init), stmt.condition, stmt.update
    body = _body(stmt.body)
    if not (_binary(init, "=") and _binary(cond, "<=") and len(body) == 1
            and isinstance(inc, (ast.PostfixOp, ast.UnaryOp)) and _op(inc) == "++"):
        return False
    idx, bound = _identifier(init.left), _identifier(cond.right)
    start = _integer(init.right)
    if (not idx or idx == bound or _identifier(cond.left) != idx
            or _identifier(inc.operand) != idx or start is None or not 0 <= start <= 32767):
        return False
    counter, limit = _private_uint(gen, idx), _private_uint(gen, bound)
    if not counter or not limit:
        return False
    st = _expression(body[0])
    acc = None
    if _binary(st, "=") and _integer(st.right) is not None:
        ref, value = st.left, _integer(st.right) & 255
    elif _binary(st, "+="):
        name, ref = _identifier(st.left), st.right
        acc = _private_uint(gen, name)
        if not acc or name in (idx, bound):
            return False
    else:
        return False
    if not isinstance(ref, ast.Index) or _identifier(ref.index) != idx:
        return False
    name = _identifier(ref.array)
    arr = _local(gen, name) if name else None
    if (not arr or not arr.uses_shared_storage or not isinstance(arr.sym_type, lt.ArrayType)
            or name in gen._vol_names):
        return False
    typ = arr.sym_type.base_type
    if (not isinstance(typ, lt.BasicType) or typ.name != "char" or typ.is_const
            or gen._is_volatile_type(typ) or gen._is_signed_type(typ)
            or start >= gen._type_size(arr.sym_type)):
        return False
    e, label, new = gen.ctx.emit_instr, gen.ctx.emit_label, gen.ctx.new_label
    end = new("RANGEEND")
    _load_pair(e, "HL", limit)
    if start:
        e("ld", f"BC,{start}")
        _store_pair(e, "BC", counter)
        e("or", "A")
        e("sbc", "HL,BC")
        e("jp", f"C,{end}")
    e("ld", "B,H")
    e("ld", "C,L")
    e("ld", f"HL,??AUTO+{arr.shared_offset+start}")
    if acc:
        loop, skip = new("BYTESUM"), new("NOCARRY")
        _load_pair(e, "DE", acc)
        e("inc", "BC")
        label(loop)
        e("ld", "A,(HL)")
        e("add", "A,E")
        e("ld", "E,A")
        e("jp", f"NC,{skip}")
        e("inc", "D")
        label(skip)
        e("inc", "HL")
        e("dec", "BC")
        e("ld", "A,B")
        e("or", "C")
        e("jp", f"NZ,{loop}")
        _store_pair(e, "DE", acc)
    else:
        done = new("FILLED")
        e("ld", f"(HL),{value}")
        e("ld", "A,B")
        e("or", "C")
        e("jp", f"Z,{done}")
        e("ld", "D,H")
        e("ld", "E,L")
        e("inc", "DE")
        e("ldir")
        label(done)
    _load_pair(e, "HL", limit)
    e("inc", "HL")
    _store_pair(e, "HL", counter)
    label(end)
    return True


def try_emit_stride(gen, stmt):
    """Register-resident induction for strided byte operations.

    Only the pointer, limit and step are cached. The target byte is always
    read and written through the original address. For the subscript form,
    wrap the index before comparing it, never an end address.
    """
    body = _body(stmt.body)
    pointer = isinstance(stmt, ast.DoWhileStmt)
    cond = stmt.condition
    if len(body) != (2 if pointer else 1) or not _binary(cond, "<" if pointer else "<="):
        return False
    move = _expression(body[0])
    update = _expression(body[1]) if pointer else stmt.update
    if not (_binary(update, "+=") and isinstance(move, ast.BinaryOp)
            and _op(move) in ("^=", "|=", "&=", "+=", "-=") and _integer(move.right) is not None):
        return False
    name, bound = _identifier(cond.left), _identifier(cond.right)
    delta = _identifier(update.right)
    if not (name and bound and delta and _identifier(update.left) == name
            and name not in (delta, bound)):
        return False
    step = _private_uint(gen, delta)
    if not step:
        return False
    ref = move.left
    if pointer:
        if (not isinstance(ref, ast.UnaryOp) or _op(ref) != "*" or _identifier(ref.operand) != name
                or {name, bound} & gen._byte_loop_address_taken):
            return False
        index, limit = _local(gen, name), _local(gen, bound)
        if not index or not limit or not _offsets_fit(index, limit):
            return False
        for sym in (index, limit):
            t = sym.sym_type
            if (not isinstance(t, lt.PointerType) or gen._type_size(t) != 2
                    or not isinstance(t.base_type, lt.BasicType) or t.base_type.name != "char"):
                return False
        typ = index.sym_type.base_type
    else:
        init = _expression(stmt.init)
        if (not _binary(init, "=") or _identifier(init.left) != name
                or _identifier(init.right) != delta or not isinstance(ref, ast.Index)
                or _identifier(ref.index) != name or not _identifier(ref.array)):
            return False
        index, limit = _private_uint(gen, name), _private_uint(gen, bound)
        arr = _local(gen, _identifier(ref.array))
        if (not index or not limit or not arr or not arr.uses_shared_storage
                or not isinstance(arr.sym_type, lt.ArrayType) or _identifier(ref.array) in gen._vol_names):
            return False
        typ = arr.sym_type.base_type
    if (not isinstance(typ, lt.BasicType) or typ.name != "char" or typ.is_const
            or gen._is_volatile_type(typ) or gen._is_signed_type(typ)):
        return False
    e, label, new = gen.ctx.emit_instr, gen.ctx.emit_label, gen.ctx.new_label
    loop, end = new("STRIDE"), new("ENDSTRIDE")
    _load_pair(e, "DE", limit)
    if pointer:
        _load_pair(e, "HL", index)
        _load_pair(e, "BC", step)
    else:
        _load_pair(e, "BC", step)
        e("ld", "A,E")
        e("sub", "C")
        e("ld", "A,D")
        e("sbc", "A,B")
        e("jp", f"C,{end}")
    label(loop)
    if not pointer:
        e("ld", f"HL,??AUTO+{arr.shared_offset}")
        e("add", "HL,BC")
    e("ld", "A,(HL)")
    op = {"^=": "xor", "|=": "or", "&=": "and", "+=": "add", "-=": "sub"}[_op(move)]
    e(op, ("A," if op == "add" else "") + str(_integer(move.right) & 255))
    e("ld", "(HL),A")
    if not pointer:
        _load_pair(e, "HL", step)
    e("add", "HL,BC")
    if pointer:
        e("ld", "A,L")
        e("sub", "E")
        e("ld", "A,H")
        e("sbc", "A,D")
        e("jp", f"C,{loop}")
    else:
        e("ld", "B,H")
        e("ld", "C,L")
        e("ld", "A,E")
        e("sub", "C")
        e("ld", "A,D")
        e("sbc", "A,B")
        e("jp", f"NC,{loop}")
    label(end)
    _store_pair(e, "HL" if pointer else "BC", index)
    return True
