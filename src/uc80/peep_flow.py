"""Copies and dead register writes, by a liveness pass (docs/k2_code_size.md).

The pass runs on the assembly text after the peephole rules, on each run of
text between two inline-asm regions (main._optimize_outside_asm).  It has
three steps.

1. Copy propagation inside a basic block.  After ``ld r,s`` (both byte
   registers) a later read of r in ``ld x,r`` or in an ALU instruction on
   r reads s, as long as neither r nor s has been written.  A label, a
   call or an unconditional jump ends the block.
2. Dead register writes.  A backward liveness pass over the bytes A, B, C,
   D, E, H and L (the flags are not tracked) finds ``ld r,s`` and
   ``ld rr,n`` instructions whose result is never read, and deletes them.
   The presets also check loads from nonvolatile local slots. Other
   memory reads can be volatile, the address of a symbol can be a link
   hook, and ``ld A,I`` sets the flags. The pass assumes that unknown
   calls, returns and jumps outside the run read every register.
   A run with an instruction that the effect tables do
   not know is left alone.
3. Dead code.  An instruction behind an unconditional jump, a return or
   ``jp (HL)`` with no label between is deleted, and so is a jump to the
   label that follows it.
4. ``inc SP / inc SP`` after a call (the cleanup of an argument when DE or
   BC holds a register local) becomes ``pop AF`` when A is dead: one byte
   for two, and 4 T-states less.  The flags after a call are never used.
5. A word that a register pair already holds.  After ``ld (X),HL`` or
   ``ld HL,(X)`` the pair HL holds the word at X until a write to HL or to
   X.  A later ``ld HL,(X)`` goes, and a later ``ld DE,(X)`` becomes
   ``ld D,H`` and ``ld E,L``.  A store through a pointer, a call, a block
   move or a label clears what the pass knows.  The pass tracks labels
   only, and it ignores the objects of fixed addresses (``___abs...``).
6. A constant that a register already holds.  After ``ld HL,5`` a later
   ``ld HL,5`` goes (also for a byte register).  A label, a call or a write
   to the register ends the fact.
7. A constant offset in two steps.  ``ld HL,4 / add HL,BC / inc HL / inc HL``
   becomes ``ld HL,6 / add HL,BC``, and ``ld DE,4 / add HL,DE / inc HL``
   becomes ``ld DE,5 / add HL,DE`` when DE is dead afterwards.  The carry
   of the add must not be read.
8. The test ``while (n--)`` on a 16-bit value in memory:
   ``push HL / dec HL / ld (X),HL / pop HL / ld A,H / or L / jcc`` becomes
   ``ld A,H / or L / dec HL / ld (X),HL`` (HL holds n-1 afterwards; when
   HL is live after the test, one ``inc HL`` follows).

9. A compare of a register local with a word in memory.  The compiler
   saves the register pair that it needs to load the word, loads the word,
   and restores the pair afterwards::

       push DE / ld DE,(X) / ld A,C / sub E / ld A,B / sbc A,D / pop DE

   When HL is dead after the compare, the word goes to HL instead, and
   push and pop go: ``ld HL,(X) / ld A,C / sub L / ld A,B / sbc A,H``.
   The signed compare of a byte local with a byte in memory
   (``ld HL,X / ld D,A / ld A,(HL) / xor 128 / push DE / ld E,A / ld A,D /
   cp E / pop DE / jr nc,T``) becomes ``ld HL,X / sub (HL) / jp po,N / xor
   128 / N: jp p,T`` when A and D are dead at both ends of the jump.
   ``--no-cmp-mem`` turns this step off (docs/family_l.md).
10. A load of A that A already holds.  After ``ld A,(X)`` or ``ld (X),A``
   the register A holds the byte at X until a write to A, a call, a store
   to memory or a label that some other path reaches with another fact.
   A later ``ld A,(X)`` goes.  The fact crosses a label of the compiler
   (``@name``) when every jump to the label has the same fact.
   ``--no-a-mem`` turns this step off (docs/family_l.md).
11. ``ld A,0`` becomes ``xor A`` when no flag is read before the next
   instruction that sets all flags, a call or a return.  ``--no-zero-xor``
   turns this step off.
12. ``ld HL,X / add HL,BC`` (or DE) goes when HL already holds X plus the
   pair, also when a conditional jump stands between.  ``--no-hl-reuse``.
13. An instruction that writes only A and the flags, such as the ``rlca``
   and ``sbc A,A`` of a sign extension that nothing uses, goes when A is dead
   and no flag is read.  ``--no-dead-alu``.
14. ``inc SP / inc SP`` after a call becomes ``pop HL`` (or DE, BC) when A is
   live and the pair is dead.  ``--no-pop-cleanup``.
15. A chain of stores through a base pointer.  After ``ld HL,N / add HL,BC``
   HL holds BC plus N.  A later ``ld HL,N2 / add HL,BC`` with N2 at most three
   away from the value that HL holds now becomes ``inc HL`` (or ``dec HL``)
   in the right number (``--no-hl-reuse``).
16. The word ``(p[0] << 8) | p[1]`` of two bytes, with the pointer in BC,
   becomes ``ld D,(HL) / inc HL / ld E,(HL) / ex DE,HL`` (``--no-be16``).
17. ``ld HL,(X) / ex DE,HL`` becomes ``ld DE,(X)`` when HL is dead
   (``--no-ex-load``).
18. A step of a register-pair counter through HL.  ``ld H,B / ld L,C / inc HL
   / ld B,H / ld C,L`` becomes ``inc BC / ld H,B / ld L,C`` (the same for DE
   and for ``dec``): HL holds the new value in both.  22 T-states become 14.

19. Local value numbering. Remove repeated calculations if all live
    register bytes would keep their values and no flag use can change.
    A byte in a register can replace a repeated read. The presets use
    this step unless ``--no-local-values`` is set.
20. Keep a saved word in the other register pair with EX DE,HL when
    the intervening code can run without that pair. See ``--no-stack-exchange``.
21. Use known register bytes in place of immediate operands. The
    switch ``--no-constant-reuse`` keeps the original constant loads.
22. Use the source pair directly when both byte copies can go.
    The switch ``--no-pair-copy`` keeps the original pair operand.

The pass turns off with ``--no-flow-opt``.
"""

from __future__ import annotations

import re

from .markers import is_marker

try:  # the register effects of one instruction
    from upeepz80.z80 import effect as _effect
except Exception:  # pragma: no cover - the pass is then off
    _effect = None

ENABLED = True
DEAD_SLOT_LOADS = False
LOCAL_VALUES = False
STACK_EXCHANGE = False
CONSTANT_REUSE = False
PAIR_COPY = False
BYTE_FORWARD = False
STACK_FUNCS: dict = {}   # label -> bytes that a call of the C function reads
CHAR_L = True       # step 15, --no-char-noext
CMP_MEM = True      # step 9, --no-cmp-mem
# a debug aid that bisects a wrong result: UC80_FLOW_LIMIT=N makes only the
# first N edits of the whole compile
_LIMIT = int(__import__("os").environ.get("UC80_FLOW_LIMIT", "-1"))
_COUNT = [0]
_LAB = [0]


def _allow() -> bool:
    if _LIMIT < 0:
        return True
    _COUNT[0] += 1
    return _COUNT[0] <= _LIMIT

_BIT = {"a": 1, "b": 2, "c": 4, "d": 8, "e": 16, "h": 32, "l": 64}
_DE = _BIT["d"] | _BIT["e"]
_HL = _BIT["h"] | _BIT["l"]
_ALL = 127
_REG8 = tuple(_BIT)
_PAIRS = {"bc": ("b", "c"), "de": ("d", "e"), "hl": ("h", "l")}
_LABEL = re.compile(r"^([A-Za-z_@?$.][A-Za-z0-9_@?$.]*):")
_IMM = re.compile(r"^[-+]?(\d+|[0-9][0-9a-f]*h|0x[0-9a-f]+)$", re.IGNORECASE)
_ALU = ("add", "adc", "sub", "sbc", "and", "or", "xor", "cp")


class _Bail(Exception):
    pass


_DEBUG = bool(__import__("os").environ.get("UC80_FLOW_DEBUG"))


def _bail(why: str):
    """Leave the run alone (UC80_FLOW_DEBUG=1 says why)."""
    if _DEBUG:
        import sys
        print(f"peep_flow: run left alone: {why}", file=sys.stderr)
    raise _Bail(why)


class _R:
    """One line of the run."""

    __slots__ = ("line", "kind", "op", "ops", "rd", "wr", "flow", "target",
                 "dead", "cond", "fw", "retmask")

    def __init__(self, line: str):
        self.line = line
        self.kind = "nop"
        self.op = ""
        self.ops: list[str] = []
        self.rd = 0
        self.wr = 0
        self.flow = "next"
        self.target = None
        self.dead = False
        self.cond = False
        self.fw = False             # the instruction writes a flag
        self.retmask = _ALL         # the registers that a return reads


def _mask(regs) -> int:
    m = 0
    for r in regs:
        m |= _BIT.get(r, 0)
    return m


def _parse(lines: list[str]) -> list[_R]:
    out = []
    char_l = False      # inside a function that returns a char in L only
    ret_label = False   # the label @name_ret of that function was seen
    fn_label = False    # the label of the function is next
    for ln in lines:
        r = _R(ln)
        out.append(r)
        if ln.startswith("; Function "):
            char_l = False
        elif ln.strip() == ";@CHARL":
            char_l = CHAR_L
            ret_label = False
            fn_label = True
        elif char_l and ln and ln[0] not in " \t;" and _LABEL.match(ln):
            # the label of the function comes first; another label that is
            # not a local label of the compiler starts other code
            if fn_label:
                fn_label = False
            elif ln[0] != "@":
                char_l = False
            elif re.match(r"^@\w+_ret:", ln):
                ret_label = True
        if not ln or not ln.strip() or ln.lstrip().startswith(";"):
            continue
        if ln[0] not in " \t":
            if _LABEL.match(ln):
                r.kind = "label"
                r.op = _LABEL.match(ln).group(1)
            else:
                r.kind = "other"
            continue
        text = ln.split(";", 1)[0].strip()
        if not text:
            continue
        parts = text.split(None, 1)
        r.op = parts[0].lower()
        if SPEED_ANALYSIS and r.op == ".align":
            r.kind = "other"
            continue
        if r.op in ("db", "dw", "dd", "defb", "defw", "ds", "defs", "equ",
                    "public", "extrn", "cseg", "dseg", "common", "aseg",
                    "end", "org", "name", "title", ".z80", "if", "else",
                    "endif", "macro", "endm", "assume"):
            r.kind = "other"
            continue
        r.ops = [o.strip() for o in parts[1].split(",")] if len(parts) > 1 \
            else []
        r.kind = "ins"
        try:
            eff = _effect(r.op, ",".join(r.ops))
        except Exception:
            _bail(f"no effect for {ln.strip()}")
        if eff.size is None:
            _bail(f"unknown instruction {ln.strip()}")
        r.rd = _mask(eff.reads)
        r.wr = _mask(eff.writes)
        if eff.swap_de_hl:
            r.rd |= _DE | _HL
            r.wr |= _DE | _HL
        r.flow = eff.flow
        r.target = eff.target
        r.cond = bool(eff.cond)
        if char_l and r.op == "ret" and not r.cond:
            r.retmask = 64
            if ret_label:
                char_l = False      # the return of the epilogue ends it
        r.fw = any(w.startswith("f") for w in eff.writes)
        if r.op == "halt":
            r.flow = "next"        # an interrupt resumes at the next line
        if eff.flow == "call":
            r.rd = _ALL
            if (not eff.cond and len(r.ops) == 1
                    and r.ops[0] in STACK_FUNCS):
                r.rd = STACK_FUNCS[r.ops[0]]    # a function of the program
            # a conditional call may not run: it kills nothing
            r.wr = 0 if eff.cond else _ALL
        if r.op in ("exx",):
            _bail("exx")
        if r.op == "ex" and r.ops and r.ops[0].lower() == "af":
            _bail("ex af,af'")
    return out


