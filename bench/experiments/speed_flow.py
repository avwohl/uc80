"""Speed-only instruction selection for complete compiler-generated regions.

Input is already separated at inline assembly. Retain every label, including
volatile-access fences. Do not carry values across opaque branches.
"""

import re
from collections import Counter


def _words(line):
    line = line.split(";", 1)[0].strip()
    return " ".join(line.lower().split())


def _leaf(lines, w, i):
    """Read two stacked word parameters without a frame.

    Temporarily hold the return address in AF. Both arguments and the return
    address go straight back, leaving BC and IX intact. The leaf must start
    by loading the operands, possibly shifting the first before the second.
    """
    if w[i:i+3] != ["push ix", "ld ix,0", "add ix,sp"]:
        return
    if i < 2 or not lines[i-2].startswith("; Function "):
        return
    j = i+3
    if w[j:j+3] == ["ld a,(ix+4)", "ld l,(ix+6)", "ld h,(ix+7)"]:
        # Byte extracts from the two words. DE may be live outside a
        # byte expression, so require that only HL is returned.
        if w[j+3:j+7] != ["ld h,l", "ld l,0", "or l", "ld l,a"]:
            return
        if j+7 >= len(w) or not re.fullmatch(r"@\w+_ret:", w[j+7]):
            return
        tail = ["ld a,l", "ld h,e", "or a"]
        k = j+7
    else:
        if w[j:j+2] != ["ld l,(ix+4)", "ld h,(ix+5)"]:
            return
        k = j+2
        while k < len(w) and w[k] in ("add hl,hl", "ld a,l", "srl h",
                                      "sra h", "rra", "ld l,a", "rr l"):
            k += 1
        if w[k:k+2] != ["ld e,(ix+6)", "ld d,(ix+7)"]:
            return
        tail = w[j+2:k]
        if tail and tail[0] not in ("add hl,hl", "ld a,l", "srl h", "sra h"):
            return
        k += 2
    end = k
    while end < len(w) and re.fullmatch(
            r"(?:ld [adehl],[adehl]|(?:and|or|xor|sub) [adehl]|"
            r"add hl,de|sbc hl,de)", w[end]):
        end += 1
    if (end + 2 >= len(w) or not re.fullmatch(r"@\w+_ret:", w[end])
            or w[end+1:end+3] != ["pop ix", "ret"]):
        return
    # Only take ordinary expressions independent of incoming AF.
    have_a = have_carry = False
    for x in [*tail, *w[k:end]]:
        if x.startswith("ld a,") and x != "ld a,a":
            have_a = True
        elif (x == "rra" or x.endswith(",a") or x.startswith(("or ", "xor ", "and ", "sub "))):
            if not have_a and x != "or a":
                return
        if x in ("rra", "rr l", "sbc hl,de") and not have_carry:
            return
        if not x.startswith("ld "):
            have_carry = True
    ops = ["pop af", "pop hl", "pop de", "push de", "push hl", "push af", *tail]
    lines[i] = "\n".join("\t" + op.replace(" ", "\t", 1) for op in ops)
    for pos in range(i+1, k):
        lines[pos] = None
    lines[end+1] = None


def _count(lines, w, refs, i):
    """A terminal unsigned do-loop can use HL as a compare scratch.

    The word load stays inside its original fences on every iteration. A
    private copy of the counter or an invariant constant need only be
    materialized once on exit. The only exit must return the copied word.
    """
    head = w[i][:-1]
    if refs[head] != 1 or w[i+1:i+2] != ["inc bc"]:
        return
    j = i+2
    while j < len(w) and j <= i+5 and not w[j].startswith("@docond"):
        j += 1
    if j >= len(w) or not re.fullmatch(r"@docond\d+:", w[j]) or refs[w[j][:-1]]:
        return
    body = w[i+2:j]
    if body and not (len(body) == 1 and re.fullmatch(r"ld de,\d+", body[0])
                     or len(body) == 3 and body[:2] == ["ld h,b", "ld l,c"]
                     and re.fullmatch(r"ld \(\?\?auto\+\d+\),hl", body[2])):
        return
    def skip(k):
        while k < len(w) and (not w[k] or re.fullmatch(r"\?\?vol\d+:", w[k])):
            k += 1
        return k
    k = skip(j+1)
    push = k < len(w) and w[k] == "push de"
    if len(body) == 1 and not push:
        return
    load = skip(k+1) if push else k
    if load >= len(w) or not re.fullmatch(r"ld de,\(_\w+(?:\+\d+)?\)", w[load]):
        return
    cmp = skip(load+1)
    seq = ["ld a,e", "sub c", "ld a,d"] + (["pop de"] if push else []) + ["sbc a,b"]
    jump = cmp + len(seq)
    if (jump >= len(w) or w[cmp:jump] != seq
            or w[jump] not in ("jr nc,"+head, "jp nc,"+head)):
        return
    end = skip(jump+1)
    if end >= len(w) or not re.fullmatch(r"@enddo\d+:", w[end]) or refs[w[end][:-1]]:
        return
    if len(body) == 3:
        ret = ["ld hl," + body[2][3:-3]]
    else:
        ret = ["ld h,d", "ld l,e"] if body else ["ld h,b", "ld l,c"]
    last = end+1+len(ret)
    if (last+1 >= len(w) or w[end+1:last] != ret or w[last+1] != "ret"
            or not re.fullmatch(r"@\w+_ret:", w[last])):
        return
    if push:
        lines[k] = None
    lines[load] = "\tld\tHL," + lines[load].split(",", 1)[1]
    lines[cmp] = "\tor\tA\n\tsbc\tHL,BC"
    lines[cmp+1:jump] = [None]*(jump-cmp-1)
    lines[jump] = "\tjp\tNC," + lines[i].rstrip()[:-1]
    if body:
        lines[end] += "\n" + "\n".join(lines[i+2:j])
        lines[i+2:j] = [None]*len(body)


