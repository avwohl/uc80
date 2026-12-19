"""Sum integer elements with an address in HL, a count in BC and a sum in DE."""

from uc_core import ast, ast_legacy as lt

from .byte_loops import (_binary, _body, _byte, _expression, _identifier, _integer,
                         _load_pair, _local, _offsets_fit, _op, _store_pair)
from .ir_loops import loop_types, ir
from uc_core.loop_lower import declaration, require


def _plan(gen, stmt):
    from .codegen import resolve_type_from_decl, _to_legacy

    def slot(name):
        require(name and name not in gen._vol_names and name not in gen._byte_loop_address_taken)
        sym = _local(gen, name)
        require(sym and not sym.is_static and not sym.is_vla and _offsets_fit(sym))
        return sym

    def word(name):
        sym = slot(name)
        t = sym.sym_type
        require(isinstance(t, lt.BasicType) and t.name in ("int", "short")
                and gen._type_size(t) == 2)
        return sym

    body = _body(stmt.body)
    require(len(body) == 1)
    change = _expression(body[0])
    require(isinstance(change, ast.BinaryOp))
    acc = _identifier(change.left)
    op, term = _op(change), change.right
    if op == "=" and isinstance(term, ast.BinaryOp) and _op(term) in ("+", "-"):
        op = _op(term) + "="
        a, term = term.left, term.right
        if op == "+=" and _identifier(term) == acc:
            a, term = term, a
        require(_identifier(a) == acc)
    require(op in ("+=", "-=") and isinstance(term, ast.Index))
    total = slot(acc)
    t = total.sym_type
    require(isinstance(t, lt.BasicType) and t.name in ("int", "short", "long")
            and not t.is_const and gen._type_size(t) in (2, 4))

    test = stmt.condition
    require(_binary(test, "<") or _binary(test, ">"))
    var, limit = (test.left, test.right) if _op(test) == "<" else (test.right, test.left)
    i = _identifier(var)
    require(i and i != acc and i not in gen._vol_names)
    update = stmt.update
    require((_op(update) == "++" and _identifier(update.operand) == i)
            or (_binary(update, "+=") and _identifier(update.left) == i
                and _integer(update.right) == 1))
    counter = None
    init = _expression(stmt.init)
    if isinstance(init, ast.Declaration):
        name, bits, _, start = declaration(loop_types(gen), init)
        require(name == i and bits == 16)
        _, typ = resolve_type_from_decl(init.decl_specs, init.declarators[0].declarator)
        index_type = gen._expand_typedefs_deep(_to_legacy(typ))
    else:
        require(_binary(init, "=") and _identifier(init.left) == i)
        counter = word(i)
        index_type, start = counter.sym_type, init.right
        require(not index_type.is_const)
    require(_integer(start) == 0)

    n = _integer(limit)
    if n is None:
        require(_identifier(limit) not in (i, acc))
        n = word(_identifier(limit))
        require(gen._is_signed_type(index_type) == gen._is_signed_type(n.sym_type))
    else:
        require(0 < n <= 32767)

    base = _identifier(term.array)
    require(base and base not in (i, acc) and base not in gen._vol_names)
    array = gen.ctx.lookup(base)
    require(array and not array.is_vla and not (array.is_static and not array.is_global))
    t = array.sym_type
    if isinstance(t, lt.PointerType):
        slot(base)
    else:
        require(isinstance(t, lt.ArrayType))
    elem = t.base_type
    require(isinstance(elem, lt.BasicType) and elem.name in ("char", "short", "int")
            and not gen._is_volatile_type(elem))
    if gen._type_size(total.sym_type) == 4:
        require(gen._type_size(elem) == 2 and total.uses_shared_storage)
    step = 1
    index = term.index
    if _binary(index, "*"):
        index, factor = index.left, index.right
        if _identifier(factor) == i:
            index, factor = factor, index
        step = _integer(factor)
        if step is None:
            require(_identifier(factor) not in (i, acc))
            step = word(_identifier(factor))
        else:
            require(0 <= step <= 32767)
    require(_identifier(index) == i)
    return term.array, array, total, op, counter, n, step