def _liveness(rs: list[_R], *, track_swaps=False):
    """live_out of every record."""
    n = len(rs)
    labels = {r.op: i for i, r in enumerate(rs) if r.kind == "label"}
    # the next real record after i (labels and nops flow through)
    live_in = [0] * n
    live_out = [0] * n
    succs: list[list[int]] = [[] for _ in range(n)]
    exit_live = [0] * n
    for i, r in enumerate(rs):
        if r.kind != "ins":
            if i + 1 < n:
                succs[i] = [i + 1]
            else:
                exit_live[i] = _ALL
            continue
        f = r.flow
        nxt = i + 1 if i + 1 < n else None
        if f in ("next", "call"):
            if nxt is None:
                exit_live[i] = _ALL
            else:
                succs[i] = [nxt]
        elif f == "branch":
            if nxt is None:
                exit_live[i] = _ALL
            else:
                succs[i].append(nxt)
            t = labels.get(r.target) if r.target else None
            if t is None:
                exit_live[i] = _ALL
            else:
                succs[i].append(t)
        elif f == "jump":
            t = labels.get(r.target) if r.target else None
            if t is None:
                exit_live[i] = STACK_FUNCS.get(r.target, _ALL)
            else:
                succs[i] = [t]
        else:                        # return, stop
            exit_live[i] = r.retmask
            if r.cond and nxt is not None:
                succs[i] = [nxt]     # ret cc also falls through
    changed = True
    order = list(range(n - 1, -1, -1))
    while changed:
        changed = False
        for i in order:
            out = exit_live[i]
            for s in succs[i]:
                out |= live_in[s]
            r = rs[i]
            if r.kind == "ins":
                new = (out & ~r.wr) | r.rd
                if track_swaps and r.op == "ex" and r.wr == _DE | _HL:
                    # EX DE,HL moves D to H and E to L, and vice versa.
                    new = (out & ~r.wr) | ((out & _DE) << 2) | ((out & _HL) >> 2)
                if r.flow in ("return", "stop"):
                    new |= r.retmask
            else:
                new = out
            if out != live_out[i] or new != live_in[i]:
                live_out[i] = out
                live_in[i] = new
                changed = True
    return live_out, live_in


def _is_reg8(o: str) -> bool:
    return o.lower() in _BIT


_WORD = re.compile(r"[@A-Za-z_?$.][A-Za-z0-9_@?$.]*")
GLOBAL_COPY = True      # copies cross labels (step 1b), --no-cmp-mem


def _cp_labels(rs: list[_R]) -> set:
    """The compiler labels (``@name``) whose every use in the run is the
    target of a jump or branch of the run: the code reaches them only by
    these jumps and by falling through."""
    labs = {r.op for r in rs if r.kind == "label" and r.op.startswith("@")}
    if not labs:
        return labs
    bad = set()
    for r in rs:
        if r.kind == "label":
            continue
        text = r.line.split(";", 1)[0]
        toks = set(_WORD.findall(text))
        if r.kind == "ins" and r.flow in ("jump", "branch") and r.target:
            toks.discard(r.target)
        bad |= toks & labs
    return labs - bad


def _meet(a: dict, b: dict) -> dict:
    return {k: v for k, v in a.items() if b.get(k) == v}


def _cp_walk(rs, eligible, edge, out_edge, rewrite):
    """One forward walk of the copy facts (``cp[d] = s``: register d holds
    what register s holds).  ``edge`` holds the facts of the jumps into a
    label, as the last walk found them (a label with no entry has no jump
    that was reached yet).  The walk puts the facts at each jump into
    ``out_edge``.  Returns True when ``rewrite`` and a line changed."""
    changed = False
    cp: dict[str, str] = {}
    reach = True
    stk: list = []          # (pair, facts at the push, bytes written since)
    for r in rs:
        if r.kind == "label":
            stk = []
            if eligible is not None and r.op in eligible:
                st = None
                if reach:
                    st = dict(cp)
                e = edge.get(r.op)
                if e is not None:
                    st = dict(e) if st is None else _meet(st, e)
                cp = st if st is not None else {}
            else:
                cp = {}
            reach = True
            continue
        if r.kind != "ins":
            continue
        ops = r.ops
        new_ops = None
        if r.op == "ld" and len(ops) == 2 and _is_reg8(ops[1]):
            src = ops[1].lower()
            dst = ops[0]
            ok_dst = _is_reg8(dst) or bool(
                re.match(r"^\((hl|(ix|iy)\s*[+-][^)]*)\)$", dst, re.I))
            if SPEED_ANALYSIS and _is_reg8(dst) and cp.get(dst.lower()) == src:
                # A repeat copy is a self-move. Let the dead-write pass
                # remove it after recomputing liveness on the new reads.
                new_ops = [dst, dst]
            elif ok_dst and src in cp:
                new_ops = [dst, cp[src].upper()]
        elif r.op in _ALU:
            idx = len(ops) - 1
            if idx >= 0 and _is_reg8(ops[idx]) and (
                    len(ops) == 1 or (len(ops) == 2
                                      and ops[0].lower() == "a")):
                src = ops[idx].lower()
                if src in cp:
                    new_ops = list(ops)
                    new_ops[idx] = cp[src].upper()
        if rewrite and new_ops is not None and new_ops != ops and _allow():
            # an address register in a store keeps its name; the register
            # operand is the only one that changes
            r.ops = new_ops
            r.line = f"\t{r.op}\t{','.join(new_ops)}"
            changed = True
            try:
                eff = _effect(r.op, ",".join(r.ops))
                r.rd = _mask(eff.reads)
            except Exception:
                raise _Bail()
        # the stack of saved pairs
        restore = None
        if r.op in ("push", "pop") and len(ops) == 1 \
                and ops[0].lower() in ("bc", "de", "hl") \
                and GLOBAL_COPY:
            pr = ops[0].lower()
            if r.op == "push":
                for ent in stk:
                    ent[2] |= r.wr & ~_mask(_PAIRS[ent[0]])
                stk.append([pr, dict(cp), 0])
            elif stk and stk[-1][0] == pr:
                ent = stk.pop()
                restore = ent
                for o in stk:
                    o[2] |= r.wr & ~_mask(_PAIRS[o[0]])
            else:
                stk = []
        else:
            if r.op in ("push", "pop") or any(
                    o.lower() == "sp" for o in ops):
                stk = []
            else:
                for ent in stk:
                    ent[2] |= r.wr & ~_mask(_PAIRS[ent[0]])
        # invalidate by the writes
        if r.wr:
            for k in list(cp):
                if _BIT[k] & r.wr or _BIT[cp[k]] & r.wr:
                    del cp[k]
        if restore is not None:
            _, snap, w = restore
            for d, sr in snap.items():
                if not ((_BIT[d] | _BIT[sr]) & w):
                    cp[d] = sr
        if r.flow in ("jump", "branch") and r.target and out_edge is not None:
            prev = out_edge.get(r.target)
            out_edge[r.target] = dict(cp) if prev is None \
                else _meet(prev, cp)
        if r.flow in ("call", "jump", "return", "stop"):
            cp.clear()
            if r.flow in ("jump", "return", "stop") and not r.cond:
                reach = False
                stk = []
            continue
        if (r.op == "ld" and len(r.ops) == 2 and _is_reg8(r.ops[0])
                and _is_reg8(r.ops[1])):
            d, s = r.ops[0].lower(), r.ops[1].lower()
            if d != s:
                cp[d] = s
    return changed


def _copy_prop(rs: list[_R]) -> bool:
    """Step 1 and 1b."""
    eligible = _cp_labels(rs) if GLOBAL_COPY else None
    edge: dict = {}
    if eligible:
        for _ in range(8):
            out: dict = {}
            _cp_walk(rs, eligible, edge, out, False)
            if out == edge:
                break
            edge = out
        else:
            eligible = None
    else:
        eligible = None
    return _cp_walk(rs, eligible, edge, None, True)


_SLOT = re.compile(r"\((?:IX[+-]\d+|\?\?AUTO\+\d+)\)", re.I)


def _dead_slot_loads(rs: list[_R]) -> bool:
    """Remove a local load only if every destination byte is dead."""
    candidates = []
    in_function = fenced = False
    for i, r in enumerate(rs):
        if r.kind == "label":
            # Each volatile access has its own fence, even across asm regions.
            fenced = r.op.startswith("??VOL")
            if not fenced and not r.op.startswith("@"):
                in_function = r.op in STACK_FUNCS
        elif r.kind == "ins":
            if (in_function and not fenced and r.op == "ld" and not r.fw
                    and r.wr and len(r.ops) == 2 and _SLOT.fullmatch(r.ops[1])):
                candidates.append(i)
            fenced = False
    if not candidates:
        return False
    live, _ = _liveness(rs, track_swaps=True)
    changed = False
    for i in candidates:
        if not (rs[i].wr & live[i]) and _allow():
            rs[i].dead = True
            changed = True
    return changed


def _dead_writes(rs: list[_R]) -> bool:
    """Step 2."""
    live_out, _ = _liveness(rs)
    changed = False
    for i, r in enumerate(rs):
        if r.kind != "ins" or r.op != "ld" or len(r.ops) != 2 or r.fw:
            continue                # ld A,I and ld A,R set the flags
        d = r.ops[0].lower()
        s = r.ops[1]
        if d in _BIT:
            dm = _BIT[d]
            # a symbol is not deleted: a load of an address can be the
            # way that the compiler makes the linker take a module
            # (__sc_float_on)
            if not (_is_reg8(s) or _IMM.match(s)):
                continue
            if s.lower() == d:
                if _allow():
                    r.dead = True
                    changed = True
                continue
            if not (dm & live_out[i]) and _allow():
                r.dead = True
                changed = True
        elif d in _PAIRS and _IMM.match(s):
            dm = _mask(_PAIRS[d])
            if not (dm & live_out[i]) and _allow():
                r.dead = True
                changed = True
    return changed


def _dead_code(rs: list[_R]) -> bool:
    """Step 3."""
    changed = False
    unreachable = False
    n = len(rs)
    labels_after: dict[int, set] = {}
    for i, r in enumerate(rs):
        if r.kind == "label":
            unreachable = False
            continue
        if r.kind != "ins":
            continue
        if unreachable:
            if _allow():
                r.dead = True
                changed = True
            continue
        if r.flow == "jump" and not r.dead and r.target:
            # a jump to the label that follows it
            j = i + 1
            while j < n and rs[j].kind in ("nop", "label"):
                if (rs[j].kind == "label" and rs[j].op == r.target
                        and _allow()):
                    r.dead = True
                    changed = True
                    break
                j += 1
            if r.dead:
                continue
        if not r.cond and r.flow in ("jump", "stop", "return"):
            unreachable = True
    return changed


_ADDR = re.compile(
    r"^\(\s*([A-Za-z_@?$.][A-Za-z0-9_@?$.]*)\s*(?:([+-])\s*(\d+))?\s*\)$")
_PAIR_NAMES = ("hl", "de", "bc")
_MEM_WRITE_OPS = frozenset((
    "inc", "dec", "rl", "rr", "rlc", "rrc", "sla", "sra", "srl", "sll",
    "set", "res", "ldi", "ldir", "ldd", "lddr", "ini", "inir", "ind",
    "indr", "rld", "rrd", "ex", "call", "rst", "halt"))


def _label_addr(op: str):
    """(label, offset) of an operand ``(label+n)``, else None.  The names
    of the objects at fixed addresses can alias each other: no."""
    m = _ADDR.match(op.strip())
    if m is None:
        return None
    name = m.group(1)
    if name.lower() in ("hl", "de", "bc", "ix", "iy", "sp", "af", "c"):
        return None
    if name.startswith("___abs") or name.lower() == "___abs":
        return None
    off = int(m.group(3)) if m.group(3) else 0
    if m.group(2) == "-":
        off = -off
    return name, off


