"""Experimental loop register allocation at the last machine-code stage.

Give a private slot one physical home at each block boundary, including the
back edge. Between boundaries allocate the original temporaries and the slot
as aliases of value numbers. The physical home can serve as scratch there.
"""
from dataclasses import dataclass

from . import joint_ir as j
from . import reglocals as rl


Z = 1 << rl._FLAG_LIST.index("fz")
REGS = j.BYTES + j.PAIRS + ("IX", "IY", "SP") + j.INDIRECT
LIMIT = 128


def mask(reg):
    return sum(rl.BYTE_BIT[c.lower()] for c in reg)


def normal(n):
    """Canonicalize only physical operands. Preserve source label spelling."""
    if n.kind == "ins" and n.flow == "next":
        n.ops = [s.upper() if s.upper() in REGS else s for s in n.ops]
    return n


@dataclass(frozen=True)
class Slot:
    kind: str
    base: int
    width: int

    def addr(self, offset=0):
        x = self.base + offset
        return f"(IX{x:+d})" if self.kind == "x" else f"(??AUTO+{x})"

    def transfer(self, reg, store):
        """IX is byte addressed, absolute word loads use little endian."""
        def move(dst, src):
            return j.instruction("ld", src, dst) if store else j.instruction("ld", dst, src)

        if self.kind == "x":
            return [move(r, self.addr(k)) for k, r in enumerate(reversed(reg))]
        if self.width == 2:
            return [move(reg, self.addr())]
        out = [move("A", self.addr()), move(reg, "A")]
        return out[::-1] if store else out


def private_slots(nodes, variables):
    """Index every access. Any unmodelled alias rules out the affected slot."""
    owner, bad, refs = {}, set(), {}
    for v in variables:
        if v.nbytes != v.size or v.size not in (1, 2):
            continue
        if v.kind == "x" and not -128 <= v.base <= 128 - v.size:
            continue
        slot = Slot(v.kind, v.base, v.size)
        refs[slot] = {}
        for k in range(v.size):
            loc = v.kind, v.base + k
            if loc in owner:
                bad.update((slot, owner[loc]))
            owner[loc] = slot
    for i, n in enumerate(nodes):
        for k, op in enumerate(n.ops):
            loc = rl._slot_of(op)
            if not loc:
                addr = rl._AUTO_IMM.fullmatch(op)
                if addr:
                    bad.add(owner.get(("a", int(addr[1] or 0))))
                elif rl._AUTO_ANY.search(op):
                    # Includes expressions referring to a subobject.
                    bad.update(s for s in refs if s.kind == "a")
                continue
            width = 1
            if n.op == "ld" and n.ops[1-k] in j.PAIRS + ("IX", "IY", "SP"):
                width = 2
            for offset in range(width):
                s = owner.get((loc[0], loc[1]+offset))
                if s is None:
                    continue
                if loc[1] < s.base or loc[1]+width > s.base+s.width:
                    bad.add(s)
                else:
                    refs[s][i] = k, s.width - (loc[1]-s.base) - width, width
    valid = {s: uses for s, uses in refs.items() if uses and s not in bad}
    # Stack words accessed exclusively by byte can also be split.
    for s, uses in refs.items():
        if s in valid and s.kind == "x" and s.width == 2 and all(v[2] == 1 for v in uses.values()):
            for offset in range(2):
                half = {k: (side, 0, 1) for k, (side, start, _) in uses.items()
                        if start == 1 - offset}
                if half:
                    valid[Slot("x", s.base + offset, 1)] = half
    return valid


def selectable(n, ref):
    return j.supported(n) or (ref is not None and n.op in j.UNARY
                              and len(n.ops) == 1 and ref[2] == 1)


class Values(j.Trace):
    """Word increments are modulo 65536 and preserve all flags."""
    def __init__(self, numbers):
        super().__init__(numbers)
        self.inverse = {}

    def value(self, key, width):
        op = key[0]
        if width == 2 and op in ("inc", "dec"):
            if key in self.inverse:
                return self.inverse[key]
            out = super().value(key, width)
            self.inverse[("dec" if op == "inc" else "inc", out)] = key[1]
            return out
        return super().value(key, width)


def assign(layout, path, target, reg, live, trace):
    """Pay for parallel copies and allow a deferred increment of the home."""
    options = [(layout, path)]
    if reg in j.PAIRS:
        for op in ("inc", "dec"):
            val = trace.value((op, j.register(layout, reg)), 2)
            if val == j.register(target, reg):
                options.append((j.put(layout, reg, val), path.add(j.instruction(op, reg))))
    for state, prefix in options:
        complete = j.restore(state, target, live, prefix)
        if complete is not None:
            yield complete


