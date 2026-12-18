"""Rebuild the second cohort from verified source archives, one program per task."""

import hashlib
import importlib
import json
import tarfile
import urllib.request
from pathlib import Path

import modern

GOLDEN = Path(__file__).with_name("golden.json")
ARCHIVES = {
    "alg": modern.ARCHIVES["algo"][:3],
    "inih": (
        "benhoyt/inih",
        "523093ea012a3591550a676f9d811557a1243ee0",
        "6d0ba0ff0e4e2c466fdb9147749cc8e03c773fe74283f3936eafdb9d22da2e37",
    ),
    "heatshrink": (
        "atomicobject/heatshrink",
        "7d419e1fa4830d0b919b9b6a91fe2fb786cf3280",
        "b18a1b7ad6f51eac7ac1a81ca072703bd21d6d8727c05cd505843643705af65d",
    ),
    "jsmn": (
        "zserge/jsmn",
        "25647e692c7906b96ffd2b05ca54c097948e879c",
        "02ac62537ea34ee33b55efa41a832b78086548715298a454b6f304e29a7c9d43",
    ),
    "tcl": (
        "zserge/partcl",
        "1ed1df73907875ee770ac65e6546bd56fbc6f637",
        "f12544655150725ae3620fcf0bcb2a8f155d8e4ea91ff917786e0b31086031cd",
    ),
    "npf": (
        "charlesnicholson/nanoprintf",
        "9ce81d0ecd72e17ba2a4b8ab0110ccaad7aa6346",
        "249383778cfd80c25c042ac6065ce36895440defb19ab9f821ec31133a140085",
    ),
    "vec": (
        "rxi/vec",
        "20e84224ceb29a8f76d2b9d0ccfc547258a14ec5",
        "69c45e11699ad93f85aae549785221dd9ff48bdf7ceb76109d2d24b2e155a86e",
    ),
    "ht": (
        "benhoyt/ht",
        "2d9180983a363308a618468d587b7522a505e260",
        "7b91664c2eb2c806d126ba8819784928013776405884e2e9ea6ccc48dc7e0dd4",
    ),
    "regex": (
        "kokke/tiny-regex-c",
        "f2632c6d9ed25272987471cdb8b70395c2460bdb",
        "a79fe8748a56023c800a8e7356d30fee503f3e1ba4a69aca9d892b4a8bb18fa3",
    ),
    "fix": (
        "PetteriAimonen/libfixmath",
        "eb9220c57e477e822357e28f86c909f381a5e751",
        "8b234c9a52ce3c36d064e286b0613842665a9e73035f1ddcc1cab3de61aee1c8",
    ),
    "gsl": (
        "ampl/gsl",
        "cf180cd7fbd06039a577f9c9ff0b428784765ac1",
        "09d1f0461e5ae41462f62b190509ffb748c0254bde76c1122e8fc4d69ae4af0c",
    ),
    "uri": (
        "maateusx/UriOnlineJudge",
        "cf1cd27684520af2e7b959b7469393ceaee1bb1f",
        "da23a30a4aa5dcec3160e77fc6d922f08f9643464eb159fc2cd6868f351d3c43",
    ),
    "rc": (
        "acmeism/RosettaCodeData",
        "1d475861d7141ef2fafff293d9339f56e4b0f5db",
        "6243ae216d0aa56951e2e26d6e44396a93ce8ac06076368c8f82d55cce1555df",
    ),
    "calg": (
        "fragglet/c-algorithms",
        "90c1c80a2907cc098308a8cc519c1adef657f82c",
        "e41ee748d3654b1ded2d6d6b70e56ee9da3a42a62b3f7aae94a081b7b8bce0e1",
    ),
    "tulip": (
        "TulipCharts/tulipindicators",
        "be18abb13e075ba866898dcc7cb52399603302a6",
        "3a34bf056dc1c4a74df5967c29dda88f09a5678432726a8a194f2a850b3f21b6",
    ),
    "lc": (
        "kenjin/Awesome-LC-C-Cracker",
        "a7a0aa15299e98bba8a9ba96dcbe43172a41c614",
        "6f647f24c177d5c6e324529163b89235ae918bbfa348dcf3e1017c408f588d54",
    ),
}


def sources(root, family):
    if family == "alg":
        return modern.sources(root, "algo")
    repo, rev, sha = ARCHIVES[family]
    archive = root / (family + ".tar.gz")
    root.mkdir(parents=True, exist_ok=True)
    if not archive.exists():
        with urllib.request.urlopen(
            f"https://codeload.github.com/{repo}/tar.gz/{rev}", timeout=180
        ) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(f"unexpected source archive for {repo}")
        archive.write_bytes(data)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != sha:
        raise ValueError(f"check cached {archive}")
    files = {}
    with tarfile.open(archive, "r|gz") as tar:
        for entry in tar:
            path = entry.name.partition("/")[2]
            if not entry.isfile() or not path.endswith((".c", ".h", "tests/untest.txt")):
                continue
            if family == "rc" and "/C/" not in path:
                continue
            files[path] = (
                tar.extractfile(entry)
                .read()
                .decode("utf-8-sig", errors="replace")
                .replace("\r\n", "\n")
            )
    return files


def inputs(root):
    """Enumerate source and runtime input independently of expected results."""
    from . import embedded, uri

    for family in ARCHIVES:
        files = sources(root, family)
        if family in embedded.PROGRAMS:
            path, src = embedded.PROGRAMS[family](files)
            yield family + "-demo", path, src, ""
            continue
        module = importlib.import_module("expansion." + family)
        for key, path, code in module.cases(files):
            stdin = uri.INPUTS[int(key)] + "\n" if family == "uri" else ""
            yield family + "-" + key, path, code, stdin


def references():
    refs = json.loads(GOLDEN.read_text())
    for name, ref in refs.items():
        if name.partition("-")[0] not in ARCHIVES or not ref["output"].strip():
            raise ValueError(f"invalid expansion reference {name}")
    return refs
