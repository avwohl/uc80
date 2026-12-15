"""Keep repeatedly updated word fields of one record in registers.

A fixed-trip loop with an invariant pointer, word additions / XORs, bit
tests and a local sum has no observable intermediate stores to its
unconditionally updated fields. Use the primary bank for those fields
and the alternate bank for the trip count and sum. Conditional stores
stay conditional. Every access is checked before emitting anything.
"""

from collections import Counter

from uc_core import ast, ast_legacy as lt

from .byte_loops import (_body, _expression, _identifier, _integer, _binary, _op,
                         _word_type, _local, _offsets_fit, _load_pair, _store_pair)


class _Unsupported(Exception):
    pass


def _need(ok):
    if not ok:
        raise _Unsupported


def _parse(gen, stmt):
    init, cond, step = _expression(stmt.init), stmt.condition, stmt.update
    _need(_binary(init, "=") and _integer(init.right) == 0 and _binary(cond, "<"))
    idx, count = _identifier(init.left), _integer(cond.right)
    _need(idx and _identifier(cond.left) == idx and count is not None and 8 <= count <= 32767)
    _need(isinstance(step, (ast.PostfixOp, ast.UnaryOp)) and _op(step) == "++"
          and _identifier(step.operand) == idx)
    taken = gen._byte_loop_address_taken

    def local(name):
        _need(name and name not in taken)
        sym = _local(gen, name)
        _need(sym and _offsets_fit(sym))
        return sym

    index = local(idx)
    _need(_word_type(gen, index.sym_type))
    pointer = accumulator = None
    fields = {}
    freq = Counter()
    written = set()

    def field(node):
        nonlocal pointer
        if isinstance(node, ast.Cast):
            _need(_word_type(gen, gen._resolve_typename(node.target_type)))
            node = node.expr
        _need(isinstance(node, ast.ArrowMember))
        base = local(_identifier(node.obj))
        if pointer is None:
            pointer = base
            t = base.sym_type
            _need(isinstance(t, lt.PointerType) and gen._type_size(t) == 2)
            rec = t.base_type
            _need(isinstance(rec, lt.StructType) and not rec.is_union
                  and not rec.is_const and not gen._is_volatile_type(rec))
            for name, typ, offset in gen._get_struct_members(rec):
                if (name and _word_type(gen, typ) and not typ.is_const
                        and 0 <= offset <= 126):
                    fields[name] = offset
        _need(base is pointer and gen._get_bitfield_info(node) is None)
        name = node.member.text
        _need(name in fields)
        freq[name] += 1
        return name

    def update(item, conditional=False):
        nonlocal accumulator
        item = _expression(item)
        if isinstance(item, (ast.IfStmt, ast.IfStmtElse)):
            test = item.condition
            _need(not conditional and _binary(test, "&"))
            name, mask = field(test.left), _integer(test.right)
            _need(mask and 0 < mask <= 65535 and mask & (mask-1) == 0)
            yes = _body(item.then_branch)
            no = _body(item.else_branch) if getattr(item, "else_branch", None) else []
            _need(len(yes) == 1 and len(no) <= 1)
            return ("bit", name, mask.bit_length()-1, update(yes[0], True),
                    update(no[0], True) if no else None)
        _need(_binary(item, "="))
        lhs, rhs = item.left, item.right
        mask = 65535
        if _binary(rhs, "&"):
            mask = _integer(rhs.right)
            _need(mask is not None and 0 <= mask <= 65535)
            rhs = rhs.left
        if isinstance(lhs, ast.Identifier):
            _need(not conditional and mask == 65535 and _identifier(lhs) != idx)
            acc = local(_identifier(lhs))
            _need(_word_type(gen, acc.sym_type) and (accumulator is None or acc is accumulator))
            accumulator = acc
            terms = []
            while _binary(rhs, "+"):
                terms.append(field(rhs.right))
                rhs = rhs.left
            _need(terms and _identifier(rhs) == _identifier(lhs))
            return "sum", terms
        dest = field(lhs)
        _need(_binary(rhs, "+") or _binary(rhs, "^"))
        _need(field(rhs.left) == dest)
        src = field(rhs.right)
        if not conditional:
            written.add(dest)
        return _op(rhs), dest, src, mask

    ops = [update(s) for s in _body(stmt.body)]
    _need(pointer and len(written) >= 2)
    # Reject overlapping members, including members of anonymous unions.
    offsets = sorted(fields[n] for n in freq)
    _need(all(b >= a+2 for a, b in zip(offsets, offsets[1:])))
    hot = [n for n, _ in freq.most_common() if n in written][:3]
    regs = dict(zip(hot, ("HL", "BC", "DE")))
    return index, count, pointer, accumulator, fields, regs, ops


