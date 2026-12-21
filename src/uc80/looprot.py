"""Loop rotation.  See docs/loop_rotation.md.

The code generator tests a ``for`` or ``while`` loop at the top:

    @FOR4:   TEST
             jr cc,@ENDFOR6        ; leave the loop
             BODY
             jr @FOR4              ; back to the test
    @ENDFOR6:

Each pass of the loop runs the conditional jump (7 T-states, not taken) and
the unconditional back jump (12 T-states).  This pass copies the test to
the end of the loop and ends it with the opposite jump to the start of the
body:

    @FOR4:   TEST
             jr cc,@ENDFOR6
    @RB0:    BODY
             TEST                  ; the copy
             jp !cc,@RB0           ; 10 T-states
    @ENDFOR6:

The first test stays as it is, so a ``continue`` that jumps to @FOR4 and
the entry into the loop work as before.  The loop saves 9 T-states for
each pass and grows by the size of the test minus the 2 bytes of the old
back jump.

The pass runs on the text of the whole program after the peephole pass.
It rotates a loop when

- the head label is @FORn or @WHILEn, and the test up to the first
  conditional jump to the exit label @ENDFORn or @ENDWHILEn has at most
  12 instructions;
- the test holds no label except @CMP_NVn (the signed compare pair), no
  jump except to such a label, no return, no restart, no DJNZ and no
  comment;
- the back jump ``jr``/``jp`` to the head stands directly before the exit
  label.  When the exit is a conditional return (``ret nc``, made by the
  peephole pass from a jump to a ``ret``), the back jump is followed by
  labels and the ``ret``.

Only hot loops are rotated, and only while the copies fit in a budget of
3 percent of the code (at least 32 bytes), deepest loops first: an outer
loop needs a body of at most 32 bytes without a call, a loop inside another
loop a body of at most 100 bytes without a call. Speed mode raises the
budget to 8 percent (at least 128 bytes) and the limits to 100 and 140 bytes.

A test that holds a call is copied as it is.  A test that is a short
``&&`` chain is rotated at its first jump only: the copy ends at the first
conditional exit and jumps to the label that is put after the first exit
jump in the top test.
"""

from __future__ import annotations

import os
import re

from .asm_dce import is_asm_begin, is_asm_end
from .markers import is_marker

try:  # the size of one instruction
    from upeepz80.z80 import effect as _effect
except Exception:  # pragma: no cover
    _effect = None

_HEAD = re.compile(r"^(@(?:FOR|WHILE)\d+):\s*(;.*)?$")
_LABEL = re.compile(r"^(@?[A-Za-z_?$.][A-Za-z0-9_@?$.]*):")
_JCC = re.compile(
    r"^\t(jr|jp)\s+(nz|z|nc|c|po|pe|p|m),\s*(\S+?)\s*(?:;.*)?$", re.I)
_JMP = re.compile(r"^\t(jr|jp)\s+(@\S+?)\s*(?:;.*)?$", re.I)
_RETCC = re.compile(r"^\tret\s+(nz|z|nc|c|po|pe|p|m)\s*(?:;.*)?$", re.I)
_RET = re.compile(r"^\tret\s*(?:;.*)?$", re.I)
_END = re.compile(r"^@END(?:FOR|WHILE)\d+$")
_CMP_NV = re.compile(r"^@CMP_NV\d+$")
_BAD_OP = re.compile(r"^\t(ret|reti|retn|rst|djnz|halt)\b", re.I)
_CALL_COND = re.compile(r"^\tcall\s+\w+\s*,", re.I)
_JP_INDIRECT = re.compile(r"^\tjp\s+\(", re.I)
_INV = {"nc": "c", "c": "nc", "nz": "z", "z": "nz", "p": "m", "m": "p",
        "po": "pe", "pe": "po"}
MAX_TEST = 12
# the copy of the test may have this many bytes (UC80_ROT_BYTES: for tests)
MAX_BYTES = int(os.environ.get("UC80_ROT_BYTES", 14))
# rotate only a loop that holds no other loop (UC80_ROT_INNER=0: all loops)
OUTER_BYTES = int(os.environ.get("UC80_ROT_OUTER", 9))
INNERMOST = os.environ.get("UC80_ROT_INNER", "1") != "0"
# hot loops only (docs/loop_rotation.md).  A loop with a call or a long
# body gains too little for the bytes of the copy, unless it lies in
# another loop: then a body of up to NESTED_BYTES, without a call, is rotated.
BODY_BYTES = int(os.environ.get("UC80_ROT_BODY", 32))
NESTED_BYTES = int(os.environ.get("UC80_ROT_NESTED", 100))
CALLS_OK = os.environ.get("UC80_ROT_CALLS", "0") != "0"
# the copies of the tests may use this share of the code, at least
# MIN_BUDGET bytes (UC80_ROT_PERCENT, UC80_ROT_MIN: for tests)
BUDGET_PERCENT = int(os.environ.get("UC80_ROT_PERCENT", 3))
MIN_BUDGET = int(os.environ.get("UC80_ROT_MIN", 32))
_CALL = re.compile(r"^\t(call|rst)\b", re.I)