def _loop_labels(rs: list[_R]) -> set[str]:
    """Labels ``@FORB...`` that only backward jumps and the line before
    reach, and that the run names nowhere else (step 5, loop entry)."""
    pos = {r.op: i for i, r in enumerate(rs) if r.kind == "label"
           and r.op.startswith("@FORB")}
    if SPEED_ANALYSIS:
        # A top-tested for loop also carries a stored induction variable
        # into the next test. Require the closing jump in this asm segment.
        backs = {r.target for r in rs if r.kind == "ins" and r.flow == "jump"}
        pos.update({r.op: i for i, r in enumerate(rs) if r.kind == "label"
                    and r.op in backs and re.fullmatch(r"@FOR\d+", r.op)})
    if not pos:
        return set()
    bad: set[str] = set()
    for i, r in enumerate(rs):
        if r.kind == "label":
            continue
        for name in pos:
            if name in r.line:
                if (r.kind == "ins" and r.flow in ("jump", "branch")
                        and r.target == name and i > pos[name]
                        and r.op in ("jr", "jp", "djnz")):
                    continue
                bad.add(name)
    return set(pos) - bad


def _mem_forward(rs: list[_R]) -> bool:
    """Step 5.  A loop entry label (``@FORB``) keeps the facts that the
    line before it and every jump to it agree on."""
    loops = _loop_labels(rs)
    if not loops:
        return _mem_walk(rs, True, {}, None)[0]
    allowed: dict[str, object] = {name: None for name in loops}
    for _ in range(8):
        entry: dict = {}
        jf: dict = {name: [] for name in loops}
        _mem_walk(rs, False, allowed, (entry, jf))
        changed = False
        for name in loops:
            e = dict(entry.get(name) or {})
            for f in jf[name]:
                e = {k: v for k, v in e.items() if f.get(k) == v}
            if allowed[name] != e:
                allowed[name] = e
                changed = True
        if not changed:
            break
    else:
        allowed = {name: {} for name in loops}
    return _mem_walk(rs, True, allowed, None)[0]


def _mem_walk(rs: list[_R], apply: bool, allowed: dict, rec):
    """One walk of step 5.  ``apply`` False only follows the facts.
    ``allowed`` maps a loop label to the facts that it keeps (None: the
    facts of the line before).  ``rec`` collects (entry facts, facts at
    each jump to a loop label)."""
    changed = False
    facts: dict[tuple[str, int], str] = {}

    def drop_overlap(sym: str, off: int, width: int) -> None:
        for (fs, fo) in list(facts):
            if fs == sym and fo <= off + width - 1 and fo + 1 >= off:
                del facts[(fs, fo)]

    def drop_pair_bytes(wr: int) -> None:
        for k in list(facts):
            if _mask(_PAIRS[facts[k]]) & wr:
                del facts[k]

    for r in rs:
        if r.kind == "label":
            if r.op in allowed:
                keep = allowed[r.op]
                if keep is None:
                    keep = dict(facts)
                if rec is not None:
                    rec[0][r.op] = dict(facts)
                facts.clear()
                facts.update(keep)
            else:
                facts.clear()
            continue
        if r.kind != "ins" or r.dead:
            continue
        if (rec is not None and r.target in allowed and r.target
                and r.flow in ("jump", "branch")):
            rec[1][r.target].append(dict(facts))
        ops = [o.strip() for o in r.ops]
        low = [o.lower() for o in ops]
        # a load of a pair from a label
        if (r.op == "ld" and len(ops) == 2 and low[0] in _PAIR_NAMES
                and _label_addr(ops[1]) is not None):
            sym, off = _label_addr(ops[1])
            held = facts.get((sym, off))
            if held == low[0]:
                if not apply:
                    continue
                if _allow():
                    r.dead = True
                    changed = True
                    continue
            elif held is not None and not apply:
                drop_pair_bytes(_mask(_PAIRS[low[0]]))
                facts[(sym, off)] = low[0]
                continue
            elif held is not None and _allow():
                d, h = _PAIRS[low[0]], _PAIRS[held]
                r.line = (f"\tld\t{d[0].upper()},{h[0].upper()}\n"
                          f"\tld\t{d[1].upper()},{h[1].upper()}")
                r.op = "ld"
                r.ops = [d[0].upper(), h[0].upper()]
                r.wr = _mask(d)
                r.rd = _mask(h)
                drop_pair_bytes(r.wr)
                facts[(sym, off)] = low[0]
                changed = True
                continue
            drop_pair_bytes(r.wr)
            facts[(sym, off)] = low[0]
            continue
        # a store of a pair to a label
        if (r.op == "ld" and len(ops) == 2 and low[1] in _PAIR_NAMES
                and _label_addr(ops[0]) is not None):
            sym, off = _label_addr(ops[0])
            drop_overlap(sym, off, 2)
            facts[(sym, off)] = low[1]
            continue
        # other writes
        if r.flow == "call" or r.op in _MEM_WRITE_OPS and (
                r.op in ("ldi", "ldir", "ldd", "lddr", "ini", "inir", "ind",
                         "indr", "rld", "rrd", "call", "rst", "halt")
                or any(o.startswith("(") for o in ops)):
            facts.clear()
            continue
        if r.op == "ld" and ops and ops[0].startswith("("):
            tgt = _label_addr(ops[0])
            if tgt is None:
                facts.clear()
            else:
                wide = len(low) > 1 and low[1] in ("hl", "de", "bc", "sp",
                                                   "ix", "iy")
                drop_overlap(tgt[0], tgt[1], 2 if wide else 1)
            continue
        if r.wr:
            drop_pair_bytes(r.wr)
        if r.flow in ("jump", "return", "stop"):
            facts.clear()
    return changed, facts


def _int_of(op: str):
    op = op.strip()
    if not _IMM.match(op):
        return None
    t = op.lower()
    try:
        if t.endswith("h"):
            return int(t[:-1], 16)
        if t.startswith(("0x", "-0x", "+0x")):
            return int(t, 16)
        return int(t, 10)
    except ValueError:
        return None


def _constant_operand(r: _R, known: dict[str, int]):
    """Use a register in place of an immediate operand when that costs less."""
    if not known or not r.ops or (r.op != "ld" and r.op not in _ALU):
        return None
    value = _int_of(r.ops[-1])
    if value is None:
        return None
    dst = r.ops[0].lower() if len(r.ops) == 2 else ""
    if r.op == "ld" and dst in _PAIRS:
        # One immediate byte or two register moves beat a word load.
        # Never read the high byte after the first move has replaced it.
        moves = []
        written = None
        for reg, byte in zip(_PAIRS[dst], ((value >> 8) & 255, value & 255)):
            if known.get(reg) == byte:
                continue
            src = next((k for k in known if k != written and known[k] == byte), None)
            moves.append((reg, src, byte))
            written = reg
        if not moves or (len(moves) == 2 and not all(src for _, src, _ in moves)):
            return None
        return "\n".join(f"\tld\t{reg.upper()},{src.upper() if src else byte}"
                         for reg, src, byte in moves)

    if r.op == "ld":
        if dst not in _BIT and dst != "(hl)" and not _INDEX_BYTE.fullmatch(dst):
            return None
        if known.get(dst) == (value & 255):
            return None  # The original pass removes this load.
    elif len(r.ops) != 1 and dst != "a":
        return None
    src = next((k for k in known if known[k] == (value & 255)), None)
    if src is None:
        return None
    return f"\t{r.op}\t" + ",".join([*r.ops[:-1], src.upper()])


def _const_forward(rs: list[_R], *, reuse=False) -> bool:
    """Remove redundant loads. In the final pass, also reuse known bytes."""
    if reuse and (not STACK_FUNCS or _fixed_offsets(rs)):
        return False
    changed = False
    known: dict[str, int] = {}
    in_function = False
    for r in rs:
        if r.kind == "label":
            if reuse and not r.op.startswith(("@", "??VOL")):
                in_function = r.op in STACK_FUNCS
            known.clear()
            continue
        if r.kind != "ins" or r.dead:
            if reuse and r.kind == "other":
                known.clear()
            continue
        ops = r.ops
        low = [o.lower() for o in ops]
        if reuse and not in_function:
            continue
        if reuse:
            # A replacement has the same effect as the original instruction.
            if r.op == "ex" and low == ["de", "hl"]:
                swap = {"h": "d", "l": "e", "d": "h", "e": "l"}
                known = {swap.get(k, k): v for k, v in known.items()}
                continue
            line = _constant_operand(r, known)
            if line is not None and _allow():
                r.line = line
                changed = True
            if r.op in ("xor", "sub") and low == ["a"]:
                known["a"] = 0
                continue
        if r.op == "ld" and len(ops) == 2:
            dst = low[0]
            v = _int_of(ops[1])
            if v is not None and dst in _BIT:
                v &= 0xFF
                if known.get(dst) == v:
                    if _allow():
                        r.dead = True
                        changed = True
                        continue
                known[dst] = v
                continue
            if v is not None and dst in _PAIRS:
                v &= 0xFFFF
                hi, lo = _PAIRS[dst]
                if known.get(hi) == v >> 8 and known.get(lo) == v & 255:
                    if _allow():
                        r.dead = True
                        changed = True
                        continue
                known[hi] = v >> 8
                known[lo] = v & 255
                continue
            if dst in _BIT and low[1] in _BIT:
                if low[1] in known:
                    known[dst] = known[low[1]]
                else:
                    known.pop(dst, None)
                continue
        if r.wr:
            for k in list(known):
                if _BIT[k] & r.wr:
                    del known[k]
        if r.flow in ("jump", "return", "stop", "call"):
            known.clear()
    return changed


_CARRY_READERS = frozenset(("adc", "sbc", "rl", "rr", "rla", "rra", "ccf",
                            "daa"))
# instructions that set the carry flag and do not read it
_CARRY_WRITERS = frozenset(("add", "sub", "and", "or", "xor", "cp", "neg",
                            "rlca", "rrca", "rlc", "rrc", "sla", "sra",
                            "srl", "scf"))


def _carry_dead_after(rs: list[_R], start: int) -> bool:
    """The carry flag (and the half carry) is not read before an
    instruction sets it again, on the straight line from record ``start``.
    A conditional jump or return ends the search with "no"."""
    steps = 0
    for r in rs[start:]:
        if r.kind != "ins":
            continue
        steps += 1
        if steps > 14:
            return False
        if r.op in _CARRY_READERS:
            return False
        if r.flow == "call":
            return True
        if r.flow == "branch" or (r.flow == "return" and r.cond):
            return False
        if r.flow in ("jump", "return", "stop"):
            return True
        if r.op in ("push", "ex") and r.ops and r.ops[0].lower() == "af":
            return False
        if r.op in _CARRY_WRITERS:
            return True
    return False


def _fold_offsets(rs: list[_R]) -> bool:
    """Step 7."""
    live_out, _ = _liveness(rs)
    n = len(rs)
    changed = False
    i = 0
    while i < n:
        r = rs[i]
        if not (r.kind == "ins" and not r.dead and r.op == "ld"
                and len(r.ops) == 2 and r.ops[0].lower() in _PAIR_NAMES):
            i += 1
            continue
        v = _int_of(r.ops[1])
        if v is None:
            i += 1
            continue
        j = i + 1
        while j < n and rs[j].kind == "nop":
            j += 1
        if j >= n or rs[j].kind != "ins" or rs[j].dead:
            i += 1
            continue
        a = rs[j]
        x = r.ops[0].lower()
        src = a.ops[1].lower() if len(a.ops) == 2 else ""
        if not (a.op == "add" and len(a.ops) == 2 and a.ops[0].lower() == "hl"
                and src in ("bc", "de") and (x == "hl" or x == src)):
            i += 1
            continue
        run = []
        k = j + 1
        net = 0
        while k < n:
            q = rs[k]
            if q.kind == "nop":
                k += 1
                continue
            if (q.kind == "ins" and not q.dead and q.op in ("inc", "dec")
                    and [o.lower() for o in q.ops] == ["hl"]):
                run.append(k)
                net += 1 if q.op == "inc" else -1
                k += 1
                continue
            break
        if not run:
            i += 1
            continue
        last = run[-1]
        ok = _carry_dead_after(rs, last + 1)
        if ok and x != "hl":
            ok = not (live_out[last] & _mask(_PAIRS[x]))
        if not ok or not _allow():
            i += 1
            continue
        nv = (v + net) & 0xFFFF
        r.ops = [r.ops[0], str(nv)]
        r.line = f"\tld\t{r.ops[0]},{nv}"
        for q in run:
            rs[q].dead = True
        changed = True
        i = last + 1
    return changed


