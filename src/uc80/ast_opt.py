"""Cost estimates for the Z80 and CP/M."""

import os

from uc_core import ast
from uc_core.ast_ops import _binary, _body, _expression, _fields, _identifier, _is_node
from uc_core.ast_optimizer import ASTOptimizer, _op


def _const_address(node) -> bool:
    """``name[c1][c2]...`` with integer literals: a fixed address."""
    while isinstance(node, ast.Index):
        if not isinstance(node.index, ast.IntLiteral):
            return False
        node = node.array
    return isinstance(node, ast.Identifier)


def _cost(node) -> int:
    """A rough size in bytes of the code of a tree.  A variable costs 3
    bytes (a load or a store), an operator 2, a literal 2, a fixed
    address 3, an index that is not a literal 8 bytes more than the index
    expression, a call 8 bytes more than its arguments and a loop 12 bytes
    for its control.  A constant assignment to a plain variable is free:
    the dead stores of an unrolled loop go away."""
    if node is None or isinstance(node, (str, int)):
        return 0
    if isinstance(node, list):
        return sum(_cost(x) for x in node)
    if not _is_node(node):
        return 0
    name = type(node).__name__
    if name in ("IntLiteral", "CharLiteral", "FloatLiteral",
                "StringLiteral"):
        return 2
    if name == "Identifier":
        return 3
    if name == "Index":
        if _const_address(node):
            return 3
        return 8 + _cost(node.index) + (
            0 if isinstance(node.array, (ast.Identifier, ast.Index))
            else _cost(node.array))
    if name == "ExpressionStmt":
        e = node.expr
        if (isinstance(e, ast.BinaryOp) and _op(e) == "="
                and isinstance(e.left, ast.Identifier)
                and isinstance(e.right, ast.IntLiteral)):
            return 0
        return _cost(e)
    if name in ("Call", "CallNoArgs"):
        return 8 + sum(_cost(getattr(node, f, None)) for f in _fields(node)
                       if f != "func")
    if name == "ForStmt":
        return 12 + sum(_cost(getattr(node, f, None)) for f in _fields(node))
    if name in ("WhileStmt", "DoWhileStmt"):
        return 8 + sum(_cost(getattr(node, f, None)) for f in _fields(node))
    if name in ("IfStmt", "IfStmtElse"):
        return 4 + sum(_cost(getattr(node, f, None)) for f in _fields(node))
    total = 0
    for f in _fields(node):
        total += _cost(getattr(node, f, None))
    if name in ("BinaryOp", "UnaryOp", "PostfixOp", "TernaryOp", "Cast"):
        total += 2
    return total


def large_program(unit):
    """Reserve space for runtime, data and stack in a CP/M program.

    The expression cost omits addressing, operand preservation, branches
    and the runtime. Allow about four machine bytes per unit plus 16 KiB
    of headroom before forgoing optional function expansion.
    """
    return sum(_cost(fn.body) for fn in unit.items
               if isinstance(fn, ast.FunctionDef)) >= 12 * 1024


class Uc80ASTOptimizer(ASTOptimizer):
    """Set Z80 costs and leave power-of-two operations to code generation."""

    unroll_cost = staticmethod(_cost)
    unroll_slack = 4
    # Limit expansion per loop. A large body can cost more than the back edge.
    speed_unroll_slack = 256
    debug_unroll = bool(os.environ.get("UC80_UNROLL_DEBUG"))
    unroll_declarations = False
    reduce_multiply = False
    fold_variable_zero = False

    def _try_loop_unroll(self, stmt, *, scoped_counter=False):
        # Leave conditional updates for the recurrence selector when
        # substituting the counter cannot simplify a test of the state.
        if self.speed_unroll and isinstance(stmt.condition, ast.BinaryOp):
            counter = _identifier(stmt.condition.left)
            for item in _body(stmt.body) or ():
                update = _expression(item)
                if not _binary(update, "=") or not isinstance(update.right, ast.TernaryOp):
                    continue
                state = _identifier(update.left)
                test = update.right.condition
                if (state and counter and self._expr_references_var(test, state)
                        and not self._expr_references_var(test, counter)):
                    return None
        return super()._try_loop_unroll(stmt, scoped_counter=scoped_counter)
