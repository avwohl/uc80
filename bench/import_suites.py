"""Track upstream tests in the ignored benchmark cache.

Current imports use Git object IDs. The reference run also has SHA-256
checksums for offline replay. Only regular files from the listed paths
are copied. No build scripts run during import.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import urllib.error
import urllib.request

import run


# December comparison only. Repository, revision, archive SHA-256 and paths to keep.
# The three vendor commits are the gitlinks in the Z80 Bench tree.
ARCHIVES = {
    "z80-bench": (
        "zlfn/z80-bench", "ca6f364870d1fd48ec6359fc0a760ad41fa114f2",
        "9fabfce72b1b55e16fcf73c714621399ff1db89df782063d6c9a2ce9a7949d0a",
        ("benchmarks/", "cstd/", "compilers.toml", "compilers-info.toml",
         "bench.py", "toolchains/", "tools/")),
    "coremark": (
        "eembc/coremark", "1f483d5b8316753a742cbf5590caf5bd0a4e4777",
        "4067e7f260218df13f2875d8f821a8ff32a84153c6e0759d7c89f96c0a8bf987",
        ("core_", "coremark.h", "LICENSE.md")),
    "stdcbench": (
        "llvm-z80/stdcbench", "91d8ca0d73d8e44b1565ff32785f136e41fde5b8",
        "93ce4f371876864291f7bd7b550c5de1a12b243b103a6b425612934bef395c4f",
        ("stdcbench.", "c90base", "LICENSE", "GPL-2", "PROVENANCE")),
    "tiny-AES-c": (
        "kokke/tiny-AES-c", "23856752fbd139da0b8ca6e471a13d5bcc99a08d",
        "b91c219c4ff2dd4f24750130c27045e264b52d763d3b5b2cd24230334176f820",
        ("aes.", "unlicense.txt")),
    "z88dk": (
        "z88dk/z88dk", "bd477350b46b8d4f90d5a253913822b0ae156dfb",
        "8c0ccf721e7020dfaf734ad50cfb9a0ffb48b024ee36af0a9ce5eb9d65097340",
        ("test/", "LICENSE")),
    "fcc": (
        "EtchedPixels/Fuzix-Compiler-Kit", "7b2a72edea6967e7df0b32e1e898fdea1754cc67",
        "f0d087efae885ecb21df53ae0ef48a8cb2bf8feb1f820d305e8a8e16b34da5f4",
        ("test/tests/", "test/wtests/", "README.md")),
    "dcc": (
        "davidly/dcc", "529ff1f54b3f15ffc488b801e8cc4c1bce4012fb",
        "fc05c84f623fa3b8af6916ec7638fc757161c82df695ea4822eb33ecccce14d1",
        ("tests/", "LICENSE")),
    "hitech": (
        "agn453/HI-TECH-Z80-C", "54071b5465b993f08a1b654525796857a6666059",
        "214519d2bf044ad7ebf62f3fccc2de9c4e89d4cf8d926d929f5870bc69d10133",
        ("test/", "overlays/", "LICENSE")),
    "sdcc": (
        "llvm-z80/sdcc", "97c01b4a8f699977ae8e72828181fbc29668c8b1",
        "0339d6e764c7edc22c5d3b92a4ce5fe7022d3dd96136fcf2239b4148ee05aa8d",
        ("support/regression/", "COPYING", "LICENSE")),
}
VENDOR = ("coremark", "stdcbench", "tiny-AES-c")
LLVM = {
    "commit": "b15153a12442f20d31ded8f7e8688c3e2feeae45",
    "raw": "https://raw.githubusercontent.com/llvm-z80/llvm-z80/{commit}/z80-test/e2e/c/{path}",
}
SUITES = [name for name in ARCHIVES if name not in VENDOR] + ["llvm-z80"]


def unpack(name, dest):
    project, commit, sha, paths = ARCHIVES[name]
    source = {"repo": project, "path": "sources.tar.gz", "sha256": sha}
    repo = {"commit": commit, "raw": f"https://codeload.github.com/{project}/tar.gz/{commit}"}
    archive = run.fetch(source, {project: repo})
    extract(archive, dest, paths)


def extract(archive, dest, paths):
    with tarfile.open(archive, "r:*") as tar:
        for member in tar:
            rel = member.name.partition("/")[2]
            if not member.isfile() or not rel.startswith(paths):
                continue
            target = dest / rel
            if not target.resolve().is_relative_to(dest.resolve()):
                raise ValueError(f"unsafe archive path {rel}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(tar.extractfile(member).read())
            if rel == "tools/build-ticks.sh":
                target.chmod(0o755)


def source_option(parser):
    parser.add_argument("--source", choices=("latest", "release", "snapshot"),
                        default="latest", help="latest upstream tests (default), latest "
                        "stable GitHub release if available, or December reference inputs")


def resolve(project, source):
    url = f"https://github.com/{project}.git"
    ref = "HEAD"
    if source == "release":
        try:
            with urllib.request.urlopen(
                    f"https://api.github.com/repos/{project}/releases/latest", timeout=30) as f:
                ref = "refs/tags/" + json.load(f)["tag_name"]
        except urllib.error.HTTPError as exc:
            if exc.code != 404:
                raise
    refs = subprocess.check_output(["git", "ls-remote", url, ref, ref + "^{}"],
                                   text=True, timeout=60)
    ids = {key: value for value, key in (line.split() for line in refs.splitlines())}
    sha = ids.get(ref + "^{}", ids.get(ref, ""))
    if not re.fullmatch("[a-f0-9]{40}", sha):
        raise SystemExit(f"cannot resolve {project} {ref}")
    return sha


def checkout(name, revision, dest):
    """Export regular blobs only. Keep the harness's own vendor gitlinks."""
    llvm = name == "llvm-z80"
    project, paths = (("llvm-z80/llvm-z80", ("z80-test/e2e/c/",)) if llvm
                      else (ARCHIVES[name][0], ARCHIVES[name][3]))
    with tempfile.TemporaryDirectory() as tmp:
        def git(*args):
            return subprocess.check_output(["git", "-C", tmp, *args], timeout=300)

        git("init", "--quiet")
        git("remote", "add", "origin", f"https://github.com/{project}.git")
        git("fetch", "--quiet", "--depth=1", "--filter=blob:none", "origin", revision)
        archive = Path(tmp) / "suite.tar"
        # Archive just the LLVM test directory, avoiding an all-LLVM fetch.
        if llvm:
            tree = revision + ":" + paths[0].rstrip("/")
            git("archive", "--prefix=src/", "-o", str(archive), tree, "--", "*.c")
            extract(archive, dest, ("",))
        else:
            # Prefixes cover families of related files such as core_ and aes.
            names = git("ls-tree", "--name-only", "-z", revision).decode().split("\0")
            roots = [p for p in names if p and p.startswith(paths)]
            roots.extend(p for p in paths if p.endswith("/") and p.split("/")[0] in names)
            if not roots:
                raise SystemExit(f"no test inputs for {project} at {revision}")
            git("archive", "--prefix=src/", "-o", str(archive), revision, "--", *roots)
            extract(archive, dest, paths)
        if name == "z80-bench":
            for vendor in VENDOR:
                path = "vendor/" + vendor
                link = git("ls-tree", revision, path).decode().split()
                if len(link) != 4 or link[1] != "commit" or link[3] != path:
                    raise SystemExit(f"review vendor source {path}")
                if link[2] == ARCHIVES[vendor][1]:
                    unpack(vendor, dest / path)
                else:
                    checkout(vendor, link[2], dest / path)


