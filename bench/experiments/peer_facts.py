"""Historical branch and field experiment. Use only in the isolated study."""

from uc_core import ast, ast_legacy as lt
from uc_core.volatility import children
from .codegen import iter_var_decls, function_param_names, decl_storage_class
from .byte_loops import _identifier, _integer, _binary, _op
from .reglocals_gen import address_taken_names
from uc_core._const import make_int_lit


def walk(tree):
    nodes = [tree]
    while nodes:
        node = nodes.pop()
        yield node
        nodes.extend(children(node))


def null(e):
    return _integer(e) == 0 or (
        isinstance(e, ast.Cast)
        and isinstance(e.target_type, lt.PointerType)
        and _integer(e.expr) == 0
    )


def run(unit):
    globals = {
        name
        for decl in unit.items
        if isinstance(decl, ast.Declaration)
        for name, t, init, fn in iter_var_decls(decl)
        if not fn and init is not None
    }
    for fn in unit.items:
        if not isinstance(fn, ast.FunctionDef):
            continue
        nodes = list(walk(fn.body))
        if any(isinstance(n, (ast.AsmDeclaration, ast.AsmStmt, ast.StmtExpr)) for n in nodes):
            continue
        locals = set(function_param_names(fn))
        ptrs = {
            name
            for decl in unit.items
            if isinstance(decl, ast.Declaration)
            for name, t, init, ff in iter_var_decls(decl)
            if t.kind == "pointer" and name not in locals
        }
        for n in nodes:
            if isinstance(n, ast.Declaration):
                for name, t, init, isfn in iter_var_decls(n):
                    if name not in locals and t.kind == "pointer":
                        ptrs.add(name)
                    else:
                        ptrs.discard(name)
                    locals.add(name)

        def nonnull(e):
            if isinstance(e, ast.UnaryOp) and _op(e) == "&":
                name = _identifier(e.operand)
                return name in globals and name not in locals
            if isinstance(e, ast.TernaryOp):
                return nonnull(e.true_expr) and nonnull(e.false_expr)
            if _binary(e, ",") or isinstance(e, ast.SequenceExpr):
                return nonnull(e.right)
            if _binary(e, "=") and _identifier(e.left) in ptrs:
                return nonnull(e.right)
            return False

        def fold(stmt):
            if not isinstance(stmt, (ast.IfStmt, ast.IfStmtElse)):
                return stmt
            cond = stmt.condition
            if not isinstance(cond, ast.BinaryOp) or _op(cond) not in ("==", "!="):
                return stmt
            tested = cond.left if null(cond.right) else cond.right if null(cond.left) else None
            if not nonnull(tested):
                return stmt
            if any(
                isinstance(s, (ast.LabelStmt, ast.CaseStmt, ast.DefaultStmt, ast.Declaration))
                for s in walk(stmt)
            ):
                return stmt
            taken = stmt.then_branch if _op(cond) == "!=" else getattr(stmt, "else_branch", None)
            use = ast.ExpressionStmt(expr=tested)
            return ast.CompoundStmt(items=[use, taken]) if taken else use

        for block in nodes:
            if isinstance(block, ast.CompoundStmt):
                block.items = [fold(item) for item in block.items]
            for attr in ("body", "then_branch", "else_branch", "stmt"):
                sub = getattr(block, attr, None)
                if sub:
                    setattr(block, attr, fold(sub))
        fields(fn, nonnull)


