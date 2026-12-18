"""Keep a 32-bit automatic in DEHL across a counted loop.

After BC allocation, a shift/update loop may still round-trip a long
through memory every iteration. Lift the load, sink the store and use
the individual register bytes for tests and conditional updates. Admit
only single-entry loops with known register effects and no other memory
references. The exit must reload both pairs, killing any counter scratch.
"""

import re

_HEADER = re.compile(r"(@FORB\d+):")
_BRANCH = re.compile(r"\tj[pr]\t(?:N?[ZC],)?(@\w+)")
_UPDATE = re.compile(r"\t(?:(?:add|adc)\tHL,HL|(?:rl|rr|sla|sra|srl)\t[DEHL])")
_IMMEDIATE = re.compile(r"\t(?:xor|and|or|cp|sub)\t\d+")


def _promote(lines, start, end, slot):
    kind, base = slot
    if kind == "ix":
        addresses = [f"(IX{base+i:+d})" for i in range(4)]
        pairs = list(zip("LHED", addresses))
    else:
        addresses = [f"(??AUTO+{base+i})" for i in range(4)]
        pairs = [("HL", addresses[0]), ("DE", addresses[2])]
    load = [f"\tld\t{reg},{addr}" for reg, addr in pairs]
    store = [f"\tld\t{addr},{reg}" for reg, addr in pairs]
    begin = start + 1 + len(load)
    if (lines[start+1:begin] != load or lines[end+2:end+2+len(load)] != load
            or not re.fullmatch(r"@ENDFOR\d+:", lines[end+1])):
        return
    # The accumulator must pass straight through the opening update.
    pos = begin
    while pos < end and _UPDATE.fullmatch(lines[pos]):
        pos += 1
    if pos == begin or lines[pos:pos+len(store)] != store:
        return
    # BC is the counter. Its scratch copy in HL must die on both edges.
    tail = lines[end-9:end]
    if (len(tail) != 9 or tail[:6] != ["\tld\tH,B", "\tld\tL,C", "\tinc\tHL",
                                       "\tld\tB,H", "\tld\tC,L", "\tld\tA,L"]
            or not re.fullmatch(r"\tsub\t\d+", tail[6])
            or tail[7] != "\tld\tA,H" or not re.fullmatch(r"\tsbc\tA,\d+", tail[8])):
        return
    byte_ops = {}
    for reg, addr in zip("LHED", addresses):
        byte_ops[f"\tld\tA,{addr}"] = f"\tld\tA,{reg}"
        byte_ops[f"\tld\t{addr},A"] = f"\tld\t{reg},A"
        for bit in range(8):
            byte_ops[f"\tbit\t{bit},{addr}"] = f"\tbit\t{bit},{reg}"
    body = lines[pos+len(store):end-9]
    labels = {s[:-1]: i for i, s in enumerate(body) if s.endswith(":")}
    # No jumps into the loop except the back edge itself. Include references
    # from jump tables and the rest of the function.
    targets = set(labels) | {lines[start][:-1]}
    for line in lines[:start] + lines[end+1:]:
        if targets.intersection(re.findall(r"@\w+", line)):
            return
    updated = []
    for i, line in enumerate(body):
        if line in byte_ops:
            line = byte_ops[line]
        elif not (line.endswith(":") or _IMMEDIATE.fullmatch(line)):
            branch = _BRANCH.fullmatch(line)
            if not branch or labels.get(branch[1], -1) <= i:
                return
        updated.append(line)
    count = ["\tinc\tBC", "\tld\tA,C", tail[6], "\tld\tA,B", tail[8], lines[end]]
    prefix = load
    # DJNZ leaves flags alone. Use it only if the first instruction
    # overwrites carry before it can be consumed on the next iteration.
    if (start > 0 and lines[start-1] == "\tld\tBC,0"
            and lines[begin].split()[0] in ("add", "sla", "srl", "sra")
            and tail[8] == "\tsbc\tA,0" and len(updated) + pos - start < 32):
        limit = int(tail[6].split()[-1])
        if 1 <= limit <= 255:
            # No BC access in the body. Count down in B, restoring BC,
            # A and the exact final compare flags on the fallthrough.
            prefix = [f"\tld\tB,{limit}"] + load
            count = [f"\tdjnz\t{lines[start][:-1]}", f"\tld\tBC,{limit}",
                     *count[1:-1]]
    return prefix + [lines[start]] + lines[begin:pos] + updated + count + store


def promote(lines, slots):
    """Return the rewritten lines, or the original list if no loop qualifies."""
    if not slots:
        return lines
    for start in range(len(lines) - 2, -1, -1):
        head = _HEADER.fullmatch(lines[start])
        if not head:
            continue
        load = lines[start+1]
        match = re.fullmatch(r"\tld\tHL,\(\?\?AUTO\+(\d+)\)", load)
        if match:
            slot = ("auto", int(match[1]))
        else:
            match = re.fullmatch(r"\tld\tL,\(IX([+-]\d+)\)", load)
            if not match:
                continue
            slot = ("ix", int(match[1]))
        if slot not in slots:
            continue
        for end in range(start + 15, len(lines) - 3):
            if lines[end] in (f"\tjp\tC,{head[1]}", f"\tjr\tC,{head[1]}"):
                result = _promote(lines, start, end, slot)
                if result is not None:
                    lines = lines[:start] + result + lines[end+1:]
                break
    return lines