def import_suite(name, source="latest"):
    project, recorded = (("llvm-z80/llvm-z80", LLVM["commit"]) if name == "llvm-z80"
                         else ARCHIVES[name][:2])
    revision = recorded if source == "snapshot" else resolve(project, source)
    if revision != recorded:
        dest = run.CACHE / "current" / name / revision
        if not dest.is_dir():
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
                tree = Path(tmp) / "tree"
                tree.mkdir()
                checkout(name, revision, tree)
                tree.rename(dest)
        return dest
    return snapshot(name)


def snapshot(name):
    if name == "llvm-z80":
        # Fetch only the standalone C programs, not the entire LLVM tree.
        manifest = run.BENCH / "support/peer/llvm-z80.sha256"
        for line in manifest.read_text().splitlines():
            sha, path = line.split()
            run.fetch({"repo": name, "path": path, "sha256": sha}, {name: LLVM})
        return run.CACHE / name / LLVM["commit"]
    dest = run.CACHE / "suites" / name / ARCHIVES[name][1]
    unpack(name, dest)
    if name == "z80-bench":
        for project in VENDOR:
            unpack(project, dest / "vendor" / project)
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suites", nargs="+", choices=SUITES)
    source_option(parser)
    args = parser.parse_args()
    for suite in args.suites:
        print(import_suite(suite, args.source))
