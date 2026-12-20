"""Scalar locals that live in BC or DE.  See docs/register_locals.md.

The code generator keeps every named local in memory: a static ``??AUTO``
slot or an IX frame slot.  This module works on the assembly text of one
function, after the body is generated, and moves up to two scalar locals
(a char, an int, a pointer) into BC or DE for the whole function.  With
``byte_regs`` (docs/byte_regs.md) a char local takes any of B, C, D and E,
and up to four locals share the two pairs.

The module is a text pass.  It needs from the code generator the slots
(``Var``) and a model of what each call reads (``Env``).  It finds
everything else in the text:

1. Each access to a slot byte becomes an access to a register byte
   (``ld A,(IX-4)`` becomes ``ld A,C``).  A text that names a slot in a
   form the pass does not know keeps the local in memory.
2. Other code of the function also uses BC and DE as scratch registers
   (``ld BC,_arr`` / ``add HL,BC``), and every call destroys them.  The
   pass finds each instruction that touches the register of a local (a
   "foreign" instruction).  A run of foreign instructions that works on
   one scratch value moves to the other pair when that pair is free
   (rename).  Otherwise the run gets ``push rr`` before it and ``pop rr``
   after it (wrap).
3. A checker proves, for the finished text, that every read of the local
   sees a write of the local and every foreign read sees a foreign write.
   A configuration that fails the check is dropped.

``prune`` runs on the whole program after the peephole pass.  It removes
a wrap that protects nothing, because the routines in the wrap never
write the register.  The wraps carry the comment ``; RL<n>``.
"""

from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass
from typing import Callable, Optional

from .regcc import LIB_REGS

try:  # the register effects of one instruction
    from upeepz80.z80 import effect as _effect, split_operands as _split_ops
    from upeepz80.z80 import strip_comment as _strip_comment
except Exception:  # pragma: no cover - the pass is then off
    _effect = None

B, C, D, E = 1, 2, 4, 8
H, L, A = 16, 32, 64
BYTE_BIT = {"b": B, "c": C, "d": D, "e": E, "h": H, "l": L, "a": A}
ALL4 = B | C | D | E
ALL7 = ALL4 | H | L | A
RET_LIVE = D | E | H | L | A
PAIR_MASK = {"BC": B | C, "DE": D | E}
LO_NAME = {"BC": "C", "DE": "E"}
HI_NAME = {"BC": "B", "DE": "D"}
OTHER_PAIR = {"BC": "DE", "DE": "BC"}
# the pair of a register name; a byte local may sit in B, C, D or E
# (docs/byte_regs.md).  "BC" and "DE" as the register of a byte local mean
# the low byte, C and E.
PAIR_OF = {"B": "BC", "C": "BC", "D": "DE", "E": "DE", "BC": "BC", "DE": "DE"}
_BIT_OF_LETTER = {"B": B, "C": C, "D": D, "E": E}
MAX_NODES = 2500
_DUMP = __import__("os").environ.get("UC80_RL_DUMP", "")


def _knob(name: str, default: float) -> float:
    """A tuning constant.  The environment variable is for the experiments
    of docs/register_locals.md (Tuning); the default is the shipped value."""
    try:
        return float(__import__("os").environ.get(name, default))
    except ValueError:
        return default


SIZE_W = _knob("UC80_RL_SIZEW", 6.0)        # weighted T-states per byte
MIN_GAIN = _knob("UC80_RL_MINGAIN", 3.0)    # the smallest gain that pays
LOOP_BASE = _knob("UC80_RL_LOOPB", 8.0)     # weight of one loop level
MIN_WEIGHT = _knob("UC80_RL_MINWEIGHT", 1.0)  # the lightest candidate
PRICE_PRUNE = _knob("UC80_RL_PRICEPRUNE", 1.0)  # 0: price every wrap
MAX_VARS = int(_knob("UC80_RL_MAXVARS", 2))  # locals in BC and DE
MAX_BYTE_VARS = int(_knob("UC80_RL_MAXBYTES", 4))  # byte locals in B, C, D, E
COLD_W = _knob("UC80_RL_COLD", 0.25)        # weight of an early-exit block
RENAME = _knob("UC80_RL_RENAME", 1.0)       # 0: wrap, never rename
PRUNE = _knob("UC80_RL_PRUNE", 1.0)         # 0: keep every wrap
_DBG = bool(__import__("os").environ.get("UC80_RL_DEBUG"))
# True while a function is allocated with byte_regs on: the rules that
# docs/byte_regs.md adds (the old text with the switch off).
_MODE = {"byte": True}


def _dbg(*a):
    if _DBG:
        import sys
        print("reglocals:", *a, file=sys.stderr)


class Bail(Exception):
    """The function has code the pass does not model."""


class Reject(Exception):
    """This configuration cannot be built."""


def enabled() -> bool:
    return _effect is not None


# ---------------------------------------------------------------------------
# The text of a function as nodes
# ---------------------------------------------------------------------------

class Node:
    """One line: an instruction, a label, a marker (a deleted no-op move
    that keeps the def-use facts) or text the pass leaves alone."""

    __slots__ = ("kind", "text", "op", "ops", "label", "rd", "wr", "flow",
                 "target", "size", "cond", "vr", "vw", "cpm", "xr", "w",
                 "pro", "wrap", "tight", "fold", "noret")

    def __init__(self, kind: str, text: str = ""):
        self.kind = kind          # ins label other data marker
        self.text = text
        self.op = ""
        self.ops: list[str] = []
        self.label = ""
        self.rd = 0               # scratch bytes the instruction reads
        self.wr = 0               # scratch bytes it writes
        self.flow = "next"
        self.target: Optional[str] = None
        self.size = 0
        self.cond = False
        self.vr = 0               # bytes read as a register local
        self.vw = 0               # bytes written as a register local
        self.cpm = 0              # bytes of a no-op copy (marker)
        self.xr = 0               # marker that reads a scratch value
        self.w = 1.0
        self.pro = False          # belongs to the prologue
        self.tight = False        # liveness treats the swap as a permutation
        self.wrap = 0
        self.fold = None          # (ld HL,slot node, (HL) node) of a folded pair
        self.noret = False        # a call that never returns


@dataclass
class Env:
    """What the pass needs to know from the code generator.  Both
    functions take the label of the callee.  ``callee_reads`` is a mask
    of the bytes B..E the callee reads; ``callee_writes`` is the mask it
    may write (the transformation always assumes ALL7 for the writes:
    the peephole pass can still change a callee)."""
    callee_reads: Callable[[str], int] = lambda name: ALL7
    callee_writes: Callable[[str], int] = lambda name: ALL7
    # an estimate of the writes, for the cost model only
    callee_writes_est: Callable[[str], int] = lambda name: ALL7
    # the bytes the function leaves live at its return (a result)
    exit_live: int = RET_LIVE
    # family I step 1 (docs/peephole_pairs.md, docs/register_locals.md)
    peep_pairs: bool = True     # the rules of pair_rules, R3 for k > 1
    slot_fold: bool = True      # fold ld HL,slot + (HL) operand; noreturn
    pair_cmp: bool = True       # docs/pair_compare.md
    byte_regs: bool = True      # docs/byte_regs.md: B, C, D, E for bytes
    noreturn: Callable[[str], bool] = lambda name: False


_NUM = re.compile(r"^[-+]?\d+$")
_LABEL = re.compile(r"^([A-Za-z_@?$.][A-Za-z0-9_@?$.]*):")


def _fmt(op: str, ops: list[str]) -> str:
    if ops:
        return f"\t{op}\t{','.join(ops)}"
    return f"\t{op}"


def _fill_effect(n: Node, env: Env, lenient: bool = False) -> None:
    ops_text = ",".join(n.ops)
    eff = _effect(n.op, ops_text)
    if eff.size is None or (eff.flow == "stop" and n.op not in
                            ("halt", "reti", "retn", "jp")):
        raise Bail(f"unknown instruction {n.text.strip()}")
    rd = wr = 0
    for r in eff.reads:
        rd |= BYTE_BIT.get(r, 0)
    for r in eff.writes:
        wr |= BYTE_BIT.get(r, 0)
    if eff.swap_de_hl:
        rd |= D | E | H | L
        wr |= D | E | H | L
    n.flow = eff.flow
    n.target = eff.target
    n.size = eff.size or 0
    n.cond = eff.cond
    if eff.flow == "call":
        if eff.cond:
            raise Bail("conditional call")
        tgt = eff.target
        rd = env.callee_reads(tgt) if tgt else ALL7
        wr = env.callee_writes(tgt) if tgt else ALL7
        # exit, abort, a _Noreturn function: nothing runs after the call
        n.noret = bool(tgt and env.slot_fold and env.noreturn(tgt))
    if n.op == "exx":
        raise Bail("exx")
    if n.op in ("ldi", "ldd"):
        # The byte count in BC changes P/V only, and nothing reads P/V
        # after the copy: the instruction does not need BC as an input.
        rd &= ~(B | C)
    n.rd = rd
    n.wr = wr


def make_ins(op: str, *ops: str, vr: int = 0, vw: int = 0,
             env: Env = None, tag: str = "") -> Node:
    n = Node("ins", _fmt(op, list(ops)) + (tag and "\t" + tag))
    n.op = op.lower()
    n.ops = list(ops)
    n.vr = vr
    n.vw = vw
    _fill_effect(n, env or Env())
    return n


def make_marker(vr: int = 0, cpm: int = 0, xr: int = 0) -> Node:
    n = Node("marker", "")
    n.vr = vr
    n.cpm = cpm
    n.xr = xr
    return n


_DATA_OPS = ("dw", "db", "defw", "defb", "ds", "defs", "defm")


_ASM_LABEL = re.compile(r"^([A-Za-z_@?$.][A-Za-z0-9_@?$.]*)::?$")


def parse(lines: list[str], env: Env) -> list[Node]:
    nodes: list[Node] = []
    in_asm = False
    for line in lines:
        if "__UC80_BARRIER" in line:
            raise Bail("barrier")
        if "__UC80_ASM_BEGIN__" in line:
            in_asm = True
            nodes.append(Node("other", line))
            continue
        if "__UC80_ASM_END__" in line:
            in_asm = False
            nodes.append(Node("other", line))
            continue
        s = _strip_comment(line).strip() if line else ""
        if not s:
            nodes.append(Node("other", line))
            continue
        if in_asm:
            # an asm block that only defines labels (the timer labels of
            # the benchmarks) is harmless; any other text is opaque
            m = _ASM_LABEL.match(s)
            if not m:
                raise Bail("asm")
            nd = Node("label", line)
            nd.label = m.group(1)
            nodes.append(nd)
            continue
        if line[0] not in " \t":
            m = _LABEL.match(s)
            if m:
                nd = Node("label", line if s[m.end():].strip() == ""
                          else line[:line.index(":") + 1])
                nd.label = m.group(1)
                nodes.append(nd)
                rest = s[m.end():].strip()
                if not rest:
                    continue
                line = "\t" + rest
                s = rest
            else:
                raise Bail(f"unknown line {line!r}")
        parts = s.split(None, 1)
        nd = Node("ins", line)
        nd.op = parts[0].lower()
        nd.ops = _split_ops(parts[1]) if len(parts) > 1 else []
        if nd.op in _DATA_OPS:
            nd.kind = "data"
            nodes.append(nd)
            continue
        _fill_effect(nd, env)
        if nd.op == "push" and "HJUNK" in line and nd.ops == ["HL"]:
            nd.rd &= ~H      # the push of a char argument: H is junk
        nodes.append(nd)
    if len(nodes) > MAX_NODES:
        raise Bail("function too long")
    return nodes


def _retext(n: Node) -> None:
    n.text = _fmt(n.op, n.ops)


def render(nodes: list[Node]) -> list[str]:
    out: list[str] = []
    for n in nodes:
        if n.kind == "marker" or n.pro:
            continue
        if n.fold:      # a folded pair that stayed in memory: both lines
            out.extend(f.text for f in n.fold)
        else:
            out.append(n.text)
    return out


_HL_MEM = re.compile(r"^\(HL\)$", re.IGNORECASE)
_FOLD_ALU = ("add", "adc", "sub", "sbc", "and", "or", "xor", "cp")
_FOLD_NOREG = ("inc", "dec", "bit", "set", "res", "rlc", "rrc", "rl", "rr",
               "sla", "sra", "srl", "sll")


def _foldable(n1: Node, n2: Node) -> bool:
    """n1 is ``ld HL,??AUTO+k`` and n2 one byte operation on ``(HL)`` that
    needs no register of BC and DE (the folded form is then never
    renamed)."""
    if not (n1.kind == "ins" and n1.op == "ld" and len(n1.ops) == 2
            and n1.ops[0].upper() == "HL" and _AUTO_IMM.match(n1.ops[1])):
        return False
    if not (n2.kind == "ins" and n2.flow == "next" and not n2.pro
            and not n1.pro):
        return False
    ops = [o for o in n2.ops]
    mem = [k for k, o in enumerate(ops) if _HL_MEM.match(o)]
    if len(mem) != 1:
        return False
    k = mem[0]
    if n2.op in _FOLD_NOREG:
        return k == len(ops) - 1 and (n2.op not in ("bit", "set", "res")
                                      or (len(ops) == 2 and k == 1))
    if n2.op in _FOLD_ALU:
        return k == len(ops) - 1
    if n2.op == "ld" and len(ops) == 2:
        if k == 1:
            return ops[0].upper() == "A"
        return ops[1].upper() == "A" or bool(_IMM_OPERAND.match(ops[1]))
    return False


_IMM_OPERAND = re.compile(r"^[-+]?(\d+|[0-9][0-9A-Fa-f]*[hH]|0[xX][0-9A-Fa-f]+)$")


def strip_after_noreturn(nodes: list[Node]) -> list[Node]:
    """Delete the instructions that follow a call that never returns, up to
    the next label.  Nothing reaches them (the cleanup ``pop DE`` or the
    stack adjustment after ``call _exit``).  Left in the text, such an
    instruction would count as a clobber of a local that is live at the
    label after it."""
    # a ``jr $+5`` can land on an instruction without a label: no deletion
    if any(nd.kind == "ins" and (nd.target or "").startswith("$")
           for nd in nodes):
        return nodes
    out: list[Node] = []
    dead = False
    for nd in nodes:
        if nd.kind == "ins" and dead:
            continue
        if nd.kind in ("label", "data"):
            dead = False
        out.append(nd)
        if nd.kind == "ins" and nd.flow == "call" and nd.noret:
            dead = True
    return out


def fold_slot_ops(nodes: list[Node], env: Env) -> list[Node]:
    """``ld HL,??AUTO+k`` followed by one byte operation on ``(HL)`` (inc,
    dec, an ALU operation, bit, set, res, a shift, a store of A or of an
    immediate, a load into A) becomes one node with the operand
    ``(??AUTO+k)``, when HL is dead after the operation (the push of a char
    argument, tagged HJUNK by the code generator, does not read H).  The
    rewrite then
    treats the node like a direct access to the slot.  A node that stays in
    memory prints as the two original lines.  The new node reads what the
    operation reads (A), and writes HL as the pair did."""
    if not env.slot_fold:
        return nodes
    succ = build_cfg(nodes)
    live = liveness(nodes, succ, env.exit_live)
    out: list[Node] = []
    i = 0
    n = len(nodes)
    while i < n:
        if i + 1 < n and _foldable(nodes[i], nodes[i + 1]) and not (
                live_out_of(succ, live, i + 1) & (H | L)):
            n1, n2 = nodes[i], nodes[i + 1]
            slot = "(??AUTO" + (_AUTO_IMM.match(n1.ops[1]).group(0)[6:] or "+0") + ")"
            f = Node("ins", n2.text)
            f.op = n2.op
            f.ops = [slot if _HL_MEM.match(o) else o for o in n2.ops]
            f.flow = "next"
            f.size = n1.size + n2.size
            f.rd = (n2.rd & ~(H | L)) | n1.rd
            f.wr = n1.wr | n2.wr | H | L
            f.fold = (n1, n2)
            out.append(f)
            i += 2
            continue
        out.append(nodes[i])
        i += 1
    return out