def select(nodes, uses, reg, live_out, small):
    """Interpret one block with a virtual slot, then replay the physical code."""
    trace = Values({})
    logical = j.ENTRY
    slot = j.register(logical, reg)
    paths = {logical: j.Path()}
    recipes = {}
    required = [k for k, r in enumerate(j.BYTES) if mask(r) & (live_out | mask(reg))]
    future = [live_out] * len(nodes)
    for k in range(len(nodes)-1, 0, -1):
        future[k-1] = nodes[k].rd | (future[k] & ~nodes[k].wr)
    for i, n in enumerate(nodes):
        before = logical
        writes = trace.writes
        if i in uses:
            side, start, width = uses[i]
            val = slot[start:start+width]
            if n.op == "ld":
                r = n.ops[1-side]
                if r not in j.BYTES + j.PAIRS or len(r) != width:
                    return
                if side == 0:
                    slot = slot[:start] + j.register(logical, r) + slot[start+width:]
                else:
                    logical = j.put(logical, r, val)
                # Aliasing costs nothing. Also keep a materialized copy if
                # a later operation needs a specific physical register.
                dst = r if side else reg[start:start+width]
                want = j.register(logical, r)
                choices = dict(paths)
                for layout, path in paths.items():
                    target = j.put(layout, dst, want)
                    copy = j.restore(layout, target, [j.INDEX[x] for x in dst], path)
                    if copy and (target not in choices or copy.rank(small) < choices[target].rank(small)):
                        choices[target] = copy
                paths = dict(sorted(choices.items(), key=lambda item: item[1].rank(small))[:j.WIDTH])
                continue
            if n.op in j.ALU and side == len(n.ops)-1 and width == 1:
                # Use a temporary logical operand without changing B.
                if len(n.ops) == 2 and n.ops[0] != "A":
                    return
                before = j.put(logical, "B", val)
                n = j.instruction(n.op, *n.ops[:-1], "B")
                logical = j.put(trace.execute(before, n), "B", j.register(logical, "B"))
            elif n.op in j.UNARY and width == 1:
                before = j.put(logical, "B", val)
                n = j.instruction(n.op, "B")
                changed = trace.execute(before, n)
                slot = slot[:start] + j.register(changed, "B") + slot[start+1:]
                after = changed
            else:
                return
        else:
            logical = trace.execute(before, n)
        if writes != trace.writes:
            recipes.clear()
        if n.op == "ld" and n.ops[0] in j.BYTES and n.ops[1] not in j.BYTES:
            recipes.setdefault(j.register(logical, n.ops[0]), []).append(
                j.address(before, n.ops[1]))
        if i not in uses or n.op not in j.UNARY:
            after = logical
        choices = {}
        for layout, path in paths.items():
            forms = j.variants(n, before, after, recipes, layout)
            if n.op in ("inc", "dec") and n.ops[0] in j.PAIRS:
                # A later use may prefer the old address. The final replay
                # checks whether the increment really can be delayed.
                forms = [(layout, None), *forms]
            for out, form in forms:
                alt = path.add(form)
                if out not in choices or alt.rank(small) < choices[out].rank(small):
                    choices[out] = alt
        if not choices:
            return
        if len(choices) > j.WIDTH:
            target = j.put(logical, reg, slot)

            def score(layout):
                cost, secondary = choices[layout].rank(small)
                moves = sum(layout[k] != target[k] for k in required)
                missing = sum(x not in layout for x in slot)
                # A live temporary is worth more than a cheap copy that
                # strands its next use, especially for the accumulator.
                missing += 4 * sum(logical[k] not in layout
                                   and (k == 0 or (logical[k],) not in recipes)
                                   for k in needed)
                return cost + (1 if small else 4) * (moves + missing), secondary

            needed = [k for k, r in enumerate(j.BYTES) if future[i] & mask(r)]
            choices = {x: choices[x] for x in sorted(choices, key=score)[:j.WIDTH]}
        paths = choices
    target = j.put(logical, reg, slot)
    plans = (p for layout, path in paths.items()
             for p in assign(layout, path, target, reg, required, trace))
    best = min(plans, key=lambda p: p.rank(small), default=None)
    if best is None:
        return
    replay = Values(trace.numbers)
    final = j.ENTRY
    for n in best.nodes:
        final = replay.execute(final, n)
    if replay.effects == trace.effects and all(final[k] == target[k] for k in required):
        return list(best.nodes)