def _high_word(ctx, total, signed, add):
    # BIT preserves carry. For a negative element, sign extension cancels
    # a carry or borrow. Without one, adjust the high word the other way.
    emit, mark = ctx.emit_instr, ctx.emit_label
    done = ctx.new_label("SUMHIGH")

    def adjust(up):
        emit("push", "HL")
        emit("ld", f"HL,{_byte(total, 2)}")
        emit("inc" if up else "dec", "HL")
        emit("ld", f"{_byte(total, 2)},HL")
        emit("pop", "HL")

    if signed:
        positive = ctx.new_label("SUMPOS")
        emit("bit", "7,(HL)")
        emit("jr", "Z," + positive)
        emit("jr", "C," + done)
        adjust(not add)
        emit("jr", done)
        mark(positive)
    emit("jr", "NC," + done)
    adjust(add)
    mark(done)


def try_emit(gen, stmt):
    if (gen._byte_loop_address_taken is None or gen._has_vla or gen.isr_safe
            or gen.type_config.int_size != 2 or gen.type_config.ptr_size != 2):
        return False
    try:
        base, array, total, op, counter, n, step = _plan(gen, stmt)
    except ir.Unsupported:
        return False

    emit, mark, fresh = gen.ctx.emit_instr, gen.ctx.emit_label, gen.ctx.new_label
    top, done = fresh("ARRAYSUM"), fresh("SUMEND")
    if isinstance(n, int):
        emit("ld", f"BC,{n}")
    else:
        _load_pair(emit, "BC", n)
        if gen._is_signed_type(n.sym_type):
            emit("bit", "7,B")
            if counter:
                valid = fresh("SUMCOUNT")
                emit("jr", "Z," + valid)
                emit("ld", "BC,0")
                mark(valid)
            else:
                emit("jr", "NZ," + done)
    # No statement can exit the loop early or see this store. Set the
    # final index even when the loop executes zero times.
    if counter:
        _store_pair(emit, "BC", counter)
    if not isinstance(n, int):
        emit("ld", "A,B")
        emit("or", "C")
        emit("jr", "Z," + done)

    if isinstance(array.sym_type, lt.ArrayType):
        gen._gen_address(base)
    else:
        _load_pair(emit, "HL", array)
    _load_pair(emit, "DE", total)
    elem = array.sym_type.base_type
    size = gen._type_size(elem)
    add = op == "+="
    mark(top)
    if size == 1 and gen._is_signed_type(elem):
        positive = fresh("SUMPOS")
        emit("bit", "7,(HL)")
        emit("jr", "Z," + positive)
        emit("dec" if add else "inc", "D")
        mark(positive)
    emit("ld", "A,E")
    emit("add" if add else "sub", "A,(HL)" if add else "(HL)")
    emit("ld", "E,A")
    if size == 2:
        emit("inc", "HL")
    emit("ld", "A,D")
    emit("adc" if add else "sbc", "A,(HL)" if size == 2 else "A,0")
    emit("ld", "D,A")

    if gen._type_size(total.sym_type) == 4:
        _high_word(gen.ctx, total, gen._is_signed_type(elem), add)

    # Account for the high byte of a word. All address arithmetic wraps
    # at 16 bits. The count controls termination even when the step is zero.
    if isinstance(step, int):
        advance = step * size - (size - 1)
        if advance <= 5:
            for _ in range(abs(advance)):
                emit("inc" if advance > 0 else "dec", "HL")
        else:
            emit("push", "BC")
            emit("ld", f"BC,{advance}")
            emit("add", "HL,BC")
            emit("pop", "BC")
    else:
        emit("push", "BC")
        _load_pair(emit, "BC", step)
        if size == 2:
            emit("dec", "HL")
            emit("add", "HL,BC")
        emit("add", "HL,BC")
        emit("pop", "BC")
    emit("dec", "BC")
    emit("ld", "A,B")
    emit("or", "C")
    emit("jr", "NZ," + top)
    _store_pair(emit, "DE", total)
    mark(done)
    return True