# ---------------------------------------------------------------------------
# Flow graph, liveness, reaching definitions
# ---------------------------------------------------------------------------

def _dollar_target(nodes, i, k) -> Optional[int]:
    """The node ``$+k`` of the instruction at i, or None."""
    off = nodes[i].size
    j = i + 1
    while j < len(nodes):
        if off == k:
            return j
        if off > k:
            return None
        nd = nodes[j]
        if nd.kind == "data":
            return None
        if nd.kind == "ins":
            off += nd.size
        j += 1
    return len(nodes) if off == k else None


def _table_targets(nodes, i, labels) -> list[int]:
    """The nodes a ``jp (hl)`` can reach: the entries of the jump table that
    a ``ld DE,@SWTABn`` (or ``ld HL``) a few lines before names."""
    for j in range(i - 1, max(i - 40, -1), -1):
        nd = nodes[j]
        if nd.kind != "ins":
            if nd.kind == "label":
                break
            continue
        if nd.op == "ld" and len(nd.ops) == 2 and nd.ops[0].upper() in ("DE", "HL"):
            lab = nd.ops[1]
            if lab in labels and "SWTAB" in lab:
                k = labels[lab] + 1
                tg = []
                while k < len(nodes) and nodes[k].kind in ("data", "other"):
                    if nodes[k].kind == "data":
                        if nodes[k].op not in ("dw", "defw"):
                            raise Bail("jump table")
                        for t in nodes[k].ops:
                            if t not in labels:
                                raise Bail("jump table target")
                            tg.append(labels[t])
                    k += 1
                return tg
    raise Bail("jp (hl)")


def build_cfg(nodes: list[Node]) -> list[list[int]]:
    n = len(nodes)
    labels = {nd.label: i for i, nd in enumerate(nodes) if nd.kind == "label"}
    succ: list[list[int]] = []
    for i, nd in enumerate(nodes):
        nxt = i + 1          # n is the exit
        if nd.kind != "ins":
            succ.append([nxt])
            continue
        f = nd.flow
        if f == "call" and nd.noret:
            succ.append([])          # the callee never returns
        elif f in ("next", "call"):
            succ.append([nxt])
        elif f in ("jump", "branch"):
            tgt = nd.target or ""
            if tgt.startswith("$"):
                m = re.match(r"^\$\s*([+-])\s*(\d+)$", tgt)
                if not m or m.group(1) != "+":
                    raise Bail("odd $ target")
                t = _dollar_target(nodes, i, int(m.group(2)))
                if t is None:
                    raise Bail("$ target")
            else:
                t = labels.get(tgt, n)
            succ.append([t, nxt] if f == "branch" else [t])
        elif f == "return":
            succ.append([n, nxt] if nd.cond else [n])
        elif f == "stop":
            if nd.op == "jp":
                succ.append(_table_targets(nodes, i, labels))
            else:
                succ.append([n])
        else:
            raise Bail("flow")
    return succ


def liveness(nodes, succ, exit_live: int):
    """Live bytes at the entry of each node (B..E, H, L, A).  The exit
    reads D, E, H, L and A: a result, or the register arguments of a
    tail call."""
    n = len(nodes)
    live_in = [0] * (n + 1)
    live_in[n] = exit_live
    rd = [nd.rd for nd in nodes]
    wr = [nd.wr for nd in nodes]
    swap = [bool(sw) and _is_swap(nd) for nd, sw in
            zip(nodes, [getattr(nd, "tight", False) for nd in nodes])]
    changed = True
    while changed:
        changed = False
        for i in range(n - 1, -1, -1):
            out = 0
            for s in succ[i]:
                out |= live_in[s]
            if swap[i]:
                new = (out & ~(D | E | H | L)) | _swap_bits(out)
            else:
                new = (out & ~wr[i]) | rd[i]
            if new != live_in[i]:
                live_in[i] = new
                changed = True
    return live_in


def _is_swap(nd) -> bool:
    return (nd.kind == "ins" and nd.op == "ex"
            and [o.upper() for o in nd.ops] == ["DE", "HL"])


def _swap_bits(m: int) -> int:
    """The input bytes of ``ex DE,HL`` that the live output bytes need."""
    out = 0
    if m & D:
        out |= H
    if m & H:
        out |= D
    if m & E:
        out |= L
    if m & L:
        out |= E
    return out


def tighten_swaps(nodes, succ, exit_live: int) -> None:
    """``ex DE,HL`` reads both pairs, but a pair whose value ends up dead
    (the new HL or the new DE is never read) is not a real read.  The
    chain assignment ``ld HL,1 / ex DE,HL / ... ld (HL),E`` leaves such
    dead values in DE, and the false reads join unrelated values into one
    web.  This sets the read mask of each swap to what is live afterwards
    (from a liveness that treats the swap as a byte permutation).  A value
    that nobody reads stays unread when a later step renames or wraps
    another instruction, so the mask stays valid."""
    swaps = [i for i, nd in enumerate(nodes) if _is_swap(nd)]
    if not swaps:
        return
    for nd in nodes:
        nd.tight = False
    for i in swaps:
        nodes[i].tight = True
    live = liveness(nodes, succ, exit_live)
    for i in swaps:
        nodes[i].rd = live[i] & (D | E | H | L)
        nodes[i].tight = False


def live_out_of(succ, live_in, i) -> int:
    out = 0
    for s in succ[i]:
        out |= live_in[s]
    return out


class Reach:
    """Reaching definitions of the four scratch bytes.  Definitions 0..3
    are the values at the entry of the function; a node's definitions come
    after."""

    def __init__(self, nodes, succ):
        n = len(nodes)
        self.defs: list[tuple[int, int]] = [(-1, B), (-1, C), (-1, D), (-1, E)]
        self.bymask = {B: 1 << 0, C: 1 << 1, D: 1 << 2, E: 1 << 3}
        gen = [0] * n
        kill = [0] * n
        for i, nd in enumerate(nodes):
            w = nd.wr | nd.cpm
            if not w:
                continue
            for bit in (B, C, D, E):
                if w & bit:
                    k = len(self.defs)
                    self.defs.append((i, bit))
                    self.bymask[bit] |= 1 << k
                    gen[i] |= 1 << k
        for i, nd in enumerate(nodes):
            w = nd.wr | nd.cpm
            for bit in (B, C, D, E):
                if w & bit:
                    kill[i] |= self.bymask[bit]
        pred: list[list[int]] = [[] for _ in range(n + 1)]
        for i in range(n):
            for s in succ[i]:
                pred[s].append(i)
        entry = 0b1111
        rin = [0] * (n + 1)
        rout = [0] * n
        work = list(range(n))
        inq = [True] * n
        head = 0
        while head < len(work):
            i = work[head]
            head += 1
            inq[i] = False
            acc = entry if i == 0 else 0
            for p in pred[i]:
                acc |= rout[p]
            rin[i] = acc
            new = (acc & ~kill[i]) | gen[i]
            if new != rout[i]:
                rout[i] = new
                for s in succ[i]:
                    if s < n and not inq[s]:
                        inq[s] = True
                        work.append(s)
        # the exit: what reaches a return or the end of the text
        acc = 0
        for p in pred[n]:
            acc |= rout[p]
        rin[n] = acc
        self.rin = rin

    def defs_at(self, i: int, bit: int) -> list[int]:
        m = self.rin[i] & self.bymask[bit]
        out = []
        k = 0
        while m:
            if m & 1:
                out.append(k)
            m >>= 1
            k += 1
        return out


# ---------------------------------------------------------------------------
# The locals and the rewrite of their accesses
# ---------------------------------------------------------------------------

@dataclass
class Var:
    name: str
    kind: str            # "a": ??AUTO slot, "x": IX frame slot
    base: int            # ??AUTO offset or IX displacement of byte 0
    size: int            # bytes of the type (1 or 2)
    nbytes: int          # bytes of the slot (a char parameter in E has 2)
    is_param: bool = False
    param_loc: Optional[str] = None   # A HL E DE: where the value arrives
    weight: float = 0.0
    reg: Optional[str] = None          # "BC" or "DE" in a configuration
    hint: bool = False                 # declared with 'register'
    is_ptr: bool = False               # a pointer (a candidate for IY)

    def letter(self) -> str:
        """The register of a one-byte local."""
        return self.reg if len(self.reg) == 1 else LO_NAME[self.reg]

    def pair(self) -> str:
        return PAIR_OF[self.reg]

    def bytemap(self):
        if self.size == 2:
            return [LO_NAME[self.reg], HI_NAME[self.reg]]
        return [self.letter()] + [None] * (self.nbytes - 1)

    def mask(self) -> int:
        if self.size == 2:
            return PAIR_MASK[self.reg]
        return _BIT_OF_LETTER[self.letter()]


_AUTO_MEM = re.compile(r"^\(\?\?AUTO\+(\d+)\)$", re.IGNORECASE)
_AUTO_IMM = re.compile(r"^\?\?AUTO(?:\+(\d+))?$", re.IGNORECASE)
_IX_MEM = re.compile(r"^\(IX([+-]\d+)\)$", re.IGNORECASE)
_AUTO_ANY = re.compile(r"\?\?AUTO", re.IGNORECASE)
_IX_ANY = re.compile(r"(?<![A-Za-z0-9_@$.?])IX(?![A-Za-z0-9_@$.?])", re.IGNORECASE)
_ALU = ("add", "adc", "sub", "sbc", "and", "or", "xor", "cp")
_SHIFT = ("rlc", "rrc", "rl", "rr", "sla", "sra", "srl", "sll")
_R8 = ("A", "B", "C", "D", "E", "H", "L")
_R16 = {"HL": ("H", "L"), "DE": ("D", "E"), "BC": ("B", "C")}


def _slot_of(opnd: str):
    m = _AUTO_MEM.match(opnd)
    if m:
        return ("a", int(m.group(1)))
    m = _IX_MEM.match(opnd)
    if m:
        return ("x", int(m.group(1)))
    return None


def _owner(res, kind, addr, width):
    """The resident local that [addr, addr+width) touches, or None; a
    partial overlap rejects the configuration."""
    hit = None
    for v in res:
        if v.kind != kind:
            continue
        lo, hi = v.base, v.base + v.nbytes
        if addr + width <= lo or addr >= hi:
            continue
        if addr < lo or addr + width > hi:
            raise Reject("partial overlap")
        if hit is not None:
            raise Reject("two locals")
        hit = v
    return hit


def rewrite_accesses(nodes: list[Node], res: list[Var], env: Env) -> list[Node]:
    """The accesses of the resident locals become register moves."""
    out: list[Node] = []
    for nd in nodes:
        if nd.kind != "ins":
            out.append(nd)
            continue
        text = ",".join(nd.ops)
        if not (_AUTO_ANY.search(text) or _IX_ANY.search(text)):
            out.append(nd)
            continue
        out.extend(_rewrite_one(nd, res, env))
    return out


def _rewrite_one(nd: Node, res: list[Var], env: Env) -> list[Node]:
    op, ops = nd.op, nd.ops
    for o in ops:                       # the address of a slot
        m = _AUTO_IMM.match(o)
        if m:
            addr = int(m.group(1) or 0)
            for v in res:
                if v.kind == "a" and v.base <= addr < v.base + v.nbytes:
                    raise Reject("address of a slot")
    mems = [(k, _slot_of(o)) for k, o in enumerate(ops) if _slot_of(o)]
    if not mems:
        return [nd]
    if len(mems) != 1:
        raise Reject("two memory operands")
    k, (kind, addr) = mems[0]
    width = 1
    other = ops[1 - k] if len(ops) == 2 else None
    if op == "ld" and other is not None and other.upper() in _R16:
        width = 2
        if kind != "a":
            raise Reject("word access to a frame slot")
    var = _owner(res, kind, addr, width)
    if var is None:
        return [nd]
    bm = var.bytemap()
    j0 = addr - var.base
    mask = var.mask()

    def reg_of(j: int) -> str:
        r = bm[j]
        if r is None:
            raise Reject("access to a pad byte")
        return r

    if width == 2:                       # ld rr,(mem)   ld (mem),rr
        pair = other.upper()
        phi, plo = _R16[pair]
        loadform = (k == 1)
        if var.size == 2:
            if j0 != 0:
                raise Reject("word access off the base")
            lo, hi = reg_of(0), reg_of(1)
            if pair == var.reg:
                if loadform:
                    return [make_marker(vr=mask, cpm=mask)]
                return [make_marker(cpm=mask, xr=mask)]
            if loadform:
                return [make_ins("ld", phi, hi, vr=_BIT_OF_LETTER[hi], env=env),
                        make_ins("ld", plo, lo, vr=_BIT_OF_LETTER[lo], env=env)]
            return [make_ins("ld", hi, phi, vw=_BIT_OF_LETTER[hi], env=env),
                    make_ins("ld", lo, plo, vw=_BIT_OF_LETTER[lo], env=env)]
        # a one-byte local with a two-byte slot: only the store of a
        # parameter in E (with D) is understood; it writes the low byte
        if loadform or j0 != 0:
            raise Reject("word access to a byte local")
        lo = reg_of(0)
        lbit = _BIT_OF_LETTER[lo]
        if plo == lo:
            return [make_marker(cpm=lbit, xr=lbit)]
        return [make_ins("ld", lo, plo, vw=lbit, env=env)]

    # ---- byte forms
    if bm[j0] is None:
        if op == "ld" and k == 0:        # a store to a pad byte: dropped
            return [make_marker()]
        raise Reject("access to a pad byte")
    r = bm[j0]
    rbit = _BIT_OF_LETTER[r]

    def sub(newops, vr=0, vw=0):
        return make_ins(op, *newops, vr=vr, vw=vw, env=env)

    if op == "ld" and len(ops) == 2:
        if k == 1:                       # ld r,(mem)
            dst = ops[0].upper()
            if dst not in _R8:
                raise Reject("ld form")
            if dst == r:
                return [make_marker(vr=rbit, cpm=rbit)]
            return [sub([dst, r], vr=rbit)]
        src = ops[1]                     # ld (mem),src
        if src.upper() in _R8:
            if src.upper() == r:
                return [make_marker(cpm=rbit, xr=rbit)]
            return [sub([r, src.upper()], vw=rbit)]
        if src.upper() in _R16 or src.upper() in ("SP", "IX", "IY"):
            raise Reject("ld form")
        return [sub([r, src], vw=rbit)]  # an immediate
    if op in ("inc", "dec") and len(ops) == 1:
        return [sub([r], vr=rbit, vw=rbit)]
    if op in _ALU and k == len(ops) - 1:
        return [sub(ops[:-1] + [r], vr=rbit)]
    if op == "bit" and k == 1:
        return [sub([ops[0], r], vr=rbit)]
    if op in ("set", "res") and k == 1:
        return [sub([ops[0], r], vr=rbit, vw=rbit)]
    if op in _SHIFT and k == 0 and len(ops) == 1:
        return [sub([r], vr=rbit, vw=rbit)]
    raise Reject(f"form {op}")


# ---------------------------------------------------------------------------
# Foreign instructions: rename and wrap
# ---------------------------------------------------------------------------

def var_liveness(nodes, succ, M: int) -> list[int]:
    """Live bytes of the resident local (mask M) at each node entry.  Reads
    as a local make a byte live, writes as a local end it; foreign
    instructions do not count."""
    n = len(nodes)
    live_in = [0] * (n + 1)
    gen = [nd.vr & M for nd in nodes]
    kill = [nd.vw & M for nd in nodes]
    changed = True
    while changed:
        changed = False
        for i in range(n - 1, -1, -1):
            out = 0
            for s in succ[i]:
                out |= live_in[s]
            new = (out & ~kill[i]) | gen[i]
            if new != live_in[i]:
                live_in[i] = new
                changed = True
    return live_in


def _is_sp_use(nd: Node) -> bool:
    if nd.kind != "ins":
        return False
    for o in nd.ops:
        u = o.upper()
        if u == "SP" or "(SP)" in u:
            return True
    return False


