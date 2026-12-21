"""Partial register allocation over a control-flow graph of machine operations.

Instructions keep their explicit byte-register, flag and control effects. A
direct move to or from an eligible local gets a virtual operand. Other uses of
that slot require an up-to-date memory copy. A minimum cut places transfers
for one virtual operand and one physical register at a time.
"""
from collections import defaultdict, deque
from dataclasses import dataclass

from . import reglocals as rl


@dataclass(frozen=True)
class Slot:
    kind: str
    base: int
    width: int

    @property
    def memory(self):
        if self.kind == "x":
            return f"(IX{self.base:+d})"
        return f"(??AUTO+{self.base})"


@dataclass(frozen=True)
class Move:
    register: str
    read: bool  # read the slot, as opposed to defining it


def operands(nodes, variables):
    """Map private bytes to virtual operands. A shared word moves as one unit."""
    owners = {}
    bad = set()
    objects = []
    for v in variables:
        if v.kind == "x" and not -128 <= v.base <= 128 - v.size:
            continue
        # IX moves address one byte at a time. Wider shared integers
        # have separate 16-bit transfers, all invalidated by an escape.
        width = 1 if v.kind == "x" else min(v.size, 2)
        units = set()
        for i in range(v.size):
            key = v.kind, v.base + i
            slot = Slot(v.kind, v.base + i - i % width, width)
            units.add(slot)
            if key in owners:
                bad.update((slot, owners[key]))
            owners[key] = slot
        objects.append(units)
    uses = defaultdict(dict)
    for i, n in enumerate(nodes):
        for k, op in enumerate(n.ops):
            loc = rl._slot_of(op)
            if not loc:
                addr = rl._AUTO_IMM.fullmatch(op)
                if addr:
                    bad.add(owners.get(("a", int(addr[1] or 0))))
                elif rl._AUTO_ANY.search(op):
                    raise rl.Bail("computed shared address")
                elif rl._IX_ANY.search(op):
                    bad.update(s for s in owners.values() if s.kind == "x")
                continue
            r = n.ops[1-k].upper() if n.op == "ld" and len(n.ops) == 2 else ""
            width = 2 if r in (*rl._R16, "IX", "IY", "SP") else 1
            for j in range(width):
                slot = owners.get((loc[0], loc[1]+j))
                if slot is not None:
                    full = (loc[1] == slot.base and width == slot.width
                            and r in (*rl._R8, *rl._R16))
                    uses[slot][i] = Move(r, k == 1) if full else None
    for units in objects:
        if not units.isdisjoint(bad):
            bad.update(units)
    return {s: u for s, u in uses.items() if s not in bad and
            any(m and m.read for m in u.values())}


class Program:
    def __init__(self, nodes, variables, size):
        self.nodes = nodes
        self.size = size
        self.succ = rl.build_cfg(nodes)
        self.protected = rl._dollar_span(nodes)
        self.uses = operands(nodes, variables)
        self.weight = ([1] * len(nodes) if size else
                       [max(1, round(4*w)) for w in rl.loop_weights(nodes, self.succ)])
        self.live = rl.liveness(nodes, self.succ, rl.ALL7)
        self.flags = rl.flags_liveness(nodes, self.succ)
        self.pred = [[] for _ in nodes]
        for i, row in enumerate(self.succ):
            for dest in row:
                if dest < len(nodes):
                    self.pred[dest].append(i)

    @classmethod
    def parse(cls, lines, variables, env, size):
        if any("__UC80_" in s for s in lines):
            raise rl.Bail("assembly barrier")
        nodes = rl.parse(lines, env)
        for n in nodes:
            if n.kind == "data" or n.flow == "stop":
                raise rl.Bail("indirect control flow")
            if n.op in ("ldi", "ldd"):
                n.rd |= rl.B | rl.C
        return cls(nodes, variables, size)

    def value_range(self, slot):
        """Live edges and participating operations, stopping at full definitions."""
        refs = self.uses[slot]
        live = {i for i, ref in refs.items() if not ref or ref.read}
        todo = list(live)
        active = set(live)
        while todo:
            j = todo.pop()
            for i in self.pred[j]:
                if i in active:
                    continue
                active.add(i)
                if i not in refs:
                    live.add(i)
                    todo.append(i)
        return live, active

    def price(self, seq):
        return sum(n.size if self.size else rl._tstates(n) for n in seq)


# A cut pays w when u is true and v is false. Compute the source side of
# the minimum cut by augmenting shortest paths in a sparse residual graph.
SOURCE, SINK = -1, -2
NEVER = 1 << 60


class Cut:
    def __init__(self):
        self.edges = defaultdict(dict)

    def edge(self, u, v, w):
        if u != v and w:
            self.edges[u][v] = self.edges[u].get(v, 0) + w
            self.edges[v].setdefault(u, 0)

    def solve(self):
        graph = self.edges
        while True:
            prev = {SOURCE: None}
            todo = deque([SOURCE])
            while todo and SINK not in prev:
                u = todo.popleft()
                for v, cap in graph[u].items():
                    if cap and v not in prev:
                        prev[v] = u
                        todo.append(v)
            if SINK not in prev:
                return set(prev)
            v, amount = SINK, NEVER
            path = []
            while v != SOURCE:
                u = prev[v]
                path.append((u, v))
                amount = min(amount, graph[u][v])
                v = u
            for u, v in path:
                graph[u][v] -= amount
                graph[v][u] += amount


def mask(reg):
    return sum(rl.BYTE_BIT[c.lower()] for c in reg)


def copies(dst, src):
    # Pairs are either identical or entirely disjoint.
    return [rl.make_ins("ld", d, s) for d, s in zip(dst, src) if d != s]


