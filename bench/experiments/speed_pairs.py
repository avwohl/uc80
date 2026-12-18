"""Retired register-pair transforms, kept for the liveness tests."""

import re

from uc80.peep_flow import (_IMM, _MEM_WORD, _R, _allow, _flags_dead_after, _int_of,
                            _label_addr, _lc, _liveness, _mask)

_INDEXED = re.compile(r"\((ix|iy)([+-]\d+)\)")


def _carry_pointer(rs: list[_R]) -> bool:
    """Keep a pointer in HL across a straight-line do/while loop.

    Move the initial copy before the head and the final copy after the
    back edge. No other entry, exit, use of BC or change of HL in the
    condition is allowed. Both copies and the jump preserve the flags.
    """
    heads = {r.op: i for i, r in enumerate(rs) if r.kind == "label"
             and re.fullmatch(r"@DO\d+", r.op)}
    if not heads:
        return False
    refs = {}
    for r in rs:
        if r.target:
            refs[r.target] = refs.get(r.target, 0) + 1
    changed = False
    for end, j in enumerate(rs):
        if j.op not in ("jr", "jp") or not j.cond or j.target not in heads:
            continue
        i = heads[j.target]
        if end-i < 7 or refs[j.target] != 1:
            continue
        if [_lc(r) for r in rs[i+1:i+3]] != [("ld", ("h", "b")), ("ld", ("l", "c"))]:
            continue
        k = i+3
        while k < end and rs[k].kind == "ins" and rs[k].flow == "next" and (
                not (rs[k].rd | rs[k].wr) & _mask("bc")):
            k += 1
        if k+3 >= end or [_lc(r) for r in rs[k:k+2]] != [
                ("ld", ("b", "h")), ("ld", ("c", "l"))]:
            continue
        cond = rs[k+2]
        if (cond.kind != "label" or not re.fullmatch(r"@DOCOND\d+", cond.op)
                or refs.get(cond.op)):
            continue
        if any(r.kind != "ins" or r.flow != "next" or r.wr & _mask("bchl")
               or r.rd & _mask("bc") for r in rs[k+3:end]):
            continue
        if _allow():
            rs[i].line = "\n".join([rs[i+1].line, rs[i+2].line, rs[i].line])
            j.line = "\n".join([f"\tjp\t{j.ops[0]},{j.target}", rs[k].line, rs[k+1].line])
            rs[i+1].dead = rs[i+2].dead = rs[k].dead = rs[k+1].dead = True
            changed = True
    return changed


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
        # If a word in DE survived arithmetic on HL, don't fetch it a
        # second time through the same saved pointer. Both reads are
        # inside one straight-line, unfenced run without memory writes.
        if (op.startswith("ld hl,(??auto") and re.fullmatch(r"ld hl,\(\?\?auto(?:\+\d+)?\)", op)
                and words[i+1:i+4] == ["ld e,(hl)", "inc hl", "ld d,(hl)"]):
            start = i
            j = i+4
            while j < len(rs) and j-i < 32:
                r = rs[j]
                if (words[j] == op and words[j+1:j+5] ==
                        ["ld e,(hl)", "inc hl", "ld d,(hl)", "ex de,hl"]
                        and not live[j+4] & _mask("de")):
                    i = j
                    replace(5, "ld H,D", "ld L,E")
                    break
                if (r.kind != "ins" or r.wr & _mask("de") or r.op not in
                        ("ld", "sub", "add", "sbc", "adc", "and", "or", "xor",
                         "push", "pop") or words[j].startswith("ld (")):
                    break
                j += 1
            if i != start:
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
        if (op.startswith("ld l,") and (_INDEXED.fullmatch(op[5:]) or op == "ld l,(hl)")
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
            first = _INDEXED.fullmatch(rs[i].ops[0].lower())
            second = (_INDEXED.fullmatch(rs[i+1].ops[0].lower())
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
