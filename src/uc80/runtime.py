"""Runtime library handling for uc80.

Parses assembly files to extract individual functions, allowing the compiler
to embed only the runtime functions that are actually used.
"""

import re
from pathlib import Path
from dataclasses import dataclass, field

from . import lib_file
from .asm_dce import ROM_DATA_MARKER


@dataclass
class AsmFunction:
    """An assembly function extracted from a .mac file."""
    name: str
    source: str
    dependencies: set[str] = field(default_factory=set)  # Other functions this calls
    publics: set[str] = field(default_factory=set)  # PUBLIC labels in this function
    externs: set[str] = field(default_factory=set)  # EXTRN dependencies


class RuntimeLibrary:
    """Manages runtime library functions.

    Parses .mac files to extract individual functions and their dependencies,
    allowing selective inclusion of only the functions actually used.
    """

    def __init__(self):
        self.functions: dict[str, AsmFunction] = {}
        self.data_sections: list[str] = []  # DSEG content
        self.file_level_externs: set[str] = set()  # EXTRN at file level (before any function)

    def load_file(self, path: Path, drop_tag: str | None = None) -> None:
        """Load and parse a .mac assembly file.  A line that holds the
        comment ``drop_tag`` is left out (uc80 --no-rt-shortcuts)."""
        content = path.read_text()
        if drop_tag:
            content = "\n".join(l for l in content.split("\n")
                                if drop_tag not in l)
        self._parse_assembly(content)

    def _parse_assembly(self, content: str) -> None:
        """Parse assembly content into individual functions.

        Each function is identified by a PUBLIC declaration followed by its label.
        A new function begins when we see a label that was declared PUBLIC.
        """
        lines = content.splitlines()

        current_func: str | None = None
        current_lines: list[str] = []
        current_publics: set[str] = set()
        current_externs: set[str] = set()
        in_dseg = False
        dseg_lines: list[str] = []
        pending_publics: set[str] = set()  # PUBLIC declarations not yet matched to labels

        # First pass: collect all PUBLIC labels
        all_publics: set[str] = set()
        for line in lines:
            match = re.match(r'\s*PUBLIC\s+([^\s,]+(?:\s*,\s*[^\s,]+)*)', line, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]
                all_publics.update(labels)

        for line in lines:
            stripped = line.strip()
            upper = stripped.upper()

            # Track segment changes
            # A named COMMON block (COMMON /name/) holds a module's zero
            # initialised variables; it is data like DSEG.
            if upper == 'DSEG' or upper.startswith('COMMON'):
                in_dseg = True
                if current_func and current_lines:
                    self._save_function(current_func, current_lines,
                                       current_publics, current_externs, all_publics)
                current_func = None
                current_lines = []
                current_publics = set()
                pending_publics = set()
                continue
            elif upper == 'CSEG':
                in_dseg = False
                continue
            elif upper.startswith('END'):
                continue
            elif upper == '.Z80':
                continue

            if in_dseg:
                dseg_lines.append(line)
                continue

            # Check for PUBLIC declaration
            match = re.match(r'\s*PUBLIC\s+([^\s,]+(?:\s*,\s*[^\s,]+)*)', line, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]

                # If any of these labels are different from the current function,
                # this might be the start of a new function section
                new_func_labels = [l for l in labels if l in all_publics and l != current_func]
                if new_func_labels and current_func is not None:
                    # Save current function before starting to collect for new one
                    if current_lines:
                        self._save_function(current_func, current_lines,
                                           current_publics, current_externs, all_publics)
                    current_func = None
                    current_lines = []
                    current_publics = set()
                    current_externs = set()

                # These are pending until we see their labels
                pending_publics.update(labels)
                if current_func is not None:
                    current_lines.append(line)
                continue

            # Check for EXTRN declaration (can have comma-separated symbols)
            match = re.match(r'\s*EXTRN\s+([^\s,]+(?:\s*,\s*[^\s,]+)*)', line, re.IGNORECASE)
            if match:
                externs_list = [e.strip() for e in match.group(1).split(',')]
                if current_func is not None:
                    current_externs.update(externs_list)
                    current_lines.append(line)
                else:
                    # File-level EXTRN (before any function)
                    self.file_level_externs.update(externs_list)
                continue

            # Check for label
            match = re.match(r'^(\w+):', line)
            if match:
                label = match.group(1)

                # Is this a PUBLIC label (start of a new function)?
                if label in all_publics:
                    # Save previous function if any
                    if current_func and current_lines:
                        self._save_function(current_func, current_lines,
                                           current_publics, current_externs, all_publics)

                    # Start new function
                    current_func = label
                    current_publics = {label}
                    # Add any other pending publics that belong to this function
                    # (multiple PUBLIC declarations before the label)
                    for pub in list(pending_publics):
                        if pub == label:
                            pending_publics.discard(pub)
                    current_externs = set()
                    current_lines = [line]
                    continue

            # Regular line - add to current function
            if current_func is not None:
                current_lines.append(line)

        # Save last function
        if current_func and current_lines:
            self._save_function(current_func, current_lines,
                               current_publics, current_externs, all_publics)

        # Save DSEG content
        if dseg_lines:
            self.data_sections.extend(dseg_lines)

    def _save_function(self, name: str, lines: list[str],
                      publics: set[str], externs: set[str],
                      all_publics: set[str]) -> None:
        """Save a parsed function."""
        source = '\n'.join(lines)

        # Find dependencies - calls to other PUBLIC functions
        deps: set[str] = set()
        for line in lines:
            # Look for CALL instructions
            match = re.search(r'\bCALL\s+(\w+)', line, re.IGNORECASE)
            if match:
                target = match.group(1)
                if target in all_publics and target not in publics:
                    deps.add(target)
            # Look for JP/JR to other functions (rare but possible)
            match = re.search(r'\b(?:JP|JR)\s+(?:[A-Z]+,\s*)?(\w+)', line, re.IGNORECASE)
            if match:
                target = match.group(1)
                if target in all_publics and target not in publics:
                    deps.add(target)

        func = AsmFunction(
            name=name,
            source=source,
            dependencies=deps,
            publics=publics,
            externs=externs
        )

        # Register under all PUBLIC names
        for pub in publics:
            self.functions[pub] = func

    def get_function(self, name: str) -> AsmFunction | None:
        """Get a function by name."""
        return self.functions.get(name)

    def get_required_functions(self, needed: set[str]) -> list[AsmFunction]:
        """Get all functions required to satisfy the given set of names.

        Follows dependencies transitively to include everything needed.
        Returns functions in dependency order (dependencies first).
        """
        required: set[str] = set()
        seen_funcs: set[int] = set()  # Track by id to handle multi-PUBLIC funcs

        def add_with_deps(name: str) -> None:
            if name in required:
                return
            func = self.functions.get(name)
            if func is None:
                return
            required.add(name)
            for dep in func.dependencies:
                add_with_deps(dep)

        # Sorted, so the embedded runtime comes out in the same order every
        # time.  Iterating the sets directly made the generated .mac differ
        # between two compiles of the same source -- same functions, same
        # binary, different file -- which defeats comparing output and any
        # build system that hashes it.
        for name in sorted(needed):
            add_with_deps(name)

        # Collect unique functions
        result: list[AsmFunction] = []
        for name in sorted(required):
            func = self.functions[name]
            if id(func) not in seen_funcs:
                seen_funcs.add(id(func))
                result.append(func)

        # Sort by dependencies (simple topological sort)
        # Functions with fewer dependencies come first; the name breaks
        # ties so the order is total.
        result.sort(key=lambda f: (len(f.dependencies), f.name))

        return result

    def get_required_externs(self, functions: list[AsmFunction]) -> set[str]:
        """Get all external symbols needed by the given functions.

        Returns file-level externs plus function-specific externs,
        minus any symbols that are defined by the functions themselves.
        """
        externs: set[str] = set()

        # Add file-level externs
        externs.update(self.file_level_externs)

        # Add function-specific externs
        for func in functions:
            externs.update(func.externs)

        # Remove any symbols that are defined by the embedded functions
        defined: set[str] = set()
        for func in functions:
            defined.update(func.publics)

        return externs - defined

    def data_symbols(self, functions: list[AsmFunction],
                     additional_refs: set[str] | None = None,
                     lib_provided: set[str] | None = None) -> set[str]:
        """PUBLIC data symbols that get_data_section defines for these
        functions (upper case)."""
        text = self.get_data_section(functions, additional_refs, lib_provided)
        names: set[str] = set()
        for line in text.splitlines():
            m = re.match(r'\s*public\s+(.+)', line, re.IGNORECASE)
            if m:
                names.update(n.strip().upper() for n in m.group(1).split(','))
        return names

    def get_data_section(self, functions: list[AsmFunction],
                         additional_refs: set[str] | None = None,
                         lib_provided: set[str] | None = None) -> str:
        """Get data section for embedded functions.

        When embedding runtime functions, we need to:
        1. Include LOCAL data (not PUBLIC) - these are private to the embedded functions
        2. EXTRN SHARED data (PUBLIC) - these should come from runtime.rel to avoid
           conflicts with library code that also uses them

        This ensures embedded code shares the same storage as library code (like
        libc's printf) for PUBLIC symbols like __tmp32, __fman1, etc.

        *lib_provided* (upper-case names) are PUBLIC symbols that a library
        module the link pulls in anyway defines.  They are not defined here a
        second time (a duplicate definition); an EXTRN takes their place.
        """
        if not self.data_sections:
            return ''
        if not functions and not additional_refs:
            return ''

        # Collect all data labels referenced by the embedded functions
        # and by the compiler's generated code (additional_refs from runtime_used)
        referenced: set[str] = set(additional_refs) if additional_refs else set()
        for func in functions:
            for line in func.source.splitlines():
                stripped = line.strip()
                if stripped.startswith(';'):
                    continue
                if ';' in line:
                    line = line[:line.index(';')]
                matches = re.findall(r'\b(__\w+)\b', line)
                referenced.update(matches)

        # Collect labels defined within the embedded function code (not data)
        code_labels = set()
        for func in functions:
            code_labels.update(func.publics)
            for line in func.source.splitlines():
                stripped = line.strip()
                match = re.match(r'^(\w+):', stripped)
                if match:
                    code_labels.add(match.group(1))
                match = re.match(r'^(@\w+):', stripped)
                if match:
                    code_labels.add(match.group(1))

        # Parse DSEG to find all data symbols and their definitions
        public_data: set[str] = set()  # Symbols that are PUBLIC in DSEG
        all_data: dict[str, list[str]] = {}  # symbol -> definition lines
        current_label: str | None = None
        current_block: list[str] = []

        for line in self.data_sections:
            stripped = line.strip()

            # Track PUBLIC declarations in DSEG
            match = re.match(r'\s*PUBLIC\s+(.+)', stripped, re.IGNORECASE)
            if match:
                labels = [l.strip() for l in match.group(1).split(',')]
                public_data.update(labels)
                continue

            # Track label definitions
            match = re.match(r'^(\w+):', stripped)
            if match:
                if current_label:
                    all_data[current_label] = current_block
                current_label = match.group(1)
                current_block = [line]
                continue

            if current_label:
                current_block.append(line)

        # Save last block
        if current_label:
            all_data[current_label] = current_block

        bss_lines: list[str] = []
        dseg_lines: list[str] = []

        # Embed ALL referenced data symbols directly (both PUBLIC and local).
        # PUBLIC symbols get PUBLIC declarations so library code can reference them.
        # Uninitialized data (DS) goes in COMMON (BSS) to save binary space.
        data_refs = referenced - code_labels
        needed = [sym for sym in data_refs if sym in all_data]
        provided = sorted(sym for sym in needed
                          if lib_provided and sym.upper() in lib_provided)
        if provided:
            needed = [sym for sym in needed if sym not in provided]
        if needed:
            for sym in sorted(needed):
                lines = all_data[sym]
                # Check if all data is uninitialized (DS only)
                # A comment line does not make the block initialised: the
                # banner of the next module follows the last data block.
                is_bss = all(
                    l.strip().startswith(';') or
                    re.match(r'\s*(DS|DEFS)\s', l.strip(), re.IGNORECASE) or
                    re.match(r'^(\w+):', l.strip()) or
                    not l.strip()
                    for l in lines
                )
                if sym in public_data:
                    if is_bss:
                        bss_lines.append(f'\tpublic\t{sym}')
                    else:
                        dseg_lines.append(f'\tpublic\t{sym}')

                if is_bss:
                    bss_lines.extend(lines)
                else:
                    dseg_lines.extend(lines)

        # Return DSEG content (initialized) then COMMON/BSS (uninitialized)
        result_lines: list[str] = []
        if provided:
            result_lines.append('\n\textrn\t' + ','.join(provided))
        if dseg_lines:
            result_lines.append('\n\tdseg')
            result_lines.append('; Embedded runtime data')
            result_lines.extend(dseg_lines)
        if bss_lines:
            result_lines.append('\n\tcommon\t//')
            result_lines.append('; Embedded runtime BSS')
            result_lines.extend(bss_lines)

        return '\n'.join(result_lines)