def _ins_after(rs: list[_R], i: int, count: int):
    """The indexes of the ``count`` instructions that follow record i with
    no label, comment-only line or other record between, or None.  A blank
    line and a ``;#`` debug marker do not count as a record between."""
    out = []
    j = i
    while len(out) < count:
        j += 1
        if j >= len(rs):
            return None
        r = rs[j]
        if r.kind == "nop" and (not r.line.strip()
                                or is_marker(r.line)):
            continue
        if r.kind != "ins" or r.dead:
            return None
        out.append(j)
    return out


def _lc(r: _R) -> tuple:
    return (r.op, tuple(o.lower() for o in r.ops))


_MEM_WORD = re.compile(r"^\([A-Za-z_@?$.][A-Za-z0-9_@?$.]*([+-]\d+)?\)$")


BIAS_CMP = True     # step 9b, --no-cmp-mem
_SCRATCH = (("h", "l"), ("d", "e"))


def _bias_cmp(rs: list[_R], i: int, live_out) -> bool:
    """The signed byte compare of two operands through the bias 128 (see
    _cmp_mem).  Returns True after one rewrite."""
    for count in (9, 7):
        k = _ins_after(rs, i, count - 1)
        if k is None:
            continue
        recs = [rs[i]] + [rs[x] for x in k]
        idx = [i] + k
        a = [_lc(r) for r in recs]
        if a[1] != ("xor", ("128",)) or a[4] != ("xor", ("128",)):
            continue
        if not (a[3][0] == "ld" and a[3][1][0] == "a"):
            continue
        p_src = recs[0].ops[1]
        q_src = recs[3].ops[1]
        if a[2][0] != "ld" or a[2][1][1] != "a" or a[2][1][0] not in "hd" \
                or len(a[2][1][0]) != 1:
            continue
        t1 = a[2][1][0]
        t2 = {"h": "l", "d": "e"}[t1]
        if count == 7:
            if not (a[5] == ("cp", (t1,)) and a[6][0] in ("jr", "jp")
                    and len(a[6][1]) == 2 and a[6][1][0] in ("c", "nc")):
                continue
            lhs, rhs = q_src, p_src
            jmp = idx[6]
        else:
            if not (a[5] == ("ld", (t2, "a")) and a[6] == ("ld", ("a", t1))
                    and a[7] == ("cp", (t2,)) and a[8][0] in ("jr", "jp")
                    and len(a[8][1]) == 2 and a[8][1][0] in ("c", "nc")):
                continue
            lhs, rhs = p_src, q_src
            jmp = idx[8]
        # operands: P, Q are plain loads (a register, (IX+d), (sym), (HL))
        def okld(o):
            ol = o.lower()
            return (ol in _BIT or ol == "(hl)" or ol.startswith("(ix")
                    or _sym_mem(o) is not None)
        if not (okld(lhs) and okld(rhs)):
            continue
        # a scratch register that the compare names must not be a source
        if any(x.lower() in (t1, t2) for x in (lhs, rhs)):
            continue
        rl = rhs.lower()
        pre = []
        if rl in _BIT:
            operand = rhs
        elif rl == "(hl)" or rl.startswith("(ix"):
            operand = rhs
        else:
            # (sym): the address goes to HL, which must be dead after
            if live_out[jmp] & 96 or lhs.lower() in ("h", "l"):
                continue
            pre = [f"\tld\tHL,{rhs.strip()[1:-1]}"]
            operand = "(HL)"
        if live_out[jmp] & 1 or not _allow():
            continue
        _LAB[0] += 1
        lab = f"@CMP_NV{900000 + _LAB[0]}"
        cond = "M" if a[-1][1][0] == "c" else "P"
        t = recs[-1].ops[1]
        lines = [f"\tld\tA,{lhs}"] + pre + [
            f"\tsub\t{operand}", f"\tjp\tPO,{lab}", "\txor\t128",
            f"{lab}:", f"\tjp\t{cond},{t}"]
        # replace the records: the first gets all the new text, the others go
        recs[0].line = "\n".join(lines)
        for r in recs[1:]:
            r.dead = True
        return True
    return False


def _cmp_mem(rs: list[_R]) -> bool:
    """Step 9."""
    live_out, _ = _liveness(rs)
    n = len(rs)
    changed = False
    for i in range(n):
        r = rs[i]
        if r.kind != "ins" or r.dead:
            continue
        # 16 bits: push P / ld P,(X) / ld A,r1 / sub Pl / ld A,r2 /
        # sbc A,Ph / pop P
        if r.op == "push" and len(r.ops) == 1 and r.ops[0].lower() in (
                "de", "bc"):
            pr = r.ops[0].lower()
            ph, pl = _PAIRS[pr]
            k = _ins_after(rs, i, 6)
            if k is None:
                continue
            a = [_lc(rs[x]) for x in k]
            x_op = rs[k[0]].ops[1] if len(rs[k[0]].ops) == 2 else ""
            if not (a[0][0] == "ld" and a[0][1][0] == pr
                    and _MEM_WORD.match(x_op)
                    and a[1][0] == "ld" and a[1][1][0] == "a"
                    and a[1][1][1] in _BIT
                    and a[2] == ("sub", (pl,))
                    and a[3][0] == "ld" and a[3][1][0] == "a"
                    and a[3][1][1] in _BIT
                    and a[4] == ("sbc", ("a", ph))
                    and a[5] == ("pop", (pr,))):
                continue
            # a compare operand in H or L is a copy of the pair, made just
            # before the push: ld H,D / ld L,E
            cpy = {}
            back = []
            q = i - 1
            while q >= 0 and len(back) < 2:
                if rs[q].kind == "ins" and not rs[q].dead:
                    back.append(q)
                elif rs[q].kind != "nop":
                    break
                q -= 1
            for q in back:
                w = _lc(rs[q])
                if (w[0] == "ld" and len(w[1]) == 2 and w[1][0] in ("h", "l")
                        and w[1][1] in (ph, pl)):
                    cpy[w[1][0]] = w[1][1]
            regs = []
            for x in (1, 3):
                v = a[x][1][1]
                if v in ("h", "l"):
                    v = cpy.get(v)
                elif v in (ph, pl):
                    v = None
                if v is None or v in ("h", "l"):
                    break
                regs.append(v)
            if len(regs) != 2:
                continue
            if live_out[k[5]] & (32 | 64) or not _allow():
                continue
            rs[k[0]].ops = ["HL", x_op]
            rs[k[0]].line = f"\tld\tHL,{x_op}"
            rs[k[1]].ops = ["A", regs[0].upper()]
            rs[k[1]].line = f"\tld\tA,{regs[0].upper()}"
            rs[k[3]].ops = ["A", regs[1].upper()]
            rs[k[3]].line = f"\tld\tA,{regs[1].upper()}"
            rs[k[2]].ops = ["L"]
            rs[k[2]].line = "\tsub\tL"
            rs[k[4]].ops = ["A", "H"]
            rs[k[4]].line = "\tsbc\tA,H"
            r.dead = True
            rs[k[5]].dead = True
            changed = True
            continue
        # signed byte compare through the bias 128 (two forms):
        #   ld A,P / xor 128 / ld H,A / ld A,Q / xor 128 / cp H / jcc
        #   ld A,P / xor 128 / ld H,A / ld A,Q / xor 128 / ld L,A /
        #   ld A,H / cp L / jcc
        # becomes ld A,lhs / sub rhs / jp po,N / xor 128 / N: jp m|p,T
        if r.op == "ld" and len(r.ops) == 2 and r.ops[0].lower() == "a" \
                and BIAS_CMP:
            if _bias_cmp(rs, i, live_out):
                changed = True
                continue
        # signed byte against a byte in memory:
        # ld A,r / xor 128 / ld HL,X / ld D,A / ld A,(HL) / xor 128 /
        # push DE / ld E,A / ld A,D / cp E / pop DE / jr nc|c,T
        if r.op == "ld" and len(r.ops) == 2 and r.ops[0].lower() == "a" \
                and r.ops[1].lower() in _BIT:
            k = _ins_after(rs, i, 11)
            if k is None:
                continue
            a = [_lc(rs[x]) for x in k]
            if not (a[0] == ("xor", ("128",))
                    and a[1][0] == "ld" and a[1][1][0] == "hl"
                    and a[2] == ("ld", ("d", "a"))
                    and a[3] == ("ld", ("a", "(hl)"))
                    and a[4] == ("xor", ("128",))
                    and a[5] == ("push", ("de",))
                    and a[6] == ("ld", ("e", "a"))
                    and a[7] == ("ld", ("a", "d"))
                    and a[8] == ("cp", ("e",))
                    and a[9] == ("pop", ("de",))
                    and a[10][0] in ("jr", "jp")
                    and len(a[10][1]) == 2 and a[10][1][0] in ("c", "nc")):
                continue
            if rs[i].ops[1].lower() in ("h", "l"):
                continue
            jr = rs[k[10]]
            t = jr.ops[1]
            # A is dead where the jump goes and where it falls (D and E
            # keep their values, HL keeps the address)
            if live_out[k[10]] & 1 or not _allow():
                continue
            _LAB[0] += 1
            lab = f"@CMP_NV{900000 + _LAB[0]}"
            cond = "M" if a[10][1][0] == "c" else "P"
            hl_line = rs[k[1]].line
            rs[k[0]].line = hl_line
            rs[k[1]].line = "\tsub\t(HL)"
            rs[k[2]].line = f"\tjp\tPO,{lab}"
            rs[k[3]].line = "\txor\t128"
            rs[k[4]].line = f"{lab}:"
            for x in k[5:10]:
                rs[x].dead = True
            jr.line = f"\tjp\t{cond},{t}"
            changed = True
    return changed


_SYM_MEM = re.compile(
    r"^\(\s*([A-Za-z_?@$.][A-Za-z0-9_@?$.]*)(\s*[+-]\s*\d+)?\s*\)$")
_NOT_SYM = {"hl", "bc", "de", "ix", "iy", "sp", "af"}
_MEM_RMW = ("ld", "inc", "dec", "res", "set", "rl", "rr", "rlc", "rrc", "sla",
            "sra", "srl", "sll", "sl1")
_MEM_WRITERS = ("ldi", "ldir", "ldd", "lddr", "ini", "inir", "ind", "indr")
POP_CLEAN = True    # step 4 with a pair, --no-pop-cleanup
A_MEM = True        # step 10, --no-a-mem


def _sym_mem(op: str):
    """The text of ``(sym+n)`` without spaces, or None."""
    m = _SYM_MEM.match(op.strip())
    if not m or m.group(1).lower() in _NOT_SYM:
        return None
    return "(" + m.group(1) + (m.group(2) or "").replace(" ", "") + ")"


