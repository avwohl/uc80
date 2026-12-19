"""Study-only path-sensitive scalar and non-null facts after argument specialization."""
from uc_core import ast
from uc_core.codegen_helpers import (function_params, iter_var_decls, resolve_type_from_decl,
                                     function_name, decl_storage_class)
from uc_core import known_args as ka
from . import regcc
from .byte_loops import _identifier, _integer, _op, _binary
from uc_core.ast_ops import ASSIGN_OPS as _ASSIGN_OPS

NONNULL = object()


def address(expr):
    if isinstance(expr, ast.UnaryOp) and _op(expr) == "&":
        return bool(_identifier(expr.operand))
    if isinstance(expr, ast.TernaryOp):
        return address(expr.true_expr) and address(expr.false_expr)
    return isinstance(expr, ast.StringLiteral)


def run(unit, keep, config):
    info = ka.Analysis(unit, regcc.scan_program(unit, function_name), keep, config,
                       lambda n: "_" + n.lower() in regcc.lib_asm_names())
    for name, body in info.bodies.items():
        if any(isinstance(x, (ast.GotoStmt, ast.LabelStmt,
                              ast.AsmStmt, ast.AsmDeclaration, ast.StmtExpr)) for x in ka.walk(body.fn.body)):
            continue
        facts = {}
        private = {}
        for decl in ka.walk(body.fn.body):
            if not isinstance(decl, ast.Declaration) or decl_storage_class(decl.decl_specs):
                continue
            for key, typ, _, _ in iter_var_decls(decl):
                if (key and body.names[key] == 1 and not typ.is_volatile and not typ.is_atomic
                        and (typ.kind == "pointer" or ka.plain_int(typ))):
                    private[key] = typ
        for n in ka.walk(body.fn.body):
            if isinstance(n, ast.UnaryOp) and _op(n) == "&":
                private.pop(_identifier(n.operand), None)
        sites = [s for _, s in info.calls[name]]
        if name not in info.fixed and sites:
            for i, param in enumerate(function_params(body.fn)):
                if not isinstance(param, ast.ParamDecl):
                    continue
                key, typ = resolve_type_from_decl(param.decl_specs, param.declarator)
                if (typ.kind == "pointer" and key not in body.blocked and key not in body.writes
                        and all(len(getattr(s, "args", [])) > i and address(s.args[i]) for s in sites)):
                    facts[key] = NONNULL
        if facts or private:
            analyze(body.fn.body, facts, private)


def analyze(block, env, private):
    def value(e):
        if address(e):
            return NONNULL
        if isinstance(e, ast.Cast) and _integer(e.expr) == 0:
            return 0
        if isinstance(e, ast.Identifier):
            return env.get(_identifier(e))
        if isinstance(e, ast.UnaryOp) and _op(e) == "!":
            a = value(e.operand)
            return None if a is None else int(not a)
        if isinstance(e, ast.TernaryOp):
            test = value(e.condition)
            if test is not None:
                return value(e.true_expr if test else e.false_expr)
        if isinstance(e, ast.BinaryOp):
            op = _op(e)
            a, b = value(e.left), value(e.right)
            if op == "=" and _identifier(e.left) in private and b in (0, NONNULL):
                return b
            if a is None or b is None:
                return None
            if op in ("==", "!=") and (NONNULL not in (a, b) or 0 in (a, b)):
                return int((a == b) == (op == "=="))
            if op == "&&":
                return int(bool(a) and bool(b))
            if op == "||":
                return int(bool(a) or bool(b))
            if op == "&" and NONNULL not in (a, b):
                return a & b
        v = _integer(e)
        if v is not None and 0 <= v <= 32767:
            return v

    def store(key, val):
        t = private.get(key)
        if (t is not None and val is not None and
                (val == 0 or (val is NONNULL) == (t.kind == "pointer"))):
            env[key] = val
        else:
            env.pop(key, None)

    def kill(stmt):
        for e in ka.walk(stmt):
            if isinstance(e, ast.BinaryOp) and _op(e) in _ASSIGN_OPS:
                env.pop(_identifier(e.left), None)
            elif isinstance(e, (ast.UnaryOp, ast.PostfixOp)) and _op(e) in ("++", "--"):
                env.pop(_identifier(e.operand), None)

    def step(stmt):
        if isinstance(stmt, ast.CompoundStmt):
            stmt.items = [step(x) for x in stmt.items]
        elif isinstance(stmt, ast.Declaration):
            kill(stmt)
            for key, t, init, _ in iter_var_decls(stmt):
                store(key, value(init))
        elif isinstance(stmt, ast.ExpressionStmt) and _binary(stmt.expr, "="):
            val = value(stmt.expr.right)
            kill(stmt)
            store(_identifier(stmt.expr.left), val)
        elif isinstance(stmt, (ast.IfStmt, ast.IfStmtElse)):
            cond = stmt.condition
            test = value(cond)
            kill(cond)
            if test is not None and not any(isinstance(n, (ast.Declaration, ast.CaseStmt,
                                                             ast.DefaultStmt)) for n in ka.walk(stmt)):
                use = ast.ExpressionStmt(expr=cond)
                arm = stmt.then_branch if test else getattr(stmt, "else_branch", None)
                return ast.CompoundStmt(items=[use, step(arm)]) if arm else use
            start = dict(env)
            key = _identifier(cond)
            if key in private and private[key].kind == "pointer":
                env[key] = NONNULL
            stmt.then_branch = step(stmt.then_branch)
            left = dict(env)
            env.clear()
            env.update(start)
            if key in private:
                env[key] = 0
            if isinstance(stmt, ast.IfStmtElse):
                stmt.else_branch = step(stmt.else_branch)
            for k in list(env):
                if left.get(k) != env[k]:
                    del env[k]
        elif isinstance(stmt, (ast.ForStmt, ast.DoWhileStmt, ast.WhileStmt)):
            kill(stmt)
            start = dict(env)
            stmt.body = step(stmt.body)
            env.clear()
            env.update(start)
        else:
            kill(stmt)
        return stmt
    step(block)
