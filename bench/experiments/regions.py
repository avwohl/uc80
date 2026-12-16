"""Try keeping a non-escaping local in a free register for just one loop."""

from dataclasses import replace

from . import reglocals as rl


def _select(nodes, succ, live, lo, hi, variables, env):
    # Entry by fall-through only. No branch can bypass the initial load.
    if any(lo <= dest <= hi for i, edges in enumerate(succ)
           if not lo <= i <= hi for dest in edges
           if not (i == lo - 1 and dest == lo and nodes[i].flow == "next")):
        return
    used = live[lo]
    slots = set()
    for n in nodes[lo:hi + 1]:
        used |= n.rd | n.wr
        for op in n.ops:
            if loc := rl._slot_of(op):
                slots.add(loc)
    choices = []
    for v in variables:
        if not any((v.kind, v.base+j) in slots for j in range(v.size)):
            continue
        if any(rl._AUTO_IMM.match(op) and v.kind == "a" and
               v.base <= int(rl._AUTO_IMM.match(op)[1] or 0) < v.base+v.size
               for n in nodes for op in n.ops):
            continue
        reg = next((r for r in (["BC", "DE"] if v.size == 2 else "CBED")
                    if not replace(v, reg=r).mask() & used), None)
        if not reg or v.size != v.nbytes:
            continue
        var = replace(v, reg=reg)
        region = nodes[lo:hi+1]
        new = []
        changed = False
        delta = 0
        try:
            for n in region:
                if not any(rl._slot_of(op) for op in n.ops):
                    new.append(n)
                    continue
                moves = rl._rewrite_one(n, [var], env)
                if moves == [n]:
                    new.append(n)
                    continue
                if any(m.vw for m in moves):
                    changed = True
                delta += rl._tstates(n) - sum(rl._tstates(m) for m in moves)
                new.extend(moves)
        except rl.Reject:
            continue
        # One fallthrough exit for a modified value. Read-only variables
        # need no writeback and allow early exits.
        if changed and (not nodes[hi].cond or any(
                dest < lo or dest > hi for edges in succ[lo:hi] for dest in edges)):
            continue
        if v.kind == "a":
            parts = [(reg, f"(??AUTO+{v.base})")]
        else:
            parts = [(r, f"(IX{v.base+i:+d})") for i,r in enumerate(reg[::-1])]
        load = [rl.make_ins("ld", r, slot) for r,slot in parts]
        store = [rl.make_ins("ld", slot, r) for r,slot in parts] if changed else []
        gain = rl.LOOP_BASE * delta - sum(rl._tstates(n) for n in load + store)
        if gain > 0:
            choices.append((gain, load + new + store))
    if choices:
        return max(choices, key=lambda x: x[0])[1]


def promote(lines, variables, env):
    if not variables or any("$" in ln or "__UC80_" in ln for ln in lines):
        return lines
    try:
        nodes = rl.parse(lines, env)
        if any(n.kind == "data" or n.flow in ("stop", "return") for n in nodes):
            return lines
        succ = rl.build_cfg(nodes)
        # Assume all result bytes live on a tail call.
        live = rl.liveness(nodes, succ, rl.ALL7)
        last = len(nodes)
        for hi in reversed(range(len(nodes))):
            for lo in succ[hi]:
                if hi >= last or lo >= hi or nodes[lo].kind != "label":
                    continue
                new = _select(nodes, succ, live, lo, hi, variables, env)
                if new:
                    nodes[lo:hi+1] = new
                    last = lo
        return rl.render(nodes) if last < len(nodes) else lines
    except rl.Bail:
        return lines
