"""Isolated experiments on private, unallocated scalar locals."""

from collections import deque

from . import reglocals as rl


def accesses(nodes, variables):
    """Require direct, full-width moves for every use of the selected slot."""
    slots = {(v.kind, v.base): v for v in variables if v.size == v.nbytes}
    owners = {}
    bad = set()
    for key, v in slots.items():
        for j in range(v.size):
            byte = (v.kind, v.base + j)
            if byte in owners:
                bad.update((key, owners[byte]))
            owners[byte] = key
    moves = {}
    for i, n in enumerate(nodes):
        for k, operand in enumerate(n.ops):
            if m := rl._AUTO_IMM.match(operand):
                bad.add(owners.get(("a", int(m[1] or 0))))
            loc = rl._slot_of(operand)
            if not loc:
                continue
            reg = n.ops[1-k].upper() if n.op == "ld" and len(n.ops) == 2 else ""
            width = 2 if reg in (*rl._R16, "IX", "IY", "SP") else 1
            if (loc in slots and slots[loc].size == width
                    and reg in (*rl._R16, *rl._R8)):
                moves[i] = (loc, reg, bool(k))
            else:
                bad.update(owners.get((loc[0], loc[1] + j)) for j in range(width))
    return {i: move for i, move in moves.items() if move[0] not in bad}


def live_slots(succ, moves):
    """A store is dead only if no path reads it before another full store."""
    live = [set() for _ in range(len(succ) + 1)]
    changed = True
    while changed:
        changed = False
        for i in reversed(range(len(succ))):
            value = set().union(*(live[j] for j in succ[i]))
            if i in moves:
                key, _, load = moves[i]
                if load:
                    value.add(key)
                else:
                    value.discard(key)
            if live[i] != value:
                live[i] = value
                changed = True
    return live


def transfer(n, move, before):
    if n.flow == "call":
        return {}
    state = {r: b for r, b in before.items() if not n.wr & rl.BYTE_BIT[r.lower()]}
    if move:
        key, reg, load = move
        if not load:
            state = {r: b for r, b in state.items() if b[0] != key}
        for j, r in enumerate(reg):
            state[r] = (key, j)
    elif rl._is_swap(n):
        for src, dst in zip("DEHL", "HLDE"):
            if src in before:
                state[dst] = before[src]
    elif n.op == "ld":
        dst, src = (o.upper() for o in n.ops)
        if src in before and dst in rl._R8:
            state[dst] = before[src]
    return state


def reload(nodes, succ, moves, live, protected, env):
    # Start at the real entry. Facts can only disappear as more predecessors
    # are discovered, including the back edges of loops.
    facts = [None] * (len(nodes) + 1)
    facts[0] = {}
    todo = deque([0])
    while todo:
        i = todo.popleft()
        after = transfer(nodes[i], moves.get(i), facts[i])
        for j in succ[i]:
            old = facts[j]
            new = after if old is None else {r: b for r, b in old.items() if after.get(r) == b}
            if new != old and j < len(nodes):
                facts[j] = new
                todo.append(j)

    out = []
    for i, n in enumerate(nodes):
        if i not in moves or i in protected or facts[i] is None:
            out.append(n)
            continue
        key, reg, load = moves[i]
        known = facts[i]
        if not load:
            if any(key in live[j] for j in succ[i]):
                out.append(n)
            continue
        # Each copy reads a register outside the destination pair, so even
        # the second byte sees the same value it had on entry.
        copies = []
        for j, dst in enumerate(reg):
            if known.get(dst) == (key, j):
                continue
            src = next((r for r in rl._R8 if r not in reg and known.get(r) == (key, j)), None)
            if not src:
                out.append(n)
                break
            copies.append(rl.make_ins("ld", dst, src))
        else:
            out.extend(copies)
    return out


def promote(lines, variables, env, method):
    if not variables or any("__UC80_" in ln for ln in lines):
        return lines
    try:
        nodes = rl.parse(lines, env)
        if any(n.kind == "data" or n.flow == "stop" or
               any(rl._IX_ANY.search(op) and not rl._slot_of(op) for op in n.ops)
               for n in nodes):
            return lines
        moves = accesses(nodes, variables)
        if not moves:
            return lines
        succ = rl.build_cfg(nodes)
        live = live_slots(succ, moves)
        protected = rl._dollar_span(nodes)
        out = method(nodes, succ, moves, live, protected, env)
        return lines if out == nodes else rl.render(out)
    except rl.Bail:
        return lines

def split(nodes, succ, moves, live, protected, env):
    """Keep a value in a register only between consecutive conflicts.

    The first access supplies its value. The last access writes back only
    if some successor reads the slot before overwriting it.
    """
    regs = rl.liveness(nodes, succ, rl.ALL7)
    mask = {**rl.PAIR_MASK, **rl._BIT_OF_LETTER}
    choices = []
    for first, (key, src, load) in moves.items():
        if first in protected:
            continue
        slot = nodes[first].ops[int(load)]
        for reg in (("BC", "DE") if len(src) == 2 else "BCDE"):
            # A register holding the value at the first access may be
            # borrowed once that register's own live range ends.
            if mask[reg] & regs[first + 1]:
                continue
            if mask[reg] & (nodes[first].rd | nodes[first].wr) and reg != src:
                continue
            edits = {}
            delta = 0
            dirty = False
            for i in range(first, len(nodes)):
                n = nodes[i]
                if n.flow != "next" or n.kind == "label" or i in protected:
                    break
                if i > first and mask[reg] & (n.rd | n.wr):
                    break
                if i not in moves or moves[i][0] != key:
                    continue
                _, other, read = moves[i]
                repl = []
                if i == first and read:
                    repl.append(rl.make_ins("ld", reg, slot))
                if reg != other:
                    dst, value = (other, reg) if read else (reg, other)
                    repl.extend(rl.make_ins("ld", d, s) for d, s in zip(dst, value))
                dirty |= not read
                delta += rl._tstates(n) - sum(rl._tstates(x) for x in repl)
                edits[i] = repl
                if i == first:
                    continue
                spill = []
                if dirty and key in live[i + 1]:
                    spill.append(rl.make_ins("ld", slot, reg))
                gain = delta - sum(rl._tstates(x) for x in spill)
                if gain > 0:
                    choices.append((gain, first, i, dict(edits), spill))

    # Disjoint intervals keep the proof of available registers local.
    occupied = set()
    selected = {}
    for _, lo, hi, edits, spill in sorted(choices, key=lambda c: -c[0]):
        span = range(lo, hi + 1)
        if occupied.isdisjoint(span):
            occupied.update(span)
            selected.update(edits)
            selected[hi] = edits[hi] + spill
    return [x for i, n in enumerate(nodes) for x in selected.get(i, [n])]