def emit(gen, stmt):
    if len(_body(stmt.body)) < 2:
        return False
    try:
        index, count, ptr, acc, offsets, regs, ops = _parse(gen, stmt)
    except _Unsupported:
        return False
    e, label, new = gen.ctx.emit_instr, gen.ctx.emit_label, gen.ctx.new_label

    def mem(name, high=0):
        return f"(IY+{offsets[name]+high})"

    def load(pair, name):
        e("ld", f"{pair[1]},{mem(name)}")
        e("ld", f"{pair[0]},{mem(name, 1)}")

    def store(pair, name):
        e("ld", f"{mem(name)},{pair[1]}")
        e("ld", f"{mem(name, 1)},{pair[0]}")

    def apply(op):
        kind = op[0]
        if kind == "bit":
            _, name, bit, yes, no = op
            other, done = new("OTHER"), new("JOIN")
            hi = bit // 8
            reg = regs[name][1-hi] if name in regs else mem(name, hi)
            e("bit", f"{bit%8},{reg}")
            e("jp", f"Z,{other}")
            apply(yes)
            if no:
                e("jp", done)
            label(other)
            if no:
                apply(no)
                label(done)
            return
        if kind == "sum":
            for name in op[1]:
                if name in regs:
                    e("push", regs[name])
                e("exx")
                if name in regs:
                    e("pop", "DE")
                else:
                    load("DE", name)
                e("add", "HL,DE")
                e("exx")
            return
        _, dest, src, mask = op
        right = regs.get(src)
        pair = regs.get(dest)
        if not pair:
            pair = "DE" if right == "HL" else "HL"
            e("push", pair)
            load(pair, dest)
        if kind == "+" and pair == "HL" and right:
            e("add", f"HL,{right}")
        else:
            for high in (0, 1):
                byte = pair[1-high]
                operand = right[1-high] if right else mem(src, high)
                e("ld", f"A,{byte}")
                if kind == "^":
                    e("xor", operand)
                else:
                    e("adc" if high else "add", f"A,{operand}")
                e("ld", f"{byte},A")
        for high in (0, 1):
            byte = pair[1-high]
            bits = (mask >> (high*8)) & 255
            if bits == 255:
                continue
            if bits == 127:
                e("res", f"7,{byte}")
            elif bits == 0:
                e("ld", f"{byte},0")
            else:
                e("ld", f"A,{byte}")
                e("and", str(bits))
                e("ld", f"{byte},A")
        if dest not in regs:
            store(pair, dest)
            e("pop", pair)

    loop = new("FIELDS")
    e("push", "IY")
    _load_pair(e, "HL", ptr)
    e("push", "HL")
    e("pop", "IY")
    if acc:
        _load_pair(e, "HL", acc)
    e("ld", f"BC,{count}")
    e("exx")
    for name, pair in regs.items():
        load(pair, name)
    label(loop)
    for op in ops:
        apply(op)
    e("exx")
    e("dec", "BC")
    e("ld", "A,B")
    e("or", "C")
    e("exx")
    e("jp", f"NZ,{loop}")
    for name, pair in regs.items():
        store(pair, name)
    e("exx")
    if acc:
        _store_pair(e, "HL", acc)
    e("ld", f"HL,{count}")
    _store_pair(e, "HL", index)
    e("pop", "IY")
    return True