def fold_branches(code: str, functions: dict) -> str:
    """Reverse a condition that skips a jump or return to the next label."""
    from upeepz80.peephole import _Code

    lines = code.split("\n")
    changes = []
    active = False
    in_asm = False
    for i, line in enumerate(lines):
        if is_asm_begin(line):
            in_asm = True
        if in_asm:
            if is_asm_end(line):
                in_asm = False
            continue
        label = _LABEL.match(line)
        if label and not label[1].startswith("@"):
            active = label[1] in functions
        if not active or not (branch := _JCC.match(line)) or not branch[3].startswith("@"):
            continue
        j = i + 1
        while j < len(lines) and is_marker(lines[j]):
            j += 1
        if j >= len(lines):
            continue
        cond = _INV[branch[2].lower()]
        jump = _JMP.match(lines[j])
        if jump and re.fullmatch(r"@\w+", jump[2]):
            # JR only supports the carry and zero conditions.
            op = jump[1] if cond in ("c", "nc", "z", "nz") else "jp"
            replacement = f"\t{op}\t{cond},{jump[2]}"
        elif _RET.match(lines[j]):
            replacement = f"\tret\t{cond}"
        else:
            continue
        k = j + 1
        while k < len(lines) and is_marker(lines[k]):
            k += 1
        if k < len(lines) and lines[k].startswith(branch[3] + ":"):
            changes.append((i, j, k, branch[3], replacement))

    if not changes:
        return code
    # A computed address can enter the second instruction without
    # passing through the test, or depend on the length of the pair.
    layout = _Code(lines)
    protected = layout.frozen | layout.offset_entries | layout.noopt
    removed = set()
    for i, j, k, target, replacement in changes:
        if i in protected or j in protected or layout.target(target) != k:
            continue
        lines[i] = replacement
        removed.add(j)
    return "\n".join(line for i, line in enumerate(lines) if i not in removed)


def _bytes(line: str) -> int:
    """The size of an instruction line in bytes (4 when unknown)."""
    if _effect is None:
        return 4
    parts = line.split(";", 1)[0].split(None, 1)
    try:
        size = _effect(parts[0].lower(), parts[1] if len(parts) > 1 else "").size
    except Exception:
        return 4
    return size or 4


def _is_instruction(line: str) -> bool:
    return bool(line) and line[0] in " \t" and bool(
        line.split(";", 1)[0].strip())


_DATA_OP = frozenset((
    "db", "dw", "dd", "ds", "defb", "defw", "defs", "equ", "public", "extrn",
    "cseg", "dseg", "common", "aseg", "end", "org", "name", "title", ".z80",
    "assume", "if", "else", "endif", "macro", "endm"))


def _is_code(line: str) -> bool:
    """An instruction, not a data or assembler directive line."""
    if not _is_instruction(line):
        return False
    return line.split(";", 1)[0].split()[0].lower() not in _DATA_OP


_ST = re.compile(r"^\tld\t\(([^()\s]+)\),(HL|DE|BC|A)\s*(?:;.*)?$", re.I)
_LD = re.compile(r"^\tld\t(HL|DE|BC|A),\(([^()\s]+)\)\s*(?:;.*)?$", re.I)
_LDR = re.compile(r"^\tld\t([ABCDEHL]),([ABCDEHL])\s*(?:;.*)?$", re.I)
_HALVES = {"HL": ("H", "L"), "DE": ("D", "E"), "BC": ("B", "C")}


