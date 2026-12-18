"""Share repeated straight-line Z80 instructions in the size preset."""

from collections import defaultdict
import re

from upeepz80.z80 import effect
from upeepz80.peephole import _Code

from . import optnone
from .asm_dce import is_asm_begin, is_asm_end
from .z80_intrinsics import BARRIER_BEGIN, BARRIER_END


_OPS = frozenset(("ld", "inc", "dec", "add", "adc", "sub", "sbc", "and", "or", "xor", "cp",
                  "ex", "cpl", "neg", "scf", "ccf", "bit", "res", "set", "rlca", "rrca",
                  "rla", "rra", "rl", "rr", "sla", "sra", "srl", "rlc", "rrc"))
_RELOCATION_OR_MACHINE_STATE = re.compile(r"\$|\b(?:sp|i|r)\b", re.IGNORECASE)
_LABEL = re.compile(r"^\s*(@uc80_outline_\d+)\s*:", re.IGNORECASE)


def _instruction(line):
    text = line.split(";", 1)[0].strip()
    if "'" in text or '"' in text:
        return None
    parts = text.split(None, 1)
    op = parts[0].lower()
    if op not in _OPS:
        return None
    operands = parts[1] if len(parts) == 2 else ""
    operands = ",".join(part.strip() for part in operands.split(","))
    if _RELOCATION_OR_MACHINE_STATE.search(operands):
        return None
    info = effect(op, operands)
    if info.flow != "next" or info.stack != 0 or not info.size:
        return None
    return (op, operands), info.size


def pick_blocks(lines, frozen=()):
    """Find profitable, nonoverlapping groups of equal instruction runs."""
    known = False
    blocked = 0
    runs = []
    current = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("; Function "):
            known = True
        if is_asm_begin(line) or stripped == BARRIER_BEGIN or optnone.is_begin(line):
            blocked += 1
        elif is_asm_end(line) or stripped == BARRIER_END or optnone.is_end(line):
            blocked -= 1
            continue
        elif not stripped or stripped.startswith(";"):
            continue
        info = (_instruction(line) if known and not blocked
                and i not in frozen and line[0] in " \t" else None)
        if info is not None:
            current.append((i, *info))
        elif current:
            runs.append(current)
            current = []
    if current:
        runs.append(current)

    candidates = defaultdict(list)
    for run in runs:
        for start in range(len(run) - 2):
            key = ()
            indices = ()
            size = 0
            for index, instruction, length in run[start:start + 10]:
                indices += (index,)
                key += (instruction,)
                size += length
                if size >= 7 and len(indices) >= 3:
                    candidates[key, size].append(indices)

    def saving(size, count):
        return (size - 3) * count - size - 1

    used = set()
    choices = []
    for (code, size), occurrences in sorted(
            candidates.items(),
            key=lambda item: -saving(item[0][1], len(item[1]))):
        if saving(size, len(occurrences)) <= 0:
            break
        disjoint = []
        last = -1
        for occurrence in occurrences:
            if occurrence[0] > last and used.isdisjoint(occurrence):
                disjoint.append(occurrence)
                last = occurrence[-1]
        if saving(size, len(disjoint)) > 0:
            choices.append((code, disjoint))
            for occurrence in disjoint:
                used.update(occurrence)
    return choices


def shrink(code, insert_index):
    lines = code.split("\n")
    end = insert_index(lines)
    # Shares the layout analysis used by the peephole optimizer, including
    # code addressed by numerical jumps, label arithmetic, and inline data.
    layout = _Code(lines)
    frozen = layout.frozen | layout.offset_entries
    blocks = pick_blocks(lines[:end], frozen)
    if not blocks:
        return code
    used_names = {m[1].lower() for line in lines if (m := _LABEL.match(line))}
    number = 0
    helpers = ["\tcseg", "; Shared instruction sequences"]
    for instructions, occurrences in blocks:
        while (label := f"@uc80_outline_{number}") in used_names:
            number += 1
        number += 1
        helpers.append(f"{label}:")
        for op, operands in instructions:
            helpers.append(f"\t{op}\t{operands}" if operands else f"\t{op}")
        helpers.append("\tret")
        for start, *rest in occurrences:
            lines[start] = f"\tcall\t{label}"
            for i in rest:
                lines[i] = None
    lines[end:end] = helpers
    return "\n".join(line for line in lines if line is not None)