def transfer(slot, reg, load):
    """A byte at an absolute address must pass through A."""
    via = "A" if slot.width == 1 and slot.kind == "a" else reg
    if load:
        return [rl.make_ins("ld", via, slot.memory), *copies(reg, via)]
    return [*copies(via, reg), rl.make_ins("ld", slot.memory, via)]


def same_value(ir, refs, live, reg, bits):
    """Prove the baseline register contains the slot on every incoming path.

    Start with no facts. A read into or store from the register establishes
    equality. A clobber of either side kills it. At a join require all edges,
    including back edges. The entry also has an implicit, unknown predecessor.
    """
    same = set()
    after = {i for i, m in refs.items() if m and m.register == reg}
    todo = list(after)
    while todo:
        for j in ir.succ[todo.pop()]:
            if not j or j not in live or j in same or not after.issuperset(ir.pred[j]):
                continue
            same.add(j)
            if (j not in refs and ir.nodes[j].flow != "call"
                    and not ir.nodes[j].wr & bits):
                after.add(j)
                todo.append(j)
    return same


def schedule(ir, slot, live, active, reg):
    """Find the cheapest valid placement for a given slot and physical home.

    At instruction i, R=2*i means the register is valid. D=R+1 means it can
    be dirty, so D implies R. Memory-only is (0,0), clean is (1,0), and a
    register definition forces (1,1). A transition into R pays for a reload,
    and leaving D pays for a spill. No transition is needed across a dead edge.
    """
    refs = ir.uses[slot]
    bits = mask(reg)
    same = same_value(ir, refs, live, reg, bits)
    graph = Cut()
    changes = {}
    for i in active:
        n = ir.nodes[i]
        r = 2*i
        graph.edge(r+1, r, NEVER)
        move = refs.get(i)
        shared = move and move.register == reg
        # A coalesced load or store preserves the original scratch value.
        # Every other overlapping use must already hold the same value.
        conflict = not shared and (n.wr & bits or
                                   (ir.live[i] & bits and i not in same))
        if (i in ir.protected or n.flow == "call" or conflict
                or (i in refs and not move)):
            graph.edge(r, SINK, NEVER)
        elif move:
            old = move.register
            if not move.read:
                graph.edge(r, r+1, NEVER)
            seq = copies(old, reg) if move.read else copies(reg, old)
            gain = ir.weight[i] * (ir.price([n]) - ir.price(seq))
            if gain >= 0:
                graph.edge(SOURCE, r, gain)
            else:
                graph.edge(r, SINK, -gain)
            changes[i] = seq
    if not changes:
        return

    load, store = (transfer(slot, reg, read) for read in (True, False))
    reload_cost, spill_cost = ir.price(load), ir.price(store)
    transitions = []
    for j in live:
        for i in (ir.pred[j] if j else [-1, *ir.pred[0]]):
            # A move before a label belongs only to its fall-through edge.
            # Never put edge code on a taken branch or inside a $+k span.
            can_move = (i == j-1 and j not in ir.protected and
                        (i == -1 or ir.nodes[i].flow in ("next", "call") or
                         ir.nodes[i].flow == "branch" and ir.succ[i][0] != j))
            if len(load) > 1 and ir.live[j] & rl.A:
                can_move = False
            weight = min(ir.weight[i], ir.weight[j]) if i >= 0 else ir.weight[j]
            up = 0 if j in same else (weight * reload_cost if can_move else NEVER)
            down = weight * spill_cost if can_move else NEVER
            # At the entry i=-1 gives the fixed false register node (SINK).
            graph.edge(2*j, 2*i, up)
            if i >= 0:
                graph.edge(2*i+1, 2*j+1, down)
            transitions.append((i, j, up, down))

    chosen = graph.solve()
    if not any(2*i in chosen for i in changes):
        return
    prefix = {}
    for i, j, up, down in transitions:
        if 2*j in chosen and 2*i not in chosen and up:
            assert up < NEVER
            prefix[j] = load
        if i >= 0 and 2*i+1 in chosen and 2*j+1 not in chosen:
            assert down < NEVER
            prefix[j] = store
    result = []
    for i, n in enumerate(ir.nodes):
        replace = i in changes and 2*i in chosen
        moves = prefix.get(i, []) + (changes[i] if replace else [])
        if ir.flags[i] and any(
                set(rl._FLAG_LIST).intersection(rl._effect(m.op, ",".join(m.ops)).writes)
                for m in moves):
            raise rl.Bail("transfer would clobber live flags")
        result.extend(moves)
        if not replace:
            result.append(n)
    return result


def allocate(lines, variables, env, size):
    """Recompute liveness after each accepted assignment. Keep ordinary code on ties."""
    if not variables or rl._effect is None:
        return lines
    try:
        ir = Program.parse(lines, variables, env, size)
        if not ir.uses:
            return lines
        original = ir.nodes
        price = rl.cost(ir.nodes, ir.succ)[int(size)]
        # Prefer the most expensive remaining virtuals. Within an assignment
        # compare the complete schedules, including entry and exit transfers.
        order = sorted(ir.uses, key=lambda s: -sum(
            ir.weight[i] * ir.price([ir.nodes[i]]) for i, ref in ir.uses[s].items() if ref))
        for slot in order:
            if slot not in ir.uses:
                continue
            live, active = ir.value_range(slot)
            best = None
            for reg in (("HL", "DE", "BC") if slot.width == 2 else rl._R8):
                candidate = schedule(ir, slot, live, active, reg)
                if candidate is not None:
                    cost = rl.cost(candidate)[int(size)]
                    if cost < price:
                        price, best = cost, candidate
            if best is not None:
                ir = Program(best, variables, size)
        return lines if ir.nodes is original else rl.render(ir.nodes)
    except rl.Bail:
        return lines