def _stack_ok(nodes, lo, hi) -> bool:
    """The stack in [lo, hi] never goes below its depth at lo and ends
    at that depth, and nothing reads SP in a way the pass cannot follow.
    The cleanup ``ld HL,n / add HL,SP / ld SP,HL`` pops n/2 words, and
    ``inc SP`` pops half of one.  The depth counts bytes."""
    depth = 0
    i = lo
    while i <= hi:
        nd = nodes[i]
        if nd.kind == "ins":
            if nd.op == "push":
                depth += 2
            elif nd.op == "pop":
                depth -= 2
                if depth < 0:
                    return False
            elif nd.op in ("inc", "dec") and [
                    o.upper() for o in nd.ops] == ["SP"]:
                if not _MODE["byte"]:   # the old pass did not follow SP
                    return False
                depth += -1 if nd.op == "inc" else 1
                if depth < 0:
                    return False
            elif nd.op == "ex" and nd.ops and "(SP)" in nd.ops[0].upper():
                if depth < 2:
                    return False
            elif (nd.op == "ld" and len(nd.ops) == 2
                  and nd.ops[0].upper() == "HL" and _NUM.match(nd.ops[1])
                  and i + 2 <= hi
                  and nodes[i + 1].kind == "ins" and nodes[i + 1].op == "add"
                  and [o.upper() for o in nodes[i + 1].ops] == ["HL", "SP"]
                  and nodes[i + 2].kind == "ins" and nodes[i + 2].op == "ld"
                  and [o.upper() for o in nodes[i + 2].ops] == ["SP", "HL"]):
                v = int(nd.ops[1])
                if v < 0 or v % 2:
                    return False
                depth -= v
                if depth < 0:
                    return False
                i += 3
                continue
            elif _is_sp_use(nd):
                return False
            elif nd.flow == "call" and nd.target in _STACK_RUNTIME:
                return False
        i += 1
    return depth == 0


_STACK_RUNTIME = {"__save_tmp64", "__restore_tmp64", "__push64_acc"}


def _region_ok(nodes, succ, s: int, e: int) -> bool:
    """[s, e] can hold a save and a restore: no label inside, no jump out
    of it, no way in but through its start."""
    n = len(nodes)
    for i in range(s, e + 1):
        nd = nodes[i]
        if i > s and nd.kind == "label":
            return False
        for t in succ[i]:
            if t == i + 1 and t <= e + 1 and t != n:
                continue
            if not (s <= t <= e) or t == n:
                if t == e + 1 and i == e:
                    continue
                return False
    for i in range(n):
        if s <= i <= e:
            continue
        for t in succ[i]:
            if s < t <= e:
                return False
    return True


def _sp_adjust_bytes(nodes, k: int):
    """The byte count of the stack cleanup ``ld HL,n / add HL,SP / ld SP,HL``
    whose ``ld SP,HL`` is nodes[k]; None when the text does not show n."""
    ins = []
    j = k - 1
    while j >= 0 and len(ins) < 2:
        nd = nodes[j]
        if nd.kind in ("other", "marker"):
            j -= 1
            continue
        if nd.kind != "ins":
            return None
        ins.append(nd)
        j -= 1
    if len(ins) < 2:
        return None
    add, ld = ins
    if not (add.op == "add" and [o.upper() for o in add.ops] == ["HL", "SP"]
            and ld.op == "ld" and len(ld.ops) == 2
            and ld.ops[0].upper() == "HL"):
        return None
    m = _NUM.match(ld.ops[1].strip())
    if not m:
        return None
    n = int(ld.ops[1])
    return n if n >= 0 and n % 2 == 0 else None


def _call_group(nodes, c: int) -> tuple[int, int]:
    """For the call at c, the index of the first argument push (or c) and
    of the last cleanup instruction (or c)."""
    n = len(nodes)
    e = c
    j = c + 1
    pops = 0
    while j < n:
        nd = nodes[j]
        if nd.kind in ("other", "marker"):
            j += 1
            continue
        if (nd.kind == "ins" and nd.op == "pop" and nd.ops
                and nd.ops[0].upper() in ("BC", "DE", "HL", "AF")):
            pops += 1
            e = j
            j += 1
            continue
        if nd.kind == "ins" and nd.op == "inc" and [o.upper() for o in nd.ops] == ["SP"]:
            pops += 0.5
            e = j
            j += 1
            continue
        break
    sp_adjust = False
    sp_ld = None
    if pops == 0:
        k = c + 1
        last = None
        cnt = 0
        while k < n and cnt < 14:
            nd = nodes[k]
            if nd.kind in ("other", "marker"):
                k += 1
                continue
            if nd.kind != "ins":
                break
            if nd.flow != "next" or nd.op == "push":
                break           # the next statement: not a cleanup of c
            cnt += 1
            if nd.op == "ld" and [o.upper() for o in nd.ops] == ["SP", "HL"]:
                last = k
                break
            k += 1
        if last is not None:
            sp_adjust = True
            sp_ld = last
            e = last
            nxt = last + 1
            while nxt < n and nodes[nxt].kind in ("other", "marker"):
                nxt += 1
            if (nxt < n and nodes[nxt].kind == "ins" and nodes[nxt].op == "ex"
                    and [o.upper() for o in nodes[nxt].ops] == ["DE", "HL"]):
                e = nxt
            # the 32-bit form saves DE in BC first: that is part of it
    s = c
    if pops > 0 or sp_adjust:
        need = int(pops) if pops > 0 else None
        if sp_adjust:
            # the call pops n bytes with ld SP,HL: n/2 pushes are its own
            nb = _sp_adjust_bytes(nodes, sp_ld)
            need = nb // 2 if nb is not None else -1
        depth = 0
        k = c - 1
        found = []
        while need != -1 and k >= 0 and (need is None or len(found) < need):
            nd = nodes[k]
            if nd.kind == "label":
                break
            if nd.kind == "ins":
                if nd.op == "pop":
                    depth += 1
                elif nd.op == "push":
                    if depth == 0:
                        found.append(k)
                    else:
                        depth -= 1
                elif nd.op == "ld" and [o.upper() for o in nd.ops] == ["SP", "HL"]:
                    # the cleanup of an inner call: its pushes are not ours
                    nb = _sp_adjust_bytes(nodes, k)
                    if nb is None:
                        found = []
                        need = -1
                        break
                    depth += nb // 2
                elif nd.flow in ("jump", "branch", "return", "stop"):
                    break
            k -= 1
        if sp_adjust and need not in (None, -1) and len(found) < need:
            found = []          # the walk ended early: the group is unknown
        if found:
            s = min(found)
    return s, e


def _cmp_ops(a: list[str], b: list[str]) -> bool:
    return [x.upper() for x in a] == b


def _renameable(nd: Node, src: str) -> bool:
    """Can the instruction use the other pair in place of ``src``?"""
    op = nd.op
    if nd.kind != "ins":
        return False
    if nd.flow != "next":
        return False
    if op in ("in", "out", "ini", "ind", "inir", "indr", "outi", "outd", "otir",
              "otdr", "ldi", "ldd", "ldir", "lddr", "cpi", "cpd", "cpir", "cpdr",
              "djnz", "exx", "daa", "rld", "rrd"):
        return False
    if op == "ex":
        return False
    for o in nd.ops:
        u = o.upper().replace(" ", "")
        if u in ("(HL)",):
            continue
        # a register token in an operand we cannot map
        if u in ("A", "H", "L", "HL", "SP", "AF", "IX", "IY", "I", "R"):
            continue
        if u in ("B", "C", "D", "E", "BC", "DE", "(BC)", "(DE)"):
            continue
        if re.match(r"^\(IX[+-]", u) or re.match(r"^\(IY[+-]", u):
            continue
        if u.startswith("(") and u.endswith(")"):
            if re.search(r"(?<![A-Za-z0-9_@$.?])(B|C|D|E|BC|DE|HL|SP)(?![A-Za-z0-9_@$.?])", u[1:-1]):
                return False
            continue
        # an immediate or a label expression
        if re.search(r"(?<![A-Za-z0-9_@$.?])(A|B|C|D|E|H|L|BC|DE|HL|SP|IX|IY)(?![A-Za-z0-9_@$.?])", u):
            return False
    if op in ("ld",) and len(nd.ops) == 2:
        d, s = nd.ops[0].upper(), nd.ops[1].upper()
        # ld (DE),r / ld r,(DE) exist only with A
        for p, q in ((d, s), (s, d)):
            if p in ("(BC)", "(DE)") and q != "A":
                return False
    return True


_SWAP = {"B": "D", "C": "E", "D": "B", "E": "C", "BC": "DE", "DE": "BC",
         "(BC)": "(DE)", "(DE)": "(BC)"}


def _rename_node(nd: Node, env: Env) -> Node:
    new = Node("ins", "")
    new.op = nd.op
    new.ops = [_SWAP.get(o.upper().replace(" ", ""), o) for o in nd.ops]
    new.vr = new.vw = 0
    _retext(new)
    _fill_effect(new, env)
    return new


def sink_pops(nodes, succ, M: int, live, other_free: bool, env: Env):
    """A cleanup ``pop rr`` whose value nobody reads: when it writes a byte
    of the local, it pops into the other pair (when that pair is free and
    dead there) or the stack pointer moves by two ``inc SP``.  Nobody reads
    the value when no scratch read sees it: the local itself may be live
    (the pop would destroy it, and a wrap would have to restore it)."""
    out = list(nodes)
    changed = False
    i = 0
    res: list[Node] = []
    slive = scratch_liveness(nodes, succ, env.exit_live)
    for i, nd in enumerate(nodes):
        if (nd.kind == "ins" and nd.op == "pop" and nd.ops
                and nd.ops[0].upper() in ("BC", "DE") and (nd.wr & M)
                and not (nd.vw & M)):
            pair = nd.ops[0].upper()
            lo = live_out_of(succ, live, i)
            if not ((live_out_of(succ, slive, i) if _MODE["byte"] else lo)
                    & PAIR_MASK[pair]):
                alt = OTHER_PAIR[pair]
                if other_free and not (lo & PAIR_MASK[alt]):
                    res.append(make_ins("pop", alt, env=env))
                else:
                    res.append(make_ins("inc", "SP", env=env))
                    res.append(make_ins("inc", "SP", env=env))
                changed = True
                continue
        res.append(nd)
    return res if changed else nodes


def fix_foreign(nodes: list[Node], unit: list[Var], taken: int, env: Env,
                wrap_id: list[int]) -> list[Node]:
    """Make the instructions that touch the registers of the locals in
    ``unit`` safe.  All locals of the unit sit in one pair (BC or DE): a
    word local, or one or two byte locals.  ``taken`` is the mask of the
    bytes that locals of the other pair occupy."""
    M = 0
    for v in unit:
        M |= v.mask()
    pair_name = unit[0].pair()
    pm = PAIR_MASK[pair_name]
    other = OTHER_PAIR[pair_name]
    om = PAIR_MASK[other]
    other_free = not (taken & om)
    # ---- 1. cleanup pops
    succ = build_cfg(nodes)
    live = liveness(nodes, succ, env.exit_live)
    nodes = sink_pops(nodes, succ, M, live, other_free, env)
    succ = build_cfg(nodes)
    live = liveness(nodes, succ, env.exit_live)
    vlive = var_liveness(nodes, succ, M)
    n = len(nodes)

    def foreign(nd):
        return (nd.kind == "ins" and ((nd.rd | nd.wr) & M & ~(nd.vr | nd.vw)))

    def dirty(i):
        nd = nodes[i]
        fw = nd.wr & M & ~nd.vw
        return bool(fw) and bool(live_out_of(succ, vlive, i) & fw)

    if not any(foreign(nd) and dirty(i) for i, nd in enumerate(nodes)):
        return nodes
    # ---- 2. webs of scratch values (over both bytes of the pair)
    reach = Reach(nodes, succ)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    isf = [bool(foreign(nd)) or (nd.kind == "ins" and (nd.rd | nd.wr) & pm
                                 and not (nd.vr | nd.vw) & pm)
           for nd in nodes]
    entry_read = [False] * n
    exit_read = [False] * n
    # the exit reads the result bytes: a scratch value that reaches the
    # exit is read there, though no instruction reads it
    for bit in (B, C, D, E):
        if bit & pm & env.exit_live:
            for k in reach.defs_at(n, bit):
                di = reach.defs[k][0]
                if di >= 0 and isf[di]:
                    exit_read[di] = True
                    entry_read[di] = True
    for i, nd in enumerate(nodes):
        if nd.kind != "ins" or not isf[i]:
            continue
        for bit in (B, C, D, E):
            if not (bit & pm and nd.rd & bit and not nd.vr & bit):
                continue
            for k in reach.defs_at(i, bit):
                di = reach.defs[k][0]
                if di < 0:
                    entry_read[i] = True
                elif isf[di]:
                    union(i, di)
    webs: dict[int, list[int]] = {}
    for i in range(n):
        if isf[i]:
            webs.setdefault(find(i), []).append(i)
    # ---- 3. rename the webs that can move to the other pair
    if other_free and RENAME:
        renamed = set()
        for root, idxs in sorted(webs.items(), key=lambda kv: min(kv[1])):
            if not any(dirty(i) for i in idxs if nodes[i].wr & M):
                continue
            if any(entry_read[i] for i in idxs):
                continue
            lo, hi = min(idxs), max(idxs)
            if any(not _renameable(nodes[i], pair_name) for i in idxs):
                continue
            if any(nodes[i].flow == "call" for i in idxs):
                continue
            # straight-line: no label, no jump in [lo, hi]
            if any(nodes[i].kind == "label" or
                   (nodes[i].kind == "ins" and nodes[i].flow != "next")
                   for i in range(lo, hi + 1)):
                continue
            if live[lo] & om:
                continue
            inweb = set(idxs)
            if any(i not in inweb and nodes[i].kind == "ins" and
                   ((nodes[i].rd | nodes[i].wr) & om)
                   for i in range(lo, hi + 1)):
                continue
            if any(nodes[i].vr | nodes[i].vw for i in idxs):
                continue
            for i in idxs:
                nodes[i] = _rename_node(nodes[i], env)
            renamed.add(root)
        if renamed:
            succ = build_cfg(nodes)
            live = liveness(nodes, succ, env.exit_live)
            vlive = var_liveness(nodes, succ, M)
            reach = Reach(nodes, succ)
            isf = [bool(foreign(nd)) or (nd.kind == "ins" and (nd.rd | nd.wr) & pm
                                         and not (nd.vr | nd.vw) & pm)
                   for nd in nodes]
            parent[:] = list(range(n))
            for i, nd in enumerate(nodes):
                if nd.kind != "ins" or not isf[i]:
                    continue
                for bit in (B, C, D, E):
                    if not (bit & pm and nd.rd & bit and not nd.vr & bit):
                        continue
                    for k in reach.defs_at(i, bit):
                        di = reach.defs[k][0]
                        if di >= 0 and isf[di]:
                            union(i, di)
            webs = {}
            for i in range(n):
                if isf[i]:
                    webs.setdefault(find(i), []).append(i)
    # ---- 4. wrap what is left
    intervals: list[list[int]] = []
    for root, idxs in webs.items():
        if not any(nodes[i].wr & M & ~nodes[i].vw and dirty(i) for i in idxs):
            continue
        if any(exit_read[i] for i in idxs):
            raise Reject("result in the resident register")
        lo, hi = min(idxs), max(idxs)
        for i in idxs:
            if nodes[i].flow == "call":
                s, e = _call_group(nodes, i)
                lo, hi = min(lo, s), max(hi, e)
        intervals.append([lo, hi])
    # a call inside an interval extends it to its group
    changed = True
    while changed:
        changed = False
        for iv in intervals:
            for i in range(iv[0], iv[1] + 1):
                if nodes[i].kind == "ins" and nodes[i].flow == "call" and (nodes[i].wr & M):
                    s, e = _call_group(nodes, i)
                    if s < iv[0] or e > iv[1]:
                        iv[0], iv[1] = min(iv[0], s), max(iv[1], e)
                        changed = True
    intervals.sort()
    merged: list[list[int]] = []
    for iv in intervals:
        # an interval that starts right after the last one joins it: one
        # push and one pop for a run such as ``ldi`` ``ldi`` ``ldi``
        if merged and iv[0] <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], iv[1])
        else:
            merged.append(list(iv))
    if _MODE["byte"] and merged and (pm & ~M):
        # A scratch value in the other byte of the pair that crosses the
        # end of an interval joins the interval: the pop at the end would
        # restore the byte and destroy the value.
        ob = pm & ~M
        for iv in merged:
            grew = True
            while grew:
                grew = False
                if not (live_out_of(succ, live, iv[1]) & ob):
                    break
                for root, idxs in webs.items():
                    a, b = min(idxs), max(idxs)
                    if (a <= iv[1] < b
                            and any((nodes[i].rd | nodes[i].wr) & ob
                                    for i in idxs)):
                        iv[0], iv[1] = min(iv[0], a), max(iv[1], b)
                        grew = True
        merged.sort()
        joined: list[list[int]] = []
        for iv in merged:
            if joined and iv[0] <= joined[-1][1] + 1:
                joined[-1][1] = max(joined[-1][1], iv[1])
            else:
                joined.append(list(iv))
        merged = joined
    inserts: list[tuple[int, int, Node, Node]] = []
    for lo, hi in merged:
        # first clobber
        c1 = None
        for i in range(lo, hi + 1):
            nd = nodes[i]
            if nd.kind == "ins" and (nd.wr & M & ~nd.vw):
                c1 = i
                break
        if c1 is None:
            continue
        for i in range(lo, hi + 1):
            nd = nodes[i]
            if nd.vw & M and nd.kind == "ins":
                raise Reject("write of the local inside a wrap")
            if nd.kind == "marker" and nd.cpm & M and not nd.vr & M:
                # a store marker: the value of the local changes
                raise Reject("store of the local inside a wrap")
            if i >= c1 and (nd.vr & M) and nd.kind == "ins":
                raise Reject("read of the local after a clobber")
            if i >= c1 and nd.kind == "marker" and (nd.vr & M):
                raise Reject("read of the local after a clobber")
        if not _region_ok(nodes, succ, lo, hi) or not _stack_ok(nodes, lo, hi):
            if _DBG:
                _dbg("wrap region", _region_ok(nodes, succ, lo, hi),
                     _stack_ok(nodes, lo, hi),
                     [x.text.strip() or x.label for x in nodes[lo:hi + 1]])
            raise Reject("wrap region")
        ob = pm & ~M
        if ob and live_out_of(succ, live, hi) & ob:
            if _DBG:
                _dbg("other byte live after", [x.text.strip() for x in
                                                 nodes[lo:hi + 3]])
            raise Reject("other byte of the pair is live")
        wrap_id[0] += 1
        tag = f"; RL{wrap_id[0]}"
        pair = pair_name
        push = make_ins("push", pair, vr=M, env=env, tag=tag)
        pop = make_ins("pop", pair, vw=M, env=env, tag=tag)
        inserts.append((lo, hi, push, pop))
    for lo, hi, push, pop in sorted(inserts, key=lambda t: -t[0]):
        nodes.insert(hi + 1, pop)
        nodes.insert(lo, push)
    return nodes


