"""Reproduce the sub-1% Unix prototypes from the earlier peer study.

Only the indicated presets participate. Keep these historical transformations
out of the installed compiler. In particular the BC experiment makes an
unverified assumption about clobbers across putchar calls.
"""

from pathlib import Path
from shutil import copyfile

import retention


GENERAL = ("index", "across", "dead")
SPECIALIZED = ("mask", "range", "tested")


def install(package, trials):
    if package.resolve() == retention.SOURCE.resolve() or (package / "peer_facts.py").exists():
        raise ValueError("expected a fresh private compiler")
    if set(trials).difference(GENERAL, SPECIALIZED):
        raise ValueError("unknown peer trial")
    if "dead" in trials:
        copyfile(Path(__file__).with_name("peer_facts.py"), package / "peer_facts.py")

    def insert(trial, module, anchor, addition, *, before=False):
        if trial not in trials:
            return
        path = package / (module + ".py")
        new = addition + anchor if before else anchor + addition
        path.write_text(retention.Control(module, anchor, new).edit(path.read_text()))

    # Both presets. Fold the ratio of two sizes in an index.
    insert(
        "index", "codegen",
        '                if op not in ("+", "-", "*", "&", "|", "^"):\n                    return None\n                a, b = val',
        r"""                if op in ("/", "%") and all(
                    isinstance(operand, (ast.SizeofType, ast.SizeofExpr)) for operand in (e.left, e.right)
                ):
                    a, b = val(e.left), val(e.right)
                    if a is not None and b is not None and 0 <= a <= 65535 and 0 < b <= 65535:
                        return a // b if op == "/" else a % b
                    return None
""",
        before=True,
    )

    # Speed. Keep a word in BC across selected calls.
    insert(
        "across", "main",
        "        code = drop_unreferenced_externs(code)\n",
        r"""        if gen.optimize_code_speed and whole_program and not (mac_files or args.runtime_lib):
            import re as rx

            def promote(body):
                if rx.search(r"(?i)\b(?:BC|B|C)\b", body):
                    return body
                calls = rx.findall(r"(?i)\bcall\s+(\S+)", body)
                if not calls or set(calls) - {"_putchar", "__conout"}:
                    return body
                slots = set(rx.findall(r"\(\?\?AUTO\+\d+\)", body))
                for key in sorted(slots):
                    store = "\tld\t" + key + ",HL"
                    load = "\tld\tHL," + key
                    if (
                        body.count(key) != body.count(store) + body.count(load)
                        or body.count(store) < 2
                        or body.count(load) < 1
                        or body.index(load) < body.index(store)
                    ):
                        continue
                    if not rx.search(r"(?m)^@\w+:\n[\s\S]+?call[\s\S]+?\bj[pr]\s+@", body):
                        continue
                    body = body.replace(
                        load + "\n\tinc\tHL\n" + store + "\n\tdec\tHL\n\tld\tL,(HL)",
                        "\tld\tA,(BC)\n\tinc\tBC\n\tld\tL,A",
                    )
                    return body.replace(store, "\tld\tB,H\n\tld\tC,L").replace(load, "\tld\tH,B\n\tld\tL,C")
                return body

            chunks = code.split("; Function ")
            code = "; Function ".join([chunks[0]] + [promote(c) for c in chunks[1:]])
""",
    )

    # Size. Propagate branch and field facts alongside the newer path pass.
    insert(
        "dead", "main",
        "        gen = CodeGenerator(module_name,",
        r"""        if (
            ast_opt is not None
            and whole_program
            and args.opt_code_size
            and not args.no_optimize
            and not rom
            and not mac_files
            and not args.startup_lib
            and not args.isr_safe
            and not roots.isrs
            and not optnone_all
            and not optnone_names
            and not sdcc_found.absolute
            and not sdcc_found.naked
        ):
            from . import peer_facts

            peer_facts.run(merged_ast)
""",
        before=True,
    )

    # Speed. Hoist a mask from an invariant bit test.
    insert(
        "mask", "licm",
        "            if self.load and cont is not None and isinstance(e, ast.Index):",
        r"""            if (
                g.optimize_code_speed
                and not cond[0]
                and slot == "condition"
                and isinstance(cont, (ast.IfStmt, ast.IfStmtElse, ast.WhileStmt, ast.DoWhileStmt))
                and g.type_config.int_size == 2
                and isinstance(e, ast.BinaryOp)
                and _op(e) == "&"
                and isinstance(e.left, ast.BinaryOp)
                and _op(e.left) == ">>"
                and self.const_of(e.right) == 1
                and self.movable(e.left.right) is not None
                and self.const_of(e.left.right) is None
                and g._type_size(g._get_expr_type(e.left)) == 2
            ):
                from uc_core.ast_optimizer import _binop
                from uc_core._const import make_int_lit

                count = e.left.right
                if (
                    isinstance(count, ast.BinaryOp)
                    and _op(count) in ("+", "-")
                    and isinstance(count.left, ast.Identifier)
                    and isinstance(count.right, ast.IntLiteral)
                ):
                    count = _binop(
                        _op(count), count.left, make_int_lit(self.const_of(count.right) & 65535, unsigned=True)
                    )
                elif not isinstance(count, ast.Identifier):
                    count = None
                if count is not None:
                    mask = _binop("<<", make_int_lit(1, unsigned=True), _binop("&", count, make_int_lit(15)))
                    key = self.key(mask)
                    if key:
                        e.left, e.right = e.left.left, mask
                        c = _Cand()
                        c.expr = mask
                        c.type = g._get_expr_type(mask)
                        c.places = [(e, "right", None)]
                        c.cost = 120
                        c.uncond = True
                        order.append(("mask", len(order)))
                        found[order[-1]] = c
                        return
""",
        before=True,
    )

    # Speed. Combine the bounds of a signed range check.
    insert(
        "range", "codegen",
        "    def _gen_branch(self, cond, label: str, jump_if: bool) -> None:\n",
        r"""        if (
            self.optimize_code_speed
            and self.type_config.int_size == 2
            and byte_loops._binary(cond, "|")
            and byte_loops._binary(cond.left, "<")
            and byte_loops._binary(cond.right, ">")
            and byte_loops._integer(cond.left.right) == 0
            and "u" not in cond.left.right.value.text.lower()
            and isinstance(cond.left.left, ast.Identifier)
            and byte_loops._identifier(cond.right.left) == cond.left.left.name.text
            and byte_loops._integer(cond.right.right) is not None
            and 0 <= byte_loops._integer(cond.right.right) < 32767
        ):
            name = cond.left.left.name.text
            sym = byte_loops._local(self, name)
            if (
                sym
                and isinstance(sym.sym_type, lt.BasicType)
                and sym.sym_type.name in ("int", "short")
                and self._is_signed_type(sym.sym_type)
                and name not in self._vol_names
            ):
                self.gen_expr(cond.left.left)
                k = byte_loops._integer(cond.right.right) + 1
                self.ctx.emit_instr("ld", f"DE,{k}")
                self.ctx.emit_instr("or", "A")
                self.ctx.emit_instr("sbc", "HL,DE")
                self.ctx.emit_instr("jp", ("NC," if jump_if else "C,") + label)
                return
""",
    )

    # Size. Reuse a tested byte when advancing a pointer.
    insert(
        "tested", "codegen",
        '        else_label = self.ctx.new_label("ELSE")\n        end_label = self.ctx.new_label("ENDIF")',
        r"""
        def source(expr):
            if isinstance(expr, ast.Identifier):
                return type(expr), expr.name.text
            if isinstance(expr, (ast.ArrowMember, ast.Member)) and isinstance(expr.obj, ast.Identifier):
                return type(expr), expr.obj.name.text, expr.member.text


        tst = stmt.condition
        val = getattr(stmt.then_branch, "value", None)
        ret = self.ctx.current_return_type
        if (
            self.optimize_code_size
            and isinstance(stmt.then_branch, ast.ReturnStmtValue)
            and not getattr(stmt, "else_branch", None)
            and not self._has_vla
            and isinstance(tst, ast.UnaryOp)
            and self._op_of(tst) == "*"
            and source(tst.operand)
            and isinstance(val, ast.UnaryOp)
            and self._op_of(val) == "*"
            and isinstance(val.operand, ast.PostfixOp)
            and self._op_of(val.operand) in ("++", "--")
            and source(val.operand.operand) == source(tst.operand)
            and ret
            and ret.name == "int"
            and self._type_size(ret) == 2
            and isinstance((p := self._get_expr_type(tst.operand)), lt.PointerType)
            and self._type_size(p.base_type) == 1
            and not self._is_volatile_type(p.base_type)
            and not self._is_volatile_type(p)
            and source(tst.operand)[1] not in self._vol_names
        ):
            self._gen_lvalue_address(tst.operand)
            e = self.ctx.emit_instr
            e("ld", "E,(HL)")
            e("inc", "HL")
            e("ld", "D,(HL)")
            e("ld", "A,(DE)")
            e("or", "A")
            e("jp", "Z," + end_label)
            e("inc" if self._op_of(val.operand) == "++" else "dec", "DE")
            e("ld", "(HL),D")
            e("dec", "HL")
            e("ld", "(HL),E")
            e("ld", "L,A")
            if self._is_signed_type(p.base_type):
                e("rlca", "")
                e("sbc", "A,A")
                e("ld", "H,A")
            else:
                e("ld", "H,0")
            e("jp", f"@{self.ctx.current_function}_ret")
            self.ctx.emit_label(end_label)
            return""",
    )
    insert(
        "tested", "codegen",
        "        early = guard.then_branch",
        r"""
        a = guard.condition
        b = getattr(early, "value", None)
        if (
            self.optimize_code_size
            and isinstance(a, ast.UnaryOp)
            and self._op_of(a) == "*"
            and isinstance(b, ast.UnaryOp)
            and self._op_of(b) == "*"
            and isinstance(b.operand, ast.PostfixOp)
        ):
            return body""",
    )
