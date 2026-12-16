"""Translate pure C integer loops into typed SSA, then select Z80 operations."""

from dataclasses import dataclass

from uc_core import ast, ast_legacy as lt
try:
    import uc_core.loop_ir as ir
except ModuleNotFoundError as exc:
    if exc.name != "uc_core.loop_ir":
        raise
    # uc_core 0.5.0 predates the new API. Keep standalone wheels functional.
    from . import _loop_ir as ir

from .byte_loops import (_binary, _body, _byte, _crc_table, _emit_rounds, _expression,
                         _identifier, _integer, _local, _offsets_fit, _op, _store_pair)


def require(condition):
    if not condition:
        raise ir.Unsupported("outside the pure integer subset")


def literal(node):
    n = _integer(node)
    require(n is not None and n >= 0 and 'w' not in node.value.text.lower())
    return n


def scalar(gen, t):
    require(isinstance(t, lt.BasicType) and not gen._is_volatile_type(t)
            and t.name in ("char", "short", "int", "long") and not t.is_const)
    width = gen._type_size(t)
    require(width in (1, 2, 4))
    return width * 8


def local(gen, name):
    require(name and name not in gen._byte_loop_address_taken)
    sym = _local(gen, name)
    require(sym and _offsets_fit(sym))
    scalar(gen, sym.sym_type)
    return sym


def declaration(gen, decl):
    # No arrays, initializers with side effects, storage classes, qualifiers
    # or declarations which introduce new types into the enclosing scope.
    from .codegen import resolve_type_from_decl, _to_legacy
    require(all(isinstance(s, (ast.BasicTypeSpec, ast.TypedefNameSpec))
                for s in decl.decl_specs))
    require(len(decl.declarators or ()) == 1)
    d = decl.declarators[0]
    require(isinstance(d, ast.InitDeclaratorWithInit)
            and isinstance(d.declarator, ast.Declarator))
    name, typ = resolve_type_from_decl(decl.decl_specs, d.declarator)
    t = gen._expand_typedefs_deep(_to_legacy(typ))
    return name, scalar(gen, t), d.init


def induction(gen, init, cond, update):
    """Canonicalize induction to a constant start, ordered test and signed step."""
    counter = None
    if isinstance(init, ast.Declaration):
        name, bits, start = declaration(gen, init)
    else:
        expr = _expression(init)
        require(_binary(expr, "="))
        name, start = _identifier(expr.left), expr.right
        counter = local(gen, name)
        bits = scalar(gen, counter.sym_type)
    require(name)
    if _identifier(cond) == name:
        test, bound = "!=", 0
    else:
        require(isinstance(cond, ast.BinaryOp))
        test = _op(cond)
        if _identifier(cond.left) == name:
            bound = literal(cond.right)
        else:
            require(_identifier(cond.right) == name)
            bound = literal(cond.left)
            test = {"<": ">", "<=": ">=", ">": "<", ">=": "<=",
                    "!=": "!=", "==": "=="}.get(test)
    update = _expression(update)
    if isinstance(update, (ast.UnaryOp, ast.PostfixOp)):
        require(_identifier(update.operand) == name)
        step = {"++": 1, "--": -1}.get(_op(update))
    else:
        require(isinstance(update, ast.BinaryOp) and _identifier(update.left) == name)
        op, rhs = _op(update), update.right
        if op == "=":
            require(isinstance(rhs, ast.BinaryOp) and _identifier(rhs.left) == name)
            op, rhs = _op(rhs) + "=", rhs.right
        require(op in ("+=", "-="))
        step = literal(rhs) * (1 if op == "+=" else -1)
    # All constants fit even a signed char. The bounded induction analysis
    # checks every intermediate value including the exit.
    start = literal(start)
    require(step and max(start, bound, abs(step)) <= 127)
    return name, counter, (bits, start, test, bound, step)