# ---------------------------------------------------------------------------
# Rules for the copies that the rewrite leaves behind
# ---------------------------------------------------------------------------

def _plain(nd: Node) -> bool:
    return nd.kind == "ins" and nd.flow == "next"


def _ld_rr(nd: Node):
    """(dst, src) of ``ld r,r'`` (upper case), else None."""
    if _plain(nd) and nd.op == "ld" and len(nd.ops) == 2:
        d, s_ = nd.ops[0].upper(), nd.ops[1].upper()
        if d in _R8 and s_ in _R8:
            return d, s_
    return None


def _no_reg_token(text: str, regs: tuple) -> bool:
    return not re.search(r"(?<![A-Za-z0-9_@$.?])(" + "|".join(regs) + r")(?![A-Za-z0-9_@$.?])",
                         text, re.IGNORECASE)


def peephole(nodes: list[Node], config: list[Var], env: Env) -> list[Node]:
    """Rules for the moves between a register local and HL or the other
    pair.  Each rule needs the register that the old code used as a
    scratch to be dead afterwards."""
    for _ in range(3):
        changed = False
        if env.peep_pairs:
            nodes, changed = drop_known_copies(nodes)
        succ = build_cfg(nodes)
        live = liveness(nodes, succ, env.exit_live)
        _PEEP["flive"] = None       # computed when a rule asks for it
        _PEEP["nodes"] = nodes
        _PEEP["succ"] = succ
        out: list[Node] = []
        i = 0
        n = len(nodes)
        while i < n:
            r = _try_rules(nodes, succ, live, config, env, i)
            if r is None and env.peep_pairs:
                r = _try_pair_rules(nodes, succ, live, env, i)
            if r is None:
                out.append(nodes[i])
                i += 1
                continue
            used, new = r
            out.extend(new)
            i += used
            changed = True
        nodes = out
        if not changed:
            break
    return nodes


_REG8 = ("A", "B", "C", "D", "E", "H", "L")
_PAIR_DST = ("BC", "DE", "HL")


def _imm_text(o: str) -> bool:
    return (not o.startswith("(") and bool(o)
            and _no_reg_token(o, ("H", "L", "HL", "BC", "DE", "SP", "IX",
                                  "IY", "A", "B", "C", "D", "E", "AF")))


def _pure_reg(nd: Node) -> bool:
    """An instruction that only changes registers and flags: no memory, no
    jump.  A write of a register local counts: when no read can see the
    byte, the write is dead."""
    if (nd.kind != "ins" or nd.flow != "next" or nd.pro or nd.fold
            or nd.cpm or nd.xr):
        return False
    op = nd.op
    ops = [o.upper().replace(" ", "") for o in nd.ops]
    if op == "ld" and len(ops) == 2:
        d, s_ = ops
        if d in _REG8:
            return s_ in _REG8 or _imm_text(nd.ops[1])
        return d in _PAIR_DST and _imm_text(nd.ops[1])
    if op in ("rlca", "rrca", "rla", "rra", "cpl", "neg", "scf", "ccf"):
        return not ops
    if op in ("and", "or", "xor", "sub", "cp") and len(ops) == 1:
        return ops[0] in _REG8 or _imm_text(nd.ops[0])
    if op in ("add", "adc", "sbc") and len(ops) == 2 and ops[0] == "A":
        return ops[1] in _REG8 or _imm_text(nd.ops[1])
    if op in ("inc", "dec") and len(ops) == 1:
        return ops[0] in _REG8
    return False


def _dollar_span(nodes: list[Node]) -> set:
    """The nodes that a ``jr cc,$+k`` jumps over or lands on: the size of
    such a node must not change."""
    keep: set = set()
    for i, nd in enumerate(nodes):
        t = nd.target if nd.kind == "ins" else None
        if not t or not t.startswith("$"):
            continue
        try:
            k = int(t[1:].replace(" ", ""), 0)
        except ValueError:
            k = None
        j = _dollar_target(nodes, i, k) if k is not None and k > 0 else None
        if j is None:                   # unknown form: keep the neighbours
            keep.update(range(max(i - 8, 0), min(i + 9, len(nodes))))
        else:
            keep.update(range(i + 1, min(j, len(nodes) - 1) + 1))
    return keep


def _dollar_landings(nodes: list[Node]) -> list:
    """For each ``jr cc,$+k`` the opcode of the node that the jump lands
    on, or "?" when no node starts k bytes after the jump."""
    res = []
    for i, nd in enumerate(nodes):
        t = nd.target if nd.kind == "ins" else None
        if not t or not t.startswith("$"):
            continue
        try:
            k = int(t[1:].replace(" ", ""), 0)
        except ValueError:
            res.append("?")
            continue
        j = _dollar_target(nodes, i, k) if k > 0 else None
        if j is None:
            res.append("?")
        elif j >= len(nodes):
            res.append("end")
        else:
            res.append(nodes[j].op or nodes[j].kind)
    return res


def drop_dead_code(nodes: list[Node], env: Env) -> list[Node]:
    """Delete the instructions that write registers and flags that nothing
    reads afterwards (the sign extension of a char that nobody uses, a copy
    of a value that is dead).  The liveness is the one of the pass:
    the exit reads the result bytes."""
    for _ in range(6):
        succ = build_cfg(nodes)
        live = liveness(nodes, succ, env.exit_live)
        flive = flags_liveness(nodes, succ)
        drop = set()
        keep = _dollar_span(nodes)
        for i, nd in enumerate(nodes):
            if i in keep or not _pure_reg(nd):
                continue
            out = live_out_of(succ, live, i)
            if nd.wr & out:
                continue
            if not nd.wr:
                continue
            eff = _effect(nd.op, ",".join(nd.ops))
            fw = 0
            for b, f in enumerate(_FLAG_LIST):
                if f in eff.writes:
                    fw |= 1 << b
            if fw & live_out_of(succ, flive, i):
                continue
            drop.add(i)
        if not drop:
            break
        if _DBG:
            _dbg("dead code", [nodes[i].text.strip() for i in sorted(drop)])
        nodes = [nd for i, nd in enumerate(nodes) if i not in drop]
    return nodes


def _window(nodes, i, k):
    """k consecutive plain-or-marker-free instruction nodes from i, or None."""
    if i + k > len(nodes):
        return None
    w = nodes[i:i + k]
    if any(x.kind != "ins" for x in w):
        return None
    return w


_PEEP: dict = {"flive": None, "nodes": None, "succ": None}


def _flags_after(nodes, succ, j) -> int:
    """The flags that are live after node j (lazily computed)."""
    if _PEEP["flive"] is None:
        _PEEP["flive"] = flags_liveness(nodes, succ)
    return live_out_of(succ, _PEEP["flive"], j)


def _try_rules(nodes, succ, live, config, env, i):
    for v in config:
        if v.size != 2:
            continue
        R = v.reg
        rhi, rlo = HI_NAME[R], LO_NAME[R]
        mask = PAIR_MASK[R]
        # ---- R0: inc rlo / jr nz,L / inc rhi / L:  ->  inc R  (the 16-bit
        # increment of a local that sits in a pair; no flag is read after)
        if _MODE["byte"] and i + 3 < len(nodes):
            a, b, c, d = nodes[i:i + 4]
            if (_plain(a) and a.op == "inc" and [o.upper() for o in a.ops] == [rlo]
                    and b.kind == "ins" and b.op == "jr" and b.flow == "branch"
                    and [o.upper() for o in b.ops][0] == "NZ"
                    and _plain(c) and c.op == "inc"
                    and [o.upper() for o in c.ops] == [rhi]
                    and d.kind == "label" and (b.target or "") == d.label
                    and not any(x.kind == "ins" and (x.target or "") == d.label
                                for k, x in enumerate(nodes) if k != i + 1)
                    and not _flags_after(nodes, succ, i + 3)):
                return 4, [make_ins("inc", R, vr=mask, vw=mask, env=env)]
        # ---- R3: inc / dec of the local through HL (k of them with
        # peep_pairs: ld H,B / ld L,C / inc HL x k / ld B,H / ld C,L)
        w = _window(nodes, i, 5)
        if w:
            p0, p1 = _ld_rr(w[0]), _ld_rr(w[1])
            if p0 and p1 and {p0, p1} == {("H", rhi), ("L", rlo)}:
                kmax = 4 if env.peep_pairs else 1
                k = 0
                while (k < kmax and i + 2 + k < len(nodes)
                       and _plain(nodes[i + 2 + k])
                       and nodes[i + 2 + k].op in ("inc", "dec")
                       and [o.upper() for o in nodes[i + 2 + k].ops] == ["HL"]):
                    k += 1
                if k and i + 4 + k <= len(nodes):
                    q3, q4 = _ld_rr(nodes[i + 2 + k]), _ld_rr(nodes[i + 3 + k])
                    if (q3 and q4 and {q3, q4} == {(rhi, "H"), (rlo, "L")}
                            and not (live_out_of(succ, live, i + 3 + k) & (H | L))):
                        return 4 + k, [make_ins(nodes[i + 2 + j].op, R,
                                                vr=mask, vw=mask, env=env)
                                       for j in range(k)]
        # ---- R1, R2: the local as the operand of an add or a subtract
        w = _window(nodes, i, 4)
        if w:
            c0, c1, c2, c3 = w
            p0, p1 = _ld_rr(c0), _ld_rr(c1)
            # ld H,Rh / ld L,Rl / ld rr,X / add HL,rr
            if (p0 and p1 and {p0, p1} == {("H", rhi), ("L", rlo)}
                    and _plain(c2) and c2.op == "ld" and len(c2.ops) == 2
                    and c2.ops[0].upper() in ("BC", "DE")
                    and c2.ops[0].upper() != R
                    and _plain(c3) and c3.op in ("add", "adc")
                    and [o.upper() for o in c3.ops] == ["HL", c2.ops[0].upper()]):
                rr = c2.ops[0].upper()
                if (_no_reg_token(c2.ops[1], ("H", "L", "HL", rr, "DE", "BC", "SP", "IX"))
                        and not (live_out_of(succ, live, i + 3) & PAIR_MASK[rr])):
                    return 4, [make_ins("ld", "HL", c2.ops[1], env=env),
                               make_ins(c3.op, "HL", R, vr=mask, env=env)]
            # ld rr,X / ld H,Rh / ld L,Rl / add HL,rr
            q0, q1 = _ld_rr(c1), _ld_rr(c2)
            if (q0 and q1 and {q0, q1} == {("H", rhi), ("L", rlo)}
                    and _plain(c0) and c0.op == "ld" and len(c0.ops) == 2
                    and c0.ops[0].upper() in ("BC", "DE")
                    and c0.ops[0].upper() != R
                    and _plain(c3) and c3.op in ("add", "adc")
                    and [o.upper() for o in c3.ops] == ["HL", c0.ops[0].upper()]):
                rr = c0.ops[0].upper()
                if (_no_reg_token(c0.ops[1], ("H", "L", "HL", rr, "DE", "BC", "SP", "IX"))
                        and not (live_out_of(succ, live, i + 3) & PAIR_MASK[rr])):
                    return 4, [make_ins("ld", "HL", c0.ops[1], env=env),
                               make_ins(c3.op, "HL", R, vr=mask, env=env)]
        # ---- R2: ld rr_hi,Rh / ld rr_lo,Rl / add|adc|sbc HL,rr
        w = _window(nodes, i, 3)
        if w:
            c0, c1, c2 = w
            p0, p1 = _ld_rr(c0), _ld_rr(c1)
            if p0 and p1:
                for rr in ("BC", "DE"):
                    if rr == R:
                        continue
                    if ({p0, p1} == {(HI_NAME[rr], rhi), (LO_NAME[rr], rlo)}
                            and _plain(c2) and c2.op in ("add", "adc", "sbc")
                            and [o.upper() for o in c2.ops] == ["HL", rr]
                            and not (live_out_of(succ, live, i + 2) & PAIR_MASK[rr])):
                        return 3, [make_ins(c2.op, "HL", R, vr=mask, env=env)]
    return None


_PAIRS3 = {"BC": ("B", "C"), "DE": ("D", "E"), "HL": ("H", "L")}
_PAIR3_MASK = {"BC": B | C, "DE": D | E, "HL": H | L}


def _pair_copy(nodes, i):
    """(dst, src) pair names when nodes i and i+1 copy one pair to another
    through two ``ld r,r'`` (in either order), else None."""
    if i + 1 >= len(nodes):
        return None
    if nodes[i].pro or nodes[i + 1].pro:
        return None     # prologue moves stand before the frame code
    a, b = _ld_rr(nodes[i]), _ld_rr(nodes[i + 1])
    if not a or not b:
        return None
    for dst, (dh, dl) in _PAIRS3.items():
        for src, (sh, sl) in _PAIRS3.items():
            if dst != src and {a, b} == {(dh, sh), (dl, sl)}:
                return dst, src
    return None


