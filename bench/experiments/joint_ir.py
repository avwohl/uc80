"""Choose Z80 operands and physical homes together in a straight-line region.

The ordinary compiler has already rotated loops and shared repeated code.
Value numbers describe the original computation. Search keeps several possible
physical layouts, then independently interprets the chosen instructions and
compares all observable effects before replacing a region.
"""
from dataclasses import dataclass
from functools import lru_cache
import re

from . import reglocals as rl

BYTES = tuple("ABCDEHL")
PAIRS = ("BC", "DE", "HL")
INDEX = {r: i for i, r in enumerate(BYTES)}
ENTRY = tuple(range(len(BYTES)))
INDIRECT = ("(BC)", "(DE)", "(HL)")
ALU = ("add", "adc", "sub", "sbc", "cp", "and", "or", "xor")
UNARY = ("inc", "dec", "rlc", "rrc", "rl", "rr", "sla", "sra", "srl")
INDEXED = re.compile(r"\(I[XY][+-]\d+\)")
CONSTANT = re.compile(r"(?:-?[0-9]+|[0-9][0-9A-Fa-f]*[Hh]|[_@?][\w@?]*(?:[+-]\d+)*)")
WIDTH = 8


def register(state, name):
    return tuple(state[INDEX[r]] for r in name)


def put(state, name, value):
    updated = list(state)
    for r, token in zip(name, value, strict=True):
        updated[INDEX[r]] = token
    return tuple(updated)


def homes(state, value):
    if len(value) == 1:
        return [r for r, x in zip(BYTES, state) if x == value[0]]
    return [p for p in PAIRS if register(state, p) == value]


def memory(op):
    return op.startswith("(") and op.endswith(")")


def literal(operand, width):
    if re.fullmatch(r"-?(?:0|[1-9][0-9]*)", operand):
        x = int(operand)
        if -(1 << (8*width-1)) <= x < (1 << (8*width)):
            return (x % (1 << (8*width))).to_bytes(width, "big")
    return None


def address(state, op):
    return register(state, op[1:-1]) if op in INDIRECT else op


def addresses(state, addr):
    if isinstance(addr, str):
        return [addr]
    return ["(" + p + ")" for p in homes(state, addr)]


def supported(n):
    if n.kind != "ins" or n.flow != "next" or "$" in n.text or ";" in n.text:
        return False
    op, args = n.op, n.ops
    for a in args:
        if (a not in BYTES + PAIRS + INDIRECT and not INDEXED.fullmatch(a)
                and not CONSTANT.fullmatch(a[1:-1] if memory(a) else a)):
            return False
    if op == "ld" and len(args) == 2:
        dst, src = args
        return (dst in BYTES + PAIRS or
                (memory(dst) and src in BYTES + PAIRS))
    if op == "ex":
        return args == ["DE", "HL"]
    if op in ("push", "pop"):
        return len(args) == 1 and args[0] in PAIRS
    if op in UNARY:
        return len(args) == 1 and (args[0] in BYTES or
                                   op in ("inc", "dec") and args[0] in PAIRS)
    if op in ALU:
        return (len(args) == 1 and args[0] not in PAIRS or
                len(args) == 2 and (args[0] == "A" and args[1] not in PAIRS
                                    or args[0] == "HL" and args[1] in PAIRS))
    return False


class Trace:
    """Value numbers for byte lanes, ordered memory effects and flag producers."""

    def __init__(self, numbers):
        self.numbers = numbers
        self.effects = []
        self.writes = 0
        self.cache = {}

    def value(self, key, width):
        return tuple(self.numbers.setdefault((key, i), len(self.numbers) + len(ENTRY))
                     for i in range(width))

    def read(self, state, operand, width):
        if operand in BYTES + PAIRS:
            return register(state, operand)
        if not memory(operand):
            data = literal(operand, width)
            if data:
                return tuple(self.value(("byte", b), 1)[0] for b in data)
            return self.value(("constant", operand, width), width)
        key = (address(state, operand), width)
        if key not in self.cache:
            self.cache[key] = self.value(("read", self.writes, key), width)
        return self.cache[key]

    def write(self, event):
        self.effects.append(event)
        self.writes += 1
        self.cache.clear()  # every write may alias any earlier load

    def execute(self, state, n):
        op, args = n.op, n.ops
        dst = args[0]
        if op == "ld":
            if memory(dst):
                val = register(state, args[1])
                loc = address(state, dst)
                self.write(("store", loc, val))
                self.cache[loc, len(val)] = val
                return state
            return put(state, dst, self.read(state, args[1], len(dst)))
        if op == "ex":
            return state[:3] + state[5:] + state[3:5]
        if op == "push":
            self.write(("push", register(state, dst)))
            return state
        if op == "pop":
            self.write(("pop",))
            return put(state, dst, self.value(("pop", self.writes), 2))
        if op in UNARY:
            event = (op, register(state, dst))
            if dst in PAIRS:
                return put(state, dst, self.value(event, 2))  # no flags
        else:
            dst = "A" if len(args) == 1 else dst
            event = (op, register(state, dst), self.read(state, args[-1], len(dst)))
        # Preserve the entire sequence of flag producers and their inputs.
        # This also preserves carry chains through intervening loads.
        self.effects.append(event)
        if op == "cp":
            return state
        return put(state, dst, self.value(("alu", len(self.effects), event), len(dst)))