def word_step(nodes, i, slot, pred, live, flags):
    """Recover a conditional carry/borrow into the high byte of an IX word."""
    if slot.kind != "x" or slot.width != 2 or i + 6 > len(nodes):
        return
    load, alu, store, skip, high, join = nodes[i:i+6]
    if not (load.op == store.op == "ld" and load.ops == ["A", slot.addr()]
            and store.ops == [slot.addr(), "A"] and skip.op in ("jr", "jp")
            and join.kind == "label" and skip.ops == ["NC", join.label]
            and high.ops == [slot.addr(1)]
            and (alu.op, alu.ops, high.op) in (("sub", ["1"], "dec"),
                                              ("add", ["A", "1"], "inc"))
            and pred[i+5] == [i+3, i+4] and not live[i+6] & rl.A and not flags[i+6]):
        return
    return high.op


def equal_bytes(nodes, end, live, flags, zeros):
    """A zero-extended word equality can consume just the two low bytes."""
    if len(nodes) < 3 or live[end] & (rl.H | rl.L | rl.A) or flags[end] != Z:
        return nodes
    high, clear, sub = nodes[-3:]
    if (high.op == "ld" and high.ops == ["H", "0"]
            and clear.op == "or" and clear.ops == ["A"]
            and sub.op == "sbc" and sub.ops[0] == "HL"
            and sub.ops[1] in ("BC", "DE") and sub.ops[1][0] in zeros):
        return nodes[:-3] + [j.instruction("ld", "A", "L"), j.instruction("cp", sub.ops[1][1])]
    return nodes


def price(nodes, small):
    return sum(n.size if small else rl._tstates(n) for n in nodes if n.kind == "ins")