def fields(fn, nonnull):
    nodes = list(walk(fn.body))
    if any(isinstance(x, (ast.GotoStmt, ast.LabelStmt)) for x in nodes):
        return
    types = {}
    invalid = set(function_param_names(fn))

    def key(e):
        if isinstance(e, ast.Identifier):
            return e.name.text
        if isinstance(e, (ast.Member, ast.ArrowMember)):
            obj = e.obj
            if isinstance(e, ast.ArrowMember):
                if not isinstance(obj, ast.UnaryOp) or _op(obj) != "&":
                    return
                obj = obj.operand
            if isinstance(obj, ast.Identifier):
                return (obj.name.text, e.member.text)

    members = {id(x.obj) for x in nodes if isinstance(x, ast.ArrowMember) and key(x)}
    for x in nodes:
        if isinstance(x, ast.Declaration):
            for name, t, init, isfn in iter_var_decls(x):
                if name in types or t.is_volatile or decl_storage_class(x.decl_specs):
                    invalid.add(name)
                types[name] = t
        if isinstance(x, ast.UnaryOp) and _op(x) == "&" and id(x) not in members:
            invalid.update(_identifier(a) for a in walk(x.operand))
    allowed = set(types) - invalid
    if not any(t.kind == "struct" and name in allowed for name, t in types.items()):
        return

    def permitted(k):
        return (k[0] if isinstance(k, tuple) else k) in allowed

    def value(e):
        if _integer(e) is not None:
            return _integer(e)
        if null(e):
            return 0
        if nonnull(e) and isinstance(e, ast.UnaryOp):
            return True
        if isinstance(e, ast.TernaryOp):
            if nonnull(e):
                return True
            cond = value(e.condition)
            return None if cond is None else value(e.true_expr if cond else e.false_expr)
        k = key(e)
        if permitted(k):
            return env.get(k)
        if isinstance(e, ast.BinaryOp) and _op(e) in ("==", "!=", "&&", "||", "&"):
            a, b = value(e.left), value(e.right)
            if a is None or b is None or a is True or b is True:
                return
            return {
                "==": int(a == b),
                "!=": int(a != b),
                "&&": int(a and b),
                "||": int(a or b),
                "&": a & b,
            }[_op(e)]

    def kills(stmt):
        return {
            key(a.left if isinstance(a, ast.BinaryOp) else a.operand)
            for a in walk(stmt)
            if (
                isinstance(a, ast.BinaryOp)
                and _op(a) in ("=", "+=", "-=", "*=", "/=", "%=", "|=", "^=", "&=", "<<=", ">>=")
            )
            or (isinstance(a, (ast.UnaryOp, ast.PostfixOp)) and _op(a) in ("++", "--"))
        }

    def effect(e):
        if isinstance(e, ast.SequenceExpr):
            effect(e.left)
            effect(e.right)
            return
        if isinstance(e, ast.BinaryOp) and _op(e) in ("=", "&=") and permitted(key(e.left)):
            k = key(e.left)
            v = value(e.right)
            if _op(e) == "&=":
                v = env[k] & v if k in env and v is not None else None
            if v is None:
                env.pop(k, None)
            else:
                env[k] = v
                if (
                    isinstance(e.right, ast.TernaryOp)
                    and v is not True
                    and isinstance(e.right.condition, (ast.Identifier, ast.Cast))
                ):
                    e.right = make_int_lit(v)
            return
        for k in kills(e):
            env.pop(k, None)

    def step(stmt):
        if isinstance(stmt, ast.CompoundStmt):
            stmt.items = [step(x) for x in stmt.items]
        elif isinstance(stmt, ast.ExpressionStmt):
            effect(stmt.expr)
        elif isinstance(stmt, (ast.IfStmt, ast.IfStmtElse)):
            c = stmt.condition
            val = value(c)
            if (
                val is not None
                and isinstance(c, ast.BinaryOp)
                and _op(c) in ("==", "!=", "&&", "||")
                and not any(
                    isinstance(a, (ast.CaseStmt, ast.DefaultStmt, ast.Declaration))
                    for a in walk(stmt)
                )
            ):
                taken = stmt.then_branch if val else getattr(stmt, "else_branch", None)
                return step(taken) if taken else ast.EmptyStmt()
            for k in kills(c):
                env.pop(k, None)
            prev = env.copy()
            stmt.then_branch = step(stmt.then_branch)
            left = env.copy()
            env.clear()
            env.update(prev)
            if getattr(stmt, "else_branch", None):
                stmt.else_branch = step(stmt.else_branch)
            for k in list(env):
                if left.get(k) != env[k]:
                    env.pop(k)
        elif isinstance(stmt, (ast.ForStmt, ast.WhileStmt, ast.DoWhileStmt)):
            for k in kills(stmt):
                env.pop(k, None)
            saved = env.copy()
            stmt.body = step(stmt.body)
            env.clear()
            env.update(saved)
        else:
            for k in kills(stmt):
                env.pop(k, None)
        return stmt

    env = {}
    step(fn.body)
    # Drop stores of pure integer constants to private scalar slots with no reads.
    exprs = [x for x in walk(fn.body) if isinstance(x, ast.ExpressionStmt)]

    def stores(x):
        if isinstance(x, ast.SequenceExpr):
            return stores(x.left) + stores(x.right)
        if (
            isinstance(x, ast.BinaryOp)
            and _op(x) in ("=", "&=")
            and permitted(key(x.left))
            and _integer(x.right) is not None
        ):
            return [x]
        return []

    ss = [s for e in exprs for s in stores(e.expr)]
    writes = {id(s.left) for s in ss}
    reads = {
        key(x)
        for x in walk(fn.body)
        if id(x) not in writes and isinstance(x, (ast.Identifier, ast.Member, ast.ArrowMember))
    }

    def remove(x):
        if isinstance(x, ast.SequenceExpr):
            x.left = remove(x.left)
            x.right = remove(x.right)
            if _integer(x.left) == 0:
                return x.right
            if _integer(x.right) == 0:
                return x.left
        if isinstance(x, ast.BinaryOp) and id(x.left) in writes and key(x.left) not in reads:
            return make_int_lit(0)
        return x

    for e in exprs:
        e.expr = remove(e.expr)
