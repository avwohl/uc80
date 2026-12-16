"""Exercise individual public routines of raymath with their real dependencies."""
import re

from . import FLOAT_CHECK


def cases(files):
    path = "src/raymath.h"
    text = files[path]
    header = "#define RMAPI\n" + text[text.index("#ifndef PI"):text.index("#if RAYMATH_USE_SIMD")]
    functions = {}
    for m in re.finditer(r"^RMAPI (\w+) (\w+)\((.*?)\)\n\{.*?^\}", text, re.M | re.S):
        functions[m[2]] = m

    def add(name, done):
        if name in done:
            return ""
        done.add(name)
        body = functions[name][0]
        before = "".join(add(fn, done) for fn in re.findall(r"\b(\w+)\(", re.sub("//.*", "", body))
                         if fn in functions)
        return before + body + "\n"

    for name, m in functions.items():
        if m[1] == "void" or m[3] == "void":
            continue
        decl = []
        args = []
        for i, arg in enumerate(m[3].split(", ")):
            typ, ident = arg.removeprefix("const ").split()
            v = f"arg{i}"
            args.append(v)
            if typ == "float":
                values = ["0.375f", "1.25f", "0.625f", "2.0f", "0.25f", "16.0f"]
                if ident == "min":
                    values[i] = "-0.25f"
                if ident == "max":
                    values[i] = "1.5f"
                val = values[i]
            elif typ == "Matrix":
                val = ("{1,0,0,1, 0,2,0,2, 0,0,3,4, 0,0,0,1}" if not i else
                       "{2,0,0,3, 1,1,0,1, 0,1,2,2, 0,0,0,1}")
            else:
                vec = [["0.5f", "-0.25f", "1", "2"], ["1", "2", "-0.5f", "0.25f"],
                       ["2", "1", "-1", "0.5f"], ["3", "2", "1", "4"]][i]
                if typ == "Quaternion":
                    vec = ["0.5f", "0.5f", "0.5f", "0.5f"] if not i else ["0","0","0","1"]
                    if i and name == "QuaternionDivide":
                        vec = ["0.5f", "-0.5f", "-0.5f", "0.5f"]
                val = "{" + ",".join(vec[:int(typ[-1]) if typ.startswith("Vector") else 4]) + "}"
            decl.append(f"static volatile {typ} {v} = {val};")
        if m[1] == "Matrix":
            fields = [f".m{i}" for i in range(16)]
        elif m[1].startswith("float") and m[1] != "float":
            fields = [f".v[{i}]" for i in range(int(m[1][5:]))]
        elif m[1] in ("float", "int"):
            fields = [""]
        else:
            fields = ["." + x for x in "xyzw"[:int(m[1][-1]) if m[1] != "Quaternion" else 4]]
        body = "\n".join(decl) + f"\nint main(void) {{\n{m[1]} r = {name}({','.join(args)});\n"
        body += "\n".join(f"emit(r{field});" for field in fields)
        yield name, path, header + add(name, set()) + FLOAT_CHECK + body + '\nputs(""); return 0;\n}\n'