class Flow:
    def __init__(self, lines, variables, result):
        nodes = self.nodes = [normal(n) for n in rl.parse(lines, rl.Env())]
        self.written = 0
        for n in nodes:
            if (n.kind == "data" or n.flow == "stop" or "HJUNK" in n.text
                    or "$" in n.text or n.op in ("rst", "exx")):
                raise rl.Bail("nonlocal control or byte-span dependency")
            if n.op in ("ldi", "ldd"):
                n.rd |= rl.B | rl.C
            if n.flow != "call":
                self.written |= n.wr
        self.succ = rl.build_cfg(nodes)
        self.pred = [[] for _ in range(len(nodes)+1)]
        for i, edges in enumerate(self.succ):
            for k in edges:
                self.pred[k].append(i)
                if k == len(nodes) and nodes[i].flow in ("branch", "jump"):
                    # A tail transfer may need any register as an argument.
                    result = rl.ALL7
        rl.tighten_swaps(nodes, self.succ, result)
        self.live = rl.liveness(nodes, self.succ, result)
        self.flags = rl.flags_liveness(nodes, self.succ)
        self.refs = private_slots(nodes, variables)

    def loops(self):
        """One fallthrough entry, one common continuation, no internal calls."""
        for end, edges in enumerate(self.succ):
            for start in edges:
                if not (start < end and end-start <= LIMIT and self.nodes[start].kind == "label"):
                    continue
                if any(i < start or i > end for k in range(start, end+1)
                       for i in self.pred[k] if not (k == start and i == start-1
                                                  and self.nodes[i].flow in ("next", "branch")
                                                  and self.succ[i].count(start) == 1)):
                    continue
                if any(n.flow == "call" or n.op == "djnz" for n in self.nodes[start:end+1]):
                    continue
                if any(k < start or k > end+1 for i in range(start, end+1)
                       if self.nodes[i].flow != "return" for k in self.succ[i]):
                    continue
                yield start, end

    def invariant_zeros(self, start, end):
        written = 0
        for n in self.nodes[start:end+1]:
            written |= n.wr
        zeros = set()
        for i in range(start-1, -1, -1):
            n = self.nodes[i]
            if n.flow not in ("next", "branch") or n.kind == "label" and self.pred[i] != [i-1]:
                break
            if n.op == "ld" and n.ops[1] == "0" and n.ops[0] in j.BYTES + j.PAIRS:
                zeros.update(r for r in n.ops[0] if not written & mask(r))
            written |= n.wr
        return zeros

    def plan(self, start, end, slot, reg, refs, zeros, small, label):
        home = mask(reg)
        live = self.live
        if home & (live[start] | live[end+1] | ~self.written):
            return
        use_a = slot.kind == "a" and slot.width == 1
        if use_a and live[start] & rl.A:
            return
        nodes = self.nodes
        if slot.kind == "x" and any("IX" in n.ops for n in nodes[start:end+1]):
            return
        init = slot.transfer(reg, False)
        body = []
        dirty = False
        i = start
        while i <= end:
            n = nodes[i]
            if i in refs:
                step = word_step(nodes, i, slot, self.pred, live, self.flags)
                if step and i+5 <= end:
                    if (live[i] | live[i+6]) & home:
                        return
                    body.append(j.instruction(step, reg))
                    dirty = True
                    i += 6
                    continue
            if n.flow == "return" and not n.cond:
                body.append(n)
                i += 1
                continue
            if not selectable(n, refs.get(i)):
                if i in refs or (live[i] | n.wr | n.rd) & home:
                    return
                body.append(n)
                i += 1
                continue
            a = i
            part_refs = {}
            conflict = False
            while i <= end and selectable(nodes[i], refs.get(i)):
                if i in refs:
                    if i > a and word_step(nodes, i, slot, self.pred, live, self.flags):
                        break
                    part_refs[i-a] = refs[i]
                    dirty |= (nodes[i].op == "ld" and refs[i][0] == 0
                              or nodes[i].op in j.UNARY)
                conflict |= bool(nodes[i].wr & home)
                i += 1
            part = nodes[a:i]
            leaving = i <= end and nodes[i].flow == "return" and not nodes[i].cond
            if leaving and not part_refs and not (live[a] & home):
                body.extend(part)
                continue
            if part_refs or conflict:
                if (live[a] | live[i]) & home:
                    return
                source = equal_bytes(part, i, live, self.flags, zeros)
                replacement = select(source, part_refs, reg, live[i], small)
                if replacement is None:
                    return
                part = replacement
            body.extend(part)
        # A path returning directly from the loop cannot observe a private
        # local. All continuing paths must restore a modified slot.
        finish = []
        if dirty:
            if use_a and live[end+1] & rl.A:
                return
            finish = slot.transfer(reg, True)
            if any(end+1 in self.succ[k] and self.nodes[k].flow in ("jump", "branch")
                   for k in range(start, end+1)):
                if end+1 >= len(nodes) or nodes[end+1].kind != "label":
                    return
                target = nodes[end+1].label
                body = [j.instruction(n.op, *n.ops[:-1], label)
                        if n.flow in ("jump", "branch") and n.target == target else n
                        for n in body]
                finish = rl.parse([label + ":"], rl.Env()) + finish
        candidate = init + body + finish
        if any(n.wr & ~self.written for n in candidate):
            return
        original = nodes[start:end+1]
        # Avoid growing relative spans and penalize transfers even for speed.
        saved = price(original, True) - price(candidate, True)
        if saved < 0:
            return
        gain = saved if small else (4 * (price(original, False) - price(body, False))
                                    - price(init + finish, False))
        if gain > 0:
            return gain, saved, candidate

    def rewrite(self, small, serial):
        claimed = set()
        changes = []
        for start, end in self.loops():
            if not claimed.isdisjoint(range(start, end+1)):
                continue
            best = None
            zeros = self.invariant_zeros(start, end)
            for slot, uses in self.refs.items():
                refs = {k: v for k, v in uses.items() if start <= k <= end}
                if not refs or not any(self.nodes[k].op != "ld" or v[0] for k, v in refs.items()):
                    continue
                for reg in (j.PAIRS if slot.width == 2 else tuple("BCDEHL")):
                    plan = self.plan(start, end, slot, reg, refs, zeros, small,
                                     f"@LSAVE{serial[0]}")
                    if plan and (best is None or plan[:2] > best[:2]):
                        best = plan
            if best:
                claimed.update(range(start, end+1))
                changes.append((start, end, best[2]))
                serial[0] += 1
        if not changes:
            return
        result = self.nodes[:]
        for a, b, repl in sorted(changes, reverse=True):
            result[a:b+1] = repl
        return rl.render(result)


def optimize(code, slots, small):
    lines = code.split("\n")
    changes = []
    serial = [0]
    if "@LSAVE" in code.upper():
        return code
    start = 0
    for i, line in enumerate(lines):
        mark = rl._FN_MARK.match(line)
        if mark:
            name = mark[1]
            start = i+1
        elif start and line.startswith("@" + name + "_ret:"):
            if name in slots and slots[name][0]:
                try:
                    flow = Flow(lines[start:i], *slots[name])
                    new = flow.rewrite(small, serial)
                    if new is not None:
                        changes.append((start, i, new))
                except rl.Bail:
                    pass
            start = 0
    for first, last, replacement in reversed(changes):
        lines[first:last] = replacement
    return "\n".join(lines)
