"""Select Z80 instructions for a proven integer recurrence."""

from dataclasses import dataclass

from uc_core import loop_ir as ir
from uc_core.loop_lower import LoopTypes, feedback

from .byte_loops import _byte, _crc_table, _emit_rounds, _local, _offsets_fit, _store_pair


@dataclass(frozen=True)
class Lookup:
    """One byte of a parallel table update. Source None means zero."""
    dest: int
    page: int
    source: int | None


def schedule(width, reflected):
    # Read each old byte before reusing its location for the next state.
    order = range(width) if reflected else reversed(range(width))
    for i in order:
        src = i + (1 if reflected else -1)
        yield Lookup(i, i, src if 0 <= src < width else None)


def emit_lookup(gen, state, right, poly, chunks):
    """Lower byte operations. HL addresses a table page and A holds the XOR.
    For multiple updates keep intermediate bytes in the free BC/DE pairs.
    """
    width = gen._type_size(state.sym_type)
    if chunks == 1:
        # Same table and single-step instruction selector as a fully
        # unrolled update. The caller has checked addresses and offsets.
        return _emit_rounds(gen, (state, width, ~poly if right else poly))
    table = _crc_table(gen, width, ~poly if right else poly)
    emit = gen.ctx.emit_instr
    memory = [_byte(state, i) for i in range(width)]
    registers = list("CBED"[:width])
    source = memory
    ops = list(schedule(width, right))
    for n in range(chunks):
        target = memory if n == chunks - 1 else registers
        emit("ld", f"A,{source[0 if right else -1]}")
        emit("ld", "L,A")
        for op in ops:
            emit("ld", f"H,HIGH({table}+{256 * op.page})")
            if op.source is None:
                emit("ld", "A,(HL)")
            else:
                emit("ld", f"A,{source[op.source]}")
                emit("xor", "(HL)")
            emit("ld", f"{target[op.dest]},A")
        source = target
    return True


def loop_types(gen):
    from .codegen import _to_legacy

    def private(name):
        if name not in gen._byte_loop_address_taken:
            sym = _local(gen, name)
            if sym and _offsets_fit(sym):
                return sym.sym_type

    return LoopTypes(gen.type_config, private,
                      lambda t: gen._expand_typedefs_deep(_to_legacy(t)),
                      lambda t: gen._expand_typedefs_deep(gen._resolve_typename(t)))


def try_emit(gen, stmt, preceding=None):
    if not gen.loop_ir:
        return False
    types = loop_types(gen)
    try:
        name, index, final, count, right, poly = feedback(types, stmt, preceding)
    except ir.Unsupported:
        return False
    state = _local(gen, name)
    counter = _local(gen, index) if index else None
    if not emit_lookup(gen, state, right, poly, count // 8):
        return False
    if counter is not None:
        emit = gen.ctx.emit_instr
        width = gen._type_size(counter.sym_type)
        if width == 1:
            emit("ld", f"A,{final}")
            emit("ld", f"{_byte(counter)},A")
        else:
            emit("ld", f"HL,{final}")
            _store_pair(emit, "HL", counter)
            if width == 4:
                emit("ld", "HL,0")
                if counter.uses_shared_storage:
                    emit("ld", f"{_byte(counter, 2)},HL")
                else:
                    emit("ld", f"{_byte(counter, 2)},L")
                    emit("ld", f"{_byte(counter, 3)},H")
    return True