def drop_known_copies(nodes: list[Node]):
    """Delete ``ld H,B / ld L,C`` when HL already equals BC (an earlier copy
    in the same straight-line run, and none of the six bytes written
    since).  Returns (nodes, changed).  No liveness is needed: the copy
    changes no register."""
    eq: list[tuple[str, str]] = []
    out: list[Node] = []
    i = 0
    changed = False
    n = len(nodes)
    while i < n:
        nd = nodes[i]
        if nd.kind == "marker":
            out.append(nd)
            i += 1
            continue
        if nd.kind != "ins" or nd.flow != "next" or nd.pro:
            eq = []
            out.append(nd)
            i += 1
            continue
        pc = _pair_copy(nodes, i)
        if pc:
            dst, src = pc
            if any({dst, src} == {a, b} for a, b in eq):
                i += 2
                changed = True
                continue
            # the copy writes dst: forget what held dst, then record it
            m = _PAIR3_MASK[dst]
            eq = [(a, b) for a, b in eq if not (_PAIR3_MASK[a] | _PAIR3_MASK[b]) & m]
            eq.append((dst, src))
            out.extend(nodes[i:i + 2])
            i += 2
            continue
        w = nd.wr
        if _is_swap(nd):
            w |= D | E | H | L
        if w:
            eq = [(a, b) for a, b in eq if not (_PAIR3_MASK[a] | _PAIR3_MASK[b]) & w]
        out.append(nd)
        i += 1
    return out, changed


def _flags_dead(nodes, j: int, calls_kill: bool = False) -> bool:
    """True when no instruction after node j reads a flag before every flag
    is written again.  A branch, a call, a return or a label stops the
    scan with False.  With ``calls_kill`` a call ends the scan with True:
    the code of this compiler never reads a flag after a call."""
    pending = set(_FLAGS)
    for k in range(j + 1, min(len(nodes), j + 16)):
        nd = nodes[k]
        if nd.kind == "marker":
            continue
        if calls_kill and nd.kind == "ins" and nd.flow == "call":
            return True
        if nd.kind != "ins" or nd.flow != "next":
            return False
        eff = _effect(nd.op, ",".join(nd.ops))
        if eff.reads & pending:
            return False
        pending -= eff.writes
        if not pending:
            return True
    return False


_FLAGS = frozenset(("fc", "fz", "fs", "fp", "fh", "fn"))


def _try_pair_add(nodes, i, env):
    """Rule (e) of _try_pair_rules: ``push R / ld R,K / add HL,R / pop R``
    where HL holds a copy of R from an earlier ``ld H,Rh / ld L,Rl`` with
    nothing that writes HL or R in between.  K has no register."""
    R = nodes[i].ops[0].upper()
    if R not in PAIR_MASK or i + 3 >= len(nodes):
        return None
    n0, n1, n2, n3 = nodes[i:i + 4]
    if not all(_plain(x) and not x.pro for x in (n0, n1, n2, n3)):
        return None
    if not (n1.op == "ld" and len(n1.ops) == 2 and n1.ops[0].upper() == R
            and n2.op == "add" and [o.upper() for o in n2.ops] == ["HL", R]
            and n3.op == "pop" and [o.upper() for o in n3.ops] == [R]):
        return None
    k = n1.ops[1]
    if not _no_reg_token(k, ("H", "L", "HL", "BC", "DE", "SP", "IX", "IY",
                             "A", "B", "C", "D", "E", "AF")) or k.startswith("("):
        return None
    pm = PAIR_MASK[R] | H | L
    j = i - 1
    steps = 0
    while j >= 1 and steps < 14:
        nj = nodes[j]
        if nj.kind == "marker":
            j -= 1
            continue
        if nj.kind != "ins" or nj.pro or nj.fold:
            return None
        steps += 1
        if _pair_copy(nodes, j - 1) == ("HL", R) and not (
                nodes[j - 1].kind != "ins" or nodes[j].kind != "ins"):
            break
        if nj.flow not in ("next", "branch") or nj.wr & pm:
            return None
        if _is_swap(nj) or nj.op in ("push", "pop") or _is_sp_use(nj):
            return None
        j -= 1
    else:
        return None
    return 4, [make_ins("ld", "HL", k, env=env),
               make_ins("add", "HL", R, vr=n2.vr | PAIR_MASK[R], env=env)]


_ALU1 = ("sub", "cp", "and", "or", "xor")
_ALU2 = ("add", "adc", "sbc")


def _sub_hl_byte(nd, hi, lo, vmask, env):
    """``nd`` with its 8-bit reads of H and L replaced by ``hi`` and
    ``lo``.  None when it reads H or L in any other way; ``nd`` itself
    when it does not read them."""
    if not nd.rd & (H | L):
        return nd
    ops = [o.upper() for o in nd.ops]

    def sub(o):
        return hi if o == "H" else lo if o == "L" else None

    new = None
    if nd.op == "ld" and len(ops) == 2 and ops[0] == "A" and ops[1] in ("H", "L"):
        new = ["A", sub(ops[1])]
    elif nd.op in _ALU1 and len(ops) == 1 and ops[0] in ("H", "L"):
        new = [sub(ops[0])]
    elif nd.op in _ALU2 and len(ops) == 2 and ops[0] == "A" and ops[1] in ("H", "L"):
        new = ["A", sub(ops[1])]
    if new is None:
        return None
    src = new[-1]
    return make_ins(nd.op, *new, vr=vmask & BYTE_BIT[src.lower()], env=env)


def _try_pair_direct(nodes, succ, live, i, R, env):
    """Rule (f) of _try_pair_rules."""
    hi, lo = _PAIRS3[R]
    vmask = nodes[i].vr | nodes[i + 1].vr
    out: list = []
    j = i + 2
    while j < len(nodes) and j < i + 12:
        nj = nodes[j]
        if not _plain(nj) or nj.pro:
            return None
        if nj.wr & (H | L | PAIR_MASK[R]):
            return None
        sj = _sub_hl_byte(nj, hi, lo, vmask, env)
        if sj is None:
            return None
        out.append(sj)
        if not (live_out_of(succ, live, j) & (H | L)):
            return j - i + 1, out
        j += 1
    return None


def _hl_equals(nodes, i, R):
    """HL holds a copy of the pair R at node i: an ``ld H,Rh / ld L,Rl``
    before it with no write of HL or R between and no label."""
    pm = PAIR_MASK[R] | H | L
    j = i - 1
    steps = 0
    while j >= 1 and steps < 14:
        nj = nodes[j]
        if nj.kind == "marker":
            j -= 1
            continue
        if nj.kind != "ins" or nj.pro or nj.fold:
            return False
        steps += 1
        if (_pair_copy(nodes, j - 1) == ("HL", R)
                and nodes[j - 1].kind == "ins"):
            return True
        if nj.flow not in ("next", "branch") or nj.wr & pm:
            return False
        if _is_swap(nj) or nj.op in ("push", "pop") or _is_sp_use(nj):
            return False
        j -= 1
    return False


def _try_pair_add2(nodes, succ, live, i, env):
    """Rule (e2) of _try_pair_rules: ``ld rr,K / add HL,rr`` where HL holds
    a copy of the other pair R and rr is dead afterwards: ``ld HL,K / add
    HL,R``.  K has no register."""
    n0, n1 = nodes[i], nodes[i + 1]
    rr = n0.ops[0].upper()
    if not (_plain(n0) and _plain(n1) and not n0.pro and not n1.pro
            and n1.op == "add" and [o.upper() for o in n1.ops] == ["HL", rr]):
        return None
    k = n0.ops[1]
    if not _no_reg_token(k, ("H", "L", "HL", "BC", "DE", "SP", "IX", "IY",
                             "A", "B", "C", "D", "E", "AF")) or k.startswith("("):
        return None
    R = "DE" if rr == "BC" else "BC"
    if live_out_of(succ, live, i + 1) & PAIR_MASK[rr]:
        return None
    if not _hl_equals(nodes, i, R):
        return None
    return 2, [make_ins("ld", "HL", k, env=env),
               make_ins("add", "HL", R, vr=PAIR_MASK[R], env=env)]


def _try_pair_rules(nodes, succ, live, env, i):
    """Rules that need no register local (docs/peephole_pairs.md)."""
    nd0 = nodes[i]
    if nd0.kind != "ins" or nd0.pro:
        return None
    # ---- (g) ld HL,K / ld Rh,H / ld Rl,L  ->  ld R,K   (HL dead afterwards)
    if (_MODE["byte"] and nd0.op == "ld" and len(nd0.ops) == 2
            and nd0.ops[0].upper() == "HL" and i + 2 < len(nodes)
            and _plain(nd0) and _imm_ok(nd0.ops[1])):
        pc2 = _pair_copy(nodes, i + 1)
        if (pc2 and pc2[0] in ("BC", "DE") and pc2[1] == "HL"
                and _plain(nodes[i + 1]) and _plain(nodes[i + 2])
                and not (live_out_of(succ, live, i + 2) & (H | L))):
            vw = nodes[i + 1].vw | nodes[i + 2].vw
            return 3, [make_ins("ld", pc2[0], nd0.ops[1], vw=vw, env=env)]
    # ---- (a) ld H,B / ld L,C / ld A,(HL)  ->  ld A,(BC)   (HL dead)
    #          ld H,B / ld L,C / ld (HL),A  ->  ld (BC),A   (HL dead)
    pc = _pair_copy(nodes, i)
    if pc and pc[0] == "HL" and pc[1] in ("BC", "DE") and i + 2 < len(nodes):
        c2 = nodes[i + 2]
        src = pc[1]
        if (_plain(c2) and not c2.pro and c2.op == "ld" and len(c2.ops) == 2
                and not (live_out_of(succ, live, i + 2) & (H | L))):
            d, s_ = c2.ops[0].upper(), c2.ops[1].upper()
            if d == "A" and s_ == "(HL)":
                mk = nodes[i].vr | nodes[i + 1].vr
                return 3, [make_ins("ld", "A", f"({src})", vr=mk, env=env)]
            if d == "(HL)" and s_ == "A":
                mk = nodes[i].vr | nodes[i + 1].vr
                return 3, [make_ins("ld", f"({src})", "A", vr=mk, env=env)]
    # ---- (e) ld H,R / ld L,R / ... / push R / ld R,K / add HL,R / pop R
    #          ->  ld HL,K / add HL,R      (HL = R still; docs/pair_compare.md)
    if env.pair_cmp and nd0.op == "push" and len(nd0.ops) == 1:
        r_ = _try_pair_add(nodes, i, env)
        if r_ is not None:
            return r_
    # ---- (e2) ld rr,K / add HL,rr  ->  ld HL,K / add HL,R   (rr dead, HL = R)
    if (env.pair_cmp and nd0.op == "ld" and len(nd0.ops) == 2
            and nd0.ops[0].upper() in ("BC", "DE") and i + 1 < len(nodes)):
        r_ = _try_pair_add2(nodes, succ, live, i, env)
        if r_ is not None:
            return r_
    # ---- (f) ld H,R / ld L,R / <ops that read H and L as bytes> with HL
    #          dead afterwards: read R directly (docs/pair_compare.md)
    if env.pair_cmp and pc and pc[0] == "HL" and pc[1] in ("BC", "DE"):
        r_ = _try_pair_direct(nodes, succ, live, i, pc[1], env)
        if r_ is not None:
            return r_
    # ---- (c) ld A,r / g.. / ld (HL),A -> g.. / ld (HL),r   (A dead)
    r = _ld_rr(nd0)
    if r and r[0] == "A" and r[1] != "A" and _plain(nd0):
        for k in range(0, 4):
            j = i + 1 + k
            if j >= len(nodes):
                break
            nj = nodes[j]
            if not _plain(nj) or nj.pro:
                break
            if (nj.op == "ld" and len(nj.ops) == 2 and nj.ops[1].upper() == "A"
                    and re.fullmatch(r"\((HL|(IX|IY)[+-][^)]*)\)", nj.ops[0].upper())
                    and not (live_out_of(succ, live, j) & A)):
                mid = nodes[i + 1:j]
                regs = BYTE_BIT[r[1].lower()]
                if any(m.wr & (A | regs) or m.rd & A
                       or m.op in ("ldir", "lddr", "ldi", "ldd") for m in mid):
                    break
                st = make_ins("ld", nj.ops[0], r[1], vr=nd0.vr, vw=nj.vw,
                              env=env)
                return k + 2, mid + [st]
            if nj.wr & A or nj.rd & A or nj.op in ("ldir", "lddr", "ldi", "ldd"):
                break
    # ---- (d) ld H,D / ld L,E / add HL,HL xk / ld D,H / ld E,L -> sla E / rl D
    if pc and pc[0] == "HL" and pc[1] in ("BC", "DE"):
        k = 0
        while (i + 2 + k < len(nodes) and _plain(nodes[i + 2 + k])
               and not nodes[i + 2 + k].pro
               and nodes[i + 2 + k].op == "add"
               and [o.upper() for o in nodes[i + 2 + k].ops] == ["HL", "HL"]):
            k += 1
        e = i + 2 + k
        if k and _pair_copy(nodes, e) == (pc[1], "HL"):
            if (not (live_out_of(succ, live, e + 1) & (H | L))
                    and _flags_dead(nodes, e + 1)):
                hi, lo = _PAIRS3[pc[1]]
                mk = _PAIR3_MASK[pc[1]]
                vm = nodes[i].vr | nodes[i + 1].vr
                vw = nodes[e].vw | nodes[e + 1].vw
                new = []
                for _ in range(k):
                    new.append(make_ins("sla", lo, vr=vm & (C | E), vw=vw & (C | E), env=env))
                    new.append(make_ins("rl", hi, vr=vm & (B | D), vw=vw & (B | D), env=env))
                return 4 + k, new
    return None


# ---------------------------------------------------------------------------
# Scratch-free forms (docs/byte_regs.md)
# ---------------------------------------------------------------------------

_SF_X = re.compile(r"^(?:[BCDEA]|\(IX[+-]\d+\))$", re.IGNORECASE)


def _imm_ok(text: str) -> bool:
    """An address expression without a register or a memory operand."""
    return (not text.startswith("(")
            and _no_reg_token(text, ("H", "L", "HL", "BC", "DE", "SP", "IX",
                                     "IY", "A", "B", "C", "D", "E", "AF")))


def scratch_liveness(nodes, succ, exit_live: int):
    """Like ``liveness``, for the scratch values only: a read as a register
    local does not make a byte live, and every write ends the value."""
    n = len(nodes)
    live_in = [0] * (n + 1)
    live_in[n] = exit_live
    gen = [(nd.rd & ~nd.vr) | nd.xr for nd in nodes]
    kill = [nd.wr | nd.cpm for nd in nodes]
    changed = True
    while changed:
        changed = False
        for i in range(n - 1, -1, -1):
            out = 0
            for s_ in succ[i]:
                out |= live_in[s_]
            new = (out & ~kill[i]) | gen[i]
            if new != live_in[i]:
                live_in[i] = new
                changed = True
    return live_in


def flags_liveness(nodes, succ) -> list[int]:
    """Bit masks (one bit per flag, in the order of _FLAG_LIST) of the flags
    that are live at the entry of each node.  A call ends every flag: the
    code of this compiler reads no flag after a call."""
    n = len(nodes)
    gen = [0] * n
    kill = [0] * n
    full = (1 << len(_FLAG_LIST)) - 1
    for i, nd in enumerate(nodes):
        if nd.kind != "ins":
            continue
        if nd.flow == "call":
            kill[i] = full
            continue
        eff = _effect(nd.op, ",".join(nd.ops))
        for b, f in enumerate(_FLAG_LIST):
            if f in eff.reads:
                gen[i] |= 1 << b
            if f in eff.writes:
                kill[i] |= 1 << b
    live_in = [0] * (n + 1)
    changed = True
    while changed:
        changed = False
        for i in range(n - 1, -1, -1):
            out = 0
            for s_ in succ[i]:
                out |= live_in[s_]
            new = (out & ~kill[i]) | gen[i]
            if new != live_in[i]:
                live_in[i] = new
                changed = True
    return live_in


_FLAG_LIST = ("fc", "fz", "fs", "fp", "fh", "fn")