def _amem_walk(rs, eligible, edge, out_edge, rewrite):
    """Forward walk of the fact "A holds the byte at (X)".  Returns True
    when ``rewrite`` and a load went."""
    changed = False
    st = None
    reach = True
    for r in rs:
        if r.kind == "label":
            if eligible is not None and r.op in eligible:
                e = edge.get(r.op, False)
                if e is False:
                    new = st if reach else None
                elif not reach:
                    new = e
                else:
                    new = e if e == st else None
                st = new
            else:
                st = None
            reach = True
            continue
        if r.kind != "ins":
            continue
        op = r.op
        ops = r.ops
        mem = _sym_mem(ops[1]) if (op == "ld" and len(ops) == 2
                                   and ops[0].lower() == "a") else None
        if mem is not None:
            if st == mem and rewrite and _allow():
                r.dead = True
                changed = True
            st = mem
            continue
        if op == "ld" and len(ops) == 2 and ops[1].lower() == "a" \
                and _sym_mem(ops[0]) is not None:
            st = _sym_mem(ops[0])
            continue
        if r.wr & 1:
            st = None
        if ((op in _MEM_RMW and ops and ops[0].startswith("("))
                or op in _MEM_WRITERS
                or (op == "ex" and ops and ops[0].lower() == "(sp)")):
            st = None
        if r.flow in ("jump", "branch") and r.target and out_edge is not None:
            prev = out_edge.get(r.target, False)
            out_edge[r.target] = st if prev is False else (
                st if prev == st else None)
        if r.flow in ("call",):
            st = None
        elif r.flow in ("jump", "return", "stop"):
            if not r.cond:
                reach = False
            st = None
    return changed


def _a_mem(rs: list[_R]) -> bool:
    """Step 10."""
    eligible = _cp_labels(rs)
    edge: dict = {}
    if eligible:
        for _ in range(8):
            out: dict = {}
            _amem_walk(rs, eligible, edge, out, False)
            if out == edge:
                break
            edge = out
        else:
            eligible = None
    else:
        eligible = None
    return _amem_walk(rs, eligible, edge or {}, None, True)


ZERO_A = True       # step 11, --no-zero-xor
_FLAG_KILL = ("cp", "and", "or", "xor", "sub", "neg")


def _flags_dead_after(rs: list[_R], start: int) -> bool:
    """No flag is read before an instruction sets all of them, on the
    straight line from record ``start`` (a call or a plain return also ends
    the search with "dead": the flags after a call are never used)."""
    steps = 0
    for r in rs[start:]:
        if r.kind != "ins":
            continue
        steps += 1
        if steps > 30:
            return False
        if r.op in _FLAG_KILL or (r.op == "add" and r.ops
                                  and r.ops[0].lower() == "a"):
            return True
        if r.flow == "call":
            return not r.cond
        if r.flow == "return":
            return not r.cond
        if r.flow == "jump" and not r.cond and r.target in STACK_FUNCS:
            return True         # a tail jump to a C function
        if r.flow in ("jump", "branch", "stop") or r.cond:
            return False
        if r.op in ("push", "pop", "ex") and r.ops and r.ops[0].lower() in (
                "af", "af'"):
            return False
        if r.fw or r.op in ("rla", "rra", "rlca",
                            "rrca", "cpl", "ccf", "scf", "daa", "adc",
                            "sbc", "djnz", "ldi", "ldir", "ldd", "lddr",
                            "halt", "di", "ei", "im", "reti", "retn"):
            return False
    return False


_INDEX_BYTE = re.compile(r"\(i[xy][+-]\d+\)")


def _value_expr(r, args, regs):
    """Return the destination and a key for a repeatable expression."""
    def pair(name):
        h, l = _PAIRS[name]
        return regs[h], regs[l]

    op = r.op
    if op == "ld" and len(args) == 2 and (args[0] in _BIT or args[0] in _PAIRS):
        dst, src = args
        if _IMM.fullmatch(src):
            return dst, ("constant", src)
        if src in ("(hl)", "(de)", "(bc)"):
            return dst, ("indirect", pair(src[1:-1]))
        if _INDEX_BYTE.fullmatch(src) or _label_addr(r.ops[1]) is not None:
            # Keep symbol names case sensitive. Writes to IX or IY end the region.
            return dst, ("memory", r.ops[1])
    elif op in ("inc", "dec") and len(args) == 1 and args[0] in _PAIRS:
        return args[0], (op, pair(args[0]))
    elif op == "add" and len(args) == 2 and args[0] == "hl" and args[1] in _PAIRS:
        return "hl", (op, pair("hl"), pair(args[1]))
    elif op in ("sub", "add", "xor", "and", "or") and r.wr == _BIT["a"]:
        src = args[-1]
        if src in _BIT or _IMM.fullmatch(src):
            return "a", (op, regs["a"], regs.get(src, src))
    return None


def _fixed_offsets(rs: list[_R]) -> bool:
    # The compiler emits JR cc,$+3 to skip INC L. Both instructions
    # end the region. Do not change other fixed jump distances.
    return any(r.kind == "ins" and "$" in r.line and not (
        r.op == "jr" and r.ops[-1:] == ["$+3"] and i + 1 < len(rs)
        and _lc(rs[i + 1]) == ("inc", ("l",))) for i, r in enumerate(rs))


def _pair_operand(r: _R):
    """Return the operand that can read any of BC, DE and HL."""
    op, args = _lc(r)
    # reglocals.prune can remove a tagged save and its matching restore.
    if op == "push" and args[0] in _PAIRS and ";" not in r.line:
        return 0, args[0]
    if op in ("add", "adc", "sbc") and args in (("hl", "bc"), ("hl", "de")):
        return 1, args[1]
    if op == "ld" and len(args) == 2:
        if args[1] in _PAIRS and _label_addr(r.ops[0]) is not None:
            return 1, args[1]
        for i in (0, 1):
            if args[1 - i] == "a" and args[i] in ("(hl)", "(bc)", "(de)"):
                return i, args[i][1:-1]
    return None


def _copied_pair(r: _R, copies):
    """Match both halves in their original order and keep symbol case."""
    operand = _pair_operand(r)
    if not operand:
        return None
    index, pair = operand
    hi, lo = _PAIRS[pair]
    if hi not in copies or lo not in copies:
        return None
    high, first = copies[hi]
    low, second = copies[lo]
    source = high + low
    if source not in _PAIRS or source == pair:
        return None
    args = r.ops.copy()
    name = source.upper()
    args[index] = f"({name})" if args[index].startswith("(") else name
    return _mask(_PAIRS[pair]), first, second, f"\t{r.op}\t{','.join(args)}"


def _fixed_layout(rs: list[_R]) -> bool:
    return _fixed_offsets(rs) or any(
        "@" in r.line and re.search(r"@\w+\s*[+-]", r.line) for r in rs)


def _byte_address(operand: str):
    """Keep symbol case and put offsets on the 16-bit address space."""
    low = operand.lower()
    if _INDEX_BYTE.fullmatch(low):
        return low[1:3], int(low[3:-1]) & 0xffff
    if low in ("(hl)", "(de)", "(bc)"):
        return low[1:-1], 0
    if (address := _label_addr(operand)) is not None:
        return address[0], address[1] & 0xffff
    return None


def _memory_bytes(address, reg):
    """The low byte of a register pair comes first in memory."""
    base, offset = address
    for i, byte in enumerate(reversed(_PAIRS.get(reg, (reg,)))):
        yield (base, (offset + i) & 0xffff), _BIT[byte]


def _byte_forward(rs: list[_R]) -> bool:
    """Reuse a byte from an earlier load or store in the same block."""
    if not STACK_FUNCS or _fixed_layout(rs):
        return False
    # Each bit identifies a register that still holds this memory byte.
    held: dict[tuple[str, int], int] = {}
    bases = {pair: _mask(regs) for pair, regs in _PAIRS.items()}
    changed = in_function = False
    for r in rs:
        if r.kind == "nop":
            continue
        if r.kind != "ins" or r.flow != "next":
            if r.kind == "label" and not r.op.startswith(("@", "??VOL")):
                in_function = r.op in STACK_FUNCS
            held.clear()
            continue
        if not in_function:
            continue
        op, args = _lc(r)
        if op == "ld" and args[0].startswith("("):
            target = _byte_address(r.ops[0])
            src = args[1]
            if target is None or (src not in _BIT and src not in _PAIRS):
                held.clear()
                continue
            # Different bases can alias. Only distinct offsets are safe.
            held = {k: v for k, v in held.items() if k[0] == target[0]}
            held.update(_memory_bytes(target, src))
            continue
        # The effect masks omit IX and IY. Reject changes to either base,
        # memory updates, stack operations and implicit memory writes.
        if (op not in ("ld", *_ALU, "bit", "inc", "dec", "rlca", "rrca",
                       "rla", "rra", "cpl", "neg", "scf", "ccf")
                or (args and args[0].startswith(("ix", "iy")))
                or (op in ("inc", "dec") and args[0].startswith("("))):
            held.clear()
            continue
        if not held and op != "ld":
            continue
        address = (_byte_address(r.ops[-1]) if (op == "ld" or op in _ALU)
                   and args[-1].startswith("(") else None)
        dst = args[0] if op == "ld" else None
        if (address in held and (dst in _BIT or op in _ALU)
                and ";" not in r.line and _allow()):
            mask = held[address]
            if mask & _BIT.get(dst, 0):
                r.dead = True
                changed = True
                continue
            src = next(reg for reg in _REG8 if mask & _BIT[reg])
            r.line = f"\t{op}\t{','.join([*r.ops[:-1], src.upper()])}"
            changed = True
        if r.wr:
            copy = _BIT.get(args[1], 0) if dst in _BIT else 0
            for key, mask in list(held.items()):
                if r.wr & bases.get(key[0], 0):
                    del held[key]
                elif mask & copy:
                    held[key] |= r.wr
                elif mask & r.wr:
                    held[key] &= ~r.wr
                    if not held[key]:
                        del held[key]
        # LD H,(HL) changes the address that supplied the byte.
        if (address and (dst in _BIT or dst in _PAIRS)
                and not r.wr & bases.get(address[0], 0)):
            for key, mask in _memory_bytes(address, dst):
                held[key] = held.get(key, 0) | mask
    return changed


def _pair_copies(rs: list[_R]) -> bool:
    """Forward two byte copies to a single use of the register pair."""
    if not STACK_FUNCS or _fixed_layout(rs):
        return False
    copies = {}
    changed = in_function = False
    live = None
    for i, r in enumerate(rs):
        if r.kind == "nop":
            continue
        if r.kind != "ins" or r.flow != "next":
            if r.kind == "label" and not r.op.startswith(("@", "??VOL")):
                in_function = r.op in STACK_FUNCS
            copies.clear()
            continue
        if not in_function:
            continue
        if len(copies) >= 2 and (match := _copied_pair(r, copies)):
            pair, first, second, replacement = match
            if live is None:
                live, _ = _liveness(rs, track_swaps=True)
            if not live[i] & pair and _allow():
                r.line = replacement
                first.dead = second.dead = True
                changed = True
        # Keep each source unchanged and each destination unused.
        for dst, (src, _) in list(copies.items()):
            if (r.rd | r.wr) & _BIT[dst] or r.wr & _BIT[src]:
                del copies[dst]
        if r.op == "ld" and len(r.ops) == 2:
            dst, src = (s.lower() for s in r.ops)
            if dst in _BIT and src in _BIT and dst != src:
                copies[dst] = src, r
    return changed


