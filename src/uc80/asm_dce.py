"""Assembly-level dead code elimination for Z80.

Removes unreachable code from assembly output by tracing reachability
from entry points (main and PUBLIC functions).
"""

import re
from dataclasses import dataclass, field

from .markers import marker_kind
from . import optnone as optnone_module

# Inline-assembly region markers.  They bracket every basic `asm("...")`
# block in the emitted .mac and are load-bearing in three modules:
# codegen writes them (it imports them from here), main.py splits the
# peephole optimizer's input on them, and the DCE below treats what lies
# between them as one opaque region that is never split, reordered or
# dropped.  They are ordinary MACRO-80 comments, so um80 ignores them.
#
# File-scope asm gets its own opening marker because the DCE has to treat
# it differently: it has no enclosing function to inherit reachability
# from, so it becomes a synthetic block that is always live.  A block of
# asm *inside* a function must NOT be pinned that way - it has to die with
# the function, or a deleted function's asm would be left stranded between
# two live functions where the previous one can fall into it.
ASM_BEGIN_MARKER = "; __UC80_ASM_BEGIN__"
ASM_BEGIN_FILE_MARKER = "; __UC80_ASM_BEGIN__ FILE-SCOPE"
ASM_END_MARKER = "; __UC80_ASM_END__"

# The ROM target puts const data in CSEG.  This comment line, followed by
# `cseg`, opens that region; it ends at the next segment directive.  Without
# the marker the DCE would read the data labels as code blocks.
ROM_DATA_MARKER = "; __UC80_ROMDATA__"


def is_asm_begin(line: str) -> bool:
    """True if `line` opens an inline-asm region (either kind)."""
    stripped = line.strip()
    return stripped in (ASM_BEGIN_MARKER, ASM_BEGIN_FILE_MARKER)


def is_asm_end(line: str) -> bool:
    """True if `line` closes an inline-asm region."""
    return line.strip() == ASM_END_MARKER


# A label inside a line of code: not part of a longer name and not after
# "?" or "@" (a prefix belongs to the label).  Equal to the former
# per-label test (?<![a-zA-Z0-9_?@])LABEL(?![a-zA-Z0-9_]) for every label.
_TOKEN_RE = re.compile(r'(?<![A-Za-z0-9_?@])[@?]*[A-Za-z0-9_]+')


@dataclass
class AsmBlock:
    """A block of assembly code starting at a label."""
    label: str
    lines: list[str] = field(default_factory=list)
    successors: set[str] = field(default_factory=set)  # Labels this block can jump to
    is_public: bool = False
    is_entry: bool = False  # main or address-taken
    has_asm: bool = False  # contains a user inline-asm region
    is_asm_region: bool = False  # synthetic block holding file-scope asm


@dataclass
class DataBlock:
    """A block of data in DSEG starting at a label."""
    label: str
    lines: list[str] = field(default_factory=list)
    is_public: bool = False
    rom: bool = False  # in the CSEG data region of the ROM target