def _sf_rule(nodes, succ, live, slive, flive, resident, env, i, phase):
    """``ld L,x / ld H,0 / ld rr,SYM / add HL,rr`` becomes the same address
    in HL through A only (no use of BC or DE), and ``ld rr,SYM / add HL,rr``
    likewise.  rr is a pair that holds a resident local; A is dead after."""
    n0 = nodes[i]
    if not _plain(n0) or n0.pro or n0.fold:
        return None

    def pair_op(a, b):
        """rr when a is ``ld rr,SYM`` and b is ``add HL,rr``."""
        if not (_plain(a) and _plain(b) and not a.pro and not b.pro
                and a.op == "ld" and len(a.ops) == 2
                and a.ops[0].upper() in ("BC", "DE")
                and b.op == "add"
                and [o.upper() for o in b.ops] == ["HL", a.ops[0].upper()]):
            return None
        rr = a.ops[0].upper()
        if not (PAIR_MASK[rr] & resident) or not _imm_ok(a.ops[1]):
            return None
        return rr

    # S1
    if phase == 1 and i + 3 < len(nodes) and n0.op == "ld" \
            and len(n0.ops) == 2 \
            and n0.ops[0].upper() == "L" and _SF_X.match(n0.ops[1]):
        n1 = nodes[i + 1]
        if (_plain(n1) and not n1.pro and n1.op == "ld"
                and [o.upper() for o in n1.ops] == ["H", "0"]):
            rr = pair_op(nodes[i + 2], nodes[i + 3])
            if rr is not None:
                x = n0.ops[1]
                sym = nodes[i + 2].ops[1]
                last = i + 3
                if _DBG:
                    _dbg("sf S1", nodes[i].text.strip(), sym,
                         "A", bool(live_out_of(succ, live, last) & A),
                         "rr", bool(live_out_of(succ, slive, last)
                                    & PAIR_MASK[rr]),
                         "flags", live_out_of(succ, flive, last))
                if (not (live_out_of(succ, live, last) & A)
                        and not (live_out_of(succ, slive, last)
                                 & PAIR_MASK[rr])
                        and not live_out_of(succ, flive, last)):
                    new = []
                    if x.upper() != "A":
                        new.append(make_ins("ld", "A", x, vr=n0.vr, env=env))
                    new += [make_ins("add", "A", f"LOW ({sym})", env=env),
                            make_ins("ld", "L", "A", env=env),
                            make_ins("ld", "A", f"HIGH ({sym})", env=env),
                            make_ins("adc", "A", "0", env=env),
                            make_ins("ld", "H", "A", env=env)]
                    return 4, new
    # S3: the signed compare of HL with a constant.  The flipped high
    # byte waits in a scratch register r; H is free after the compare, so
    # it takes the place of r.
    if (phase == 2 and i + 6 < len(nodes) and n0.op == "ld"
            and [o.upper() for o in n0.ops] == ["A", "H"]):
        w = nodes[i + 1:i + 7]
        if all(_plain(x) and not x.pro and not x.fold for x in w):
            n1, n2, n3, n4, n5, n6 = w
            r = n2.ops[0].upper() if n2.op == "ld" and len(n2.ops) == 2 else ""
            if (n1.op == "xor" and [o.upper() for o in n1.ops] == ["128"]
                    and r in ("B", "C", "D", "E")
                    and n2.ops[1].upper() == "A"
                    and BYTE_BIT[r.lower()] & resident
                    and n3.op == "ld" and [o.upper() for o in n3.ops] == ["A", "L"]
                    and n4.op == "sub" and len(n4.ops) == 1
                    and _imm_ok(n4.ops[0])
                    and n5.op == "ld" and [o.upper() for o in n5.ops] == ["A", r]
                    and n6.op == "sbc" and len(n6.ops) == 2
                    and n6.ops[0].upper() == "A" and _imm_ok(n6.ops[1])):
                last = i + 6
                if not (live_out_of(succ, slive, last) & BYTE_BIT[r.lower()]):
                    body = [n0, n1, make_ins("ld", "H", "A", env=env), n3, n4,
                            make_ins("ld", "A", "H", env=env), n6]
                    if not (live_out_of(succ, live, last) & H):
                        return 7, body
                    # H holds a copy of a register: put the copy back
                    for k in (1, 2):
                        c = nodes[i - k] if i - k >= 0 else None
                        if (c is not None and _plain(c) and not c.pro
                                and c.op == "ld" and len(c.ops) == 2
                                and c.ops[0].upper() == "H"
                                and c.ops[1].upper() in ("B", "C", "D", "E")
                                and c.ops[1].upper() != r
                                and (k == 1 or (_plain(nodes[i - 1])
                                                and nodes[i - 1].wr == L))):
                            return 7, body + [make_ins(
                                "ld", "H", c.ops[1].upper(), vr=c.vr, env=env)]
    # S3a: the same, behind the copy ``ld H,X / ld L,Y`` when HL is dead
    # after the compare: the compare reads X and Y directly.
    if (phase == 2 and i + 8 < len(nodes) and n0.op == "ld"
            and len(n0.ops) == 2 and n0.ops[0].upper() == "H"
            and n0.ops[1].upper() in ("B", "C", "D", "E")):
        n1 = nodes[i + 1]
        w = nodes[i + 2:i + 9]
        if (_plain(n1) and not n1.pro and n1.op == "ld"
                and len(n1.ops) == 2 and n1.ops[0].upper() == "L"
                and n1.ops[1].upper() in ("B", "C", "D", "E")
                and all(_plain(x) and not x.pro and not x.fold for x in w)):
            m0, m1, m2, m3, m4, m5, m6 = w
            r = m2.ops[0].upper() if m2.op == "ld" and len(m2.ops) == 2 else ""
            if (m0.op == "ld" and [o.upper() for o in m0.ops] == ["A", "H"]
                    and m1.op == "xor" and [o.upper() for o in m1.ops] == ["128"]
                    and r in ("B", "C", "D", "E")
                    and m2.ops[1].upper() == "A"
                    and BYTE_BIT[r.lower()] & resident
                    and m3.op == "ld" and [o.upper() for o in m3.ops] == ["A", "L"]
                    and m4.op == "sub" and len(m4.ops) == 1
                    and _imm_ok(m4.ops[0])
                    and m5.op == "ld" and [o.upper() for o in m5.ops] == ["A", r]
                    and m6.op == "sbc" and len(m6.ops) == 2
                    and m6.ops[0].upper() == "A" and _imm_ok(m6.ops[1])):
                last = i + 8
                if (not (live_out_of(succ, live, last) & (H | L))
                        and not (live_out_of(succ, slive, last)
                                 & BYTE_BIT[r.lower()])):
                    return 9, [
                        make_ins("ld", "A", n0.ops[1].upper(), vr=n0.vr,
                                 env=env),
                        m1, make_ins("ld", "H", "A", env=env),
                        make_ins("ld", "A", n1.ops[1].upper(), vr=n1.vr,
                                 env=env),
                        m4, make_ins("ld", "A", "H", env=env), m6]
    # S4: ld rr,(mem) / add HL,rr with a memory word that the sum reads
    if (phase == 1 and i + 1 < len(nodes) and n0.op == "ld"
            and len(n0.ops) == 2
            and n0.ops[0].upper() in ("BC", "DE")):
        n1 = nodes[i + 1]
        rr = n0.ops[0].upper()
        m = re.match(r"^\((\?\?AUTO\+\d+|[A-Za-z_@$.?][A-Za-z0-9_@$.?]*"
                     r"(?:\+\d+)?)\)$", n0.ops[1])
        if (m and _plain(n1) and not n1.pro and n1.op == "add"
                and [o.upper() for o in n1.ops] == ["HL", rr]
                and PAIR_MASK[rr] & resident):
            last = i + 1
            if (not (live_out_of(succ, live, last) & A)
                    and not (live_out_of(succ, slive, last) & PAIR_MASK[rr])
                    and not live_out_of(succ, flive, last)):
                base = m.group(1)
                return 2, [make_ins("ld", "A", f"({base})", env=env),
                           make_ins("add", "A", "L", env=env),
                           make_ins("ld", "L", "A", env=env),
                           make_ins("ld", "A", f"({base}+1)", env=env),
                           make_ins("adc", "A", "H", env=env),
                           make_ins("ld", "H", "A", env=env)]
    # S5: ld R,K / add HL,R where R is a resident pair and HL holds a copy
    # of R: the sum is HL = K + R, and R need not change.
    if (phase == 1 and i + 1 < len(nodes) and n0.op == "ld"
            and len(n0.ops) == 2 and n0.ops[0].upper() in ("BC", "DE")
            and (PAIR_MASK[n0.ops[0].upper()] & resident)
            == PAIR_MASK[n0.ops[0].upper()]):
        R = n0.ops[0].upper()
        n1 = nodes[i + 1]
        if (_plain(n1) and not n1.pro and n1.op == "add"
                and [o.upper() for o in n1.ops] == ["HL", R]
                and _imm_ok(n0.ops[1]) and _hl_equals(nodes, i, R)
                and not (live_out_of(succ, slive, i + 1) & PAIR_MASK[R])):
            return 2, [make_ins("ld", "HL", n0.ops[1], env=env),
                       make_ins("add", "HL", R, vr=PAIR_MASK[R], env=env)]
    # S2
    if phase == 1 and i + 1 < len(nodes) and n0.op == "ld":
        rr = pair_op(n0, nodes[i + 1])
        if rr is not None:
            sym = n0.ops[1]
            last = i + 1
            if (not (live_out_of(succ, live, last) & A)
                    and not (live_out_of(succ, slive, last) & PAIR_MASK[rr])
                    and not live_out_of(succ, flive, last)):
                return 2, [make_ins("ld", "A", "L", env=env),
                           make_ins("add", "A", f"LOW ({sym})", env=env),
                           make_ins("ld", "L", "A", env=env),
                           make_ins("ld", "A", "H", env=env),
                           make_ins("adc", "A", f"HIGH ({sym})", env=env),
                           make_ins("ld", "H", "A", env=env)]
    return None


def scratch_free(nodes: list[Node], config: list[Var], env: Env):
    """Rewrite the address sums that use BC or DE as a scratch pair where
    a resident local sits, so that they need no wrap.  Phase 1 changes the
    sums; phase 2 changes the signed compares, which need to know which
    copies of a local the sums left dead.  Returns (nodes, changed)."""
    resident = 0
    for v in config:
        resident |= v.mask()
    changed_any = False
    for phase in (1, 2):
        succ = build_cfg(nodes)
        live = liveness(nodes, succ, env.exit_live)
        slive = scratch_liveness(nodes, succ, env.exit_live)
        flive = flags_liveness(nodes, succ)
        out: list[Node] = []
        i = 0
        n = len(nodes)
        while i < n:
            r = _sf_rule(nodes, succ, live, slive, flive, resident, env, i,
                         phase)
            if r is None:
                out.append(nodes[i])
                i += 1
            else:
                used, new = r
                out.extend(new)
                i += used
                changed_any = True
        nodes = out
    return nodes, changed_any


# ---------------------------------------------------------------------------
# The checker
# ---------------------------------------------------------------------------

def check(nodes: list[Node], resident: int, exit_live: int = 0) -> bool:
    """True when, for the bytes in ``resident``, every read as a local
    sees only writes as a local, and every other read sees only other
    writes.  The value at the entry counts as both."""
    succ = build_cfg(nodes)
    reach = Reach(nodes, succ)
    n = len(nodes)
    for bit in (B, C, D, E):
        if bit & resident & exit_live:
            for k in reach.defs_at(n, bit):
                di = reach.defs[k][0]
                if di >= 0 and (nodes[di].vw & bit):
                    return False      # the result is the local
    for i, nd in enumerate(nodes):
        if nd.kind not in ("ins", "marker"):
            continue
        for bit in (B, C, D, E):
            if not bit & resident:
                continue
            if nd.vr & bit:
                for k in reach.defs_at(i, bit):
                    di = reach.defs[k][0]
                    if di < 0:
                        continue
                    d = nodes[di]
                    if (d.wr & bit) and not (d.vw & bit):
                        return False
            frd = ((nd.rd & ~nd.vr) | nd.xr) & bit
            if frd:
                for k in reach.defs_at(i, bit):
                    di = reach.defs[k][0]
                    if di < 0:
                        continue
                    d = nodes[di]
                    if (d.vw & bit) and not (d.wr & bit & ~d.vw):
                        return False
                    if (d.vw & bit) and not (d.cpm & bit):
                        return False
    return True


# ---------------------------------------------------------------------------
# Cost
# ---------------------------------------------------------------------------

def _is8(o: str) -> bool:
    return o.upper() in _R8


def _tstates(nd: Node) -> int:
    if nd.fold:
        return _tstates(nd.fold[0]) + _tstates(nd.fold[1])
    op = nd.op
    ops = [o.upper().replace(" ", "") for o in nd.ops]
    n = len(ops)

    def mem(o):
        return o.startswith("(") and o.endswith(")")

    def ixm(o):
        return o.startswith("(IX") or o.startswith("(IY")

    if op == "ld" and n == 2 and "IY" in ops:
        d, s = ops
        if d == "IY":
            return 20 if mem(s) else 14
        return 10 if d == "SP" else 20
    if op in ("inc", "dec") and ops == ["IY"]:
        return 10
    if op == "ld" and n == 2:
        d, s = ops
        if d in ("A", "B", "C", "D", "E", "H", "L") and s in ("A", "B", "C", "D", "E", "H", "L"):
            return 4
        if d in ("BC", "DE", "HL") and not mem(s) and s not in ("BC", "DE", "HL"):
            return 10
        if d == "SP" and s == "HL":
            return 6
        if ixm(d) or ixm(s):
            return 19
        if d in ("(HL)", "(BC)", "(DE)") or s in ("(HL)", "(BC)", "(DE)"):
            return 10 if (s not in ("A", "B", "C", "D", "E", "H", "L", "(HL)", "(BC)", "(DE)") and d == "(HL)") else 7
        if d == "HL" and mem(s):
            return 16
        if s == "HL" and mem(d):
            return 16
        if d in ("BC", "DE", "SP") and mem(s):
            return 20
        if s in ("BC", "DE", "SP") and mem(d):
            return 20
        if d == "A" and mem(s):
            return 13
        if s == "A" and mem(d):
            return 13
        if d in ("A", "B", "C", "D", "E", "H", "L"):
            return 7
        return 10
    if op == "push":
        return 15 if ops[0] in ("IX", "IY") else 11
    if op == "pop":
        return 14 if ops[0] in ("IX", "IY") else 10
    if op in ("inc", "dec"):
        o = ops[0]
        if o in ("BC", "DE", "HL", "SP"):
            return 6
        if ixm(o):
            return 23
        if o == "(HL)":
            return 11
        return 4
    if op in ("add", "adc", "sbc") and n == 2 and ops[0] in ("HL", "IX", "IY"):
        return 11 if (op == "add" and ops[0] == "HL") else 15
    if op in _ALU:
        s = ops[-1]
        if ixm(s):
            return 19
        if s == "(HL)":
            return 7
        if s in ("A", "B", "C", "D", "E", "H", "L"):
            return 4
        return 7
    if op in ("jp",):
        return 10
    if op in ("jr",):
        return 10 if n == 1 else 9
    if op == "djnz":
        return 10
    if op == "call":
        return 17
    if op == "ret":
        return 10 if n == 0 else 8
    if op == "ex":
        return 4 if ops == ["DE", "HL"] else 19
    if op in ("bit",):
        return 20 if ixm(ops[-1]) else (12 if ops[-1] == "(HL)" else 8)
    if op in ("set", "res") or op in _SHIFT:
        return 23 if ixm(ops[-1]) else (15 if ops[-1] == "(HL)" else 8)
    if op in ("rlca", "rrca", "rla", "rra", "cpl", "ccf", "scf", "daa", "nop", "di", "ei"):
        return 4
    if op in ("neg",):
        return 8
    if op in ("ldir", "lddr"):
        return 21
    if op in ("ldi", "ldd"):
        return 16
    if op == "rst":
        return 11
    return 8