def _stack_exchange(rs: list[_R]) -> bool:
    """Replace a PUSH and POP with one or two register exchanges."""
    if not STACK_FUNCS or _fixed_offsets(rs):
        return False
    pairs = {"hl": _HL, "de": _DE}
    swap = ("ex", ("de", "hl"))
    allowed = ("ld", "inc", "dec", "bit", *_ALU)
    changed = in_function = False
    live = None
    start = None
    for i, r in enumerate(rs):
        if r.kind == "nop":
            continue
        if r.kind != "ins":
            if r.kind == "label" and not r.op.startswith(("@", "??VOL")):
                in_function = r.op in STACK_FUNCS
            start = None
            continue
        if not in_function:
            continue
        if r.op == "push":
            saved = pairs.get(r.ops[0].lower())
            start = i if saved else None
            if saved:
                spare = (_HL | _DE) ^ saved
                unwritten = saved
                trailing_swap = False
            continue
        if start is None:
            continue
        if r.op != "pop":
            if r.op == "ex" and not trailing_swap and _lc(r) == swap:
                trailing_swap = True
            elif (trailing_swap or r.flow != "next" or r.op not in allowed
                  or any(op.lower() == "sp" for op in r.ops)
                  or (r.rd | r.wr) & spare or r.rd & unwritten):
                start = None
            else:
                # After EX, each byte of the original pair must get a
                # new value before the intervening code can read it.
                unwritten &= ~r.wr
            continue

        push, start = start, None
        dest = pairs.get(r.ops[0].lower())
        if not dest or (trailing_swap and (dest != saved or unwritten)):
            continue
        # PUSH HL / ... / POP DE needs only the initial EX.
        # POP HL needs a second EX. An existing EX just before POP HL
        # already puts the computed result in DE and restores HL.
        restore = dest == saved and not trailing_swap
        if restore and unwritten == saved:
            continue  # Leave an unused save for reglocals.prune.
        clobbered = spare if restore else unwritten
        if clobbered:
            if live is None:
                live, _ = _liveness(rs, track_swaps=True)
            if live[i] & clobbered:
                continue
        if not _allow():
            continue
        if push and _lc(rs[push - 1]) == swap:
            rs[push - 1].dead = rs[push].dead = True
        else:
            rs[push].line = "\tex\tDE,HL"
        if restore:
            r.line = "\tex\tDE,HL"
        else:
            r.dead = True
        changed = True
    return changed


def _local_values(rs: list[_R]) -> bool:
    """Number expressions along a fall-through path in generated C code."""
    if not STACK_FUNCS or _fixed_offsets(rs):
        return False

    changed = in_function = False
    inputs = {name: name for name in _REG8}
    regs = inputs.copy()
    numbers = {}
    states = []
    live, _ = _liveness(rs, track_swaps=True)
    last_flags = -1

    def reset():
        regs.update(inputs)
        numbers.clear()
        states.clear()

    for i, r in enumerate(rs):
        if r.kind == "nop":
            continue
        if r.kind != "ins":
            if r.kind == "label" and not r.op.startswith(("@", "??VOL")):
                in_function = r.op in STACK_FUNCS
            # This includes both fences around each volatile access.
            reset()
            continue
        if not in_function:
            continue

        op, args = _lc(r)
        if (op in ("cp", "bit") or (op in ("and", "or") and args == ("a",))
                or (op in ("jr", "jp") and r.flow == "branch" and "$" not in r.line)):
            # Keep the values on fall-through. Never erase a test or jump.
            states.clear()
            continue

        before = regs.copy()
        if op == "ld" and len(args) == 2 and args[0] in _BIT and args[1] in _BIT:
            regs[args[0]] = regs[args[1]]
        elif op == "ex" and args == ("de", "hl"):
            regs["d"], regs["h"] = regs["h"], regs["d"]
            regs["e"], regs["l"] = regs["l"], regs["e"]
        elif (value := _value_expr(r, args, regs)) is not None:
            dst, expr = value
            targets = _PAIRS.get(dst, (dst,))
            key = (len(targets), expr)
            first = key not in numbers
            number = numbers.setdefault(key, len(numbers))
            for offset, reg in enumerate(targets):
                regs[reg] = (number, offset)
            if first:
                # Preserve the first computation, including the first read.
                states.clear()
                continue
            if (dst in _BIT and expr[0] in ("memory", "indirect")
                    and regs[dst] != before[dst]):
                held = next((k for k, v in before.items() if v == regs[dst]), None)
                if held is not None and _allow():
                    r.line = f"\tld\t{dst.upper()},{held.upper()}"
                    changed = True
        elif op in _ALU and r.wr == _BIT["a"]:
            # An untracked input such as carry can differ at each use.
            regs["a"] = ("unknown", i)
            states.clear()
            continue
        else:
            # Any store can alias a previous read. Calls, stack operations
            # and instructions with unknown effects also end the region.
            reset()
            continue

        if r.fw:
            last_flags = i
        # Limit the search for an equivalent state in long basic blocks.
        states.append((i, before))
        if len(states) > 16:
            states.pop(0)
        if not r.wr & live[i]:
            continue
        for start, old in states:
            if any(live[i] & _BIT[k] and regs[k] != v for k, v in old.items()):
                continue
            if last_flags >= start and not _flags_dead_after(rs, i + 1):
                continue
            if _allow():
                for ins in rs[start:i + 1]:
                    if ins.kind == "ins":
                        ins.dead = True
                changed = True
                # Restore the actual scratch values too. Only live bytes
                # had to agree when we removed the instructions.
                regs.update(old)
                states.clear()
            break
    return changed


def _zero_a(rs: list[_R]) -> bool:
    """Step 11: ``ld A,0`` becomes ``xor A`` (one byte less) when no flag
    is read afterwards."""
    changed = False
    for i, r in enumerate(rs):
        if (r.kind == "ins" and not r.dead and r.op == "ld"
                and [o.lower() for o in r.ops] == ["a", "0"]
                and _flags_dead_after(rs, i + 1) and _allow()):
            r.op = "xor"
            r.ops = ["A"]
            r.line = "\txor\tA"
            changed = True
    return changed


HL_SUM = True       # step 12, --no-hl-reuse
DEAD_ALU = True     # step 13, --no-dead-alu


def _split_base(x: str):
    """``X`` of ``ld HL,X`` as (symbol or None, offset), or None."""
    v = _int_of(x)
    if v is not None:
        return (None, v)
    m = re.match(r"^([A-Za-z_@?$.][A-Za-z0-9_@?$.]*)\s*([+-]\s*\d+)?$", x)
    if not m or m.group(1).lower() in _PAIRS or m.group(1).lower() in _BIT:
        return None
    return (m.group(1), int((m.group(2) or "0").replace(" ", "")))


def _hl_sum(rs: list[_R]) -> bool:
    """Step 12: ``ld HL,X / add HL,BC`` (or DE) when HL already holds X
    plus that pair, or a few bytes away from it.  HL holds ``base + pair +
    k``; ``inc HL`` and ``dec HL`` change k; a conditional jump does not
    change HL on the way that falls through; a label, a call, a jump and a
    write to HL or to the pair end the fact.  The new add becomes at most
    three ``inc HL`` or ``dec HL`` (a chain of stores through a base
    pointer, step L7).  The carry of the add must be dead."""
    changed = False
    state = None            # (base, pair, k)
    n = len(rs)
    i = 0
    while i < n:
        r = rs[i]
        if r.kind == "label":
            state = None
            i += 1
            continue
        if r.kind != "ins" or r.dead:
            i += 1
            continue
        if (r.op == "ld" and len(r.ops) == 2 and r.ops[0].lower() == "hl"
                and r.ops[1].lower() not in _PAIRS
                and not r.ops[1].startswith("(")):
            k = _ins_after(rs, i, 1)
            sb = _split_base(r.ops[1])
            if k is not None and sb is not None:
                a = rs[k[0]]
                if (a.op == "add" and [o.lower() for o in a.ops] in (
                        ["hl", "bc"], ["hl", "de"])):
                    pair = a.ops[1].lower()
                    if (state is not None and state[0] == sb[0]
                            and state[1] == pair
                            and abs(sb[1] - state[2]) <= 3
                            and _carry_dead_after(rs, k[0] + 1)
                            and _allow()):
                        delta = sb[1] - state[2]
                        if delta == 0:
                            r.dead = True
                            a.dead = True
                        else:
                            op = "inc" if delta > 0 else "dec"
                            r.line = "\n".join(
                                [f"\t{op}\tHL"] * abs(delta))
                            r.op = ""
                            r.kind = "nop"
                            a.dead = True
                        changed = True
                        state = (sb[0], pair, sb[1])
                    else:
                        state = (sb[0], pair, sb[1])
                    i = k[0] + 1
                    continue
        if state is not None:
            if (r.op in ("inc", "dec") and [o.lower() for o in r.ops]
                    == ["hl"]):
                state = (state[0], state[1],
                         state[2] + (1 if r.op == "inc" else -1))
            else:
                m = 96 | _mask(_PAIRS[state[1]])
                if r.wr & m or r.flow in ("call", "jump", "return", "stop"):
                    state = None
        i += 1
    return changed


_BE16_TAIL = [("ld", ("l", "(hl)")), ("ld", ("h", "l")), ("ld", ("l", "0")),
              ("push", ("hl",)), ("ld", ("l", "c")), ("ld", ("h", "b")),
              ("inc", ("hl",)), ("ld", ("l", "(hl)")), ("ld", ("h", "0")),
              ("pop", ("de",)), ("ld", ("a", "h")), ("or", ("d",)),
              ("ld", ("h", "a")), ("ld", ("a", "l")), ("or", ("e",)),
              ("ld", ("l", "a"))]
BE16 = True         # step 16, --no-be16
EX_LOAD = True      # step 17, --no-ex-load


def _be16(rs: list[_R]) -> bool:
    """Step 16: the word ``(p[0] << 8) | p[1]`` of two bytes, with the
    pointer in BC and in HL, becomes ``ld D,(HL) / inc HL / ld E,(HL) / ex
    DE,HL``.  A and DE hold other values afterwards, so they must be dead,
    and so must the flags."""
    live_out, _ = _liveness(rs)
    changed = False
    for i, r in enumerate(rs):
        if (r.kind != "ins" or r.dead or r.op != "ld"
                or [o.lower() for o in r.ops] != ["l", "(hl)"]):
            continue
        k = _ins_after(rs, i, len(_BE16_TAIL) - 1)
        if k is None:
            continue
        idx = [i] + k
        got = [_lc(rs[x]) for x in idx]
        if got[4:6] == [("ld", ("h", "b")), ("ld", ("l", "c"))]:
            got[4:6] = got[5], got[4]       # the copy in the other order
        if got != _BE16_TAIL:
            continue
        # HL must be a copy of BC before the block
        back = []
        q = i - 1
        while q >= 0 and len(back) < 2:
            if rs[q].kind == "ins" and not rs[q].dead:
                back.append(q)
            elif rs[q].kind != "nop":
                break
            q -= 1
        have = {_lc(rs[q]) for q in back}
        if not ({("ld", ("l", "c")), ("ld", ("h", "b"))} <= have
                or {("ld", ("c", "l")), ("ld", ("b", "h"))} <= have):
            continue
        last = idx[-1]
        if live_out[last] & (1 | 8 | 16) or not _flags_dead_after(
                rs, last + 1) or not _allow():
            continue
        lines = ["\tld\tD,(HL)", "\tinc\tHL", "\tld\tE,(HL)",
                 "\tex\tDE,HL"]
        rs[idx[0]].line = "\n".join(lines)
        for x in idx[1:]:
            rs[x].dead = True
        changed = True
    return changed


def _ex_load(rs: list[_R]) -> bool:
    """Step 17: ``ld HL,(X) / ex DE,HL`` becomes ``ld DE,(X)`` when HL is
    dead afterwards."""
    live_out, _ = _liveness(rs)
    changed = False
    for i, r in enumerate(rs):
        if (r.kind != "ins" or r.dead or r.op != "ld" or len(r.ops) != 2
                or r.ops[0].lower() != "hl"
                or not _MEM_WORD.match(r.ops[1])):
            continue
        k = _ins_after(rs, i, 1)
        if k is None:
            continue
        a = rs[k[0]]
        if (a.op != "ex" or [o.lower() for o in a.ops] != ["de", "hl"]
                or live_out[k[0]] & 96 or not _allow()):
            continue
        r.ops = ["DE", r.ops[1]]
        r.line = f"\tld\tDE,{r.ops[1]}"
        a.dead = True
        changed = True
    return changed


_ALU_A_ONLY = frozenset(("rlca", "rrca", "rla", "rra", "cpl", "neg"))


