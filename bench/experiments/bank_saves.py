"""Replace local balanced Z80 stack saves with a pair of bank exchanges.

Only for a closed compiler experiment with an available alternate bank.
No values in that bank survive a call or a change of control flow.
"""
from . import reglocals as rl


BANK = frozenset("bcdehl")
ACC = frozenset(("a", *rl._FLAG_LIST))
PAIRS = {"BC", "DE", "HL"}
SIMPLE = frozenset("ld inc dec add adc sub sbc cp and or xor cpl neg bit set res "
                   "rl rla rlc rlca rr rra rrc rrca sla srl sra ex scf ccf".split())


def excluded(code):
    blocked = set()
    name = None
    for line in code.splitlines():
        mark = rl._FN_MARK.match(line)
        if mark:
            name = mark[1]
        if "__UC80_" in line or "#noopt" in line:
            blocked.add(name)
    return blocked


def replacement(nodes, lo, hi, pairs, live, flags, small):
    """The region is a run of pushes, a stack-free body and matching pops."""
    bank = ACC if pairs == ["AF"] else BANK
    saved = set().union(*(set(p.lower()) for p in pairs))
    if bank == ACC:
        saved = ACC
    # A single pair is a speed improvement only. It saves no bytes.
    if small and len(pairs) == 1:
        return
    exchange = "\tex\tAF,AF'" if bank == ACC else "\texx"
    text = [exchange]
    written = set()
    for i in range(lo + len(pairs), hi - len(pairs)):
        n = nodes[i]
        if n.kind != "ins" or n.flow != "next" or n.op not in SIMPLE:
            return
        eff = rl._effect(n.op, ",".join(n.ops))
        if eff.swap_de_hl:
            return
        if "sp" in eff.writes:
            return
        if "sp" in eff.reads:
            # The original address points at or above the old top of
            # stack. Keep the same address with fewer bytes pushed.
            if (i == lo + len(pairs) or n.op != "add" or n.ops != ["HL", "SP"]
                    or flags[i+1]):
                return
            prev = nodes[i-1]
            if (prev.op != "ld" or prev.ops[0] != "HL" or not prev.ops[1].isdigit()
                    or not 2 * len(pairs) <= int(prev.ops[1]) <= 32767):
                return
            text[-1] = f"\tld\tHL,{int(prev.ops[1]) - 2 * len(pairs)}"
        if (eff.reads & bank) - written:
            return
        written.update(eff.writes & bank)
        text.append(n.text)
    if not written & saved:
        return
    if any(live[hi] & rl.BYTE_BIT[r] for r in written - saved):
        return
    return text + [exchange]


def function(lines, small):
    if not any(s.lstrip().lower().startswith("push") for s in lines):
        return
    nodes = rl.parse(lines, rl.Env())
    if len(nodes) != len(lines):
        return
    for n in nodes:
        if (n.kind == "data" or n.flow == "stop" or "$" in n.text
                or n.op in ("rst", "exx") or "'" in n.text):
            return
        if n.op in ("ldi", "ldd"):
            n.rd |= rl.B | rl.C
        if n.kind == "ins":
            n.ops = [o.upper() for o in n.ops]
    succ = rl.build_cfg(nodes)
    live = rl.liveness(nodes, succ, rl.ALL7)
    flags = rl.flags_liveness(nodes, succ)
    changes = []
    i = 0
    while i < len(nodes):
        lo = i
        n = nodes[i]
        i += 1
        if n.op != "push" or n.ops[0] not in PAIRS | {"AF"}:
            continue
        pairs = [n.ops[0]]
        k = i
        if pairs[0] != "AF":
            while (k < len(nodes) and nodes[k].op == "push"
                   and nodes[k].ops[0] in PAIRS and nodes[k].ops[0] not in pairs):
                pairs.append(nodes[k].ops[0])
                k += 1
        while k < len(nodes) and nodes[k].op in SIMPLE:
            k += 1
        hi = k + len(pairs)
        if hi > len(nodes) or any(pop.op != "pop" or pop.ops != [pair]
                                  for pop, pair in zip(nodes[k:hi], reversed(pairs))):
            continue
        text = replacement(nodes, lo, hi, pairs, live, flags, small)
        if text:
            changes.append((lo, hi, text))
            i = hi
    if changes:
        result = lines[:]
        for start, end, body in reversed(changes):
            result[start:end] = body
        return result


def optimize(code, small, blocked):
    lines = code.split("\n")
    start = None
    changes = []
    for i, line in enumerate(lines):
        m = rl._FN_MARK.match(line)
        if m:
            name = m[1]
            start = i+1 if name not in blocked else None
        elif start is not None and line.startswith("@" + name + "_ret:"):
            try:
                body = function(lines[start:i], small)
                if body:
                    changes.append((start, i, body))
            except rl.Bail:
                pass
            start = None
    for a, b, body in reversed(changes):
        lines[a:b] = body
    return "\n".join(lines)
