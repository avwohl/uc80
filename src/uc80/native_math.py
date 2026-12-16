"""Compile the bundled math programs for the CP/M speed preset.

Use the VM generator's symbolic instruction stream, before byte packing
and branch relaxation. Each procedure gets a static frame above the
largest of its callees. The call graph is acyclic. Siblings can share
storage just as in the interpreter. A stack entry is a literal or the
address of a local or temporary. PICK and LDC need no machine code.
"""

from pathlib import Path
import re

from .asm_dce import is_asm_begin
from .lib import gen_vm_modules as vm


class Program(vm.Gen):
    def stmt(self, stmt, top=False):
        super().stmt(stmt, top)
        if stmt[0] == "decl":
            # A variable has an address even when its initializer was a literal.
            self.emit(("bind",))


def programs():
    progs, entries = {}, {}
    for path in sorted(Path(vm.SRC).glob("lc_*.vc")):
        tables, funcs, externs, aliases = vm.parse_file(path.read_text())
        for fn in funcs:
            prog = Program(fn, tables, funcs, externs, path.stem[3:])
            prog.run()
            label = prog.prog_label(fn)
            progs[label] = prog
            if fn["entry"]:
                name = fn["name"]
                for alias in [name, *aliases.get(name, [])]:
                    entries["_" + alias] = label
    return progs, entries


class Native:
    def __init__(self, progs, roots):
        self.progs = progs
        self.bases = {}
        self.height = max(self.frame(label) for label in roots)
        self.names = {label: f"@math{i}" for i, label in enumerate(self.bases)}
        self.lines = []
        self.refs = set()
        self.tables = {}

    def frame(self, label):
        prog = self.progs[label]
        if label not in self.bases:
            self.bases[label] = max((self.frame(n) for n in sorted(prog.calls)), default=0)
        return self.bases[label] + prog.maxh

    def slot(self, n):
        return f"@mathstack+{4*(self.base+n)}"

    def emit(self, op, args=""):
        self.lines.append(f"\t{op}\t{args}" if args else f"\t{op}")

    def load(self, src):
        if isinstance(src, int):
            self.emit("ld", f"HL,{src & 65535}")
            self.emit("ld", f"DE,{src >> 16}")
        elif self.lines[-2:] == self.stores(src):
            # A popped expression temporary has no other reader. Named
            # locals and the out-of-line return slots still need the store.
            if src in self.temps:
                del self.lines[-2:]
        else:
            self.emit("ld", f"HL,({src})")
            self.emit("ld", f"DE,({src}+2)")

    @staticmethod
    def stores(dest):
        return [f"\tld\t({dest}),HL", f"\tld\t({dest}+2),DE"]

    def store(self, dest):
        self.lines.extend(self.stores(dest))

    def push_result(self):
        dest = self.slot(len(self.stack))
        self.store(dest)
        self.stack.append(dest)

    def call(self, target):
        self.refs.add(target)
        self.emit("call", target)

    def binary(self, target, left, right):
        self.refs.add("__tmp32")
        self.load(right)
        self.store("__tmp32")
        self.load(left)
        self.call(target)

    def compare(self, op, label):
        b, a = self.stack.pop(), self.stack.pop()
        self.binary("__fcmp", a, b)
        # Z,C together mean unordered, which the VM treats as greater.
        # In the Z and NZ cases respectively, branch on the indicated carry.
        z, nz = {"JLT": (None, "C"), "JLE": ("NC", "C"), "JGT": ("C", "NC"),
                 "JGE": ("", "NC"), "JEQ": ("NC", None), "JNE": ("C", "")}[op]
        skip = f"@mathskip{len(self.lines)}"
        nonzero = skip + "n"
        self.emit("jp", "NZ," + nonzero)
        if z is not None:
            self.emit("jp", (z + "," if z else "") + label)
        if z != "":
            self.emit("jp", skip)
        self.lines.append(nonzero + ":")
        if nz is not None:
            self.emit("jp", (nz + "," if nz else "") + label)
        self.lines.append(skip + ":")

    def invoke(self, target):
        callee = self.progs[target].fn
        n = len(callee["args"])
        base = self.bases[target]
        for i, arg in enumerate(self.stack[-n:]):
            self.load(arg)
            self.store(f"@mathstack+{4*(base+i)}")
        del self.stack[-n:]
        self.emit("call", self.names[target])
        self.push_result()
        for i in range(1, callee["results"]):
            pos = base + self.progs[target].maxh - callee["results"] + i
            self.load(f"@mathstack+{4*pos}")
            self.push_result()

    def generate(self, label, aliases):
        prog = self.progs[label]
        name = self.names[label]
        self.base = self.bases[label]
        self.temps = {self.slot(i) for i in range(len(prog.vars), prog.maxh)}
        self.stack = [self.slot(i) for i in range(len(prog.fn["args"]))]
        for alias in aliases:
            self.lines.append(alias + ":")
        if aliases:
            self.emit("ld", "HL,2")
            self.emit("add", "HL,SP")
            self.emit("ld", "DE," + self.slot(0))
            self.emit("ld", f"BC,{4*len(self.stack)}")
            self.emit("ldir")
        self.lines.append(name + ":")
        stream = iter(prog.code)
        s = self.stack
        for item in stream:
            if isinstance(item, tuple):
                k = item[0]
                if k == "bind":
                    self.load(s.pop())
                    self.push_result()
                elif k == "ldc":
                    s.append(item[1])
                elif k == "label":
                    self.lines.append(name + item[1] + ":")
                elif k == "jump":
                    if item[1] == "JMP":
                        self.emit("jp", name + item[2])
                    else:
                        self.compare(item[1], name + item[2])
                elif k != "table":
                    raise ValueError(item)
                continue
            if vm.PICK <= item < vm.PUT or item == vm.OP["PICKX"]:
                n = next(stream) if item < vm.PICK else item - vm.PICK
                s.append(s[-1-n])
                continue
            if vm.PUT <= item < vm.LDC or item == vm.OP["PUTX"]:
                n = next(stream) if item < vm.PICK else item - vm.PUT
                self.load(s.pop())
                self.store(s[-1-n])
                continue
            op = vm.LOW[item]
            if op.startswith("RET"):
                n = next(stream)
                assert len(s) == n + prog.fn["results"]
                # Results can refer to argument or local slots in any order.
                # Copy toward the high end, beyond all the local variables.
                for i in reversed(range(1, len(s)-n)):
                    self.load(s[n+i])
                    self.store(self.slot(prog.maxh - prog.fn["results"] + i))
                self.load(s[n])
                del s[n:]
                self.emit("ret")
                continue
            if op == "CALL":
                self.invoke(next(stream)[1])
                continue
            arg = s.pop()
            if op in ("ADD", "SUB", "MUL", "CALLB"):
                target = next(stream)[1] if op == "CALLB" else "__f" + op.lower()
                self.binary(target, s.pop(), arg)
            elif op == "POLY":
                table = prog.tables[next(stream)[1]]
                assert next(stream) == len(table)
                self.load(table[-1])
                # Keep the running polynomial in DEHL, in the same operand
                # order as _vm_pl, including NaN and signed-zero handling.
                self.refs.add("__tmp32")
                for coefficient in reversed(table[:-1]):
                    for factor, fn in ((arg, "__fmul"), (coefficient, "__fadd")):
                        self.store("__tmp32")
                        self.load(factor)
                        self.call(fn)
            elif op == "TBL":
                key = next(stream)[1]
                tab = name + "T" + key
                self.tables[tab] = prog.tables[key]
                self.load(arg)
                self.call("__ftoi")
                self.emit("add", "HL,HL")
                self.emit("add", "HL,HL")
                self.emit("ld", "DE," + tab)
                self.emit("add", "HL,DE")
                self.emit("ld", "DE," + self.slot(len(s)))
                self.emit("ld", "BC,4")
                self.emit("ldir")
                s.append(self.slot(len(s)))
                continue
            else:
                self.load(arg)
                if op in ("CALLU", "CALLU2"):
                    self.call(next(stream)[1])
                    if op == "CALLU2":
                        self.push_result()
                        self.refs.add("__tmp32")
                        self.load("__tmp32")
                elif op == "ABS":
                    self.emit("res", "7,D")
                elif op == "NEG":
                    self.emit("ld", "A,D")
                    self.emit("xor", "128")
                    self.emit("ld", "D,A")
                elif op == "TRUNC":
                    self.call("__ftoi")
                    self.call("__itof")
                elif op in ("SGN", "EXPO"):
                    self.emit("ld", "A," + ("D" if op == "SGN" else "E"))
                    self.emit("rlca")
                    if op == "SGN":
                        self.emit("and", "1")
                    else:
                        self.emit("ld", "A,D")
                        self.emit("rla")
                    self.emit("ld", "L,A")
                    self.emit("ld", "H,0")
                    self.emit("ld", "DE,0")
                    self.call("__itof")
                else:
                    raise ValueError(op)
            self.push_result()


