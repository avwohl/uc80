"""Try dropping pair operations whose upper bits are never consumed."""

from . import peep_flow as flow


def narrow(rs):
    live, _ = flow._liveness(rs)
    changed = False
    for i, ins in enumerate(rs):
        if ins.kind != "ins" or ins.dead:
            continue
        ops = [op.lower() for op in ins.ops]
        if ins.op == "ld" and ops[0] in flow._PAIRS:
            # Of the two immediate bytes only one is needed.
            n = flow._int_of(ops[1])
            if n is None or not -32768 <= n <= 65535:
                continue
            hi, lo = flow._PAIRS[ops[0]]
            need = live[i] & flow._mask((hi, lo))
            if need in (flow._BIT[hi], flow._BIT[lo]):
                reg = hi if need == flow._BIT[hi] else lo
                value = n >> 8 if reg == hi else n
                ins.line = f"\tld\t{reg.upper()},{value & 255}"
                changed = True
            continue
        # In a right shift by k followed by a mask, if the mask clears
        # the top k bits the source of those bits cannot affect the result.
        # The final AND also overwrites flags. Only A may be observed.
        if ins.op not in ("srl", "sra") or ops[0] not in flow._REG8 or ops[0] == "a":
            continue
        j = i
        while (j+1 < len(rs) and rs[j].op == ins.op and rs[j].ops == ins.ops
               and rs[j+1].op == "rra" and not (rs[j].dead or rs[j+1].dead)):
            j += 2
        count = (j-i)//2
        if not 1 <= count <= 7 or j >= len(rs) or live[j-1] & flow._BIT[ops[0]]:
            continue
        mask = rs[j]
        if mask.op != "and" or len(mask.ops) != 1:
            continue
        n = flow._int_of(mask.ops[0])
        if n is None or n < 0 or n >= 1 << (8-count):
            continue
        for k in range(i, j, 2):
            rs[k].dead = True
        changed = True
    return changed