def loop_weights(nodes, succ) -> list[float]:
    n = len(nodes)
    diff = [0] * (n + 2)
    for i in range(n):
        for t in succ[i]:
            if t <= i and t < n:
                diff[t] += 1
                diff[i + 1] -= 1
    out = []
    d = 0
    for i in range(n):
        d += diff[i]
        out.append(LOOP_BASE ** min(d, 3))
    if COLD_W != 1.0 and _MODE["byte"]:
        # A forward branch around code that ends in a return jumps over an
        # early exit (``if (row == n) { ...; return; }``).  The static
        # guess: the exit is the rare path, so its loops do not count
        # as hot as the loops of the main path.
        for i, nd in enumerate(nodes):
            if nd.kind != "ins" or nd.flow != "branch" or not succ[i]:
                continue
            t = succ[i][0]
            if not (i + 1 < t < n):
                continue
            j = t - 1
            while j > i and nodes[j].kind != "ins":
                j -= 1
            if (j > i and nodes[j].flow in ("jump", "return")
                    and not nodes[j].cond and succ[j] == [n]):
                for k in range(i + 1, t):
                    out[k] *= COLD_W
    return out


def cost(nodes, succ=None, est=None) -> tuple[float, int]:
    """(weighted T-states, bytes) of the function."""
    if succ is None:
        succ = build_cfg(nodes)
    w = loop_weights(nodes, succ)
    t = 0.0
    nb = 0
    for i, nd in enumerate(nodes):
        if nd.kind != "ins":
            continue
        c = _tstates(nd)
        if nd.flow == "call" and est is not None and nd.target:
            pass
        t += w[i] * c
        nb += nd.size
    return t, nb


def _weighted_cost(nodes, env: Env) -> float:
    _MODE["byte"] = env.byte_regs
    """Cost with the wraps priced at what they cost after ``prune`` (a wrap
    around calls that write nothing of the pair is free)."""
    succ = build_cfg(nodes)
    w = loop_weights(nodes, succ)
    t = 0.0
    nb = 0
    free = set()
    # a wrap whose interior writes nothing of the pair, with the callee
    # estimates, is removed later
    stack: dict[str, tuple[int, str]] = {}
    for i, nd in enumerate(nodes):
        tag = _wrap_tag(nd)
        if tag is None:
            continue
        if nd.op == "push":
            stack[tag] = (i, nd.ops[0].upper())
        elif tag in stack:
            s, pair = stack.pop(tag)
            pm = PAIR_MASK[pair]
            ok = True
            for j in range(s + 1, i):
                x = nodes[j]
                if x.kind != "ins":
                    continue
                wr = x.wr
                if x.flow == "call" and x.target:
                    wr = env.callee_writes_est(x.target)
                if wr & pm and not _wrap_tag(x):
                    ok = False
                    break
            if ok and PRICE_PRUNE:
                free.add(s)
                free.add(i)
    for i, nd in enumerate(nodes):
        if nd.kind != "ins" or i in free:
            continue
        t += w[i] * _tstates(nd)
        nb += nd.size
    return t + SIZE_W * nb


_WRAP = re.compile(r";\s*RL(\d+)\s*$")


def _wrap_tag(nd: Node):
    if nd.kind != "ins" or nd.op not in ("push", "pop"):
        return None
    m = _WRAP.search(nd.text)
    return m.group(1) if m else None


# ---------------------------------------------------------------------------
# One function
# ---------------------------------------------------------------------------

@dataclass
class Result:
    lines: list[str]
    assigned: list[Var]
    prologue: list[str]
    gain: float


def _entry_moves(assigned: list[Var], env: Env):
    """Moves of register parameters into their registers, for a frame
    function (the prologue pushed them already).  Returns the nodes."""
    moves = []          # (dst letter, src letter)
    for v in assigned:
        if not v.is_param or v.param_loc is None:
            continue
        loc = v.param_loc
        dstmap = v.bytemap()
        if loc == "A":
            srcs = ["A"]
        elif loc == "E":
            srcs = ["E"]
        elif loc == "HL":
            srcs = ["L", "H"]
        else:
            srcs = ["E", "D"]
        for j, s in enumerate(srcs):
            if j < len(dstmap) and dstmap[j] is not None and dstmap[j] != s:
                moves.append((dstmap[j], s))
    out = []
    pending = list(moves)
    while pending:
        srcs = {s for _, s in pending}
        for m in pending:
            if m[0] not in srcs:
                pending.remove(m)
                dbit = _BIT_OF_LETTER[m[0]]
                out.append(make_ins("ld", m[0], m[1], vw=dbit, env=env))
                break
        else:
            raise Reject("cycle in the parameter moves")
    for nd in out:
        nd.pro = True
    return out


def try_config(base_nodes: list[Node], config: list[Var], env: Env,
               frame: bool, wrap_id: list[int], sf: bool = False):
    """Build the text for one assignment of locals to registers.  Returns
    (nodes, prologue nodes) or raises Reject.  With ``sf`` the address
    sums that use BC or DE as a scratch pair take the scratch-free form."""
    _MODE["byte"] = env.byte_regs
    nodes = [copy_node(nd) for nd in base_nodes]
    nodes = rewrite_accesses(nodes, config, env)
    landings = _dollar_landings(nodes) if env.byte_regs else None
    if sf:
        nodes, changed = scratch_free(nodes, config, env)
        if not changed:
            raise Reject("scratch-free form: nothing to change")
    pro: list[Node] = []
    if frame:
        pro = _entry_moves(config, env)
        nodes = pro + nodes
    resident = 0
    for v in config:
        resident |= v.mask()
    if env.byte_regs:
        order = ["BC", "DE"]
    else:                               # the order of the old pass
        order = []
        for v in config:
            if v.pair() not in order:
                order.append(v.pair())
    for pair_name in order:
        unit = [v for v in config if v.pair() == pair_name]
        if not unit:
            continue
        taken = 0
        for u in config:
            if u.pair() != pair_name:
                taken |= u.mask()
        nodes = fix_foreign(nodes, unit, taken, env, wrap_id)
    # the check runs before the peephole too: the peephole removes copies
    # of an entry value that the check must see
    if not check(nodes, resident, env.exit_live):
        raise Reject("check before the peephole")
    nodes = peephole(nodes, config, env)
    if env.byte_regs:
        nodes = drop_dead_code(nodes, env)
    if not check(nodes, resident, env.exit_live):
        raise Reject("check")
    if landings is not None and _dollar_landings(nodes) != landings:
        raise Reject("a jump of the form $+k lands on another instruction")
    return nodes, pro


def copy_node(nd: Node) -> Node:
    n = Node(nd.kind, nd.text)
    n.op = nd.op
    n.ops = list(nd.ops)
    n.label = nd.label
    n.rd, n.wr = nd.rd, nd.wr
    n.flow, n.target, n.size, n.cond = nd.flow, nd.target, nd.size, nd.cond
    n.vr, n.vw, n.cpm, n.xr = nd.vr, nd.vw, nd.cpm, nd.xr
    n.pro = nd.pro
    n.fold = nd.fold
    n.noret = nd.noret
    return n


def _slot_weight(nodes, succ, v: Var) -> float:
    w = loop_weights(nodes, succ)
    tot = 0.0
    for i, nd in enumerate(nodes):
        if nd.kind != "ins":
            continue
        for o in nd.ops:
            s = _slot_of(o)
            if s and s[0] == v.kind and v.base <= s[1] < v.base + v.nbytes:
                tot += w[i]
    return tot


def allocate(lines: list[str], vars_: list[Var], env: Env, frame: bool,
             wrap_id: list[int], max_vars: int = MAX_VARS) -> Optional[Result]:
    """Choose registers for the locals in ``vars_`` and return the new text
    of the function body, or None when nothing pays."""
    _MODE["byte"] = env.byte_regs
    if _effect is None or not vars_:
        return None
    try:
        nodes = parse(lines, env)
        nodes = strip_after_noreturn(nodes)
        nodes = fold_slot_ops(nodes, env)
        succ = build_cfg(nodes)
    except Bail as ex:
        _dbg("bail", ex)
        return None
    # a jump to a label outside the function is a tail call: it reads the
    # argument registers, so the exit keeps the wide mask.  The jump to
    # the return label (@name_ret, emitted after the region) is a return.
    labels = {nd.label for nd in nodes if nd.kind == "label"}
    if any(nd.kind == "ins" and nd.flow in ("jump", "branch")
           and (nd.target or "") not in labels
           and not (nd.target or "").startswith(("$", "@")) for nd in nodes):
        env = dataclasses.replace(env, exit_live=RET_LIVE)
    tighten_swaps(nodes, succ, env.exit_live)
    for v in vars_:
        v.weight = _slot_weight(nodes, succ, v)
    ranked = sorted([v for v in vars_ if v.weight >= MIN_WEIGHT],
                    key=lambda v: -v.weight * (2.0 if v.hint else 1.0))
    cands = ranked[:4]
    _dbg("candidates", [(v.name, v.weight) for v in vars_])
    if not cands:
        return None
    base = _weighted_cost(nodes, env)
    best = (0.0, None, None)
    singles = []
    byte_regs = env.byte_regs and MAX_BYTE_VARS > 2

    def options(v):
        if v.size == 2:
            return ("BC", "DE")
        return ("C", "E", "B", "D") if byte_regs else ("BC", "DE")

    twin = {"B": "D", "D": "B"}     # B and D cost what C and E cost alone
    def build_singles(batch):
        nonlocal best
        for v in batch:
            for reg in options(v):
                if byte_regs and v.size == 1 and reg in twin:
                    continue
                v.reg = reg
                try:
                    new, pro = try_config(nodes, [v], env, frame, wrap_id)
                except (Reject, Bail) as ex:
                    _dbg("reject", v.name, reg, ex)
                    continue
                finally:
                    v.reg = None
                gain = base - _weighted_cost(new, env) - 0.0
                if v.hint and gain > 0:
                    gain *= 1.25     # 'register' is a priority hint
                _dbg("single", v.name, reg, "gain", gain)
                if _DUMP == v.name + ":" + reg:
                    import sys
                    print("\n".join(render(new)), file=sys.stderr)
                singles.append((gain, v, reg, new, pro))
                if gain > best[0] + MIN_GAIN:
                    best = (gain, [(v, reg)], (new, pro))
                if byte_regs and v.size == 1 and reg in ("C", "E"):
                    # the same value for the high byte of the pair, not built
                    singles.append((gain, v, "B" if reg == "C" else "D",
                                    None, None))

    build_singles(cands)
    if byte_regs and not singles and len(ranked) > 4:
        # the four heaviest locals cannot take a register (a scratch value
        # lives across a label, say): try the next four
        more = ranked[4:8]
        _dbg("next candidates", [v.name for v in more])
        build_singles(more)
        cands = cands + more
    singles.sort(key=lambda t: -t[0])

    def fits(assign, v, reg):
        """The register of v is free in the assignment."""
        v.reg = reg
        m = v.mask()
        v.reg = None
        for u, r in assign:
            u.reg = r
            um = u.mask()
            u.reg = None
            if um & m:
                return False
        return True

    def evaluate(assign):
        for v, r in assign:
            v.reg = r
        try:
            pairs = {v.pair() for v, _ in assign}
            res = None
            # the scratch-free form pays when both pairs hold a local: the
            # scratch sums can then neither be renamed nor leave BC free
            for sf in ((False, True) if len(pairs) == 2 and byte_regs
                       else (False,)):
                try:
                    new, pro = try_config(nodes, [v for v, _ in assign], env,
                                          frame, wrap_id, sf)
                except (Reject, Bail) as ex:
                    _dbg("reject", "+".join(v.name for v, _ in assign), ex)
                    continue
                g = base - _weighted_cost(new, env)
                if res is None or g > res[0]:
                    res = (g, new, pro, sf)
        finally:
            for v, _ in assign:
                v.reg = None
        if res is None:
            return None
        gain, new, pro, sf = res
        if _DUMP and _DUMP == ",".join(f"{v.name}:{r}" for v, r in assign):
            import sys
            print("\n".join(render(new)), file=sys.stderr)
        if gain > 0:
            gain *= 1.0 + 0.25 * sum(v.hint for v, _ in assign) / len(assign)
        _dbg("config", " ".join(f"{v.name}:{r}" for v, r in assign),
             "sf" if sf else "", "gain", gain)
        return gain, new, pro

    limit = MAX_BYTE_VARS if byte_regs else max_vars
    if limit >= 2 and len(cands) >= 2:
        tried = set()
        level = []                  # (gain, assign) of the last size
        if byte_regs:
            # the best register of each local in each pair: a local that
            # is poor alone (a scratch pair in the way) can be good beside
            # a local in the other pair
            top = []
            seen_vp: dict = {}
            for t in singles:
                if t[0] <= 0:
                    continue
                key = (id(t[1]), PAIR_OF[t[2]])
                # both bytes of a pair for a byte local, so that two byte
                # locals can share a pair
                if seen_vp.get(key, 0) >= (2 if t[1].size == 1 else 1):
                    continue
                seen_vp[key] = seen_vp.get(key, 0) + 1
                top.append(t)
            top = top[:10]
        else:
            top = [t for t in singles if t[0] > 0][:6]
        for a in range(len(top)):
            for b in range(len(top)):
                _, v1, r1 = top[a][:3]
                _, v2, r2 = top[b][:3]
                if v1 is v2:
                    continue
                if byte_regs:
                    key = frozenset(((id(v1), r1), (id(v2), r2)))
                    if key in tried or not fits([(v1, r1)], v2, r2):
                        continue
                else:               # the order of the old search
                    key = (id(v1), id(v2))
                    if r1 == r2 or key in tried:
                        continue
                tried.add(key)
                ev = evaluate([(v1, r1), (v2, r2)])
                if ev is None:
                    continue
                gain, new, pro = ev
                level.append((gain, [(v1, r1), (v2, r2)]))
                if gain > best[0] + MIN_GAIN:
                    best = (gain, [(v1, r1), (v2, r2)], (new, pro))
        # three and four locals: extend the best of the last size
        size = 2
        while byte_regs and size < limit and level:
            level.sort(key=lambda t: -t[0])
            nxt = []
            seen = set()
            for _g, assign in level[:2]:
                if _g <= 0:
                    continue
                used = {id(v) for v, _ in assign}
                for w in cands:
                    if id(w) in used:
                        continue
                    for reg in options(w):
                        if not fits(assign, w, reg):
                            continue
                        cfg = assign + [(w, reg)]
                        key = frozenset((id(v), r) for v, r in cfg)
                        if key in seen:
                            continue
                        seen.add(key)
                        ev = evaluate(cfg)
                        if ev is None:
                            continue
                        gain, new, pro = ev
                        nxt.append((gain, cfg))
                        if gain > best[0] + MIN_GAIN:
                            best = (gain, cfg, (new, pro))
            level = nxt
            size += 1
    if best[1] is None:
        return None
    gain, assign, (new, pro) = best
    for v, reg in assign:
        v.reg = reg
    lines_out = render(new)
    prologue = [n.text for n in pro]
    return Result(lines_out, [v for v, _ in assign], prologue, gain)


# ---------------------------------------------------------------------------
# What the runtime routines read and write
# ---------------------------------------------------------------------------

_SKIP_DIRECTIVES = frozenset((
    "cseg", "dseg", "aseg", "common", "end", ".z80", ".8080", "public",
    "extrn", "ext", "extern", "global", "name", "title", "page", "list",
    ".list", ".xlist", "nolist", ".radix", "radix", "org", "equ", "defl",
    ".printx", "subttl", "entry", ".phase", ".dephase"))


