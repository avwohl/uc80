"""Share repeated straight-line Z80 instructions in the size preset."""

from collections import defaultdict
import re

from upeepz80.z80 import effect
from upeepz80.peephole import _Code

from . import optnone
from .asm_dce import is_asm_begin, is_asm_end
from .z80_intrinsics import BARRIER_BEGIN, BARRIER_END


_INITIAL_LIMIT = 10
_MERGE_LIMIT = 32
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


def _saving(size, count):
    # Each copy becomes a three-byte CALL. The shared body needs one RET.
    return (size - 3) * count - size - 1


def _extend(runs, candidates):
    """Extend repeated prefixes only. Bound the work on long uniform runs."""
    following = {a[0]: b for run in runs for a, b in zip(run, run[1:])}
    level = {key: sites for key, sites in candidates.items()
             if len(key[0]) == _INITIAL_LIMIT and len(sites) > 1}
    for _ in range(_INITIAL_LIMIT, _MERGE_LIMIT):
        if not level:
            break
        longer = defaultdict(list)
        for (code, size), sites in level.items():
            for site in sites:
                if site[-1] in following:
                    index, op, length = following[site[-1]]
                    longer[code + (op,), size + length].append(site + (index,))
        level = {key: sites for key, sites in longer.items() if len(sites) > 1}
        candidates.update(level)


def _replacement(key, sites, choices, owner):
    """Return the new calls and all the old calls they can replace."""
    selected = []
    removed = defaultdict(set)
    last = -1
    for site in sites:
        if site[0] <= last:
            continue
        overlaps = {owner[i] for i in site if i in owner}
        # Each new call must cover a distinct old call in the same run.
        if not any(copy[0] >= site[0] for _, copy in overlaps):
            continue
        selected.append(site)
        last = site[-1]
        for old, copy in overlaps:
            removed[old].add(copy)

    gain = _saving(key[1], len(selected))
    if gain <= 0:
        return None
    for old, lost in removed.items():
        # Put the remaining copies back inline if the helper no longer pays.
        count = len(choices[old])
        if _saving(old[1], count - len(lost)) <= 0:
            lost.update(choices[old])
            gain -= _saving(old[1], count)
        else:
            gain -= (old[1] - 3) * len(lost)
    fewer_calls = sum(map(len, removed.values())) > len(selected)
    if gain > 0 or (gain == 0 and fewer_calls):
        return selected, removed
    return None


def _merge(runs, candidates, choices):
    """Replace overlapping groups only when the whole plan improves."""
    _extend(runs, candidates)
    owner = {i: (key, site) for key, sites in choices.items()
             for site in sites for i in site}
    for key, sites in _ranked(candidates):
        if key in choices:
            continue
        replacement = _replacement(key, sites, choices, owner)
        if not replacement:
            continue
        selected, removed = replacement
        for old, lost in removed.items():
            for site in lost:
                for i in site:
                    del owner[i]
            choices[old] = [s for s in choices[old] if s not in lost]
            if not choices[old]:
                del choices[old]
        choices[key] = selected
        for site in selected:
            for i in site:
                owner[i] = key, site


def _ranked(candidates):
    profitable = [(key, sites) for key, sites in candidates.items()
                  if _saving(key[1], len(sites)) > 0]
    return sorted(profitable, key=lambda item: -_saving(item[0][1], len(item[1])))


def pick_blocks(lines, frozen=(), *, merge=True):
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
            for index, instruction, length in run[start:start + _INITIAL_LIMIT]:
                indices += (index,)
                key += (instruction,)
                size += length
                if size >= 7 and len(indices) >= 3:
                    candidates[key, size].append(indices)

    used = set()
    choices = {}
    for key, occurrences in _ranked(candidates):
        disjoint = []
        last = -1
        for occurrence in occurrences:
            if occurrence[0] > last and used.isdisjoint(occurrence):
                disjoint.append(occurrence)
                last = occurrence[-1]
        if _saving(key[1], len(disjoint)) > 0:
            choices[key] = disjoint
            for occurrence in disjoint:
                used.update(occurrence)
    if choices and merge:
        _merge(runs, candidates, choices)
    return [(code, sites) for (code, _), sites in choices.items()]


def shrink(code, insert_index, *, merge=True):
    lines = code.split("\n")
    end = insert_index(lines)
    # Shares the layout analysis used by the peephole optimizer, including
    # code addressed by numerical jumps, label arithmetic, and inline data.
    layout = _Code(lines)
    frozen = layout.frozen | layout.offset_entries
    blocks = pick_blocks(lines[:end], frozen, merge=merge)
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