EXTERNAL = re.compile(r"\s*extrn\s+([^;]+)", re.I)


def embed(code, insert_at):
    lines = code.splitlines()
    external = {n.strip() for line in lines if (m := EXTERNAL.match(line))
                for n in m[1].split(",")}
    # An entry point comes from lc_NAME.vc, including the f and l aliases.
    stems = {p.stem[2:] for p in Path(vm.SRC).glob("lc_*.vc")}
    if (not any(n in stems or n[:-1] in stems for n in external)
            or any(is_asm_begin(line) for line in lines)):
        return code
    progs, entries = programs()
    wanted = entries.keys() & external
    if not wanted or "@math" in code.lower():
        return code
    native = Native(progs, sorted({entries[n] for n in wanted}))
    for label in native.bases:
        native.generate(label, sorted(n for n in wanted if entries[n] == label))
    for label, table in native.tables.items():
        native.lines.append(label + ":")
        native.lines.extend(vm.pool_lines(table))
    # Keep shared bytecode for large sets of functions. Each generated
    # instruction takes at most four bytes. Tables use four per element.
    if len(native.lines) + sum(map(len, native.tables.values())) > 4096:
        return code
    defined = set(re.findall(r"^\s*([_a-zA-Z0-9]+):", code, re.M))
    refs = sorted(native.refs - defined - external)
    for i, line in enumerate(lines):
        m = EXTERNAL.match(line)
        if m and wanted.intersection(n.strip() for n in m[1].split(",")):
            keep = [n for n in m[1].split(",") if n.strip() not in wanted]
            lines[i] = "\textrn\t" + ",".join(keep) if keep else ""
    body = ["\tcseg", *("\textrn\t" + ref for ref in refs), *native.lines,
            "\tcommon\t/UC80MATH/", "@mathstack:", f"\tds\t{4*native.height}"]
    i = insert_at(lines)
    lines[i:i] = body
    return "\n".join(lines)
