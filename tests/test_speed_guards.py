"""Optimizer preconditions that can be checked without the CP/M toolchain."""

from itertools import product

from uc_core import ast
from uc_core._const import int_value
from uc_core.codegen_helpers import make_identifier

from bench.experiments import loop_regs, unsigned_updates
from uc80.runtime import load_runtime_library


def test_legacy_divider_opt_out():
    fast = load_runtime_library(fast_arithmetic=True)
    old = load_runtime_library(fast_arithmetic=True, compact_div16=False, fast_div16=False)
    assert "__div16_bits:" in fast.get_function("__div16").source
    assert "__dv8w" in old.get_function("__div16").source
    assert "__div16_bits:" not in old.get_function("__div16").source


def test_unsigned_fold_equivalence():
    # Compare folded prefixes of short update chains to 16-bit arithmetic.
    def assign(op, rhs):
        return ast.ExpressionStmt(expr=ast.BinaryOp(
            op=op, left=make_identifier("y"), right=rhs))

    ops = {"+=": int.__add__, "-=": int.__sub__, "*=": int.__mul__,
           "^=": int.__xor__, "|=": int.__or__, "&=": int.__and__,
           "/=": lambda a, b: a // b if b else 0,
           "%=": lambda a, b: a % b if b else 0}
    for inverted, seq in product([False, True], product(ops, repeat=3)):
        x = make_identifier("x")
        items = [assign("=", ast.UnaryOp(op="~", operand=x) if inverted else x)]
        items.extend(assign(op, x) for op in seq)
        assert unsigned_updates.simplify(items, 0, lambda _: False) is None
        result = unsigned_updates.simplify(items, 0, lambda _: True)
        if not result:
            continue
        assignment, stop = result
        value = assignment.right
        for a in (0, 1, 2, 255, 256, 0x8000, 0x83ed, 65535):
            expected = 65535 - a if inverted else a
            for op in seq[:stop-1]:
                expected = ops[op](expected, a) & 65535
            if isinstance(value, ast.UnaryOp):
                got = 65535 - a
            elif isinstance(value, ast.Identifier):
                got = a
            else:
                got = int_value(value)
            assert got == expected, (a, inverted, seq, stop)


def test_register_loop_rejects_unknown_effects():
    load = ["\tld\tHL,(??AUTO+0)", "\tld\tDE,(??AUTO+2)"]
    before = ["\tld\tBC,0", "@FORB1:", *load, "\tadd\tHL,HL", "\trl\tE", "\trl\tD",
              "\tld\t(??AUTO+0),HL", "\tld\t(??AUTO+2),DE"]
    after = ["@FORUPD2:", "\tld\tH,B", "\tld\tL,C", "\tinc\tHL", "\tld\tB,H",
             "\tld\tC,L", "\tld\tA,L", "\tsub\t13", "\tld\tA,H", "\tsbc\tA,0",
             "\tjp\tC,@FORB1", "@ENDFOR3:", *load]
    slots = {("auto", 0)}
    assert "\tdjnz\t@FORB1" in loop_regs.promote(before + after, slots)
    for lines in (["\tjp\t@FORB1"] + before + after,
                  ["\tjp\t@FORUPD2"] + before + after,
                  before + after[:-1],
                  before + ["\tcall\t_update"] + after,
                  before + ["\tld\tA,(??AUTO+6)"] + after,
                  before + ["\tld\tA,B"] + after,
                  before + ["\tjp\tNZ,@ENDFOR3"] + after):
        assert loop_regs.promote(lines, slots) == lines