def parse_lenient(lines: list[str], env: Env) -> list[Node]:
    """Like ``parse`` for library text and a whole program: a line the
    pass does not know becomes an instruction that reads and writes
    everything and ends the flow."""
    nodes: list[Node] = []
    for line in lines:
        s = _strip_comment(line).strip() if line else ""
        if not s:
            nodes.append(Node("other", line))
            continue
        if line[0] not in " \t":
            m = _LABEL.match(s)
            if m:
                nd = Node("label", line)
                nd.label = m.group(1)
                nodes.append(nd)
                rest = s[m.end():].strip()
                if rest.startswith(":"):      # ``name::`` is a public label
                    rest = rest[1:].strip()
                if not rest:
                    continue
                s = rest
                line = "\t" + rest
            else:
                nodes.append(_unknown(line))
                continue
        parts = s.split(None, 1)
        op = parts[0].lower()
        if op in _SKIP_DIRECTIVES:
            nd = Node("other", line)
            nd.op = op
            nd.ops = _split_ops(parts[1]) if len(parts) > 1 else []
            nodes.append(nd)
            continue
        nd = Node("ins", line)
        nd.op = op
        nd.ops = _split_ops(parts[1]) if len(parts) > 1 else []
        if op in _DATA_OPS:
            nd.kind = "data"
            nodes.append(nd)
            continue
        try:
            _fill_effect(nd, env)
        except Bail:
            nodes.append(_unknown(line))
            continue
        nodes.append(nd)
    return nodes


def _unknown(line: str) -> Node:
    nd = Node("ins", line)
    nd.op = "?"
    nd.flow = "stop"
    nd.rd = nd.wr = ALL7
    return nd


def _lenient_succ(nodes, i, labels, entries):
    """Successors of node i for a whole program; None for 'unknown'
    (a computed jump or a size the pass cannot follow).  A jump or call
    to a label that is not in the text gives the string of the name."""
    nd = nodes[i]
    n = len(nodes)
    if nd.kind != "ins":
        return [i + 1], None
    f = nd.flow
    if f in ("next", "call"):
        return [i + 1], (nd.target if f == "call" else None)
    if f in ("jump", "branch"):
        tgt = nd.target or ""
        if tgt.startswith("$"):
            m = re.match(r"^\$\s*\+\s*(\d+)$", tgt)
            t = _dollar_target(nodes, i, int(m.group(1))) if m else None
            if t is None:
                return None, None
            return ([t, i + 1] if f == "branch" else [t]), None
        if tgt in labels and tgt not in entries:
            return ([labels[tgt], i + 1] if f == "branch" else [labels[tgt]]), None
        # another routine: a tail jump
        return ([i + 1] if f == "branch" else []), tgt
    if f == "return":
        return ([i + 1] if nd.cond else []), None
    return None, None


class _Summaries:
    """May-write masks of the routines of a text, from the text."""

    # what a routine the pass cannot follow may write (iyptr adds a bit)
    FULL = ALL7

    def __init__(self, nodes):
        self.nodes = nodes
        self.labels = {nd.label: i for i, nd in enumerate(nodes)
                       if nd.kind == "label"}
        self.memo: dict[str, int] = {}
        self.base: dict[str, tuple[int, set]] = {}
        ent = set()
        for nd in nodes:
            if nd.kind == "other" and nd.op == "public":
                ent.update(nd.ops)
            elif nd.kind == "ins" and nd.flow == "call" and nd.target:
                ent.add(nd.target)
        self.entries = {e for e in ent if e in self.labels}

    def _scan(self, label):
        """(direct writes, set of other routines) of the routine."""
        nodes, labels = self.nodes, self.labels
        start = labels[label]
        seen = set()
        stack = [start]
        w = 0
        deps = set()
        while stack:
            i = stack.pop()
            if i in seen or i >= len(nodes):
                continue
            seen.add(i)
            nd = nodes[i]
            if nd.kind == "label" and i != start and nd.label in self.entries:
                # falls into another routine
                deps.add(nd.label)
                continue
            if nd.kind == "data":
                return self.FULL, set()
            if nd.kind == "ins":
                if nd.flow != "call":
                    w |= nd.wr
                elif not nd.target:
                    # rst n: the vector target may write anything
                    return self.FULL, set()
            succ, ext = _lenient_succ(nodes, i, labels, self.entries)
            if succ is None:
                return self.FULL, set()
            if ext is not None:
                if ext in labels:
                    deps.add(ext)
                else:
                    return self.FULL, set()
            stack.extend(succ)
        return w, deps

    def writes(self, label: str, _busy=None) -> int:
        if label in self.memo:
            return self.memo[label]
        if label not in self.labels:
            return self.FULL
        busy = _busy if _busy is not None else set()
        if label in busy:
            return 0            # a cycle adds nothing of its own
        busy.add(label)
        if label not in self.base:
            self.base[label] = self._scan(label)
        w, deps = self.base[label]
        cyc = False
        for d in deps:
            if d in busy:
                cyc = True
                continue
            w |= self.writes(d, busy)
        busy.discard(label)
        if w == self.FULL or not cyc or not busy:
            self.memo[label] = w
        return w


_HELPERS = None


def _helper_table():
    """label -> (reads, writes) of the routines of lib/rt."""
    global _HELPERS
    if _HELPERS is not None:
        return _HELPERS
    from pathlib import Path
    table: dict[str, tuple[int, int]] = {}
    root = Path(__file__).parent / "lib" / "rt"
    files = []
    if _effect is not None and root.is_dir():
        for path in sorted(root.glob("*.mac")):
            try:
                text = path.read_text(errors="replace")
            except OSError:
                continue
            files.append(text.split("\n"))
    nodes: list[Node] = []
    for lines in files:
        nodes.extend(parse_lenient(lines, Env(lambda t: 0, lambda t: 0)))
        nodes.append(Node("other", ""))
    sums = _Summaries(nodes)
    labels = sums.labels
    # reads: backward liveness over the reachable part of each routine
    for lab in sums.entries:
        w = sums.writes(lab)
        table[lab.lower()] = (_routine_reads(sums, lab), w)
    _HELPERS = table
    return table


def _routine_reads(sums: _Summaries, label: str, _busy=None) -> int:
    memo = getattr(sums, "rmemo", None)
    if memo is None:
        memo = sums.rmemo = {}
    if label in memo:
        return memo[label]
    busy = _busy if _busy is not None else set()
    if label in busy or label not in sums.labels:
        return ALL7
    busy.add(label)
    nodes, labels = sums.nodes, sums.labels
    start = labels[label]
    reach = []
    seen = set()
    stack = [start]
    succs = {}
    ext_reads = {}
    ok = True
    while stack:
        i = stack.pop()
        if i in seen or i >= len(nodes):
            continue
        seen.add(i)
        nd = nodes[i]
        if nd.kind == "label" and i != start and nd.label in sums.entries:
            ext_reads[i] = _routine_reads(sums, nd.label, busy)
            succs[i] = []
            continue
        if nd.kind == "data":
            ok = False
            break
        s, ext = _lenient_succ(nodes, i, labels, sums.entries)
        if s is None:
            ok = False
            break
        extra = 0
        if ext is not None:
            extra = _routine_reads(sums, ext, busy)
        ext_reads[i] = extra
        succs[i] = s
        stack.extend(s)
    busy.discard(label)
    if not ok:
        memo[label] = ALL7
        return ALL7
    live = {i: 0 for i in succs}
    changed = True
    order = sorted(succs, reverse=True)
    while changed:
        changed = False
        for i in order:
            nd = nodes[i]
            out = 0
            for t in succs[i]:
                out |= live.get(t, 0)
            if nd.kind == "ins":
                rd = nd.rd | ext_reads.get(i, 0)
                kill = nd.wr if nd.flow != "call" else 0
                new = (out & ~kill) | rd
                if nd.flow == "call" and nd.target:
                    new = out | ext_reads.get(i, 0)
            else:
                new = out | ext_reads.get(i, 0)
            if new != live[i]:
                live[i] = new
                changed = True
    r = live[start]
    memo[label] = r
    return r


# Library routines outside lib/rt that take a register argument.
_LIB_READS = {"__putchar_v": E,
              # stack-argument routines of libc: no register is read
              "__puts_s": 0, "__qsort_s": 0}
_LIB_READS.update({
    entry.label: sum(BYTE_BIT[b] for pair in entry.registers for b in pair.lower())
    for entry in LIB_REGS.values()
})


def helper_reads(label: str) -> int:
    if label in _LIB_READS:
        return _LIB_READS[label]
    t = _helper_table().get(label.lower())
    return t[0] if t else ALL7


def helper_writes(label: str) -> int:
    t = _helper_table().get(label.lower())
    return t[1] if t else ALL7


def function_writes(lines: list[str], env: Env, own_label: str) -> int:
    """May-write mask of one finished function (calls through ``env``)."""
    try:
        nodes = parse(lines, env)
    except Bail:
        return ALL7
    w = 0
    for nd in nodes:
        if nd.kind != "ins":
            continue
        if nd.flow == "call":
            if not nd.target:
                w |= ALL7           # rst n: the vector target is unknown
            elif nd.target != own_label:
                w |= env.callee_writes_est(nd.target)
        else:
            w |= nd.wr
    return w


# ---------------------------------------------------------------------------
# Removing the wraps that protect nothing
# ---------------------------------------------------------------------------

_TAG_ANY = re.compile(r"\s*;\s*RL(\d+)\s*$")


def strip_tags(code: str) -> str:
    return re.sub(r"[ \t]*; RL\d+[ \t]*(?=\n|$)", "", code)


_FN_MARK = re.compile(r"^; Function (\S+)")


def drop_dead_copies(code: str) -> str:
    """Delete ``ld B,r`` and ``ld C,r`` of a compiled function when nothing
    reads the byte before it is written again or the function returns.
    A function of this compiler returns no value in B or C, and a call of
    one of its functions or a library function reads no register in B or
    C (the stack convention, or A, HL, E and DE for the register
    convention).  The rt helpers are looked up in their table.  A call
    does not end the value: the callee may leave the byte alone.  The text
    is the final program (uc80 --no-param-reg keeps these copies)."""
    if _effect is None or "; Function " not in code:
        return code
    lines = code.split("\n")
    # line ranges of the compiled functions: from the marker to the first
    # RET after the @name_ret label
    ranges: list[tuple[int, int]] = []
    names: set[str] = set()
    i = 0
    while i < len(lines):
        m = _FN_MARK.match(lines[i])
        if not m:
            i += 1
            continue
        nm = m.group(1)
        j = i + 1
        end = None
        seen_ret_label = False
        while j < len(lines) and not lines[j].startswith("; Function "):
            if lines[j].startswith(f"@{nm}_ret:"):
                seen_ret_label = True
            if seen_ret_label and lines[j].strip().lower() in (
                    "ret", "reti", "retn"):
                end = j
                break
            j += 1
        if end is not None:
            ranges.append((i, end))
            names.add("_" + nm)
        i = (end if end is not None else j) + 1
    if not ranges:
        return code
    helpers = _helper_table()

    def reads_of(t: Optional[str]) -> int:
        if not t:
            return ALL7
        if t in names:
            return D | E | H | L | A
        if t == "__callhl":
            return H | L
        if t in _LIB_READS:
            return _LIB_READS[t]
        if t.startswith("__"):
            h = helpers.get(t.lower())
            return h[0] if h else ALL7
        return ALL7

    env = Env(reads_of, lambda t: ALL7)
    nodes = parse_lenient(lines, env)
    if len(nodes) != len(lines):
        # a line gave two nodes: the line numbers below would be wrong
        return code
    labels = {nd.label: k for k, nd in enumerate(nodes) if nd.kind == "label"}
    entries: set = set()

    def live_after(k: int, bit: int, lo: int, hi: int) -> bool:
        """The byte ``bit`` written by node k may still be read."""
        seen: set = set()
        stack = [k + 1]
        steps = 0
        while stack:
            j = stack.pop()
            if j in seen:
                continue
            seen.add(j)
            steps += 1
            if steps > 300 or j > hi or j < lo:
                return True
            nd = nodes[j]
            if nd.kind in ("label", "other", "marker"):
                stack.append(j + 1)
                continue
            if nd.kind != "ins":
                return True
            succ, ext = _lenient_succ(nodes, j, labels, entries)
            if succ is None:
                return True
            if nd.flow == "call":
                if not nd.target:
                    return True
                if nd.rd & bit:
                    return True
                # a callee may leave the byte alone (prune removed the wrap
                # because it does): the value flows on
                stack.extend(succ)
                continue
            if nd.flow in ("jump", "branch") and ext is not None:
                if reads_of(ext) & bit:
                    return True
            if nd.rd & bit:
                return True
            if nd.flow == "next" and nd.wr & bit:
                continue            # written again
            if nd.flow == "return":
                if nd.cond:
                    stack.extend(succ)
                continue
            if nd.flow == "stop":
                return True
            stack.extend(succ)
        return False

    drop: set = set()
    for lo, hi in ranges:
        in_asm = False
        for k in range(lo, hi):
            text = lines[k]
            if "__UC80_ASM_BEGIN__" in text:
                in_asm = True
            elif "__UC80_ASM_END__" in text:
                in_asm = False
            nd = nodes[k]
            if in_asm or nd.kind != "ins" or nd.flow != "next" \
                    or nd.op != "ld":
                continue
            if len(nd.ops) != 2 or nd.ops[0].upper() not in ("B", "C"):
                continue
            if nd.ops[1].upper() not in ("A", "B", "C", "D", "E", "H", "L"):
                continue
            if ";" in nd.text and "RL" in nd.text:
                continue
            bit = B if nd.ops[0].upper() == "B" else C
            if not live_after(k, bit, lo, hi):
                drop.add(k)
    if not drop:
        return code
    return "\n".join(ln for k, ln in enumerate(lines) if k not in drop)


def prune(code: str) -> str:
    """Remove each ``push rr`` / ``pop rr`` wrap (``; RLn``) when nothing
    between the two writes rr.  The text is the final program: the
    routines it calls are in it or in lib/rt."""
    if "; RL" not in code or _effect is None:
        return code
    if not PRUNE:
        return strip_tags(code)
    lines = code.split("\n")
    pairs: dict[str, list[int]] = {}
    for i, ln in enumerate(lines):
        m = _TAG_ANY.search(ln)
        if m:
            pairs.setdefault(m.group(1), []).append(i)
    todo = [(k, v) for k, v in pairs.items() if len(v) == 2]
    if not todo:
        return strip_tags(code)
    env = Env(lambda t: ALL7, lambda t: ALL7)
    nodes = parse_lenient(lines, env)
    if len(nodes) != len(lines):
        # a line gave two nodes: the line numbers below would be wrong
        return strip_tags(code)
    sums = _Summaries(nodes)
    helpers = _helper_table()

    def callee_w(t: Optional[str]) -> int:
        if not t:
            return ALL7
        if t in sums.labels:
            return sums.writes(t)
        h = helpers.get(t.lower())
        return h[1] if h else ALL7

    removed: set[int] = set()
    todo.sort(key=lambda kv: kv[1][1] - kv[1][0])
    for _, (p, q) in todo:
        a, b = nodes[p], nodes[q]
        if not (a.kind == "ins" and a.op == "push" and b.kind == "ins"
                and b.op == "pop" and a.ops == b.ops and a.ops
                and a.ops[0].upper() in PAIR_MASK):
            continue
        pm = PAIR_MASK[a.ops[0].upper()]
        ok = True
        depth = 0
        for j in range(p + 1, q):
            if j in removed:
                continue
            nd = nodes[j]
            if nd.kind in ("other", "marker"):
                continue
            if nd.kind != "ins":
                ok = False
                break
            if nd.flow == "call":
                if callee_w(nd.target) & pm:
                    ok = False
                    break
                if nd.target in _STACK_RUNTIME:
                    ok = False
                    break
            elif nd.flow in ("jump", "branch"):
                if not (nd.target or "").startswith("$"):
                    ok = False
                    break
            elif nd.flow in ("return", "stop"):
                ok = False
                break
            if nd.wr & pm and nd.flow != "call":
                ok = False
                break
            if nd.op == "push":
                depth += 1
            elif nd.op == "pop":
                depth -= 1
                if depth < 0:
                    ok = False
                    break
            elif _is_sp_use(nd):
                ok = False
                break
        if ok and depth == 0:
            removed.add(p)
            removed.add(q)
    out = [ln for i, ln in enumerate(lines) if i not in removed]
    return strip_tags("\n".join(out))