class LibModules:
    """Which symbols each module of libc (lc/) and the runtime (rt/) defines
    and needs, read from the library sources.

    The linker pulls a library module whenever one of its symbols is
    undefined, and then the whole module comes in.  When the compiler
    embeds a runtime function that such a module also defines, the image
    carries the function twice and ul80 warns "%Mult. Def. Global".
    rt_modules_linked() predicts which runtime modules the link will pull,
    so the compiler can leave their functions to the library.
    """

    def __init__(self, lib_dir: Path):
        self.defines: dict[str, str] = {}       # symbol -> module (libc first)
        self.needs: dict[str, set[str]] = {}    # module -> symbols it needs
        self.module_defines: dict[str, set[str]] = {}
        for sub in ("lc", "rt"):
            d = lib_dir / sub
            if not d.is_dir():
                continue
            for path in sorted(d.glob("*.mac")):
                key = f"{sub}/{path.stem}"
                pubs: set[str] = set()
                exts: set[str] = set()
                for line in path.read_text(errors="replace").splitlines():
                    m = re.match(r"\s*(PUBLIC|EXTRN)\s+([^;]+)", line, re.IGNORECASE)
                    if not m:
                        continue
                    names = {n.strip().upper() for n in m.group(2).split(",")
                             if n.strip()}
                    (pubs if m.group(1).upper() == "PUBLIC" else exts).update(names)
                self.module_defines[key] = pubs
                self.needs[key] = exts - pubs
                for name in pubs:
                    self.defines.setdefault(name, key)

    def __bool__(self) -> bool:
        return bool(self.module_defines)

    def rt_modules_linked(self, undefined: set[str], defined: set[str]) -> set[str]:
        """Runtime modules (keys "rt/...") the linker pulls in.

        *undefined*: symbols the program references; *defined*: symbols the
        program itself defines (they pull nothing).  Upper-case names.
        """
        pulled: set[str] = set()
        seen: set[str] = set()
        work = list(undefined)
        while work:
            sym = work.pop()
            if sym in seen or sym in defined:
                continue
            seen.add(sym)
            mod = self.defines.get(sym)
            if mod is None or mod in pulled:
                continue
            pulled.add(mod)
            work.extend(self.needs[mod])
        return {m for m in pulled if m.startswith("rt/")}