def _dead_alu(rs: list[_R]) -> bool:
    """Step 13: an instruction that writes only A and the flags, when A is
    dead afterwards and no flag is read before the next instruction that
    sets all flags (``rlca`` or ``sbc A,A`` of a sign extension that nobody
    uses)."""
    live_out, _ = _liveness(rs)
    changed = False
    for i, r in enumerate(rs):
        if r.kind != "ins" or r.dead or r.flow != "next":
            continue
        ops = [o.lower() for o in r.ops]
        pure = (r.op in _ALU_A_ONLY and not ops) \
            or (r.op in ("sbc", "adc") and ops == ["a", "a"]) \
            or (r.op in ("add", "sub", "and", "or", "xor", "inc", "dec")
                and ops[:1] == ["a"] and len(ops) <= 2
                and (len(ops) == 1 or _IMM.match(r.ops[1])
                     or ops[1] in _BIT)) \
            or (r.op in ("inc", "dec") and ops == ["a"])
        if not pure or live_out[i] & 1:
            continue
        if r.op in ("sbc", "adc", "rla", "rra"):
            pass
        if _flags_dead_after(rs, i + 1) and _allow():
            r.dead = True
            changed = True
    return changed


def _inc_sp(rs: list[_R]) -> bool:
    """Step 4."""
    live_out, _ = _liveness(rs)
    n = len(rs)
    changed = False
    i = 0
    while i < n:
        r = rs[i]
        if not (r.kind == "ins" and r.flow == "call" and not r.dead
                and not r.cond):
            i += 1
            continue
        j = i + 1
        run = []
        while j < n:
            q = rs[j]
            if q.kind == "nop":
                j += 1
                continue
            if (q.kind == "ins" and not q.dead and q.op == "inc"
                    and [o.lower() for o in q.ops] == ["sp"]):
                run.append(j)
                j += 1
                continue
            break
        pairs = len(run) // 2
        # the register that the pops can fill: A (pop AF), else a pair
        # that is dead afterwards (pop HL, DE or BC; --no-pop-cleanup)
        reg = None
        if pairs:
            lv = live_out[run[2 * pairs - 1]]
            if not lv & 1:
                reg = "AF"
            elif POP_CLEAN:
                for nm, bits in (("HL", 96), ("DE", 24), ("BC", 6)):
                    if not lv & bits:
                        reg = nm
                        break
        if reg is not None and _allow():
            for k in range(pairs):
                a, b = run[2 * k], run[2 * k + 1]
                rs[a].line = f"\tpop\t{reg}"
                rs[b].dead = True
            changed = True
        i = j if run else i + 1
    return changed


def _pair_step(rs: list[_R]) -> bool:
    """Step 9."""
    n = len(rs)
    idx = [k for k in range(n) if rs[k].kind == "ins" and not rs[k].dead]
    changed = False
    for a in range(len(idx) - 4):
        seq = [rs[k] for k in idx[a:a + 5]]
        if any(x.dead for x in seq):
            continue
        sig = [(x.op, tuple(o.lower() for o in x.ops)) for x in seq]
        for hi, lo, pair in (("b", "c", "BC"), ("d", "e", "DE")):
            for op in ("inc", "dec"):
                if sig == [("ld", ("h", hi)), ("ld", ("l", lo)),
                           (op, ("hl",)), ("ld", (hi, "h")),
                           ("ld", (lo, "l"))]:
                    # the five records must be adjacent lines, with no
                    # label between them
                    if idx[a + 4] - idx[a] != 4 and any(
                            rs[k].kind not in ("nop",)
                            for k in range(idx[a], idx[a + 4] + 1)
                            if k not in idx[a:a + 5]):
                        continue
                    if not _allow():
                        continue
                    seq[0].line = f"\t{op}\t{pair}"
                    seq[1].line = f"\tld\tH,{hi.upper()}"
                    seq[2].line = f"\tld\tL,{lo.upper()}"
                    seq[3].dead = True
                    seq[4].dead = True
                    changed = True
    return changed


def _post_dec(rs: list[_R]) -> bool:
    """Step 3."""
    live_out, _ = _liveness(rs)
    n = len(rs)
    changed = False
    i = 0
    while i < n:
        r = rs[i]
        if not (r.kind == "ins" and not r.dead and r.op == "push"
                and r.ops == ["HL"]):
            i += 1
            continue
        idx = [i]
        j = i + 1
        while j < n and len(idx) < 7:
            if rs[j].kind == "nop":
                j += 1
                continue
            if rs[j].kind != "ins" or rs[j].dead:
                break
            idx.append(j)
            j += 1
        if len(idx) < 7:
            i += 1
            continue
        if _LIMIT >= 0 and not _allow():
            i += 1
            continue
        seq = [rs[k] for k in idx]
        sig = [(x.op, tuple(o.lower() for o in x.ops)) for x in seq[:6]]
        if not (sig[0] == ("push", ("hl",)) and sig[1] == ("dec", ("hl",))
                and sig[2][0] == "ld" and len(sig[2][1]) == 2
                and sig[2][1][0].startswith("(") and sig[2][1][1] == "hl"
                and "(" not in sig[2][1][0][1:]
                and not re.search(r"\b(hl|ix|iy|bc|de)\b", sig[2][1][0])
                and sig[3] == ("pop", ("hl",))
                and sig[4] == ("ld", ("a", "h")) and sig[5] == ("or", ("l",))):
            i += 1
            continue
        jmp = seq[6]
        if jmp.flow not in ("branch", "return") or not jmp.rd & 0:
            pass
        if jmp.op not in ("jr", "jp", "ret") or not jmp.ops or \
                jmp.ops[0].lower() not in ("z", "nz"):
            i += 1
            continue
        hl_live = bool(live_out[idx[6]] & (32 | 64))
        store = seq[2].line
        a, o = seq[4].line, seq[5].line
        dec = seq[1].line
        new = [a, o, dec, store]
        if hl_live:
            new.append("\tinc\tHL")
        # place the new text in the records of the old sequence
        slots = idx[:6]
        for k, text in zip(slots, new + [None] * (6 - len(new))):
            if text is None:
                rs[k].dead = True
            else:
                rs[k].line = text
        changed = True
        i = idx[6] + 1
    return changed


UNROLL_COPY = False
FAST_PAIRS = False
SPEED_ANALYSIS = False  # --opt-code-speed


_PAIR_INDEXED = re.compile(r"\((ix|iy)([+-]\d+)\)")


