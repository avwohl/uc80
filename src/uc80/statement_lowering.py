"""Lower C2y selection headers and named jumps to ordinary C statements."""

from dataclasses import replace
import re

from uc_core import _dcfast, ast
from uc_core.volatility import children

NAMED_JUMP_SPELLING = re.compile(
    r"\b(?:break|continue)(?:\s|/\*.*?\*/|//[^\n]*\n)+[A-Za-z_]", re.DOTALL)
SELECTION_SPELLING = re.compile(r"\b(?:if|switch)\b")
_NAMED_BREAK = getattr(ast, "NamedBreakStmt", ())
_NAMED_CONTINUE = getattr(ast, "NamedContinueStmt", ())
_SELECTION_HEADER = getattr(ast, "SelectionHeader", ())
_SELECTION_DECL = getattr(ast, "SelectionDecl", ())
_LOOPS = (ast.ForStmt, ast.WhileStmt, ast.DoWhileStmt)
_TARGETS = _LOOPS + (ast.SwitchStmt,)


def lower(unit, report, named_jumps):
    active = {}
    next_label = 0
    labels_in_unit = set()
    pending = [unit] if named_jumps else []
    while pending:
        node = pending.pop()
        if isinstance(node, ast.LabelStmt):
            labels_in_unit.add(node.label.text)
        pending.extend(children(node, skip_params=False))

    def walk_children(node):
        if not _dcfast.is_dataclass(node) or isinstance(node, ast.Token):
            return
        for field in _dcfast.fields(node):
            if field.name == "pos":
                continue
            value = getattr(node, field.name)
            if isinstance(value, list):
                for i, child in enumerate(value):
                    value[i] = walk(child)
            elif _dcfast.is_dataclass(value) and not isinstance(value, ast.Token):
                new = walk(value)
                if new is not value:
                    setattr(node, field.name, new)

    def jump_destination(token, pos):
        return ast.LabelStmt(label=token, stmt=ast.EmptyStmt(pos=pos), pos=pos)

    def lower_selection(node):
        if isinstance(node, (ast.IfStmt, ast.IfStmtElse)):
            field = "condition"
        elif isinstance(node, ast.SwitchStmt):
            field = "expr"
        else:
            return node
        header = getattr(node, field)
        if isinstance(header, _SELECTION_HEADER):
            declaration, condition = header.declaration, header.expression
        elif isinstance(header, _SELECTION_DECL):
            decl = header.declarator
            item = ast.InitDeclaratorWithInit(declarator=decl, init=header.init,
                                             pos=header.pos)
            declaration = ast.Declaration(decl_specs=header.decl_specs,
                                          declarators=[item], pos=header.pos)
            while not isinstance(decl, ast.Declarator):
                decl = decl.inner
            condition = ast.Identifier(name=decl.name, pos=decl.pos)
        else:
            return node
        setattr(node, field, condition)
        return ast.CompoundStmt(items=[declaration, node], pos=node.pos)

    def walk(node):
        nonlocal next_label
        to_continue = isinstance(node, _NAMED_CONTINUE)
        if to_continue or isinstance(node, _NAMED_BREAK):
            name = node.label.text
            target = active.get(name)
            if target is None or (to_continue and not isinstance(target[0], _LOOPS)):
                what = "loop" if to_continue else "loop or switch"
                report(node, f"'{name}' does not name an enclosing {what}", node.label)
                return ast.EmptyStmt(pos=node.pos)
            destinations = target[1]
            if to_continue not in destinations:
                while True:
                    next_label += 1
                    label = f"__uc80_named_{next_label}"
                    if label not in labels_in_unit:
                        break
                destinations[to_continue] = replace(node.label, text=label)
            return ast.GotoStmt(label=destinations[to_continue], pos=node.pos)

        if named_jumps and isinstance(node, ast.LabelStmt):
            labels = []
            inner = node
            last_label = node
            while isinstance(inner, ast.LabelStmt):
                last_label = inner
                labels.append(inner.label.text)
                inner = inner.stmt
            if isinstance(inner, _TARGETS):
                exits = {}
                save = dict(active)
                active.update((name, (inner, exits)) for name in labels)
                walk_children(inner)
                active.clear()
                active.update(save)
                if True in exits:
                    inner.body = ast.CompoundStmt(
                        items=[inner.body, jump_destination(exits[True], inner.pos)],
                        pos=inner.body.pos)
                last_label.stmt = lower_selection(inner)
                if False in exits:
                    return ast.CompoundStmt(
                        items=[node, jump_destination(exits[False], inner.pos)],
                        pos=node.pos)
                return node
        walk_children(node)
        return lower_selection(node)

    walk(unit)
