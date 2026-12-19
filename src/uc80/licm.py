"""Loop-invariant code motion of pure integer expressions (docs/licm.md).

The pass runs on the AST of each function before the frame is sized, in
the place where addrcse.py runs.  In a loop such as::

    for (y = 0; y < 24; y++)
        for (x = 0; x < 80; x++)
            i = y * 80 + x;

the product ``y * 80`` has the same value in every pass of the inner loop.
The pass computes the product once into a new local before the inner loop::

    for (y = 0; y < 24; y++) {
        { int __licm0 = y * 80;
          for (x = 0; x < 80; x++)
              i = __licm0 + x; }
    }

The new local is an ordinary local.  The register-locals pass (BC, DE and
IY) can move it into a register.

What the pass moves is an expression made of integer constants, of local
variables, of casts to integer types, of unary - ~ + and of the binary
operators + - * << >> & | ^ (a shift only by a constant).  A local variable
qualifies when nothing in the loop assigns it, its address is never taken
and it is not volatile.  Such an expression reads no memory, calls nothing
and cannot trap, so evaluating it once before the loop (even when the loop
runs zero times) changes nothing that the program can observe.  An
expression moves only when it costs at least ``UC80_LICM_MINCOST`` T-states
(default 40).

With the load part (docs/licm_load.md, switch --no-licm-load) the pass also
moves the load of an array element ``tab[i]`` and the address of a row
``m[i]`` of a two-dimensional array out of a loop that has no call, no store
through a pointer and no store to the same array.

The pass leaves a loop alone when the loop holds a label, or a case label
of a switch outside the loop (a jump into the loop would skip the moved
code).  It leaves a function alone that is naked, that is an interrupt
function, or that holds inline assembly, a statement expression or setjmp.
"""

from __future__ import annotations

import os

from uc_core import ast

from uc_core.ast_ops import _fields, _is_node
from uc_core.address_reuse import _unsafe
from uc_core.licm import LoopMotion
from uc_core.row_reuse import RowWindows


def _min_cost() -> int:
    try:
        return int(os.environ.get("UC80_LICM_MINCOST", 40))
    except ValueError:
        return 40


def _load_cost(name="UC80_LICM_MINCOST_LOAD") -> int:
    try:
        return int(os.environ.get(name, 40))
    except ValueError:
        return 40


class _Fn(LoopMotion):
    unary_cost = 10
    index_cost = 16
    address_cost = 21
    double_width = 2

    @staticmethod
    def read_cost(size):
        return 7 * min(size, 2)

    def __init__(self, gen, func, stats):
        super().__init__(gen, func, stats)
        self.max_hoists = os.environ.get("UC80_LICM_MAX")
        self.min_cost = _min_cost()
        self.debug = bool(os.environ.get("UC80_LICM_DEBUG"))
        self.load_cost = _load_cost()
        self.addr_cost = _load_cost("UC80_LICM_MINCOST_ADDR")

    @staticmethod
    def width_cost(size):
        return 1.0 if size <= 2 else 2.5

    @staticmethod
    def binary_cost(op, f, ca, cb):
        if op in ("+", "-"):
            own = 12 * f
        elif op in ("&", "|", "^"):
            own = 16 * f
        elif op == "*":
            k = cb if cb is not None else ca
            if k is None:
                own = 200 * f
            else:
                k = abs(k)
                if k <= 1:
                    own = 0
                else:
                    shifts = k.bit_length() - 1
                    adds = bin(k).count("1") - 1
                    own = (11 * shifts + 12 * adds) * f
        else:
            if cb is None:
                return None
            k = cb
            if k < 0 or k >= 32:
                return None
            own = 20 if k >= 8 else 11 * k * f
        return own

    def scale_cost(self, t) -> int:
        try:
            n = self.g._type_size(t)
        except Exception:
            return 60
        if n <= 1:
            return 0
        if n & (n - 1) == 0:
            return min(11 * (n.bit_length() - 1), 40)
        return 60


class RowReuse(RowWindows, _Fn):
    row_prefix = "__uc80_row"


class LicmMixin:
    """The hook of the pass in the code generator."""

    enable_licm = True
    enable_licm_load = True
    invariant_load = False
    string_length = False
    square_step = False
    row_reuse = frozenset()

    def _licm_isr_set(self, unit) -> set:
        """The names that an interrupt function, or a function that one
        calls, mentions.  A load of such a global array does not move."""
        from . import codegen as cg
        mentions: dict = {}
        for item in unit.items:
            if not isinstance(item, ast.FunctionDef) or item.body is None:
                continue
            nm = cg.function_name(item)
            if nm is None:
                continue
            names: set = set()
            stack = [item.body]
            while stack:
                x = stack.pop()
                if isinstance(x, list):
                    stack.extend(x)
                    continue
                if not _is_node(x):
                    continue
                if isinstance(x, ast.Identifier):
                    names.add(x.name.text)
                for f in _fields(x):
                    v = getattr(x, f, None)
                    if v is not None and not isinstance(v, (str, int)):
                        stack.append(v)
            mentions[nm] = names
        roots = (set(self.isr_funcs or {})
                 | set(getattr(self, "vector_funcs", None) or ()))
        out: set = set()
        todo = [r for r in roots if r in mentions]
        seen = set(todo)
        while todo:
            f = todo.pop()
            for nm in mentions.get(f, ()):
                out.add(nm)
                if nm in mentions and nm not in seen:
                    seen.add(nm)
                    todo.append(nm)
        return out

    def _licm_run(self, unit) -> dict:
        stats = {"n": 0}
        if not self.enable_licm and not self.row_reuse:
            return stats
        from . import codegen as cg
        self._licm_isr_names = (self._licm_isr_set(unit)
                                if self.enable_licm_load else set())
        only = os.environ.get("UC80_LICM_ONLY")
        only = set(only.split(",")) if only else None
        saved_locals = self.ctx.locals
        for item in unit.items:
            if not isinstance(item, ast.FunctionDef) or item.body is None:
                continue
            name = cg.function_name(item)
            if name is None or (only is not None and name not in only):
                continue
            # Functions with a VLA still skip ordinary code motion.
            if name in self.row_reuse:
                analysis = RowReuse
            elif self.enable_licm and name not in self.optnone:
                analysis = _Fn
            else:
                continue
            if (name in getattr(self, "naked", ())
                    or name in (self.isr_funcs or {})
                    or name in (getattr(self, "vector_funcs", None) or ())
                    or _unsafe(item.body)):
                continue
            snap = self._type_scope_snapshot()
            self.ctx.locals = {}
            try:
                self._register_body_types(item.body)
                fn = analysis(self, item, stats)
                try:
                    fn.run()
                except RecursionError:
                    # every edit keeps the meaning of the function
                    pass
            finally:
                self.ctx.locals = saved_locals
                self._type_scope_restore(snap)
        return stats
