"""Select a compact console formatter for a closed set of literal formats."""

from uc_core import ast
from uc_core._dcfast import fields, is_dataclass

from .printf_hook import PRINTF_FORMAT_ARG

ENTRY = "@uc80_printf"


def conversions(unit, decode):
    """Find every conversion or decline the whole program.

    Only the direct callee of a checked call may name printf. Walk initializers
    and nested lists as well as function bodies so an escaped address, another
    printf-family entry or an opaque assembly reference keeps the full engine.
    """
    specs = set()
    stack = list(unit.items)
    seen = set()
    while stack:
        node = stack.pop()
        if isinstance(node, (list, tuple)):
            stack.extend(node)
            continue
        if not is_dataclass(node) or id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, ast.AsmDeclaration):
            return None
        if isinstance(node, ast.Identifier) and node.name.text in PRINTF_FORMAT_ARG:
            return None
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Identifier)
                and node.func.name.text == "printf" and node.args):
            arg = node.args[0]
            parts = arg if isinstance(arg, list) else [arg]
            if not parts or not all(isinstance(p, ast.StringLiteral)
                                    and p.value.text.startswith('"') for p in parts):
                return None
            text = "".join(decode(p.value.text) for p in parts)
            if not text.isascii() or "\0" in text:
                return None
            i = 0
            nargs = 1
            while i < len(text):
                if text[i] == "%":
                    i += 1
                    if i == len(text) or text[i] not in "diusc%":
                        return None
                    specs.add(text[i])
                    nargs += text[i] != "%"
                i += 1
            if len(node.args) != nargs:
                return None
            stack.extend(node.args[1:])
        else:
            stack.extend(getattr(node, f.name) for f in fields(node))
    return specs or None


def emit(ctx, specs):
    """Keep the normal variadic ABI. IX points to the last consumed argument,
    HL scans the format and BC counts C characters before CR/LF translation.
    __conout takes E and preserves BC, DE and HL.
    """
    op = ctx.emit_instr
    label = ctx.emit_label
    ctx.implicit_externs.add("__conout")
    ctx.emit("; Compact console printf for literal formats")
    label(ENTRY)
    op("push", "IX")
    op("ld", "IX,4")
    op("add", "IX,SP")
    op("push", "BC")
    op("push", "DE")
    op("ld", "L,(IX+0)")
    op("ld", "H,(IX+1)")
    op("ld", "BC,0")
    label("@pf_next")
    op("ld", "A,(HL)")
    op("inc", "HL")
    op("or", "A")
    op("jr", "Z,@pf_done")
    op("ld", "E,A")
    op("cp", "37")
    op("jr", "Z,@pf_format")
    label("@pf_char")
    op("inc", "BC")
    op("call", "__conout")
    op("jr", "@pf_next")
    label("@pf_done")
    op("ld", "H,B")
    op("ld", "L,C")
    op("pop", "DE")
    op("pop", "BC")
    op("pop", "IX")
    op("ret")

    label("@pf_format")
    op("ld", "A,(HL)")
    op("inc", "HL")
    if specs == {"%"}:
        op("jr", "@pf_char")
        return
    if "%" in specs:
        op("cp", "37")
        op("jr", "Z,@pf_char")
    op("inc", "IX")
    op("inc", "IX")
    if "c" in specs:
        op("ld", "E,(IX+0)")
        if specs <= {"c", "%"}:
            op("jr", "@pf_char")
            return
        op("cp", "'c'")
        op("jr", "Z,@pf_char")

    op("push", "HL")
    op("ld", "L,(IX+0)")
    op("ld", "H,(IX+1)")
    decimal = specs & set("diu")
    if "s" in specs:
        if decimal:
            op("cp", "'s'")
            op("jr", "NZ,@pf_number")
        label("@pf_string")
        op("ld", "A,(HL)")
        op("inc", "HL")
        op("or", "A")
        op("jr", "Z,@pf_resume")
        op("ld", "E,A")
        op("inc", "BC")
        op("call", "__conout")
        op("jr", "@pf_string")
        label("@pf_resume")
        op("pop", "HL")
        op("jr", "@pf_next")
    if not decimal:
        return

    label("@pf_number")
    if decimal != {"u"}:
        if "u" in decimal:
            op("cp", "'u'")
            op("jr", "Z,@pf_unsigned")
        op("bit", "7,H")
        op("jr", "Z,@pf_unsigned")
        op("ld", "E,45")
        op("call", "__conout")
        op("inc", "BC")
        op("xor", "A")
        op("sub", "L")
        op("ld", "L,A")
        op("ld", "A,0")
        op("sbc", "A,H")
        op("ld", "H,A")
    label("@pf_unsigned")
    op("push", "BC")
    op("ld", "BC,0")
    for divisor in (10000, 1000, 100, 10):
        op("ld", f"DE,{-divisor}")
        op("call", "@pf_digit")
    op("ld", "A,48")
    op("add", "A,L")
    op("ld", "E,A")
    op("call", "@pf_send")
    op("pop", "HL")
    op("add", "HL,BC")
    op("ld", "B,H")
    op("ld", "C,L")
    op("pop", "HL")
    op("jp", "@pf_next")

    # A starts one below '0'. Carry means another subtraction succeeded.
    # Undo the final subtraction, then suppress zeros before the first digit.
    label("@pf_digit")
    op("ld", "A,47")
    label("@pf_subtract")
    op("inc", "A")
    op("add", "HL,DE")
    op("jr", "C,@pf_subtract")
    op("sbc", "HL,DE")
    op("ld", "E,A")
    op("cp", "48")
    op("jr", "NZ,@pf_send")
    op("ld", "A,C")
    op("or", "A")
    op("ret", "Z")
    label("@pf_send")
    op("inc", "BC")
    op("jp", "__conout")
