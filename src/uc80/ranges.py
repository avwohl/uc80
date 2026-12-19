"""Value ranges of integer locals, for the 16-bit compare (docs/range_compare.md).

A signed 16-bit compare of ``x`` with a constant costs 44 T-states, an
unsigned compare costs 22.  The two give the same answer when both operands
are in 0..32767.  The loop variable of ``for (x = 0; x < 80; x++)`` is in
that range, but the compare does not know this.  This pass finds the
ranges.  It has two parts.

Function-wide ranges.  A local variable is tracked when its type is a
signed 16-bit integer, it is not volatile, it has automatic storage, it is
not a parameter and its address is never taken.  Every store to the
variable is one of these:

  - ``v = e`` or an initializer ``e``: the range of ``e``;
  - the update clause of a ``for`` statement: ``v++``, ``++v`` or
    ``v += s``, where the condition of the statement has the conjunct
    ``v < L`` or ``v <= L``, the body and the condition store nothing to
    ``v``, and ``s`` is not negative.  The update runs only when the
    condition was true, so the new value is at most ``top + max(s)``,
    where ``top`` is the largest value that the condition lets through.

Any other store (``v--``, ``v -= e``, ``v++`` outside such a update) gives
the full range.  The ranges are the least solution of these equations,
found by iteration; the result is checked once more at the end and a
variable that fails the check gets the full range.

The range of an expression comes from the ranges of the variables and
from the operators + - * << >> & | ^ % / and unary - ~ on integer
constants.  A value that leaves the range of the 16-bit int gives no range
(the code wraps).  Anything else (a call, a load, a variable that is not
tracked) gives no range.

Loop ranges.  Inside a ``for`` statement of the form above, whose init
clause stores ``v = e`` or declares ``v`` with an initializer, the
variable ``v`` is in ``min(e) .. max(max(e), top + max(s))`` whatever other
stores to ``v`` the function has.  This holds for the condition, the body
and the update, and only there.  It needs a loop body that stores nothing to
``v``, declares no other ``v``, and has no label and no case label of a
switch outside the loop (a jump into the loop could skip the condition).

The code generator asks the range of both operands of a compare of two
16-bit signed values.  When both are in 0..32767 it uses the unsigned
compare.

No label, no inline assembly and no statement expression may be in the
function for the function-wide ranges.
"""

from __future__ import annotations

import os


from uc_core.ranges import IntegerRanges


class RangeMixin(IntegerRanges):
    range_debug = bool(os.environ.get("UC80_RANGE_DEBUG"))

    # -- the use ---------------------------------------------------------

    def _is_nonneg_operand(self, e) -> bool:
        """``e`` is in 0..32767."""
        r = self._ival(e)
        return r is not None and r[0] >= 0 and r[1] <= self.type_config.int_max

    def _both_nonneg(self, left, right) -> bool:
        return (self.enable_range_cmp
                and (self._range_env or self._range_scoped
                     or self._const_val(left) is not None
                     or self._const_val(right) is not None)
                and self._is_nonneg_operand(left)
                and self._is_nonneg_operand(right))
