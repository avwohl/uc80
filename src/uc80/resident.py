"""Allocate complete small loops to registers before frame-slot allocation.

Plan a loop without emitting any instructions. BC can carry a scalar, HL
and DE can address two streams or hold a wide value. A is scratch. Every
edge leaving the plan writes back the modified locals before normal code
generation resumes. Unsupported operations fall back to ordinary lowering.
"""

from uc_core import ast, ast_legacy as lt

from .byte_loops import (_body, _byte, _expression, _identifier,
                         _integer, _load_pair, _local, _offsets_fit, _op,
                         _postfix, _store_pair)


class Unsupported(Exception):
    pass


def require(value):
    if not value:
        raise Unsupported


class Plan:
    def __init__(self, gen):
        self.gen = gen
        self.slots = {}
        self.used = set()
        self.dirty = set()
        self.code = []
        self.returns = []
        self.start = gen.ctx.new_label("REGLOOP")
        self.done = gen.ctx.new_label("REGEXIT")

    def reserve(self, pair):
        require(self.used.isdisjoint(pair))
        self.used.update(pair)

    def emit(self, op, operands):
        self.code.append((op, operands))

    def slot(self, name, *, write=False):
        require(name and name not in self.gen._byte_loop_address_taken
                and name not in self.gen._vol_names)
        if name not in self.slots:
            sym = _local(self.gen, name)
            require(sym and not sym.is_static and not sym.is_vla and _offsets_fit(sym))
            t = sym.sym_type
            size = self.gen._type_size(t)
            if isinstance(t, lt.PointerType):
                base = t.base_type
                require(size == 2 and isinstance(base, lt.BasicType)
                        and base.name in ("char", "int", "short")
                        and not self.gen._is_volatile_type(base))
                pair = "DE" if "H" in self.used else "HL"
            else:
                require(isinstance(t, lt.BasicType) and t.name in ("short", "int", "long")
                        and size in (2, 4))
                pair = "BC" if size == 2 else "DEHL"
            self.reserve(pair)
            self.slots[name] = sym, pair
        sym, pair = self.slots[name]
        if write:
            require(not sym.sym_type.is_const)
            self.dirty.add(name)
        return sym.sym_type, pair

    def read(self, expr, size=1):
        require(isinstance(expr, ast.UnaryOp) and _op(expr) == "*")
        advance = _postfix(expr.operand, "++")
        t, pair = self.slot(advance or _identifier(expr.operand), write=bool(advance))
        require(isinstance(t, lt.PointerType) and self.gen._type_size(t.base_type) == size)
        return t.base_type, pair, advance

    def change(self, expr):
        op = _op(expr)
        require(isinstance(expr, (ast.UnaryOp, ast.PostfixOp)) and op in ("++", "--"))
        t, pair = self.slot(_identifier(expr.operand), write=True)
        require(len(pair) == 2)
        step = self.gen._type_size(t.base_type) if isinstance(t, lt.PointerType) else 1
        for _ in range(step):
            self.emit("inc" if op == "++" else "dec", pair)
        return t, pair

    def update(self, expr):
        op = _op(expr)
        if op in ("++", "--"):
            self.change(expr)
            return
        require(op in (">>=", "<<=") and _integer(expr.right) == 1)
        t, pair = self.slot(_identifier(expr.left), write=True)
        require(isinstance(t, lt.BasicType))
        if op == ">>=":
            self.emit("sra" if self.gen._is_signed_type(t) else "srl", pair[0])
            for r in pair[1:]:
                self.emit("rr", r)
        else:
            self.emit("sla", pair[-1])
            for r in pair[-2::-1]:
                self.emit("rl", r)

    def compare_bytes(self, left, right):
        a, p, ap = self.read(left)
        b, q, aq = self.read(right)
        require(p != q and self.gen._is_signed_type(a) == self.gen._is_signed_type(b))
        self.emit("ld", "A,(DE)")
        self.emit("cp", "(HL)")
        if ap:
            self.emit("inc", p)
        if aq:
            self.emit("inc", q)

    def bit_test(self, expr):
        mask = _integer(expr.right)
        if mask is not None:
            t, pair = self.slot(_identifier(expr.left))
            require(isinstance(t, lt.BasicType) and mask > 0 and not mask & (mask-1)
                    and mask.bit_length() <= 8 * len(pair))
            bit = mask.bit_length() - 1
            self.emit("bit", f"{bit % 8},{pair[-1-bit//8]}")
            return
        # A word read can use DE for its two bytes while HL advances.
        name = _identifier(expr.left)
        sym = self.gen.ctx.lookup(name) if name else None
        require(sym and sym.is_global and isinstance(sym.sym_type, lt.BasicType)
                and sym.sym_type.name in ("int", "short") and not self.gen._is_volatile_type(sym.sym_type)
                and name not in self.gen._vol_names and name not in self.gen.absolute)
        _, p, advance = self.read(expr.right, 2)
        require(p == "HL" and advance)
        self.reserve("DE")
        self.emit("ld", f"DE,({sym.label()})")
        self.emit("ld", "A,(HL)")
        self.emit("and", "E")
        self.emit("ld", "E,A")
        self.emit("inc", "HL")
        self.emit("ld", "A,(HL)")
        self.emit("and", "D")
        self.emit("inc", "HL")
        self.emit("or", "E")

    def test(self, expr, truth, target):
        op = _op(expr)
        if op == "!":
            return self.test(expr.operand, not truth, target)
        if (op == "&&" and not truth) or (op == "||" and truth):
            self.test(expr.left, truth, target)
            return self.test(expr.right, truth, target)
        if op in ("==", "!=") and (
                _integer(expr.right) == 0 or isinstance(expr.right, ast.CharLiteral)
                and self.gen._const_int_operand(expr.right) == 0):
            return self.test(expr.left, truth == (op == "!="), target)
        if op in ("<", ">=") and _integer(expr.right) == 0:
            require(not set(expr.right.value.text.lower()) & {"w", "u"})
            require(isinstance(expr.left, ast.UnaryOp))
            t, pair = self.change(expr.left)
            require(isinstance(t, lt.BasicType) and self.gen._is_signed_type(t))
            self.emit("bit", f"7,{pair[0]}")
            truth = truth == (op == "<")
        elif op in ("==", "!="):
            self.compare_bytes(expr.left, expr.right)
            truth = truth == (op == "!=")
        elif op == "&" and isinstance(expr, ast.BinaryOp):
            self.bit_test(expr)
        elif isinstance(expr, ast.UnaryOp) and op == "*":
            _, p, advance = self.read(expr)
            self.emit("ld", f"A,({p})")
            if advance:
                self.emit("inc", p)
            self.emit("or", "A")
        else:
            if isinstance(expr, ast.UnaryOp):
                _, pair = self.change(expr)
            else:
                _, pair = self.slot(_identifier(expr))
            self.emit("ld", "A," + pair[0])
            for r in pair[1:]:
                self.emit("or", r)
        self.emit("jp", ("N" if truth else "") + "Z," + target)

    def body(self, stmt):
        for item in _body(stmt):
            if isinstance(item, ast.IfStmt) and not getattr(item, "else_branch", None):
                arm = _body(item.then_branch)
                require(len(arm) == 1)
                label = self.done
                if isinstance(arm[0], (ast.ReturnStmt, ast.ReturnStmtValue)):
                    label = self.gen.ctx.new_label("REGRETURN")
                    self.returns.append((label, arm[0]))
                else:
                    require(isinstance(arm[0], ast.BreakStmt))
                self.test(item.condition, True, label)
            else:
                self.update(_expression(item))

    def plan(self, stmt):
        pre = not isinstance(stmt, ast.DoWhileStmt)
        if pre:
            self.test(stmt.condition, False, self.done)
        self.body(stmt.body)
        if isinstance(stmt, ast.ForStmt) and stmt.update:
            self.update(stmt.update)
        if pre:
            self.emit("jp", self.start)
        else:
            self.test(stmt.condition, True, self.start)
        # The ordinary allocator already handles two independent word values.
        require(self.dirty and (len(self.used) == 6 or any(
            pair == "DEHL" for _, pair in self.slots.values())))

    def transfer(self, store):
        emit = self.gen.ctx.emit_instr
        for name, (sym, pair) in self.slots.items():
            if store and name not in self.dirty:
                continue
            if len(pair) == 2:
                (_store_pair if store else _load_pair)(emit, pair, sym)
            else:
                step = 2 if sym.uses_shared_storage else 1
                for i, reg in enumerate(("HL", "DE") if step == 2 else "LHED"):
                    memory = _byte(sym, i * step)
                    emit("ld", f"{memory},{reg}" if store else f"{reg},{memory}")

    def generate(self, stmt):
        if isinstance(stmt, ast.ForStmt) and stmt.init:
            expr = _expression(stmt.init)
            with self.gen._vol_region(expr):
                self.gen.gen_expr_discard(expr)
        self.transfer(False)
        self.gen.ctx.emit_label(self.start)
        for op, args in self.code:
            self.gen.ctx.emit_instr(op, args)
        if self.returns and isinstance(stmt, ast.DoWhileStmt):
            self.gen.ctx.emit_instr("jp", self.done)
        for label, ret in self.returns:
            self.gen.ctx.emit_label(label)
            self.transfer(True)
            self.gen.gen_statement(ret)
        self.gen.ctx.emit_label(self.done)
        self.transfer(True)


def try_emit(gen, stmt):
    if (not gen.resident_loops or gen._byte_loop_address_taken is None or gen._has_vla
            or gen.isr_safe or gen._optnone_now
            or gen.type_config.int_size != 2 or not stmt.condition
            or isinstance(getattr(stmt, "init", None), ast.Declaration)):
        return False
    labels = gen.ctx.label_counter
    plan = Plan(gen)
    try:
        plan.plan(stmt)
    except Unsupported:
        gen.ctx.label_counter = labels
        return False
    plan.generate(stmt)
    return True