def leave_to_library(runtime_lib: "RuntimeLibrary", lib_mods: "LibModules",
                     funcs: list[AsmFunction], code: str,
                     program_publics: set[str],
                     runtime_used: set[str]) -> tuple[list[AsmFunction], set[str]]:
    """Drop embedded functions that a library module will supply anyway.

    Returns (functions still to embed, PUBLIC symbols of the runtime modules
    the link pulls in).  See LibModules.  The loop reaches a fixed point
    because dropping a function never removes a module from the prediction:
    it only removes a symbol the program defined itself.
    """
    # Every prototype of every included header is an EXTRN; main.py prunes
    # the unused ones last (drop_unreferenced_externs), and so does this.
    from .codegen import drop_unreferenced_externs
    undefined = {n.strip().upper()
                 for line in drop_unreferenced_externs(code).splitlines()
                 for m in [re.match(r"\s*EXTRN\s+([^;]+)", line, re.IGNORECASE)] if m
                 for n in m.group(1).split(",") if n.strip()}
    prog_defined = {n.upper() for n in program_publics}
    kept = list(funcs)
    provided: set[str] = set()
    while True:
        defined = set(prog_defined)
        for f in kept:
            defined.update(p.upper() for p in f.publics)
        defined |= runtime_lib.data_symbols(kept, runtime_used, provided)
        wanted = set(undefined)
        wanted.update(n.upper() for f in kept for n in f.externs)
        mods = lib_mods.rt_modules_linked(wanted, defined)
        now_provided: set[str] = set()
        for m in mods:
            now_provided |= lib_mods.module_defines[m]
        now_kept = [f for f in funcs
                    if not any(p.upper() in now_provided for p in f.publics)]
        if now_provided == provided and len(now_kept) == len(kept):
            return kept, provided
        kept, provided = now_kept, now_provided


