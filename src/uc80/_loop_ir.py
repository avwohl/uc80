"""A small SSA representation for pure, counted, single-state integer loops.

A frontend supplies a proven-private unsigned scalar, an induction variable
and a side-effect-free, if-converted body. Values are fixed-width bit vectors.
There is no target instruction, C spelling, or register assignment here.
"""
from dataclasses import dataclass
import operator


class Unsupported(ValueError):
    """The representation cannot prove the proposed transformation."""


@dataclass(frozen=True)
class Instruction:
    op: str
    bits: int
    operands: tuple[int, ...] = ()
    literal: int = 0


@dataclass(frozen=True)
class Block:
    instructions: tuple[int, ...]
    successors: tuple[int, ...]


@dataclass(frozen=True)
class Loop:
    """Entry, header, body/back edge and exit. Value numbers index instructions.

    Header phis select the entry or back-edge value, in that order. The
    header's final predicate selects the body (true) or exit (false).
    """
    values: tuple[Instruction, ...]
    blocks: tuple[Block, ...]
    index: int
    state: int

    def trip_count(self, limit=64):
        """Bounded evaluation of the induction slice. Never assume no wrap."""
        values = self.values
        initial, update = values[self.index].operands
        test = values[self.blocks[1].instructions[-1]]
        step = values[update]
        n = values[initial].literal
        bound = values[test.operands[1]].literal
        compare = {"<": operator.lt, "<=": operator.le, ">": operator.gt,
                   ">=": operator.ge, "!=": operator.ne, "==": operator.eq}[test.op]
        for count in range(limit + 1):
            # Keep the induction variable in the common nonnegative range
            # of signed and unsigned types, independent of C promotions.
            if not 0 <= n < 1 << (values[self.index].bits - 1):
                break
            if not compare(n, bound):
                return count, n
            n += step.literal
        raise Unsupported("unproved loop bound")

    def feedback(self):
        """Prove one iteration equals a shift with conditional constant XOR.

        Interpret each output bit as an affine function over GF(2). Bit i
        in a coefficient mask denotes input bit i. The extra bit is the
        constant term. Reject nonlinear operations instead of sampling.
        """
        width = self.values[self.state].bits
        one = 1 << width
        variable = tuple(1 << i for i in range(width))
        env = {self.state: variable}

        def truth(v):
            nonzero = {b for b in v if b}
            if one in nonzero:
                return one
            if len(nonzero) > 1:
                raise Unsupported("nonlinear predicate")
            return next(iter(nonzero), 0)

        def product(a, b):
            if not a or not b:
                return 0
            if a == one or a == b:
                return b
            if b == one:
                return a
            raise Unsupported("nonlinear product")

        def evaluate(ins):
            op, bits, k = ins.op, ins.bits, ins.literal
            if op == "const":
                return tuple(one if k & (1 << i) else 0 for i in range(bits))
            args = [env[x] for x in ins.operands]
            a = args[0]
            if op == "resize":
                return (a + (0,) * bits)[:bits]
            if op == "truth":
                return (truth(a),)
            if op == "shl":
                return (0,) * k + a[:bits-k]
            if op == "lshr":
                return a[k:] + (0,) * k
            b = args[1]
            if op == "xor":
                return tuple(x ^ y for x, y in zip(a, b))
            if op == "and":
                return tuple(product(x, y) for x, y in zip(a, b))
            if op == "or":
                return tuple(x ^ y ^ product(x, y) for x, y in zip(a, b))
            if op == "mul":
                if any(a[1:]):
                    a, b = b, a
                if any(a[1:]):
                    raise Unsupported("multiply by a non-boolean")
                return tuple(product(a[0], x) for x in b)
            if op == "select":
                return tuple(y ^ product(a[0], x ^ y) for x, y in zip(b, args[2]))
            raise Unsupported(op)

        for ref in self.blocks[2].instructions:
            if ref != self.values[self.index].operands[1]:
                env[ref] = evaluate(self.values[ref])
        result = env[self.values[self.state].operands[1]]
        for right, shifted, outgoing in (
            (True, variable[1:] + (0,), variable[0]),
            (False, (0,) + variable[:-1], variable[-1]),
        ):
            diff = [x ^ y for x, y in zip(result, shifted)]
            if any(diff) and all(d in (0, outgoing) for d in diff):
                return right, sum(1 << i for i, d in enumerate(diff) if d)
        raise Unsupported("not a feedback shift")


class Builder:
    """Build typed three-address operations with local value numbering."""

    def __init__(self, bits, counter_bits, start, comparison, stop, step):
        if (not 1 <= bits <= 64 or not 2 <= counter_bits <= 64
                or comparison not in ("<", "<=", ">", ">=", "!=", "==")
                or not 0 <= stop < 1 << (counter_bits - 1) or not step):
            raise Unsupported("invalid induction")
        self.bits = bits
        self.step = step
        self.values = [Instruction("input", bits),
                       Instruction("const", counter_bits, literal=start),
                       Instruction("const", counter_bits, literal=stop)]
        self.index = self._append(Instruction("phi", counter_bits))
        self.state = self._append(Instruction("phi", bits))
        self.test = self._append(Instruction(comparison, 1, (self.index, 2)))
        self.first_body = len(self.values)
        self.number = {}

    def _append(self, ins):
        self.values.append(ins)
        return len(self.values) - 1

    def emit(self, op, bits, *args, literal=0):
        """Operands must be prior body results or the loop-carried state."""
        if (not 1 <= bits <= 64 or len(self.values) >= 128 or
                any(a != self.state and not self.first_body <= a < len(self.values)
                    for a in args)):
            raise Unsupported("invalid width, operand or expression size")
        types = tuple(self.values[a].bits for a in args)
        if op in ("and", "or", "xor", "mul"):
            args = tuple(sorted(args))
            valid = types == (bits, bits)
        elif op == "select":
            valid = types == (1, bits, bits)
        elif op in ("lshr", "shl"):
            valid = types == (bits,) and 0 <= literal < bits
        elif op == "resize":
            valid = len(types) == 1
            if types == (bits,):
                return args[0]
        elif op == "truth":
            valid = len(types) == 1 and bits == 1
        else:
            valid = op == "const" and not types and 0 <= literal < 1 << bits
        if not valid:
            raise Unsupported("ill-typed operation")
        ins = Instruction(op, bits, args, literal)
        if ins not in self.number:
            self.number[ins] = self._append(ins)
        return self.number[ins]

    def finish(self, value):
        value = self.emit("resize", self.bits, value)
        counter_bits = self.values[self.index].bits
        back = len(self.values)
        values = self.values + [Instruction("add", counter_bits, (self.index,), self.step)]
        values[self.index] = Instruction("phi", counter_bits, (1, back))
        values[self.state] = Instruction("phi", self.bits, (0, value))
        blocks = (Block((0, 1, 2), (1,)), Block((self.index, self.state, self.test), (2, 3)),
                  Block(tuple(range(self.first_body, back + 1)), (1,)), Block((), ()))
        return Loop(tuple(values), blocks, self.index, self.state)