class Body:
    """If-convert a single scalar recurrence. No memory or call operations."""

    def __init__(self, gen, builder, name, index):
        self.gen, self.ir = gen, builder
        self.name, self.index = name, index
        self.bits = max(16, builder.bits)
        self.bindings = {name: builder.state}

    def expr(self, x):
        emit, bits = self.ir.emit, self.bits
        if isinstance(x, ast.IntLiteral):
            return emit("const", bits, literal=literal(x))
        if isinstance(x, ast.Identifier):
            require(_identifier(x) in self.bindings)
            return emit("resize", bits, self.bindings[_identifier(x)])
        if isinstance(x, ast.Cast):
            t = self.gen._expand_typedefs_deep(self.gen._resolve_typename(x.target_type))
            width = scalar(self.gen, t)
            require(t.is_signed is False and width <= bits)
            return emit("resize", bits, emit("resize", width, self.expr(x.expr)))
        if isinstance(x, ast.TernaryOp):
            return emit("select", bits, self.test(x.condition),
                        self.expr(x.true_expr), self.expr(x.false_expr))
        require(isinstance(x, ast.BinaryOp))
        return self.binary(_op(x), x.left, x.right)

    def binary(self, op, left, right):
        if op in ("<<", ">>"):
            # Only shift the unsigned input. No signed right shifts, no
            # wider intermediates whose high bits could affect this result.
            require(_identifier(left) == self.name and literal(right) == 1)
            return self.ir.emit("shl" if op == "<<" else "lshr", self.bits,
                                self.expr(left), literal=1)
        opcode = {"^": "xor", "&": "and", "|": "or", "*": "mul"}.get(op)
        require(opcode)
        return self.ir.emit(opcode, self.bits, self.expr(left), self.expr(right))

    def test(self, x):
        inverted = False
        if isinstance(x, ast.UnaryOp) and _op(x) == "!":
            x, inverted = x.operand, True
        elif _binary(x, "!=") or _binary(x, "=="):
            inverted = _op(x) == "=="
            if _integer(x.left) == 0:
                x = x.right
            else:
                require(literal(x.right) == 0)
                x = x.left
        # A predicate must not observe bits outside the modeled width.
        require(isinstance(x, ast.Identifier) or _binary(x, "&"))
        bit = self.ir.emit("truth", 1, self.expr(x))
        if inverted:
            bit = self.ir.emit("xor", 1, bit, self.ir.emit("const", 1, literal=1))
        return bit

    def assign(self, stmt):
        x = _expression(stmt)
        require(isinstance(x, ast.BinaryOp) and _identifier(x.left) == self.name)
        op = _op(x)
        if op == "=":
            value = self.expr(x.right)
        else:
            require(op in ("^=", "|=", "&=", "<<=", ">>="))
            value = self.binary(op[:-1], x.left, x.right)
        return self.ir.emit("resize", self.ir.bits, value)

    def lower(self, items):
        for stmt in items:
            if isinstance(stmt, ast.Declaration):
                name, _, init = declaration(self.gen, stmt)
                require(name and name not in self.bindings and name != self.index)
                # Restrict automatic temporaries to a single bit. This makes
                # the stored value identical even for signed temporaries.
                require(_binary(init, "&") and (_integer(init.right) == 1
                                                or _integer(init.left) == 1))
                value = self.expr(init)
            elif isinstance(stmt, (ast.IfStmtElse, ast.IfStmt)):
                cond = self.test(stmt.condition)
                yes = _body(stmt.then_branch)
                require(len(yes) == 1)
                a = self.assign(yes[0])
                b = self.bindings[self.name]
                if isinstance(stmt, ast.IfStmtElse):
                    no = _body(stmt.else_branch)
                    require(len(no) == 1)
                    b = self.assign(no[0])
                value = self.ir.emit("select", self.ir.bits, cond, a, b)
                name = self.name
            else:
                name, value = self.name, self.assign(stmt)
            self.bindings[name] = value
        return self.ir.finish(self.bindings[self.name])


def lower(gen, stmt, preceding=None):
    body = _body(stmt.body)
    if preceding is None:
        init, update = stmt.init, stmt.update
    else:
        require(len(body) > 1 and isinstance(preceding, ast.ExpressionStmt))
        init, update, body = preceding, body[-1], body[:-1]
    require(body)
    index, counter, induction_args = induction(gen, init, stmt.condition, update)
    first = next((x for x in body if not isinstance(x, ast.Declaration)), None)
    if isinstance(first, (ast.IfStmt, ast.IfStmtElse)):
        branch = _body(first.then_branch)
        require(len(branch) == 1)
        first = branch[0]
    expr = _expression(first)
    require(isinstance(expr, ast.BinaryOp))
    name = _identifier(expr.left)
    require(name != index)
    state = local(gen, name)
    require(state.sym_type.is_signed is False)
    builder = ir.Builder(scalar(gen, state.sym_type), *induction_args)
    return Body(gen, builder, name, index).lower(body), state, counter


@dataclass(frozen=True)
class Lookup:
    """One byte of a parallel table update. Source None means zero."""
    dest: int
    page: int
    source: int | None


def schedule(width, reflected):
    # Read each old byte before reusing its location for the next state.
    order = range(width) if reflected else reversed(range(width))
    for i in order:
        src = i + (1 if reflected else -1)
        yield Lookup(i, i, src if 0 <= src < width else None)


def emit_lookup(gen, state, right, poly, chunks):
    """Lower byte operations. HL addresses a table page and A holds the XOR.
    For multiple updates keep intermediate bytes in the free BC/DE pairs.
    """
    width = gen._type_size(state.sym_type)
    if chunks == 1:
        # Same table and single-step instruction selector as a fully
        # unrolled update. The caller has checked addresses and offsets.
        return _emit_rounds(gen, (state, width, ~poly if right else poly))
    table = _crc_table(gen, width, ~poly if right else poly)
    emit = gen.ctx.emit_instr
    memory = [_byte(state, i) for i in range(width)]
    registers = list("CBED"[:width])
    source = memory
    ops = list(schedule(width, right))
    for n in range(chunks):
        target = memory if n == chunks - 1 else registers
        emit("ld", f"A,{source[0 if right else -1]}")
        emit("ld", "L,A")
        for op in ops:
            emit("ld", f"H,HIGH({table}+{256 * op.page})")
            if op.source is None:
                emit("ld", "A,(HL)")
            else:
                emit("ld", f"A,{source[op.source]}")
                emit("xor", "(HL)")
            emit("ld", f"{target[op.dest]},A")
        source = target
    return True


def try_emit(gen, stmt, preceding=None):
    if not gen.loop_ir or gen.type_config.int_size != 2:
        return False
    try:
        loop, state, counter = lower(gen, stmt, preceding)
        count, final = loop.trip_count()
        require(count in (8, 16, 24, 32))
        right, poly = loop.feedback()
    except ir.Unsupported:
        return False
    if not emit_lookup(gen, state, right, poly, count // 8):
        return False
    if counter is not None:
        emit = gen.ctx.emit_instr
        width = gen._type_size(counter.sym_type)
        if width == 1:
            emit("ld", f"A,{final}")
            emit("ld", f"{_byte(counter)},A")
        else:
            emit("ld", f"HL,{final}")
            _store_pair(emit, "HL", counter)
            if width == 4:
                emit("ld", "HL,0")
                if counter.uses_shared_storage:
                    emit("ld", f"{_byte(counter, 2)},HL")
                else:
                    emit("ld", f"{_byte(counter, 2)},L")
                    emit("ld", f"{_byte(counter, 3)},H")
    return True