def _fast_pairs(rs: list[_R]) -> bool:
    """Avoid stack traffic when the operands already fit in registers.

    Only look at contiguous compiler instructions. A label (including
    a volatile fence), directive or asm boundary stops the match.
    """
    if len(rs) < 3:
        return False
    live, _ = _liveness(rs)
    words = [(r.op + " " + ",".join(r.ops)).lower() if r.kind == "ins" else ""
             for r in rs]
    changed = False
    i = 0

    def replace(n, *lines):
        nonlocal changed, i
        if _allow():
            for r, line in zip(rs[i:i+n], lines):
                r.line = "\t" + line.replace(" ", "\t", 1)
            for j in range(i + len(lines), i + n):
                rs[j].dead = True
            changed = True
        i += n

    while i < len(rs):
        op = words[i]
        if (op in ("ld h,b", "ld h,d") and i+3 < len(rs)
                and words[i+1] == ("ld l,c" if op == "ld h,b" else "ld l,e")):
            pair = "BC" if op == "ld h,b" else "DE"
            if words[i+2] == "push hl" and not live[i+2] & _mask("hl"):
                replace(3, "push " + pair)
                continue
            if pair == "DE" and words[i+2] == "ex de,hl" and not live[i+2] & _mask("hl"):
                replace(3)
                continue
        if op in ("push de", "push bc"):
            pair = op[5:]
            if (i+4 < len(rs) and words[i+1].startswith("ld hl,(")
                    and _label_addr(rs[i+1].ops[1])
                    and words[i+2] in ("inc hl", "dec hl")
                    and words[i+3] == "ld " + words[i+1][6:] + ",hl"
                    and words[i+4] == "pop " + pair):
                if _allow():
                    rs[i].dead = rs[i+4].dead = True
                    changed = True
                i += 5
                continue
        if op == "push hl" and i+2 < len(rs) and words[i+1] in ("pop ix", "pop iy"):
            # Immediately after copying HL into an index register, an
            # offset-zero byte access can still use faster (HL).
            pair = words[i+1][4:]
            j = i+2
            while j < len(rs) and words[j].startswith(("ld bc,", "ld de,")):
                j += 1
            if j < len(rs) and re.fullmatch(r"ld [abcdehl],\(" + pair + r"\+0\)", words[j]):
                if _allow():
                    rs[j].line = f"\tld\t{rs[j].ops[0]},(HL)"
                    changed = True
                i = j+1
                continue
        if (op == "ld a,l" and i+6 < len(rs) and words[i+1] == "and 1"
                and words[i+2].startswith(("jr z,", "jp z,"))
                and words[i+3] in ("inc bc", "dec bc", "inc de", "dec de")
                and rs[i+4].kind == "label" and re.fullmatch(r"@SKIP\d+", rs[i+4].op)
                and rs[i+2].target == rs[i+4].op
                and words[i+5] in ("srl h", "sra h") and words[i+6] == "rr l"
                and not live[i+6] & _mask("a")
                and sum(1 for r in rs if r.target == rs[i+4].op) == 1):
            # An independent counter tests the same bit that RR shifts
            # into carry. INC/DEC rr preserve all the shift flags.
            if _allow():
                rs[i].line, rs[i+1].line = rs[i+5].line, rs[i+6].line
                rs[i+2].line = f"\tjr\tnc,{rs[i+4].op}"
                rs[i+5].dead = rs[i+6].dead = True
                changed = True
            i += 7
            continue
        if (op.startswith("ld l,") and (_PAIR_INDEXED.fullmatch(op[5:]) or op == "ld l,(hl)")
                and words[i+1:i+3] == ["ld h,0", "ex de,hl"] and not live[i+2] & _mask("hl")):
            replace(3, "ld E," + rs[i].ops[1], "ld D,0")
            continue
        if op.startswith("push ") and i+1 < len(rs) and words[i+1] == "pop " + op[5:]:
            replace(2)
            continue
        if op == "push af":
            # Pure moves and 16-bit pointer steps preserve both A and F.
            j = i+1
            while j < len(rs) and (words[j] in ("inc bc", "inc de", "inc hl", "dec bc",
                                               "dec de", "dec hl", "ex de,hl")
                                   or rs[j].op == "ld" and not rs[j].fw and not rs[j].wr & 1
                                   and "sp" not in words[j]):
                j += 1
            if j < len(rs) and words[j] == "pop af":
                if _allow():
                    rs[i].dead = rs[j].dead = True
                    changed = True
                i = j+1
                continue
        if (op in ("ld h,b", "ld h,d") and i+3 < len(rs)):
            pair = "bc" if op == "ld h,b" else "de"
            if (words[i+1:i+4] == ["ld l," + pair[1], "inc " + pair, "ld (hl),a"]
                    and not live[i+3] & _mask("hl")):
                replace(4, f"ld ({pair.upper()}),A", "inc " + pair.upper())
                continue
        if (op == "ld h,d" and words[i+1:i+6] == [
                "ld l,e", "ld d,b", "ld e,c", "or a", "sbc hl,de"]
                and not live[i+5] & _mask("de")):
            replace(6, "ex DE,HL", "or A", "sbc HL,BC")
            continue
        if (op == "ld l,a" and words[i+1:i+4] == ["ld h,0", "inc hl", "ld a,l"]
                and not live[i+3] & _mask("hl") and _flags_dead_after(rs, i+4)):
            replace(4, "inc A")
            continue
        if (op.startswith("ld hl,") and i+2 < len(rs)
                and words[i+1].startswith("ld de,") and words[i+2] == "add hl,de"
                and re.fullmatch(r"[_?][?\w]*(?:[+-]\d+)?", rs[i].ops[1])
                and _label_addr(rs[i+1].ops[1]) and not live[i+2] & _mask("de")):
            # HL has a cheaper direct memory load and may already hold
            # the index. Load the constant base in DE instead.
            replace(3, "ld HL," + rs[i+1].ops[1], "ld DE," + rs[i].ops[1], "add HL,DE")
            continue
        if op == "push hl" and i + 3 < len(rs):
            # Keep a pending operand in DE while computing a new HL.
            # Both bytes of HL must be overwritten before use. No stack
            # access, control transfer, or use of DE can intervene.
            j = i+1
            pending = _mask("hl")
            while j < len(rs) and rs[j].kind == "ins" and rs[j].op in (
                    "ld", "inc", "dec", "add", "sub", "sbc", "adc", "and", "or",
                    "xor", "rlca", "rrca", "srl", "sla", "sra", "rla", "rra", "rr", "rl"):
                r = rs[j]
                if ("sp" in words[j] or (r.rd | r.wr) & _mask("de") or r.rd & pending):
                    break
                pending &= ~r.wr
                j += 1
            if not pending and j < len(rs) and words[j] == "pop de":
                if _allow():
                    rs[i].line = "\tex\tDE,HL"
                    rs[j].dead = True
                    changed = True
                i = j+1
                continue
            # Store a word through an indexed pointer plus a small offset.
            if (i + 8 < len(rs) and words[i+1] in ("push ix", "push iy")
                    and words[i+2] == "pop hl" and words[i+3].startswith("ld de,")
                    and words[i+4:i+9] == ["add hl,de", "pop de", "ld (hl),e",
                                           "inc hl", "ld (hl),d"]
                    and not live[i+8] & _mask("hl") and _flags_dead_after(rs, i+9)):
                offset = _int_of(rs[i+3].ops[1])
                if offset is not None and -128 <= offset <= 126:
                    base = rs[i+1].ops[0]
                    if live[i+8] & _mask("de"):
                        replace(9, "ex DE,HL", f"ld ({base}{offset:+d}),E", f"ld ({base}{offset+1:+d}),D")
                    else:
                        replace(9, f"ld ({base}{offset:+d}),L", f"ld ({base}{offset+1:+d}),H")
                    continue
        if (op in ("push bc", "push de") and i + 3 < len(rs)
                and words[i+3] == "pop " + op[5:]
                and words[i+1].startswith("ld " + op[5:] + ",")
                and words[i+2] == "add hl," + op[5:]):
            spare = "DE" if op == "push bc" else "BC"
            src = rs[i+1].ops[1]
            if (not live[i+3] & _mask(spare.lower())
                    and (_IMM.fullmatch(src) or _MEM_WORD.fullmatch(src)
                         or re.fullmatch(r"[_?][?\w]*(?:[+-]\d+)?", src))):
                replace(4, f"ld {spare},{src}", f"add HL,{spare}")
                continue
        if op == "ex de,hl" and i + 2 < len(rs):
            if words[i+1] == "push hl" and not live[i+1] & _mask("dehl"):
                replace(2, "push DE")
                continue
            if words[i+1:i+3] == ["pop de", "ex de,hl"]:
                replace(3, "pop HL")
                continue
            if words[i+1:i+3] == ["pop de", "add hl,de"] and not live[i+2] & _mask("de"):
                replace(3, "pop HL", "add HL,DE")
                continue
            # Duplicating DE after swapping DE and HL makes the incoming
            # HL irrelevant. Often a subsequent load kills HL as well.
            if words[i+1:i+3] == ["ld d,h", "ld e,l"]:
                if live[i+2] & _mask("hl"):
                    replace(3, "ld H,D", "ld L,E")
                else:
                    replace(3)
                continue
            # INC/DEC rr leave the flags alone. Step the original pair.
            end = i + 1
            while end < len(rs) and words[end] in ("inc hl", "dec hl"):
                end += 1
            if end > i + 1 and end < len(rs) and words[end] == "ex de,hl":
                replace(end-i+1, *(s[:4] + "DE" for s in words[i+1:end]))
                continue
        if (op == "push de" and i+6 < len(rs)
                and words[i+2:i+7] == ["ld a,e", "sub l", "ld a,d", "pop de", "sbc a,d"]
                and words[i+1].startswith("ld de,")):
            # The compare only needs one byte of the word at a time.
            auto = re.fullmatch(r"\(\?\?AUTO\+(\d+)\)", rs[i+1].ops[1])
            if auto:
                addr = int(auto[1])
                replace(7, f"ld A,(??AUTO+{addr})", "sub L", f"ld A,(??AUTO+{addr+1})", "sbc A,D")
                continue
        if (op == "ld h,d" and i+6 < len(rs) and words[i+1] == "ld l,e"
                and words[i+2].startswith("ld de,") and _MEM_WORD.fullmatch(rs[i+2].ops[1])
                and words[i+3:i+7] == ["ld a,l", "sub e", "ld a,h", "sbc a,d"]
                and not live[i+6] & _mask("dehl")):
            # Compare DE directly against the word loaded into HL.
            replace(7, "ld HL," + rs[i+2].ops[1], "ld A,E", "sub L", "ld A,D", "sbc A,H")
            continue
        if op in ("inc de", "dec de", "inc bc", "dec bc") and i+3 < len(rs):
            # Post-increment through a copied pointer. Copy the old address
            # first instead of undoing the increment in HL.
            pair = op[4:]
            undo = "dec hl" if op.startswith("inc") else "inc hl"
            if words[i+1:i+4] == ["ld h," + pair[0], "ld l," + pair[1], undo]:
                if i+4 < len(rs) and words[i+4] == "ld a,(hl)" and not live[i+4] & _mask("hl"):
                    replace(5, "ld A,(" + pair.upper() + ")", op)
                else:
                    replace(4, "ld H," + pair[0], "ld L," + pair[1], op)
                continue
        if op.startswith(("ld (iy", "ld (ix")) and i+3 < len(rs):
            # Forward a just-stored pair to the following loads. Both
            # displacements must be distinct and use the same base.
            first = _PAIR_INDEXED.fullmatch(rs[i].ops[0].lower())
            second = (_PAIR_INDEXED.fullmatch(rs[i+1].ops[0].lower())
                      if words[i+1].startswith("ld (") else None)
            if (first and second and first[1] == second[1] and int(first[2]) != int(second[2])
                    and all(-128 <= int(m[2]) <= 127 for m in (first, second))
                    and op.endswith(",e") and words[i+1].endswith(",d")
                    and words[i+2] == "ld l," + first[0] and words[i+3] == "ld h," + second[0]):
                i += 2
                replace(2, "ld L,E", "ld H,D")
                continue
        i += 1
    return changed


def _unroll_copy(rs: list[_R]) -> bool:
    """Eight LDIs and one conditional jump copy at 17.25 T/byte.

    LDI sets P/V while BC is nonzero. Expand only after the liveness
    passes, which can discard a BC load ahead of standalone LDIs.
    Keep the count so BC and the flags end exactly as for LDIR.
    """
    changed = False
    for i, r in enumerate(rs):
        if r.op != "ldir" or not i or rs[i-1].op != "ld":
            continue
        operands = rs[i-1].ops
        if len(operands) != 2 or operands[0].lower() != "bc":
            continue
        n = _int_of(operands[1])
        if n is None or not 2 <= n <= 65535 or not _allow():
            continue
        if n <= 16:
            lines = ["\tldi"] * n
        else:
            _LAB[0] += 1
            loop = f"@LDILOOP{_LAB[0]}"
            lines = ["\tldi"] * (n % 8) + [loop + ":"] + ["\tldi"] * 8 + [f"\tjp\tPE,{loop}"]
        r.line = "\n".join(lines)
        changed = True
    return changed


def optimize(code: str) -> str:
    """Apply the steps to the text of one run of code.  A run with exx
    (the names of the registers change meaning) is split at the labels of
    functions, and each part without exx is done alone."""
    if not ENABLED or _effect is None:
        return code
    lines = code.split("\n")
    try:
        res = _optimize_lines(lines)
        return code if res == code else res
    except _Bail as e:
        if not e.args or e.args[0] not in ("exx", "ex af,af'"):
            return code
    # split at the labels that are not local labels of the compiler
    parts: list[list[str]] = [[]]
    for ln in lines:
        if (ln and ln[0] not in " \t;" and _LABEL.match(ln)
                and ln[0] not in "@?" and parts[-1]):
            parts.append([])
        parts[-1].append(ln)
    out: list[str] = []
    for part in parts:
        try:
            out.append(_optimize_lines(part))
        except _Bail:
            out.append("\n".join(part))
    res = "\n".join(out)
    return code if res == code else res


def _optimize_lines(lines: list[str]) -> str:
    rs = _parse(lines)
    any_change = False
    for _ in range(4):
        if _pair_step(rs):
            rs = _drop(rs)
            rs = _parse(_text(rs))
            any_change = True
        c = _copy_prop(rs)
        d = _dead_writes(rs)
        if d:
            rs = _drop(rs)
        if DEAD_SLOT_LOADS and _dead_slot_loads(rs):
            rs = _drop(rs)
            d = True
        k = _dead_code(rs)
        if k:
            rs = _drop(rs)
        m = _inc_sp(rs)
        if m:
            rs = _drop(rs)
            rs = _parse(_text(rs))
        f = _mem_forward(rs)
        if f:
            rs = _drop(rs)
            rs = _parse(_text(rs))
            m = True
        q = _const_forward(rs)
        if q:
            rs = _drop(rs)
            rs = _parse(_text(rs))
        o = _fold_offsets(rs)
        if o:
            rs = _drop(rs)
            rs = _parse(_text(rs))
            q = True
        p = _post_dec(rs)
        if p:
            rs = _drop(rs)
            rs = _parse(_text(rs))
        v = False
        if CMP_MEM:
            v = _cmp_mem(rs)
            if v:
                rs = _drop(rs)
                rs = _parse(_text(rs))
        if HL_SUM and _hl_sum(rs):
            v = True
            rs = _drop(rs)
            rs = _parse(_text(rs))
        if BE16 and _be16(rs):
            v = True
            rs = _drop(rs)
            rs = _parse(_text(rs))
        if EX_LOAD and _ex_load(rs):
            v = True
            rs = _drop(rs)
            rs = _parse(_text(rs))
        if DEAD_ALU and _dead_alu(rs):
            v = True
            rs = _drop(rs)
            rs = _parse(_text(rs))
        if ZERO_A and _zero_a(rs):
            v = True
            rs = _parse(_text(rs))
        if A_MEM:
            if _a_mem(rs):
                v = True
                rs = _drop(rs)
                rs = _parse(_text(rs))
        if LOCAL_VALUES and _local_values(rs):
            v = True
            rs = _parse(_text(_drop(rs)))
        if BYTE_FORWARD and _byte_forward(rs):
            v = True
            rs = _parse(_text(_drop(rs)))
        if STACK_EXCHANGE and _stack_exchange(rs):
            v = True
            rs = _parse(_text(_drop(rs)))
        if FAST_PAIRS and _fast_pairs(rs):
            v = True
            rs = _parse(_text(_drop(rs)))
        any_change = any_change or c or d or p or k or m or q or v
        if not (c or d or p or k or m or q or v):
            break
    if PAIR_COPY and _pair_copies(rs):
        rs = _parse(_text(_drop(rs)))
        any_change = True
    # Give offset folding and local value numbering the whole word first.
    if CONSTANT_REUSE and _const_forward(rs, reuse=True):
        rs = _drop(rs)
        any_change = True
    if UNROLL_COPY and _unroll_copy(rs):
        any_change = True
    if not any_change:
        return "\n".join(lines)
    return "\n".join(r.line for r in rs)


def _text(rs: list[_R]) -> list[str]:
    out: list[str] = []
    for r in rs:
        out.extend(r.line.split("\n"))
    return out


def _drop(rs: list[_R]) -> list[_R]:
    return [r for r in rs if not r.dead]