def _trim_junction(lines: list[str], k: int, copy: list[str]) -> list[str]:
    """The copy of the test follows the update code.  Its first
    instructions are dropped when the update has just made them true: a
    load of what the last instruction stored, and the copy of a pair into
    HL that the last two instructions made from HL."""
    prev: list[str] = []
    j = k - 1
    while j >= 0 and len(prev) < 2:
        ln = lines[j]
        if not ln.strip() or ln.lstrip().startswith(";"):
            j -= 1
            continue
        if ln[0] not in " \t":
            return copy             # a label: another path joins here
        prev.append(ln)
        j -= 1
    # The copy can hold ``;#`` markers between its instructions.  The
    # decision looks at the instructions only, and a drop removes
    # instructions only: each marker stays (the bytes are the same with and
    # without -g).
    ins = [i for i, x in enumerate(copy) if not is_marker(x)]

    def drop(count: int) -> list[str]:
        gone = set(ins[:count])
        return [x for i, x in enumerate(copy) if i not in gone]

    if prev and ins:
        st, ld = _ST.match(prev[0]), _LD.match(copy[ins[0]])
        if (st and ld and st.group(1) == ld.group(2)
                and st.group(2).upper() == ld.group(1).upper()):
            return drop(1)
    if len(prev) == 2 and len(ins) >= 2:
        # ld B,H / ld C,L  then  ld H,B / ld L,C  (either order)
        a = [_LDR.match(x) for x in prev]
        b = [_LDR.match(copy[i]) for i in ins[:2]]
        if all(a) and all(b):
            fwd = {(m.group(1).upper(), m.group(2).upper()) for m in a}
            back = {(m.group(2).upper(), m.group(1).upper()) for m in b}
            if fwd == back and any(
                    fwd == {(hi, "H"), (lo, "L")} or fwd == {("H", hi), ("L", lo)}
                    for hi, lo in (("B", "C"), ("D", "E"))):
                return drop(2)
    return copy


_JR_BACK = re.compile(
    r"^\t(jr)\s+(nz|z|nc|c|po|pe|p|m),\s*(@FORB\d+)\s*(?:;.*)?$", re.I)


def fast_bottom_tests(code: str, limit: int = NESTED_BYTES) -> str:
    """The bottom test of a counted ``for`` loop (``--no-for-entry`` turns
    the shape off) jumps back with ``jr cc`` (12 T-states when taken).
    Rotation uses ``jp cc`` (10).  A hot loop, without a call and with a
    body of at most NESTED_BYTES, gets the ``jp``: one byte more, 2
    T-states less in each pass (docs/k2_code_size.md)."""
    if "@FORB" not in code:
        return code
    lines = code.split("\n")
    pos = {}
    for i, ln in enumerate(lines):
        m = _LABEL.match(ln)
        if m and ln[0] not in " \t" and m.group(1).startswith("@FORB"):
            pos[m.group(1)] = i
    for k, ln in enumerate(lines):
        m = _JR_BACK.match(ln)
        if not m or m.group(3) not in pos or pos[m.group(3)] >= k:
            continue
        body = [x for x in lines[pos[m.group(3)] + 1:k] if _is_instruction(x)]
        if any(_CALL.match(x) for x in body):
            continue
        if sum(_bytes(x) for x in body) > limit:
            continue
        lines[k] = f"\tjp\t{m.group(2)},{m.group(3)}"
    return "\n".join(lines)


def rotate(code: str, *, speed: bool = False) -> str:
    """Rotate the loops of the program text ``code``."""
    # Larger bodies still benefit from avoiding a jump per iteration.
    # Keep the tuning overrides available for comparisons in both modes.
    def limit(key, normal, fast):
        return fast if speed and "UC80_ROT_" + key not in os.environ else normal

    nested = limit("NESTED", NESTED_BYTES, 140)
    if HARDEN:
        code = fast_bottom_tests(code, nested)
    return _rotate(code, nested, limit("BODY", BODY_BYTES, 100),
                   limit("OUTER", OUTER_BYTES, 14), limit("MIN", MIN_BUDGET, 128),
                   limit("PERCENT", BUDGET_PERCENT, 8))


HARDEN = True


