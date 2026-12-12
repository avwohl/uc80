"""Lexical lifetimes of automatic variable-length arrays."""

from uc_core import ast
from uc_core import ast_legacy as lt
from uc_core.volatility import children


def bounds(t, *, through_pointers=False):
    """Yield the variable dimensions of a resolved or legacy type."""
    while t is not None:
        if getattr(t, "kind", None) == "array":
            size, t = t.size_expr, t.element
        elif isinstance(t, lt.ArrayType):
            size, t = t.size, t.base_type
        elif through_pointers and getattr(t, "kind", None) == "pointer":
            t = t.pointee
            continue
        elif through_pointers and isinstance(t, lt.PointerType):
            t = t.base_type
            continue
        else:
            break
        if getattr(size, "_vla_bound", False):
            yield size


def plan(function, error):
    """Mark jumps that must restore SP and diagnose entry into a VLA scope."""
    labels = {}
    gotos = []
    loops = (ast.ForStmt, ast.WhileStmt, ast.DoWhileStmt)

    def allocated(active):
        return sum(allocates for _, allocates in active)

    def descend(node, active=(), break_at=None, continue_at=None, switch_at=None):
        if node is None:
            return
        if isinstance(node, ast.CompoundStmt):
            for i, item in enumerate(node.items):
                node.items[i] = descend(item, active, break_at, continue_at, switch_at)
                declaration = item
                while isinstance(declaration, (ast.LabelStmt, ast.CaseStmt, ast.DefaultStmt)):
                    declaration = declaration.stmt
                active += getattr(declaration, "_vla_ids", ())
            return node
        if isinstance(node, ast.ForStmt) and getattr(node.init, "_vla_ids", ()):
            initial = node.init
            node.init = None
            block = ast.CompoundStmt(items=[initial, node], pos=node.pos)
            return descend(block, active, break_at, continue_at, switch_at)
        if isinstance(node, loops):
            body = node.body
            for child in children(node, skip_params=False):
                if child is not body:
                    descend(child, active, break_at, continue_at, switch_at)
            node.body = descend(body, active, active, active, switch_at)
        elif isinstance(node, ast.SwitchStmt):
            descend(node.expr, active, break_at, continue_at, switch_at)
            node.body = descend(node.body, active, active, continue_at, active)
        elif isinstance(node, ast.LabelStmt):
            labels[node.label.text] = active
            node.stmt = descend(node.stmt, active, break_at, continue_at, switch_at)
        elif isinstance(node, (ast.CaseStmt, ast.DefaultStmt)):
            if switch_at is not None and active != switch_at:
                error(node, "switch label enters the scope of a variable length array")
            node.stmt = descend(node.stmt, active, break_at, continue_at, switch_at)
        elif isinstance(node, ast.GotoStmt):
            gotos.append((node, active))
        elif isinstance(node, (ast.BreakStmt, ast.ContinueStmt)):
            target = break_at if isinstance(node, ast.BreakStmt) else continue_at
            if target is not None and len(active) > len(target):
                node._vla_unwind = allocated(target)
        elif isinstance(node, ast.IfStmtElse):
            descend(node.condition, active, break_at, continue_at, switch_at)
            node.then_branch = descend(node.then_branch, active, break_at, continue_at, switch_at)
            node.else_branch = descend(node.else_branch, active, break_at, continue_at, switch_at)
        elif isinstance(node, ast.IfStmt):
            descend(node.condition, active, break_at, continue_at, switch_at)
            node.then_branch = descend(node.then_branch, active, break_at, continue_at, switch_at)
        else:
            for child in children(node, skip_params=False):
                descend(child, active, break_at, continue_at, switch_at)
        return node

    descend(function.body)
    for jump, active in gotos:
        target = labels.get(jump.label.text)
        if target is None:
            continue
        if active[:len(target)] != target:
            error(jump, "goto enters the scope of a variable length array", jump.label)
        elif len(active) > len(target):
            jump._vla_unwind = allocated(target)