@lru_cache(maxsize=8192)
def instruction(op, *args):
    return rl.make_ins(op, *args)


@lru_cache(maxsize=8192)
def cycles(n):
    return rl._tstates(n)


def byte_forms(state, token, recipes, dest):
    """An ALU source can use a register, immediate, (HL) or indexed operand."""
    yield from homes(state, token)
    for recipe in recipes.get(token, ()):
        for src in addresses(state, recipe):
            if not memory(src) or src == "(HL)" or INDEXED.fullmatch(src) or dest == "A":
                yield src


def variants(n, before, after, recipes, state):
    """Generate physical instruction forms that implement the same operation."""
    op, args = n.op, n.ops
    dst, src = args[0], args[-1]
    if op == "ld":
        if memory(dst):
            for loc in addresses(state, address(before, dst)):
                for r in homes(state, register(before, src)):
                    if (r in BYTES and r != "A" and loc != "(HL)"
                            and not INDEXED.fullmatch(loc)):
                        continue
                    yield state, instruction("ld", loc, r)
            return
        value = register(after, dst)
        yield state, None  # keep an alias or fold the read into a later use
        if dst in PAIRS:
            for p in PAIRS:
                yield put(state, p, value), instruction("ld", p, src)
        elif src in BYTES:
            for r in byte_forms(state, value, recipes, dst):
                if r != dst:
                    yield put(state, dst, value), instruction("ld", dst, r)
        else:
            for operand in addresses(state, address(before, src)):
                targets = ("A",) if (memory(operand) and operand != "(HL)"
                                      and not INDEXED.fullmatch(operand)) else BYTES
                for r in targets:
                    yield put(state, r, value), instruction("ld", r, operand)
    elif op == "ex":
        yield state, None
        yield state[:3] + state[5:] + state[3:5], n
    elif op == "push":
        for p in homes(state, register(before, dst)):
            yield state, instruction("push", p)
    elif op == "pop":
        for p in PAIRS:
            yield put(state, p, register(after, dst)), instruction("pop", p)
    elif op in UNARY:
        for r in homes(state, register(before, dst)):
            yield put(state, r, register(after, dst)), instruction(op, r)
    elif dst == "HL" and len(args) == 2:
        if register(state, "HL") == register(before, "HL"):
            for r in homes(state, register(before, src)):
                yield put(state, "HL", register(after, "HL")), instruction(op, "HL", r)
    elif state[0] == before[0]:
        choices = (byte_forms(state, register(before, src), recipes, None)
                   if src in BYTES else addresses(state, address(before, src)))
        for r in choices:
            if r in ("(BC)", "(DE)"):
                continue
            yield put(state, "A", (after[0],)), instruction(op, *args[:-1], r)


@dataclass(frozen=True)
class Path:
    time: int = 0
    size: int = 0
    nodes: tuple = ()

    def add(self, n):
        if n is None:
            return self
        return Path(self.time + cycles(n), self.size + n.size, self.nodes + (n,))

    def rank(self, small):
        return (self.size, self.time) if small else (self.time, self.size)


def restore(state, target, live, path):
    """Parallel copies for live exits. Decline layouts needing a swap or spill."""
    while True:
        todo = [i for i in live if state[i] != target[i]]
        if not todo:
            return path
        for i in todo:
            if target[i] not in state:
                return None
            if state[i] in (target[j] for j in todo) and state.count(state[i]) == 1:
                continue
            src = BYTES[state.index(target[i])]
            path = path.add(instruction("ld", BYTES[i], src))
            state = put(state, BYTES[i], (target[i],))
            break
        else:
            return None