def _word_mutators(lines, w):
    """Find leaf updates *p = f(*p, arg) on two register arguments.

    For a direct address at the call site, use absolute word operations.
    Keep the same result registers and flags, including the advanced HL.
    """
    found = {}
    for i, op in enumerate(w):
        if (not re.fullmatch(r"_\w+:", op) or not i
                or not lines[i-1].startswith("; Function ")):
            continue
        if w[i+1:i+8] != ["push hl", "push de", "ld e,(hl)", "inc hl",
                           "ld d,(hl)", "ex de,hl", "pop de"]:
            continue
        j = i+8
        while j < len(w) and re.fullmatch(
                r"add hl,de|or a|sbc hl,de|ld a,[hl]|ld [hl],a|"
                r"(?:and|or|xor) (?:\d+|[de])|(?:inc|dec) hl", w[j]):
            j += 1
        if (w[j:j+5] == ["ex de,hl", "pop hl", "ld (hl),e", "inc hl", "ld (hl),d"]
                and j+6 < len(w) and re.fullmatch(r"@\w+_ret:", w[j+5])
                and w[j+6] == "ret"):
            found[lines[i].strip()[:-1]] = lines[i+8:j]
    return found


def _reuse_address(lines, w, i):
    """Reuse an indexed word address across a read/modify/write.

    Save HL before the last base addition. Repeating that addition at
    the store reproduces both BC and flags. The intervening instructions
    can only read data and use their own balanced stack temporaries.
    """
    if not re.fullmatch(r"ld hl,\((?:\?\?auto\+\d+|_\w+)\)", w[i]):
        return
    # Each level starts from HL alone. A fresh index loaded from
    # memory overwrites both halves of DE before the exchange.
    j = i+1
    while j < i+24:
        while j < len(w) and w[j] == "add hl,hl":
            j += 1
        if (j+1 >= len(w) or not re.fullmatch(r"ld bc,(?:_\w+|\?\?auto\+\d+)", w[j])
                or w[j+1:j+5] != ["add hl,bc", "ld e,(hl)", "inc hl", "ld d,(hl)"]):
            return
        j += 1
        if w[j+4:j+5] == ["push de"]:
            break
        if w[j+4:j+5] != ["ex de,hl"]:
            return
        j += 5
    else:
        return
    if j-i < 5:
        return
    depth = 0
    for k in range(j+1, min(len(w), j+40)):
        if w[k] == "push hl" and depth == 0:
            end = k+1+j-i
            if (lines[k+1:end+1] != lines[i:j+1] or w[end+1:end+5] !=
                    ["pop de", "ld (hl),e", "inc hl", "ld (hl),d"]):
                return
            lines[j] = "\tpush\tHL\n" + lines[j]
            lines[k:end+2] = ["\tex\tDE,HL", "\tpop\tHL", lines[j-1],
                              "\tadd\tHL,BC"] + [None]*(end-k-2)
            return
        if w[k] in ("push de", "push hl"):
            depth += 1
        elif w[k] in ("pop de", "pop hl") and depth:
            depth -= 1
        elif not re.fullmatch(r"ld (?:hl|bc|d|e),[()_?a-z0-9+]+|inc hl|ex de,hl|"
                              r"(?:add|sbc) hl,(?:hl|bc|de)|or a", w[k]):
            return


def optimize(code, *, inline=True):
    lines = code.splitlines()
    w = [_words(line) for line in lines]
    refs = Counter(s.split(",")[-1].split()[-1] for s in w
                   if s.startswith(("jp ", "jr ", "djnz ")))
    mutators = _word_mutators(lines, w) if inline else {}
    for i, word in enumerate(w):
        if lines[i] is None:
            continue
        if word.startswith("ld hl,("):
            _reuse_address(lines, w, i)
        if (mutators and i and word.startswith("call _")
                and re.fullmatch(r"ld hl,\?\?auto\+\d+", w[i-1])):
            ops = mutators.get(lines[i].split()[-1])
            if ops is not None:
                addr = lines[i-1].split(",")[-1]
                lines[i-1] = f"\tld\tHL,({addr})"
                lines[i] = "\n".join([*ops, f"\tld\t({addr}),HL",
                                      "\tex\tDE,HL", f"\tld\tHL,{addr}+1"])
        if word == "push ix":
            _leaf(lines, w, i)
        elif re.fullmatch(r"@do\d+:", word):
            _count(lines, w, refs, i)
    return "\n".join(line for line in lines if line is not None)
