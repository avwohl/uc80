"""Block-local CSE of array element addresses, and chained constant stores.

See docs/addr_cse.md.  The pass runs on the AST of each function before
the frame is sized.  It finds the element address of ``a[i]``, ``a[i+1]``,
``p[i]``, ``s.arr[i]``, ``p->arr[i]`` and ``a[i][j]`` that the function
computes more than once on a straight run of statements, and it computes
the address once into a new local pointer::

    __acse0 = &a[i];  ...  *__acse0  ...  __acse0[1]  ...

The new local is an ordinary pointer local.  The register-locals pass
(BC, DE and IY) can move it into a register.

An address depends only on the variables in it.  A key is therefore made
of local variables that nothing can change but an assignment in the
function itself: an integer or pointer local, not volatile, with no ``&``
on its name.  A store through a pointer, a call and an interrupt cannot
change such a variable, so these do not end a run.  A run of statements
ends at an assignment to a variable of the key (anywhere inside a
statement), at a declaration of such a variable and at a label.

The second part of the file turns ``a = b = K`` with a constant K that
fits every target into ``b = K; a = K;``.
"""

from __future__ import annotations

import os
import sys

from uc_core import ast
from uc_core import ast_legacy as lt

LOOP_W = float(os.environ.get("UC80_ACSE_LOOP_W", 8.0))
# the weight of a use that a branch may skip
BRANCH_W = float(os.environ.get("UC80_ACSE_BRANCH_W", 0.5))
NEED_CERT = int(os.environ.get("UC80_ACSE_NEED_CERT", 1))
_ASSIGN = ("=", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<=", ">>=")
_ARITH = ("+", "-", "*", "<<", ">>", "&", "|", "^")


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except ValueError:
        return default


from uc_core.address_reuse import AddressReuse, _unsafe


class _Fn(AddressReuse):
    loop_weight = LOOP_W
    branch_weight = BRANCH_W

    def __init__(self, gen, func, stats):
        super().__init__(gen, func, stats)
        self.register_temp = bool(os.environ.get("UC80_ACSE_REGISTER"))
        self.mem_ok = (not gen.isr_funcs
                       and not getattr(gen, "vector_funcs", ())
                       and not os.environ.get("UC80_ACSE_NO_MEM"))
        self.min_gain = _env_float("UC80_ACSE_MIN_GAIN", 12.0)
        self.debug = bool(os.environ.get("UC80_ACSE_DEBUG"))

    # a rough cost in T-states of computing the address

    def ecost(self, e) -> float:
        if isinstance(e, ast.IntLiteral) or self.const_of(e) is not None:
            return 10
        if isinstance(e, ast.Identifier):
            v = self.vars.get(e.name.text)
            if v is not None and isinstance(v.type, lt.ArrayType):
                return 10
            return 16
        if isinstance(e, ast.BinaryOp):
            a, b = self.ecost(e.left), self.ecost(e.right)
            if e.op in ("+", "-") and self.const_of(e.right) is not None:
                k = abs(self.const_of(e.right))
                return a + (6 * k if k <= 3 else 21)
            if e.op == "*":
                return a + b + 100
            if e.op in ("<<", ">>"):
                k = self.const_of(e.right)
                return a + (11 * k if k is not None and k < 5 else 100)
            return a + b + 11
        if isinstance(e, ast.UnaryOp):
            return self.ecost(e.operand) + 20
        if isinstance(e, ast.Cast):
            return self.ecost(e.expr) + 8
        if isinstance(e, ast.Index):
            return self.ecost(e.array) + self.ecost(e.index) + 33
        if isinstance(e, (ast.Member, ast.ArrowMember)):
            return self.ecost(e.obj) + 21
        return 30

    def addr_cost(self, base, core, size) -> float:
        c = self.ecost(base) + self.ecost(core) + 11
        if size & (size - 1) == 0:
            c += 11 * (size.bit_length() - 1)
        else:
            c += 100
        return c

    def gain_of(self, members) -> float:
        """Estimated T-states that the pointer saves.  -1e9 when no access
        is certain: every access sits behind a branch, so the pointer may
        cost more than it saves (a pointer in front of a rare branch)."""
        first = members[0][2]
        c_addr = first.cost
        gain = -(c_addr + 16)
        certain = 0
        for _k, (w0, bd0), o in members:
            rel = o.w / w0 if w0 else 1.0
            use_orig = c_addr + (17 if o.off else 0)
            use_t = 16 if o.off == 0 else 30
            gain += rel * (use_orig - use_t)
            if o.bd == bd0:
                certain += 1
        if NEED_CERT and certain < NEED_CERT:
            return -1e9
        return gain

    def gen_allows(self) -> bool:
        lim = os.environ.get("UC80_ACSE_MAX")
        if lim is None:
            return True
        try:
            return self.stats["n"] < int(lim)
        except ValueError:
            return True

class AddrCseMixin:
    """The hook of the pass in the code generator."""

    enable_addr_cse = True
    enable_chain_store = True

    def _acse_run(self, unit) -> dict:
        stats = {"n": 0, "chain": 0}
        if not (self.enable_addr_cse or self.enable_chain_store):
            return stats
        if self.type_config.ptr_size != 2:
            return stats
        from . import codegen as cg
        only = os.environ.get("UC80_ACSE_ONLY")
        only = set(only.split(",")) if only else None
        saved_locals = self.ctx.locals
        for item in unit.items:
            if not isinstance(item, ast.FunctionDef) or item.body is None:
                continue
            name = cg.function_name(item)
            if name is None or (only is not None and name not in only):
                continue
            if (name in getattr(self, "naked", ())
                    or name in self.optnone or _unsafe(item.body)):
                continue
            snap = self._type_scope_snapshot()
            self.ctx.locals = {}
            try:
                self._register_body_types(item.body)
                fn = _Fn(self, item, stats)
                if not self.enable_addr_cse:
                    fn.select_and_apply = lambda: None
                try:
                    fn.run()
                except RecursionError:
                    # A very deep expression.  Every edit that the pass
                    # makes keeps the meaning of the function, so what is
                    # done so far can stay.
                    if os.environ.get("UC80_ACSE_DEBUG"):
                        print(f"acse: {name}: recursion limit",
                              file=sys.stderr)
            finally:
                self.ctx.locals = saved_locals
                self._type_scope_restore(snap)
        return stats
