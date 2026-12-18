"""Source preparation for the early Unix comparison. No compiler-specific edits."""

from dataclasses import dataclass
import hashlib
import re
import tarfile
import urllib.request


ARCHIVES = {
    "v7": ("e005199fcbe9d3676ddf72c1d31dd42f7216ad8a",
           "a177b62a6ef02c92c2170c131ca25e13c244e05aed9cc950e03d0833856ca4b6"),
    "bsd": ("515282d08337a5f1c65b9121691b41a7850ba8b2",
            "68c7a17892b4a335dacfaf040780f47450511bb6bebf525ff169454b2363426f"),
}
V7 = "v7/usr/src/"
BERKELEY = "bsd/.ref-BSD-4_2/usr/src/"
BSD43 = "bsd/.ref-33e3443dd4c23107d73103d379be0d85ebab1a04/usr/src/"


def sources(cache, paths):
    """Read only the requested regular files from verified historical archives."""
    result = {}
    cache.mkdir(parents=True, exist_ok=True)
    for tree, (rev, digest) in ARCHIVES.items():
        requested = [p for p in paths if p.startswith(tree + "/")]
        if not requested:
            continue
        archive = cache / (tree + ".tar.gz")
        if not archive.exists():
            url = f"https://codeload.github.com/dspinellis/unix-history-repo/tar.gz/{rev}"
            with urllib.request.urlopen(url, timeout=120) as response:
                data = response.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"unexpected archive from {url}")
            archive.write_bytes(data)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
            raise ValueError(f"check cached {archive}")
        with tarfile.open(archive) as tar:
            for path in requested:
                member = tar.getmember("unix-history-repo-" + rev + "/" + path.split("/", 1)[1])
                if not member.isfile():
                    raise ValueError(path)
                result[path] = tar.extractfile(member).read().decode("latin1")
    return result


# Limited to the declarations in these snapshots. The compiler never sees K&R C.
TYPE = r"(?:struct\s+\w+|unsigned(?:\s+(?:char|short|int|long))?|long(?:\s+int)?|short|char|int|double|float|FILE|u_long|complex|void)\b"
HEADER = re.compile(
    rf"^(?P<ret>(?:static\s+)?(?:{TYPE}\s*\**\s*)?)(?P<fn>\w+)\s*"
    rf"\((?P<args>[\w,\s]*)\)\s*(?P<decls>(?:(?:{TYPE}|register\b)[^{{}};]+;\s*)*)\{{",
    re.M)


def modernize(text, void):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"^#\s*include.*|^#\s*define\s+NULL\b.*", "", text, flags=re.M)
    text = re.sub(r"^#(?:if defined\(LIBC_SCCS|ifndef lint).*?^#endif[^\n]*",
                  "", text, flags=re.M | re.S)
    text = re.sub(r"^static char \*sccsid.*", "", text, flags=re.M)
    text = re.sub(r"\bregister\s+(?!\s|" + TYPE + r")", "int ", text)
    text = re.sub(r"\bregister\s+", "", text)
    text = re.sub(r"\bdouble static\b", "static double", text)
    prototypes = []

    def header(m):
        name = m["fn"]
        if name in ("for", "while", "if", "switch"):
            return m[0]
        ret = m["ret"].strip()
        if ret in ("", "static"):
            ret += " void" if name in void.split() else " int"
        args = [a.strip() for a in m["args"].split(",") if a.strip()]
        types = {a: "int " + a for a in args}
        for group in m["decls"].strip().split(";"):
            if not group.strip():
                continue
            t = re.match(TYPE, group.strip())
            for decl in re.split(r",(?![^()]*\))", group.strip()[t.end():]):
                arg = re.search(r"\w+", decl)[0]
                if arg not in types:
                    raise ValueError(f"{name}: unexpected declaration {decl}")
                types[arg] = t[0] + " " + decl.strip()
        sig = ret.strip() + " " + name + "(" + (", ".join(types.values()) or "void") + ")"
        prototypes.append(sig + ";")
        return sig + "\n{"

    text = HEADER.sub(header, text)
    return text, prototypes


@dataclass
class Case:
    name: str
    kind: str
    path: str
    driver: str
    # Inclusive 1-based ranges for extracts. Empty means the whole file.
    lines: tuple = ()
    edits: tuple = ()
    void: str = ""
    prefix: str = ""
    rename: str = ""
    headers: str = ""
    stream: str | None = None
    second: str = ""
    stdin: str = ""

    def render(self, files):
        text = files[self.path]
        if self.lines:
            lines = text.splitlines(keepends=True)
            text = "\n".join("".join(lines[a-1:b]) for a, b in self.lines)
        for before, after in self.edits:
            if before not in text:
                raise ValueError(f"{self.name}: missing {before!r}")
            text = text.replace(before, after)
        if "math" in self.headers:
            text = re.sub(r"^[ \t]*double\s+\w+\(\)(?:,\s*\w+\(\))*;", "", text, flags=re.M)
            text = re.sub(r"\berrno\b", "unix_errno", text)
        if self.name == "timezone":  # Make the implicit aggregate braces explicit.
            text = re.sub(r'^\t(\d.*?, ".*?", [^,]+),', r'\t{\1},', text, flags=re.M)
            text = text.replace("\t-1\n", "\t{-1,0,0}\n")
        if self.kind == "command":
            text = re.sub(r"fprintf\s*\(\s*stderr\s*,", "printf(", text)
        text, prototypes = modernize(text, self.void)
        # Put prototypes after initial type definitions, before the first body.
        first = text.index(prototypes[0][:-1] + "\n{")
        text = text[:first] + "\n".join(prototypes) + "\n\n" + text[first:]
        for name in self.rename.split():
            text = re.sub(rf"\b{name}\b", "unix_" + name, text)
        header = "".join(f"#include <{h}.h>\n" for h in ("stdio " + self.headers).split())
        if "math" in self.headers:
            header += "#if defined(__SDCC) && !defined(__Z88DK)\n"
            for fn in "sqrt log atan exp sin cos sinh cosh floor ldexp frexp modf".split():
                header += f"#define {fn} {fn}f\n"
            header += "#endif\n"
        if self.stream is not None:
            from .streams import streams
            header += streams(self.stream, self.second, text + self.driver)
        body = self.prefix + "\n" + text + "\n" + self.driver + "\n"
        if self.stream is not None:
            body = re.sub(r"\bstdout\b", "((FILE *)0)", body)
        return header + body