def _rotate(code: str, nested_limit: int, body_limit: int, outer_limit: int,
            minimum: int, percent: int) -> str:
    if "@FOR" not in code and "@WHILE" not in code:
        return code
    lines = code.split("\n")
    n = len(lines)
    label_at: dict[str, int] = {}
    for i, ln in enumerate(lines):
        m = _LABEL.match(ln)
        if m and ln[0] not in " \t":
            label_at.setdefault(m.group(1), i)
    spans = []                         # (first, last) line of each loop
    for lab, pos in label_at.items():
        if lab.startswith("@FOR") or lab.startswith("@WHILE"):
            # the window is 40 lines of text; a ;# marker is no line
            seen = 0
            j = pos + 1
            while j < n and seen < 40:
                if is_marker(lines[j]):
                    j += 1
                    continue
                seen += 1
                jm = _JCC.match(lines[j])
                if jm and _END.match(jm.group(3)):
                    ex = label_at.get(jm.group(3))
                    if ex is not None and ex > j:
                        spans.append((pos, ex))
                    break
                j += 1
    cands: list = []                   # loops that may be rotated
    reserved: set[int] = set()
    out: dict[int, str] = {}           # index -> replacement text
    after: dict[int, str] = {}         # index -> text added after the line
    count = 0
    for i in range(n):
        m = _HEAD.match(lines[i])
        if not m or label_at.get(m.group(1)) != i:
            continue
        head = m.group(1)
        # the test: up to the first conditional jump to an exit label
        j = i + 1
        local: list[str] = []
        pending_nv: set[str] = set()
        test_end = None
        ninstr = 0
        while j < n and ninstr <= MAX_TEST:
            ln = lines[j]
            lab = _LABEL.match(ln) if ln and ln[0] not in " \t" else None
            if lab:
                if _CMP_NV.match(lab.group(1)):
                    local.append(lab.group(1))
                    j += 1
                    continue
                break
            if is_marker(ln):
                j += 1              # a debug marker: copied with the test
                continue
            if not _is_instruction(ln):
                break               # a comment, a blank line, a directive
            if _RETCC.match(ln):
                test_end = j        # the exit is a conditional return
                break
            if (_BAD_OP.match(ln) or _JP_INDIRECT.match(ln)
                    or _CALL_COND.match(ln)):
                break
            jm = _JCC.match(ln)
            if jm and _END.match(jm.group(3)):
                test_end = j
                break
            if jm and _CMP_NV.match(jm.group(3)):
                pending_nv.add(jm.group(3))
                ninstr += 1
                j += 1
                continue
            if _JMP.match(ln) or jm:
                break
            ninstr += 1
            j += 1
        if test_end is None or ninstr == 0:
            continue
        if sum(_bytes(x) for x in lines[i + 1:test_end]
               if _is_instruction(x)) > MAX_BYTES:
            continue
        # every jump to a @CMP_NV label stays inside the copied test
        if not pending_nv <= set(local):
            continue
        rc = _RETCC.match(lines[test_end])
        if rc:
            cond = rc.group(1)
            # the back jump is followed by labels and the RET of the exit
            k = None
            for x in range(test_end + 1, n):
                bm = _JMP.match(lines[x])
                if not bm or bm.group(2) != head:
                    continue
                y = x + 1
                while y < n and (not lines[y].strip()
                                 or lines[y].lstrip().startswith(";")
                                 or (lines[y][0] not in " \t"
                                     and _LABEL.match(lines[y]))):
                    y += 1
                if y < n and _RET.match(lines[y]):
                    k = x
                    break
            if k is None or k in reserved:
                continue
        else:
            jm = _JCC.match(lines[test_end])
            cond = jm.group(2)
            exit_label = jm.group(3)
            ex = label_at.get(exit_label)
            if ex is None or ex <= test_end:
                continue
            # the back jump: the last line before the exit label
            k = ex - 1
            while k > test_end and (not lines[k].strip()
                                    or is_marker(lines[k])):
                k -= 1
            bm = _JMP.match(lines[k])
            if not bm or bm.group(2) != head or k in reserved:
                continue
        if any(idx in reserved for idx in (test_end, k)):
            continue
        if any(_HEAD.match(lines[x]) for x in range(test_end + 1, k)):
            # a loop inside: only a short test pays
            if INNERMOST and sum(_bytes(x) for x in lines[i + 1:test_end]
                                 if _is_instruction(x)) > outer_limit:
                continue
        body_bytes = sum(_bytes(x) for x in lines[test_end + 1:k]
                         if _is_instruction(x))
        has_call = any(_CALL.match(x) for x in lines[test_end + 1:k])
        nested = any(a < i and k < b for a, b in spans)
        if nested:
            ok = body_bytes <= nested_limit and (CALLS_OK or not has_call)
        else:
            ok = body_bytes <= body_limit and (CALLS_OK or not has_call)
        if not ok:
            continue
        body_label = f"@RB{count}"
        count += 1
        depth = sum(1 for a, b in spans if a < i and k < b)
        rename = {lab: lab + "r" for lab in local}
        copy: list[str] = []
        for idx in range(i + 1, test_end):
            ln = lines[idx]
            for a, b in rename.items():
                ln = re.sub(re.escape(a) + r"(?![A-Za-z0-9_@?$.])", b, ln)
            copy.append(ln)
        copy = _trim_junction(lines, k, copy)
        copy.append(f"\tjp\t{_INV[cond.lower()]},{body_label}")
        cost = sum(_bytes(x) for x in copy if _is_instruction(x)) + 1
        cands.append((-depth, body_bytes, k, test_end, copy, body_label, cost))
        reserved.update((k, test_end))
    # Prefer the deepest loops with the shortest bodies.
    budget = max(minimum, sum(_bytes(x) for x in lines
                                 if _is_code(x)) * percent // 100)
    cands.sort(key=lambda c: c[:2])
    for _d, _bb, k, test_end, copy, body_label, cost in cands:
        if cost > budget:
            continue
        budget -= cost
        out[k] = "\n".join(copy)
        after[test_end] = body_label + ":"
    if not out:
        return code
    res: list[str] = []
    for i, ln in enumerate(lines):
        res.append(out.get(i, ln))
        if i in after:
            res.append(after[i])
    return "\n".join(res)