def load_lib_modules() -> LibModules:
    """The module/symbol index of the default libraries (may be empty)."""
    return LibModules(lib_file("runtime.mac").parent)


RT_SHORTCUT_TAG = ";@rt-shortcut"


def _table_float_product() -> tuple[str, str]:
    """Generate the exact 24-by-24 product for the speed runtime."""
    asm = lib_file("rt_alt/rt_fmul_quarter_square.mac").read_text()
    multiply, square_byte = [
        part.split("\n", 1)[1].split("\tRET", 1)[0].strip("\n")
        for part in (asm[asm.index("@fmul_byte_product:"):],
                     asm[asm.index("@fmul_byte_square:"):])
    ]

    def inline_byte_product(square, label):
        lines = square_byte if square else multiply
        for page in ("sum", "diff", "square"):
            lines = lines.replace(f"@fmul_{page}_page", f"{label}_{page}_page")
        return lines.splitlines()

    def product_columns(square=False, narrow=None):
        prefix = narrow or ("square" if square else "product")
        code = ["\tld\tDE,0", "\txor\tA", "\tex\tAF,AF'"]
        if narrow:
            code += ["\tld\tHL,0", "\tld\t(__fmul_ll),HL"]

        def count_carry(label):
            # The table product uses BC. Keep the extra carry byte in A'.
            code.extend((f"\tjr\tNC,{label}", "\tex\tAF,AF'", "\tinc\tA",
                         "\tex\tAF,AF'", f"{label}:"))

        for column in range(2 if narrow else 0, 5):
            for i in range(max(0, column - 2), min(column, 2) + 1):
                j = column - i
                if square and i > j:
                    continue
                if (narrow == "narrow_left" and i != 2
                        or narrow == "narrow_right" and j != 2):
                    continue
                label = f"@fmul_{prefix}_{column}_{i}"
                if square and i == j:
                    code.append(f"\tld\tA,(__fman1+{i})")
                else:
                    right = "__fman1" if square else "__fman2"
                    code += [f"\tld\tA,({right}+{j})", "\tld\tC,A",
                             f"\tld\tA,(__fman1+{i})"]
                code += inline_byte_product(square and i == j, label)
                if square and i != j:
                    code.append("\tadd\tHL,HL")
                    count_carry(f"{label}_double")
                code += ["\tadd\tHL,DE", "\tex\tDE,HL"]
                if not narrow and column not in (0, 4):
                    # The sum of up to three 16-bit products can carry twice.
                    count_carry(label)
            if column < 4:
                code += ["\tld\tA,E", f"\tld\t(__fmul_ll+{column}),A",
                         "\tld\tE,D"]
                if narrow or column == 0:
                    code.append("\tld\tD,0")
                else:
                    code += ["\tex\tAF,AF'", "\tld\tD,A", "\txor\tA", "\tex\tAF,AF'"]
        code.append("\tld\tHL,(__fmul_ll+2)")
        return code

    body = ["__fmul_man:", "\tld\tBC,(__fman1)", "\tld\tA,B", "\tor\tC",
            "\tjp\tZ,@fmul_narrow_left", "\tld\tHL,(__fman2)", "\tld\tA,H",
            "\tor\tL", "\tjp\tZ,@fmul_narrow_right", *product_columns()]
    tables = ["@fmul_square:", *product_columns(square=True), "\tjp\t__fmul_man_norm"]
    for side, scale, other in (("left", "__fman1", "__fman2"), ("right", "__fman2", "__fman1")):
        label = f"@fmul_narrow_{side}"
        tables += [f"{label}:", f"\tld\tA,({scale}+2)", "\tcp\t128", f"\tjr\tNZ,{label}_product",
                   # An exact power of two only changes the exponent.
                   f"\tld\tHL,({other})", f"\tld\tA,({other}+2)", "\tld\tE,A",
                   "\tjp\t__fmul_man_store", f"{label}_product:"]
        if side == "left":
            # Two short significands have an exact 16-bit product. Its
            # bottom 32 bits are zero, so no rounding is needed.
            tables += ["\tld\tHL,(__fman2)", "\tld\tA,H", "\tor\tL",
                       "\tjp\tZ,@fmul_bytes"]
        tables += [*product_columns(narrow=f"narrow_{side}"), "\tjp\t__fmul_man_norm"]
    tables += ["@fmul_bytes:", "\tld\tA,(__fman2+2)", "\tld\tC,A",
               "\tld\tA,(__fman1+2)", *inline_byte_product(False, "@fmul_short"),
               "\tbit\t7,H", "\tjr\tZ,@fmul_short_shift", "\tcall\t__fmul_expinc",
               "\tjr\t@fmul_short_store", "@fmul_short_shift:", "\tadd\tHL,HL",
               "@fmul_short_store:", "\tld\tE,H", "\tld\tH,L", "\tld\tL,0",
               "\tjp\t__fmul_man_store"]
    tables += [ROM_DATA_MARKER, "\tcseg", "\t.align\t256"]
    for label, values in (("sum", range(512)),
                          ("diff", (*range(256), *range(-256, 0)))):
        tables.append(f"@fmul_{label}_squares:")
        squares = [value * value // 4 for value in values]
        for shift in (0, 8):
            data = [(value >> shift) & 255 for value in squares]
            tables.extend("\tdb\t" + ",".join(map(str, data[i:i + 16]))
                          for i in range(0, 512, 16))
    tables.append("\tcseg")
    return "\n".join(body), "\n".join(tables)


def load_runtime_library(shortcuts: bool = True,
                         compact_div16: bool = True,
                         compact_arithmetic: bool = False,
                         fast_arithmetic: bool = False,
                         fast_div16: bool = True) -> RuntimeLibrary:
    """Load the default runtime library.  Without ``shortcuts`` the lines
    tagged ``;@rt-shortcut`` are left out.  Without ``compact_div16`` the
    functions of lib/rt_alt/*.mac (the older __div16, with __dv8w for a
    divisor of 256 or more) replace the ones of the same name. Compact
    arithmetic replaces integer multiply and divide and selected
    binary32 operations. Fast arithmetic uses page-aligned multiply
    tables and specialized integer and binary32 routines. With
    fast_div16 off, the explicit legacy divider choice takes priority."""
    lib = RuntimeLibrary()
    runtime_path = lib_file("runtime.mac")
    if runtime_path.exists():
        lib.load_file(runtime_path,
                      None if shortcuts else RT_SHORTCUT_TAG)
        alternatives = []
        if fast_arithmetic and fast_div16:
            alternatives.append("rt_div16_fast.mac")
        elif not compact_div16:
            alternatives.append("rt_div16.mac")
        if compact_arithmetic:
            alternatives.extend(("rt_mul32.mac", "rt_div32.mac", "rt_sdivmod32.mac",
                                 "rt_mul64.mac", "rt_div64.mac", "rt_fcmp.mac",
                                 "rt_u8tof.mac"))
        if fast_arithmetic:
            alternatives.extend(("rt_int_to_float.mac", "rt_funpack.mac",
                                 "rt_smul16_32.mac", "rt_mul16_small.mac",
                                 "rt_u8tof.mac", "rt_fcmp_constant.mac", "rt_fsub_fast.mac"))
            mul64 = lib.get_function("__mul64")
            if mul64:
                # Both operands fit in 16 bits on the short path. The high
                # 32 bits of the accumulator are already clear in this case.
                first, word, rest = mul64.source.partition("\n__mul64_word:\n")
                _, full, tail = rest.partition("\n__mul64_full:\n")
                copy, marker, loop = tail.partition("\tLDIR\n\tLD\tB,A")
                if word and full and marker:
                    fast = lib_file("rt_alt/rt_mul64_word.mac").read_text().rstrip()
                    mul64.source = (first + word + fast + full + copy
                                    + "\tLDIR\n__mul64_copied:\n\tLD\tB,A" + loop)
                    mul64.dependencies.add("__mul16_32")
                    mul64.externs.add("__mul16_32")
            fdiv = lib.get_function("__fdiv")
            if fdiv:
                before, start, rest = fdiv.source.partition("\n__fdiv_man:\n")
                _, end, tail = rest.partition("\n\t; sticky: a non-zero remainder")
                if start and end:
                    digits = lib_file("rt_alt/rt_fdiv_digits.mac").read_text().rstrip()
                    fdiv.source = before + "\n" + digits + end + tail
            fadd = lib.get_function("__fadd")
            if fadd:
                fragments = (("_fa_shift", "\n_fa_aligned:\n", "align"),
                             ("_fa_nz", "\n_fa_up:\n", "normalize"),
                             ("_fa_unp", "\n\tRET\n", "unpack"))
                updated = fadd.source
                for label, end_marker, fragment in fragments:
                    before, start, rest = updated.partition(f"\n{label}:\n")
                    _, end, tail = rest.partition(end_marker)
                    if not start or not end:
                        break
                    asm = lib_file(f"rt_alt/rt_fadd_{fragment}.mac").read_text().rstrip()
                    if fragment == "unpack":
                        end = "\n"
                    updated = before + "\n" + asm + end + tail
                else:
                    # _fa_unp returns the extended mantissa and sign/exponent
                    # in registers, so each block is stored a word at a time.
                    for n in (1, 2):
                        old = f"\tLD\tIX,__fa{n}\n\tCALL\t_fa_unp"
                        new = (f"\tCALL\t_fa_unp\n\tLD\t(__fa{n}+2),HL"
                               f"\n\tLD\t(__fa{n}+4),DE\n\tLD\tL,B"
                               f"\n\tLD\tH,C\n\tLD\t(__fa{n}),HL")
                        updated = updated.replace(old, new, 1)
                    registers = lib_file("rt_alt/rt_fadd_registers.mac").read_text().rstrip()
                    updated = updated.replace("__fadd:\n", registers + "\n", 1)
                    updated = updated.replace("\tLD\tA,D\n\tLD\tD,0\n\tCALL\t__fpack\n_fa_done:",
                                              "\tLD\tB,D\n\tSRL\tC\n\tLD\tA,E\n\tRLA\n\tRRCA\n"
                                              "\tLD\tE,A\n\tLD\tA,C\n\tOR\tB\n\tLD\tD,A\n_fa_done:")
                    fadd.source = updated
                    fadd.dependencies.add("__neg32")
                    fadd.dependencies.discard("__fpack")
        if compact_arithmetic or fast_arithmetic:
            fmul = lib.get_function("__fmul")
            if fmul:
                before, start, rest = fmul.source.partition("\n__fmul_man:\n")
                _, end, tail = rest.partition("\n__fmul_man_norm:\n")
                if start and end:
                    if fast_arithmetic:
                        product, tables = _table_float_product()
                        tail += "\n" + tables
                    else:
                        product = lib_file("rt_alt/rt_fmul_product.mac").read_text().rstrip()
                    fmul.source = before + "\n" + product + end + tail
                    fmul.dependencies.discard("__mul16_32")
                    fmul.externs.discard("__mul16_32")
            if fmul and fast_arithmetic:
                before, _, rest = fmul.source.partition("\n__fmul_unpack:\n")
                _, end, tail = rest.partition("\n\t; Underflow check:")
                if end:
                    unpack = lib_file("rt_alt/rt_fmul_unpack.mac").read_text().rstrip()
                    fmul.source = before + "\n" + unpack + end + tail
                    fmul.dependencies.discard("__funpack")
                    fmul.externs.discard("__funpack")
                before, start, rest = fmul.source.partition("\tCALL\t__fmul_man\n")
                _, end, tail = rest.partition("\n__fmul_zero:\n")
                if start and end:
                    fmul.source = before + "\tJP\t__fmul_man\n" + end + tail
                    old = ("__fmul_man_store:\n\tLD\t(__fman1),HL\n"
                           "\tLD\t(__fman1+2),DE\n\tRET")
                    pack = lib_file("rt_alt/rt_fmul_pack.mac").read_text().rstrip()
                    fmul.source = fmul.source.replace(old, "__fmul_man_store:\n" + pack, 1)
                    square_entry = lib_file("rt_alt/rt_fsquare.mac").read_text().rstrip()
                    fmul.source = fmul.source.replace("@fmul_square:\n",
                                                     square_entry + "\n@fmul_square:\n", 1)
                    # The fast product does not use IX.
                    fmul.source = fmul.source.replace("\tPUSH\tIX\n", "").replace("\tPOP\tIX\n", "")
                    before, start, rest = fmul.source.partition("\n\t; Result sign = xor")
                    _, end, tail = rest.partition("\n\tLD\tA,C\n\tINC\tA")
                    if start and end:
                        exponents = ["\tLD\tA,(__tmp32+3)", "\tLD\tB,A", "\tXOR\tD",
                                     "\tAND\t80H", "\tLD\t(__fsgn1),A",
                                     "\tLD\tA,E", "\tADD\tA,A", "\tLD\tA,D", "\tRLA",
                                     "\tLD\tC,A", "\tLD\tA,(__tmp32+2)", "\tADD\tA,A",
                                     "\tLD\tA,B", "\tRLA", "\tLD\tB,A"]
                        fmul.source = before + "\n" + "\n".join(exponents) + end + tail
                    before, start, rest = fmul.source.partition("\n__fmul_man_round:\n")
                    _, end, tail = rest.partition("\n__fmul_rup:\n")
                    if start and end:
                        rounding = [
                            "\tLD\tA,B", "\tADD\tA,A", "\tJR\tNC,__fmul_man_store",
                            "\tJR\tNZ,__fmul_rup", "\tLD\tA,(__fmul_ll)", "\tLD\tC,A",
                            "\tLD\tA,(__fmul_ll+1)", "\tOR\tC", "\tJR\tNZ,__fmul_rup",
                            "\tBIT\t0,L", "\tJR\tZ,__fmul_man_store",
                        ]
                        fmul.source = before + start + "\n".join(rounding) + end + tail
                    fmul.publics.add("__fsquare")
                    lib.functions["__fsquare"] = fmul
                    fmul.dependencies.discard("__fpack")
                    fmul.externs.discard("__fpack")
        for filename in alternatives:
            alt = lib_file(f"rt_alt/{filename}")
            if alt.exists():
                lib.load_file(alt)
        if alternatives:
            # An alternative file can name functions from the original runtime.
            for f in lib.functions.values():
                f.dependencies |= {n for n in f.externs
                                   if n in lib.functions and n not in f.publics}
    return lib