class AssemblyDCE:
    """Dead code elimination for Z80 assembly."""

    def __init__(self):
        self.blocks: dict[str, AsmBlock] = {}
        self.data_blocks: dict[str, DataBlock] = {}
        self.public_labels: set[str] = set()
        self.public_data_labels: set[str] = set()
        self.extrn_labels: set[str] = set()
        self.header_lines: list[str] = []
        self.footer_lines: list[str] = []
        self.dseg_lines: list[str] = []
        self.rom_lines: list[str] = []     # CSEG data region (ROM target)
        self.common_labels: set[str] = set()
        self.keep_labels: set[str] = set()
        self.export_common = False
        self.common_lines: list[str] = []  # COMMON segment lines (BSS)
        self.current_segment = "CSEG"
        self._explicit_entry = False  # True when caller provides entry points
        self._asm_counter = 0  # Names the synthetic file-scope asm blocks

    def eliminate_dead_code(self, asm_text: str, entry_points: set[str] | None = None,
                            extra_entry_points: set[str] | None = None,
                            keep_labels: set[str] | None = None,
                            export_common: bool = False) -> str:
        """Remove unreachable code and data from assembly.

        Args:
            asm_text: The assembly source text
            entry_points: Set of entry point labels. If None, uses _main and all PUBLIC.
            extra_entry_points: Additional entry points, unioned with whichever
                set is used above. Unlike `entry_points` these do not switch on
                explicit-entry (whole-program) mode, so the default
                PUBLIC-data preservation rule is unchanged. Used for labels
                defined by hand-written assembly, whose reachability uc80
                cannot infer.

        Returns:
            Assembly with dead code and data removed.
        """
        self.keep_labels = set(keep_labels or ())
        self.export_common = export_common
        self._parse_assembly(asm_text)

        # Determine entry points
        if entry_points is not None:
            self._explicit_entry = True
            entry_points = set(entry_points)  # don't mutate the caller's set
        else:
            entry_points = set()
            if "_main" in self.blocks:
                entry_points.add("_main")
            # All PUBLIC labels are potential entry points
            entry_points.update(self.public_labels)
        if extra_entry_points:
            entry_points |= extra_entry_points
        entry_points |= self.keep_labels

        # Find reachable code blocks
        reachable_code = self._find_reachable(entry_points)

        # Find referenced data blocks
        referenced_data = self._find_referenced_data(reachable_code)

        # Rebuild assembly with only reachable blocks and referenced data
        return self._rebuild_assembly(reachable_code, referenced_data)

    def _parse_assembly(self, asm_text: str) -> None:
        """Parse assembly into blocks."""
        lines = asm_text.splitlines()

        current_block: AsmBlock | None = None
        in_header = True
        in_dseg = False
        in_common = False
        in_asm = False
        in_rom = False
        rom_pending = False

        for line in lines:
            stripped = line.strip()
            upper = stripped.upper()

            # User inline-asm region: opaque.  Checked before everything
            # else so that nothing inside it is interpreted - a label does
            # not split a block (and so cannot be dropped on its own), a
            # PUBLIC/EXTRN is not hoisted into the header, and a segment
            # directive is left where the author put it.
            if not in_asm and is_asm_begin(line):
                in_asm = True
                in_header = False
                if stripped == ASM_BEGIN_FILE_MARKER or current_block is None:
                    # File-scope asm: no enclosing function to inherit
                    # reachability from, so it becomes a synthetic block
                    # that is always an entry point.
                    if current_block is not None:
                        self.blocks[current_block.label] = current_block
                    self._asm_counter += 1
                    label = f"??ASM{self._asm_counter}"
                    current_block = AsmBlock(label=label, lines=[],
                                             is_entry=True, is_asm_region=True,
                                             has_asm=True)
                    self.blocks[label] = current_block
                current_block.has_asm = True
                current_block.lines.append(line)
                continue
            if in_asm:
                current_block.lines.append(line)
                self._analyze_control_flow(stripped, current_block)
                # uc80 cannot know how hand-written assembly reaches its
                # targets (computed jumps, address-taken labels), so every
                # identifier in it counts as a possible successor.  This can
                # only keep too much code, never delete live code.
                code_part = '' if stripped.startswith(';') else line.split(';')[0]
                for token in re.findall(
                        r'(?<![A-Za-z0-9_?@])(\@?\?*[A-Za-z_][A-Za-z0-9_]*)',
                        code_part):
                    current_block.successors.add(token)
                if is_asm_end(line):
                    in_asm = False
                    if current_block.is_asm_region:
                        current_block = None
                continue

            # The CSEG data region of the ROM target (see ROM_DATA_MARKER)
            if stripped == ROM_DATA_MARKER:
                if current_block:
                    self.blocks[current_block.label] = current_block
                    current_block = None
                rom_pending = True
                continue

            # Track segment changes
            if upper == 'DSEG':
                in_rom = False
                in_dseg = True
                in_common = False
                self.current_segment = "DSEG"
                if current_block:
                    self.blocks[current_block.label] = current_block
                    current_block = None
                continue
            elif upper == 'CSEG':
                if rom_pending:
                    rom_pending = False
                    in_rom = True
                    in_dseg = False
                    in_common = False
                    self.current_segment = "CSEG"
                    continue
                in_rom = False
                in_dseg = False
                in_common = False
                self.current_segment = "CSEG"
                if in_header:
                    self.header_lines.append(line)
                continue
            elif upper.startswith('COMMON'):
                in_rom = False
                in_common = True
                in_dseg = False
                self.current_segment = "COMMON"
                if current_block:
                    self.blocks[current_block.label] = current_block
                    current_block = None
                self.common_lines.append(line)
                continue

            # Collect COMMON content separately (BSS - always preserved)
            if in_common:
                self.common_lines.append(line)
                m = re.match(r'^(\@?\?*\w+):', line)
                if m:
                    self.common_labels.add(m.group(1))
                continue

            # Collect the ROM data region separately
            if in_rom:
                self.rom_lines.append(line)
                continue

            # Collect DSEG content separately
            if in_dseg:
                self.dseg_lines.append(line)
                continue

            # Track PUBLIC declarations - always preserve
            match = re.match(r'\s*PUBLIC\s+(.+)', line, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]
                self.public_labels.update(labels)
                # Always add PUBLIC to header (they need to be at the top)
                self.header_lines.append(line)
                continue

            # Track EXTRN declarations - always preserve in header
            # (they may appear anywhere in the source but need to be at top of output)
            match = re.match(r'\s*EXTRN\s+(.+)', line, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]
                self.extrn_labels.update(labels)
                # Always add to header_lines to preserve them
                self.header_lines.append(line)
                continue

            # Check for END directive
            if upper == 'END' or upper.startswith('END\t') or upper.startswith('END '):
                if current_block:
                    self.blocks[current_block.label] = current_block
                self.footer_lines.append(line)
                continue

            # EQU constants - always preserve in header
            if '\tEQU\t' in upper or ' EQU ' in upper:
                self.header_lines.append(line)
                continue

            # Header directives
            if upper in ('.Z80', '') or upper.startswith(';'):
                if in_header and current_block is None:
                    self.header_lines.append(line)
                elif current_block:
                    current_block.lines.append(line)
                continue

            # Check for label
            match = re.match(r'^(\@?\?*\w+):', line)
            if match:
                label = match.group(1)
                in_header = False

                # The ``;#line`` debug markers just before a label are for the
                # code after the label: they go with its block, so that
                # they stay when a dead block before it goes (the position
                # is the same, a label is not a byte).
                moved: list[str] = []
                if current_block:
                    while current_block.lines and marker_kind(
                            current_block.lines[-1]) == "line":
                        moved.append(current_block.lines.pop())
                    moved.reverse()

                # Save previous block
                if current_block:
                    self.blocks[current_block.label] = current_block

                # Start new block
                current_block = AsmBlock(
                    label=label,
                    lines=[line] + moved,
                    is_public=label in self.public_labels
                )

                # Check if this is an entry point
                if label == "_main" or label in self.public_labels:
                    current_block.is_entry = True

                continue

            # Regular instruction - add to current block
            if current_block:
                current_block.lines.append(line)

                # Track control flow
                self._analyze_control_flow(stripped, current_block)
            elif in_header:
                self.header_lines.append(line)

        # Save final block
        if current_block:
            self.blocks[current_block.label] = current_block

        # Parse DSEG (and the ROM data region) into data blocks
        self._parse_data_blocks(self.dseg_lines, False)
        self._parse_data_blocks(self.rom_lines, True)

    def _parse_data_blocks(self, data_lines: list[str], rom: bool) -> None:
        """Parse DSEG lines (or the ROM data region) into data blocks."""
        current_data: DataBlock | None = None
        pending_public: set[str] = set()
        alignment_lines = []

        for line in data_lines:
            stripped = line.strip()
            if re.match(r"\.ALIGN\s", stripped, re.IGNORECASE):
                alignment_lines.append(line)
                continue

            # Track PUBLIC declarations in DSEG
            match = re.match(r'\s*PUBLIC\s+(.+)', line, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]
                pending_public.update(labels)
                self.public_data_labels.update(labels)
                # The declaration is not kept with the block before it (a
                # dead block would take it along); it is written again
                # in front of the block it names.
                continue

            # Check for label (with optional colon)
            # Patterns: "label:" or "label:\tDS 2" or "label\tDW 0"
            # Note: Labels may have @ or multiple ? prefixes (e.g., ??AUTO)
            match = re.match(r'^(\@?\?*\w+):?\s*(DS|DW|DB)?', line)
            if match and (match.group(2) or line.strip().endswith(':')):
                label = match.group(1)

                # Save previous block
                if current_data:
                    self.data_blocks[current_data.label] = current_data

                # Start new block
                is_pub = label in pending_public or label in self.public_data_labels
                block_lines = [*alignment_lines, line]
                alignment_lines.clear()
                if label in pending_public:
                    block_lines.insert(0, f"\tpublic\t{label}")
                current_data = DataBlock(
                    label=label,
                    lines=block_lines,
                    is_public=is_pub,
                    rom=rom
                )
                pending_public.discard(label)
                continue

            # Regular line (data, comment, etc.) - add to current block
            if current_data:
                current_data.lines.append(line)

        # Save final block
        if current_data:
            self.data_blocks[current_data.label] = current_data

    def _find_referenced_data(self, reachable_code: set[str]) -> set[str]:
        """Find all data labels referenced by reachable code and other data."""
        referenced: set[str] = set()

        # Collect all lines from reachable code blocks
        for label in reachable_code:
            if label not in self.blocks:
                continue
            block = self.blocks[label]
            for line in block.lines:
                # Skip full comment lines (may start with whitespace)
                stripped = line.strip()
                if stripped.startswith(';'):
                    continue
                # Remove inline comments before checking for references
                code_part = line
                if ';' in code_part:
                    code_part = code_part[:code_part.index(';')]

                # Look for references to data labels
                referenced.update(
                    t for t in _TOKEN_RE.findall(code_part)
                    if t in self.data_blocks)

        # Preserve PUBLIC data labels only in non-explicit mode
        # (when explicit entry points are given, we're in whole-program mode
        # and data should only survive if actually referenced by live code)
        if not self._explicit_entry:
            for data_label in self.data_blocks:
                if self.data_blocks[data_label].is_public:
                    referenced.add(data_label)

        # Objects the user asked to keep (#pragma uc80 keep / public)
        referenced |= self.keep_labels & set(self.data_blocks)

        # Data referenced from other data (worklist: each block is
        # scanned once, so the cost is linear in the size of the data).
        work = [l for l in referenced if l in self.data_blocks]
        while work:
            data_block = self.data_blocks[work.pop()]
            for line in data_block.lines:
                # Skip comments
                if line.strip().startswith(';'):
                    continue
                code_part = line
                if ';' in code_part:
                    code_part = code_part[:code_part.index(';')]
                for tok in _TOKEN_RE.findall(code_part):
                    if tok in self.data_blocks and tok not in referenced:
                        referenced.add(tok)
                        work.append(tok)

        return referenced

    def _analyze_control_flow(self, line: str, block: AsmBlock) -> None:
        """Analyze a line for control flow targets."""
        # Strip trailing comments before matching control flow
        code = line.split(';')[0].rstrip() if ';' in line else line

        # CALL instruction
        match = re.match(r'\s*CALL\s+(\@?\?*\w+)', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

        # Unconditional JP
        match = re.match(r'\s*JP\s+(\@?\?*\w+)\s*$', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

        # Conditional JP
        match = re.match(r'\s*JP\s+\w+,\s*(\@?\?*\w+)', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

        # JR instructions
        match = re.match(r'\s*JR\s+(\@?\?*\w+)\s*$', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

        match = re.match(r'\s*JR\s+\w+,\s*(\@?\?*\w+)', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

        # DJNZ
        match = re.match(r'\s*DJNZ\s+(\@?\?*\w+)', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

        # DW with label reference (jump tables)
        match = re.match(r'\s*DW\s+(\@?\?*\w+)', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

        # LD reg,label (address-taken labels, e.g. LD DE,@SWTAB)
        match = re.match(r'\s*LD\s+\w+,\s*(\@\w+)', code, re.IGNORECASE)
        if match:
            target = match.group(1)
            block.successors.add(target)
            return

    def _find_reachable(self, entry_points: set[str]) -> set[str]:
        """Find all blocks reachable from entry points."""
        reachable: set[str] = set()
        worklist = list(entry_points)
        # File-scope asm is always live: uc80 cannot tell whether it is
        # reached, and dropping hand-written code is a silent miscompile.
        worklist += [label for label, block in self.blocks.items()
                     if block.is_asm_region]

        # A function under optnone (docs/optnone.md) is whole: one live block
        # of its ;#noopt region makes every block of the region live.
        groups = optnone_module.noopt_groups(
            [(lb, blk.lines) for lb, blk in self.blocks.items()])
        pending = list(worklist)
        while True:
            self._explore(pending, reachable)
            more = []
            for g in groups:
                if g & reachable:
                    more.extend(sorted(g - reachable))
            if not more:
                return reachable
            pending = more

    def _explore(self, worklist: list, reachable: set) -> None:
        """Follow the jumps and the fall-through from ``worklist``."""
        while worklist:
            label = worklist.pop()
            if label in reachable:
                continue
            if label not in self.blocks:
                continue  # External or undefined

            reachable.add(label)
            block = self.blocks[label]

            # Add all successors
            for succ in block.successors:
                if succ not in reachable:
                    worklist.append(succ)

            # Fall-through to next block (if no unconditional jump/ret at
            # end).  A file-scope asm region is pinned live on its own, so
            # it must not drag the function that follows it in with it.
            if (not block.is_asm_region
                    and not self._block_ends_with_terminator(block)):
                # Find next block in source order
                next_label = self._find_next_block(label)
                if next_label and next_label not in reachable:
                    worklist.append(next_label)

    def _block_ends_with_terminator(self, block: AsmBlock) -> bool:
        """Check if block ends with unconditional control transfer."""
        if block.has_asm and not block.is_asm_region:
            # A block holding hand-written asm: the asm may end in a
            # computed jump (`jp (hl)`), which this scan reads as an
            # unconditional terminator, and the code after it - including
            # the function's own epilogue - would then be deleted.  Never
            # claim a terminator for such a block.
            return False
        for line in reversed(block.lines):
            stripped = line.strip()
            # Strip trailing comments
            if ';' in stripped:
                stripped = stripped[:stripped.index(';')].rstrip()
            stripped = stripped.upper()
            if not stripped:
                continue
            # Unconditional terminators
            # RET alone is unconditional, RET Z/NZ/C/NC/PE/PO/P/M are conditional
            # RETI and RETN end a block as well: an interrupt function
            # ends in one of them, and the function after it is not
            # reached by falling through.
            if stripped in ('RET', 'RETI', 'RETN'):
                return True
            # JP (HL) or JP (IX) or JP (IY) are unconditional
            if stripped.startswith('JP\t(') or stripped.startswith('JP ('):
                return True
            # JP label (no condition) is unconditional
            if stripped.startswith('JP\t') or stripped.startswith('JP '):
                rest = stripped[3:].strip()
                # Check if first part is a condition code
                conds = ('Z,', 'NZ,', 'C,', 'NC,', 'PE,', 'PO,', 'P,', 'M,')
                if not any(rest.startswith(c) for c in conds):
                    return True
            # JR label (no condition) is unconditional
            if stripped.startswith('JR\t') or stripped.startswith('JR '):
                rest = stripped[3:].strip()
                conds = ('Z,', 'NZ,', 'C,', 'NC,')
                if not any(rest.startswith(c) for c in conds):
                    return True
            # Any other instruction - not a terminator
            return False
        return False

    def _find_next_block(self, label: str) -> str | None:
        """Find the block that follows the given label in source order."""
        labels = list(self.blocks.keys())
        try:
            idx = labels.index(label)
            if idx + 1 < len(labels):
                return labels[idx + 1]
        except ValueError:
            pass
        return None

    def _rebuild_assembly(self, reachable_code: set[str], referenced_data: set[str]) -> str:
        """Rebuild assembly with only reachable blocks and referenced data."""
        lines = []

        # Compute surviving labels for filtering PUBLIC/EXTRN
        surviving = reachable_code | referenced_data
        # A COMMON (BSS) label has no block of its own; its PUBLIC survives
        # when the user asked to keep it.
        surviving |= self.keep_labels & self.common_labels
        if self.export_common:
            surviving |= self.common_labels & self.public_labels
        # EQU constants are always preserved (they're in header_lines),
        # so their PUBLIC declarations should survive too
        for line in self.header_lines:
            m = re.match(r'^(\@?\?*\w+)\s+EQU\s', line, re.IGNORECASE)
            if m:
                surviving.add(m.group(1))

        # All labels defined by eliminated blocks (for EXTRN cleanup)
        eliminated_defined = set()
        for label in self.blocks:
            if label not in reachable_code:
                eliminated_defined.add(label)
        for label in self.data_blocks:
            if label not in referenced_data:
                eliminated_defined.add(label)

        # Header — filter PUBLIC/EXTRN for eliminated blocks
        for line in self.header_lines:
            match = re.match(r'\s*PUBLIC\s+(.+)', line, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]
                kept = [l for l in labels if l in surviving]
                if kept:
                    lines.append(f"\tPUBLIC\t{','.join(kept)}")
                continue
            match = re.match(r'\s*EXTRN\s+(.+)', line, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]
                # Remove labels that were defined by now-eliminated blocks
                kept = [l for l in labels if l not in eliminated_defined]
                if kept:
                    lines.append(f"\tEXTRN\t{','.join(kept)}")
                continue
            lines.append(line)

        # Reachable code blocks in original order
        # The ``;#endfunc`` and ``;#endinline`` markers of a dead block stay
        # when their opening marker stays: a function that ends in an endless
        # loop has a dead epilogue block, and the debug info needs the end.
        open_funcs: list[str] = []
        open_inline = 0
        for label, block in self.blocks.items():
            if label in reachable_code:
                lines.extend(block.lines)
                for ln in block.lines:
                    kind = marker_kind(ln)
                    if kind == "func":
                        open_funcs.append(ln.split()[1])
                    elif kind == "endfunc":
                        if open_funcs:
                            open_funcs.pop()
                    elif kind == "inline":
                        open_inline += 1
                    elif kind == "endinline":
                        open_inline = max(0, open_inline - 1)
            else:
                for ln in block.lines:
                    kind = marker_kind(ln)
                    if kind == "endinline" and open_inline:
                        open_inline -= 1
                        lines.append(ln)
                    elif (kind == "endfunc" and open_funcs
                          and ln.split()[1:2] == open_funcs[-1:]):
                        open_funcs.pop()
                        lines.append(ln)

        # ROM data (CSEG) - only include referenced data blocks
        rom_blocks = [b for lb, b in self.data_blocks.items()
                      if b.rom and lb in referenced_data]
        if rom_blocks:
            lines.append("")
            lines.append("\tCSEG")
            for data_block in rom_blocks:
                lines.extend(data_block.lines)

        # DSEG - only include referenced data blocks
        ram_blocks = [b for lb, b in self.data_blocks.items()
                      if not b.rom and lb in referenced_data]
        if ram_blocks:
            lines.append("")
            lines.append("\tDSEG")
            for data_block in ram_blocks:
                lines.extend(data_block.lines)

        # COMMON segment (BSS) - always preserved
        if self.common_lines:
            lines.append("")
            lines.extend(self.common_lines)

        # Footer (END)
        if self.footer_lines:
            lines.append("")
            lines.extend(self.footer_lines)

        return '\n'.join(lines)


def eliminate_dead_code(asm_text: str, entry_points: set[str] | None = None,
                        extra_entry_points: set[str] | None = None,
                        keep_labels: set[str] | None = None,
                        export_common: bool = False) -> str:
    """Remove unreachable code from assembly.

    Args:
        asm_text: The assembly source text
        entry_points: Set of entry point labels. If None, uses _main and all PUBLIC.
        extra_entry_points: Extra entry points added on top of the chosen set,
            without switching to explicit-entry mode.
        keep_labels: Labels of functions or objects that stay whatever
            refers to them (entry points, and data or BSS the user named).
        export_common: Keep the PUBLIC declaration of every BSS (COMMON)
            label, so the link map and assembly can name it.

    Returns:
        Assembly with dead code removed.
    """
    dce = AssemblyDCE()
    return dce.eliminate_dead_code(asm_text, entry_points, extra_entry_points,
                                   keep_labels, export_common)
