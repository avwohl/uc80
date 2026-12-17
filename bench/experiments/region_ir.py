"""Trial lowering for loops whose C values fit together in the Z80 register file.

The front end constructs typed operations without assigning registers. Each
local has one virtual register, including at branch joins and the back edge.
There are no spills or calls in a region. The sole exit commits dirty locals.
"""
from dataclasses import dataclass
from itertools import permutations

from uc_core import ast, ast_legacy as lt

from .byte_loops import (_byte, _expression, _identifier, _integer, _load_pair,
                         _local, _offsets_fit, _op, _store_pair)
from .resident import Unsupported, require


@dataclass(frozen=True)
class Value:
    key: str | int
    width: int
    signed: bool = False
    pointer: bool = False
    indirect: bool = False
    advance: bool = False
    index: str | None = None


class Region:
    def __init__(self, gen):
        self.gen = gen
        self.slots = {}
        self.indexed_base = None
        self.dirty = set()
        self.ops = []
        self.labels = 0
        self.exit = self.label()
        self.step = self.label()

    def label(self):
        self.labels += 1
        return self.labels

    def slot(self, node, write=False):
        name = _identifier(node)
        g = self.gen
        require(name and name not in g._byte_loop_address_taken and name not in g._vol_names)
        sym = _local(g, name)
        require(sym and not sym.is_static and not sym.is_vla and _offsets_fit(sym))
        t = sym.sym_type
        if write:
            require(not t.is_const)
            self.dirty.add(name)
        ptr = isinstance(t, lt.PointerType)
        if ptr:
            require(isinstance(t.base_type, lt.BasicType) and t.base_type.name == "char"
                    and not g._is_volatile_type(t.base_type))
        else:
            require(isinstance(t, lt.BasicType) and t.name in ("char", "short", "int"))
        width = g._type_size(t)
        require(width in (1, 2))
        self.slots[name] = sym
        return Value(name, width, not ptr and g._is_signed_type(t), ptr)

    def value(self, expr, write=False):
        indexed = isinstance(expr, ast.Index)
        if indexed or isinstance(expr, ast.UnaryOp) and _op(expr) == "*":
            p = expr.array if indexed else expr.operand
            post = isinstance(p, ast.PostfixOp) and _op(p) == "++"
            v = self.slot(p.operand if post else p, post)
            require(v.pointer)
            base = self.slots[v.key].sym_type.base_type
            require(not write or not base.is_const)
            index = None
            if indexed:
                sub = self.slot(expr.index)
                require(not post and sub.width == 2 and not sub.pointer
                        and self.indexed_base in (None, v.key))
                self.indexed_base = v.key
                index = sub.key
            return Value(v.key, 1, self.gen._is_signed_type(base), indirect=True,
                         advance=post, index=index)
        return self.slot(expr, write)

    def operand(self, expr, left):
        if isinstance(expr, ast.IntLiteral):
            n = _integer(expr)
            require(n is not None and 0 <= n <= (1 << (8 * left.width - left.signed)) - 1
                    and not left.pointer and not set(expr.value.text.lower()) & set("wul"))
            return Value(n, left.width, left.signed)
        right = self.value(expr)
        require(left.key != right.key or not (left.advance or right.advance))
        return right

    def update(self, node):
        expr = _expression(node)
        op = _op(expr)
        if isinstance(expr, (ast.PostfixOp, ast.UnaryOp)) and op in ("++", "--"):
            self.ops.append(("inc" if op == "++" else "dec", self.slot(expr.operand, True)))
            return
        require(isinstance(expr, ast.BinaryOp) and op in ("=", "+=", "-=", "^=", "&=", "|="))
        left = self.value(expr.left, True)
        require(not left.pointer and (not left.indirect or op == "="))
        right = self.operand(expr.right, left)
        require(not (op == "-=" and right.indirect))
        require(not right.pointer and (left.width == right.width or
                                        right.width == 1 and not right.signed))
        self.ops.append(("update", op, left, right))

    def test(self, expr, truth, dest):
        op = _op(expr)
        if isinstance(expr, ast.UnaryOp) and op == "!":
            return self.test(expr.operand, not truth, dest)
        if isinstance(expr, ast.BinaryOp):
            if op in ("&&", "||"):
                short = (op == "||") == truth
                skip = dest if short else self.label()
                self.test(expr.left, op == "||", skip)
                self.test(expr.right, truth, dest)
                if not short:
                    self.ops.append(("label", skip))
                return
            require(op in ("==", "!=", "<", ">", "<=", ">="))
            a = self.value(expr.left)
            b = self.operand(expr.right, a)
            require((a.width, a.signed, a.pointer) == (b.width, b.signed, b.pointer)
                    and not b.indirect)
            if op in (">", "<="):
                require(not a.indirect)
                a, b = b, a
            self.ops.append(("compare", a, b, op in ("==", "!="),
                             truth == (op in ("==", "<", ">")), dest))
            return
        post = None
        if isinstance(expr, (ast.PostfixOp, ast.UnaryOp)) and op in ("++", "--"):
            v = self.slot(expr.operand, True)
            change = "inc" if op == "++" else "dec"
            if isinstance(expr, ast.PostfixOp):
                require(v.width == 2)  # a pair increment preserves the test flags
                post = change
            else:
                self.ops.append((change, v))
        else:
            v = self.value(expr)
        self.ops.append(("test", v, post, truth, dest))

    def body(self, stmt):
        if isinstance(stmt, ast.CompoundStmt):
            for child in stmt.items:
                self.body(child)
        elif isinstance(stmt, (ast.IfStmt, ast.IfStmtElse)):
            other = getattr(stmt, "else_branch", None)
            alt = self.label()
            self.test(stmt.condition, False, alt)
            self.body(stmt.then_branch)
            if other is not None:
                done = self.label()
                self.ops.append(("jump", done))
                self.ops.append(("label", alt))
                self.body(other)
                alt = done
            self.ops.append(("label", alt))
        elif isinstance(stmt, (ast.BreakStmt, ast.ContinueStmt)):
            self.ops.append(("jump", self.exit if isinstance(stmt, ast.BreakStmt) else self.step))
        elif isinstance(stmt, ast.ExpressionStmt):
            self.update(stmt)
        else:
            require(isinstance(stmt, ast.EmptyStmt))

    def build(self, stmt):
        start = self.label()
        tail = isinstance(stmt, ast.DoWhileStmt) or (
            isinstance(stmt, ast.ForStmt) and self.gen._for_entry_true(stmt))
        self.ops.append(("label", start))
        if not tail:
            self.test(stmt.condition, False, self.exit)
        self.body(stmt.body)
        self.ops.append(("label", self.step))
        if isinstance(stmt, ast.ForStmt) and stmt.update:
            self.update(stmt.update)
        if tail:
            self.test(stmt.condition, True, start)
        else:
            self.ops.append(("jump", start))
        self.ops.append(("label", self.exit))
        require(self.dirty and len(self.slots) >= 2)

    def allocate(self):
        # All pairs can load a byte via A. Only HL can add another pair
        # directly. Byte registers are interchangeable when A is scratch.
        words, bytes_ = [], []
        for name, sym in self.slots.items():
            (words if self.gen._type_size(sym.sym_type) == 2 else bytes_).append(name)
        require(len(words) * 2 + len(bytes_) <= 6)
        best = None
        for pairs in permutations(("HL", "DE", "BC"), len(words)):
            regs = dict(zip(words, pairs))
            if self.indexed_base and regs[self.indexed_base] != "HL":
                continue
            free = [r for r in "CBEDLH" if r not in "".join(pairs)]
            regs.update(zip(bytes_, free))
            # ADD HL,rr replaces six byte operations. Shared slot loads
            # and stores for HL are one byte and four cycles cheaper.
            score = sum(1 + (n in self.dirty) for n in words
                        if regs[n] == "HL" and self.slots[n].uses_shared_storage)
            for ins in self.ops:
                if ins[:2] == ("update", "+=") and self.pair_add(regs, *ins[2:]):
                    score += 4
            if best is None or score > best[0]:
                best = score, regs
        return best[1]

    @staticmethod
    def pair_add(regs, dst, src):
        return regs[dst.key] == "HL" and src.width == 2 and isinstance(src.key, str)

    def generate(self, regs):
        ctx = self.gen.ctx
        emit = ctx.emit_instr
        labels = {i: ctx.new_label("VREG") for i in range(1, self.labels + 1)}

        def transfer(store):
            for name, sym in self.slots.items():
                if store and name not in self.dirty:
                    continue
                r = regs[name]
                if len(r) == 2:
                    (_store_pair if store else _load_pair)(emit, r, sym)
                elif store:
                    emit("ld", f"A,{r}")
                    emit("ld", f"{_byte(sym)},A")
                else:
                    emit("ld", f"A,{_byte(sym)}")
                    emit("ld", f"{r},A")

        def part(value, i):
            if i >= value.width:
                return "0"  # only zero extension admitted
            if isinstance(value.key, int):
                return str((value.key >> (8 * i)) & 255)
            r = regs[value.key]
            return f"({r})" if value.indirect else r[-1-i]

        def access(v, i=0, store=False):
            # An indexed operation borrows HL. Restore the base before any
            # branch or arithmetic, while A still contains the byte.
            if v.index and i == 0:
                emit("add", "HL," + regs[v.index])
            operand = part(v, i)
            emit("ld", operand + ",A" if store else "A," + operand)
            if v.index and i == 0:
                emit("or", "A")
                emit("sbc", "HL," + regs[v.index])
            if v.advance and i == 0:
                emit("inc", regs[v.key])

        def update(op, dst, src):
            if op == "+=" and self.pair_add(regs, dst, src):
                emit("add", "HL," + regs[src.key])
                return
            for i in range(dst.width):
                target = part(dst, i)
                if op == "=":
                    access(src, i)
                else:
                    # An indirect source needs A, including when its address
                    # is in BC or DE. Subtraction cannot swap its operands.
                    if src.indirect:
                        access(src, i)
                        rhs = target
                    else:
                        access(dst, i)
                        rhs = part(src, i)
                    if op == "+=":
                        emit("adc" if i else "add", "A," + rhs)
                    elif op == "-=":
                        emit("sbc" if i else "sub", ("A," if i else "") + rhs)
                    else:
                        emit({"^=": "xor", "|=": "or", "&=": "and"}[op], rhs)
                access(dst, i, store=True)

        def compare(a, b, equality, truth, dest):
            access(a)
            emit("cp" if equality else "sub", part(b, 0))
            if equality:
                if a.width == 2:
                    done = ctx.new_label("VNE")
                    emit("jp", "NZ," + (done if truth else dest))
                    access(a, 1)
                    emit("cp", part(b, 1))
                emit("jp", ("Z," if truth else "NZ,") + dest)
                if a.width == 2 and truth:
                    ctx.emit_label(done)
            else:
                if a.width == 2:
                    access(a, 1)
                    emit("sbc", "A," + part(b, 1))
                if a.signed:
                    # Signed less-than is sign XOR overflow.
                    ok = ctx.new_label("VSIGN")
                    emit("jp", "PO," + ok)
                    emit("xor", "128")
                    ctx.emit_label(ok)
                    emit("jp", ("M," if truth else "P,") + dest)
                else:
                    emit("jp", ("C," if truth else "NC,") + dest)

        transfer(False)
        for kind, *args in self.ops:
            if kind == "label":
                ctx.emit_label(labels[args[0]])
            elif kind == "jump":
                emit("jp", labels[args[0]])
            elif kind == "test":
                v, post, truth, target = args
                access(v)
                emit("or", part(v, 1) if v.width == 2 else "A")
                if post:
                    emit(post, regs[v.key])
                emit("jp", ("NZ," if truth else "Z,") + labels[target])
            elif kind == "compare":
                compare(*args[:-1], labels[args[-1]])
            elif kind == "update":
                update(*args)
            else:
                emit(kind, regs[args[0].key])
        transfer(True)


def try_emit(gen, stmt):
    if (not getattr(gen, "region_ir", False) or gen._byte_loop_address_taken is None
            or gen._optnone_now or gen._has_vla or gen.isr_safe or gen.debug_info
            or not stmt.condition):
        return False
    region = Region(gen)
    try:
        region.build(stmt)
        regs = region.allocate()
    except Unsupported:
        return False
    region.generate(regs)
    gen._byte_loop_lowered = True
    return True