def select(nodes, live, small):
    """Bounded dynamic programming. Merge equal layouts at each instruction."""
    original = Path()
    for n in nodes:
        original = original.add(n)
    trace = Trace({})
    state = ENTRY
    paths = {state: Path()}
    recipes = {}
    for i, n in enumerate(nodes):
        before = state
        old = trace.writes
        state = trace.execute(before, n)
        if old != trace.writes:
            recipes.clear()
        if n.op == "ld" and n.ops[0] in BYTES and n.ops[1] not in BYTES:
            token = register(state, n.ops[0])
            recipes.setdefault(token, []).append(address(before, n.ops[1]))
        if n.op == "ld" and n.ops[0] in PAIRS:
            # A word comparison can consume the two bytes as immediates.
            data = literal(n.ops[1], 2)
            if data:
                for r, b in zip(n.ops[0], data):
                    recipes[register(state, r)] = [str(b)]
        choices = {}
        for layout, path in paths.items():
            for out, form in variants(n, before, state, recipes, layout):
                alt = path.add(form)
                if alt.size > original.size:
                    continue
                if out not in choices or alt.rank(small) < choices[out].rank(small):
                    choices[out] = alt
        if not choices:
            return nodes
        if len(choices) > WIDTH:
            def estimate(layout):
                score, secondary = choices[layout].rank(small)
                moves = sum(layout[j] != state[j] for j in live[i])
                missing = sum(state[j] not in layout for j in live[i])
                return score + (1 if small else 4) * (moves + missing), secondary
            keep = sorted(choices, key=estimate)[:WIDTH]
            if state in choices and state not in keep:
                keep[-1] = state
            paths = {k: choices[k] for k in keep}
        else:
            paths = choices
    best = original
    for layout, path in paths.items():
        alt = restore(layout, state, live[-1], path)
        if (alt and alt.size <= original.size and
                alt.rank(small)[0] < best.rank(small)[0]):
            best = alt
    if best is original:
        return nodes
    check = Trace(trace.numbers)
    final = ENTRY
    for n in best.nodes:
        final = check.execute(final, n)
    if check.effects != trace.effects or any(final[j] != state[j] for j in live[-1]):
        return nodes
    return list(best.nodes)


def function(lines, small):
    try:
        nodes = rl.parse(lines, rl.Env())
        for n in nodes:
            if n.kind == "data" or n.flow == "stop" or "HJUNK" in n.text:
                return lines
            if n.op in ("ldi", "ldd"):
                n.rd |= rl.B | rl.C
        succ = rl.build_cfg(nodes)
        live = rl.liveness(nodes, succ, rl.ALL7)
        protected = rl._dollar_span(nodes)
        result = []
        start = 0
        for end in range(len(nodes) + 1):
            if end < len(nodes) and end not in protected and supported(nodes[end]):
                continue
            part = nodes[start:end]
            if len(part) >= 2 and any(n.op in ("ld", "ex") for n in part):
                required = [[j for j, r in enumerate(BYTES) if live[i] & rl.BYTE_BIT[r.lower()]]
                            for i in range(start + 1, end + 1)]
                part = select(part, required, small)
            result.extend(part)
            if end < len(nodes):
                result.append(nodes[end])
            start = end + 1
        return rl.render(result) if result != nodes else lines
    except rl.Bail:
        return lines


def excluded(code):
    """Remember barriers by function before the backend removes their markers."""
    bad = set()
    name = None
    for line in code.splitlines():
        m = rl._FN_MARK.match(line)
        if m:
            name = m[1]
        if "__UC80_" in line or "#noopt" in line:
            bad.add(name)
    return bad


def optimize(code, small, skip):
    lines = code.split("\n")
    out = []
    start = 0
    for i, line in enumerate(lines):
        m = rl._FN_MARK.match(line)
        if m:
            name = m[1]
            start = i + 1
        elif start and line.startswith("@" + name + "_ret:"):
            if name not in skip:
                # Only compiled function bodies. The following epilogue and
                # all transfers out of the function require every register.
                replacement = function(lines[start:i], small)
                if replacement != lines[start:i]:
                    out.append((start, i, replacement))
            start = 0
    for first, last, replacement in reversed(out):
        lines[first:last] = replacement
    return "\n".join(lines)
