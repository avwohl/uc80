"""Reconstruct portable modern C inputs without redistributing upstream source."""

import hashlib
from pathlib import Path
import tarfile
import urllib.request

# Historical inputs are identified by revision *and* digest. Refresh both
# and recheck the host references together when updating a project.
ARCHIVES = {
    "ray": ("raysan5/raylib", "6c9da9b97a6788b92af094d6f527fa9c6e802e91",
            "b7a9d93b00eca843d5ace40f1df2f57eb7c7b8727bb08b20778759cff530553f",
            "src/raymath.h"),
    "dsp": ("ARM-software/CMSIS-DSP", "6c27d38bd524ad829e20b2f95d6e792bea6b9b52",
            "df22911182b74eb36d04599da3139afdafdd5ad01a4cd426f85193eeb3890f1d",
            "Source/"),
    "algo": ("TheAlgorithms/C", "e5dad3fa8def3726ec850ca66a7f51521f8ad393",
             "2005a652e86a263a52f778de98b26bb76e8e7163a52647e087b45010a23b1bf0", ""),
    "ex": ("exercism/c", "ce9c4f741f67e15d05b49df2a53df83587028e18",
           "b7a47815e9ed99f234ce2aea037c740f7260227c7c88e334f101bc1f707ff683",
           "exercises/practice/"),
    "lib": ("embeddedartistry/libc", "6f23cc0848d10d93b35c4ecafeff4d10f0b81795",
            "d257499668c232426179446b9d690bc6abfbb70815166dd29c8ab96a008f45e9",
            "src/"),
}


def sources(root: Path, family: str):
    repo, rev, sha, prefix = ARCHIVES[family]
    root.mkdir(parents=True, exist_ok=True)
    archive = root / (family + ".tar.gz")
    if not archive.exists():
        url = f"https://codeload.github.com/{repo}/tar.gz/{rev}"
        with urllib.request.urlopen(url, timeout=180) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(f"archive checksum mismatch for {url}")
        archive.write_bytes(data)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != sha:
        raise ValueError(f"archive checksum mismatch for {archive}")
    files = {}
    with tarfile.open(archive) as tar:
        for entry in tar:
            name = entry.name.partition("/")[2]
            if entry.isfile() and name.startswith(prefix) and name.endswith((".c", ".h")):
                files[name] = tar.extractfile(entry).read().decode("utf-8-sig").replace("\r\n", "\n")
    return files


# Four printable nibbles check all 16 bits without pulling a decimal
# conversion library into every small program.
WORD_CHECK = """
#include <stdio.h>
#include <stdint.h>
static void show_word(uint16_t v) {
    putchar('A'+(v>>12)); putchar('A'+((v>>8)&15));
    putchar('A'+((v>>4)&15)); putchar('A'+(v&15));
}
"""
INT_CHECK = WORD_CHECK + """
static void show_int(uint32_t v) {
    show_word((uint16_t)(v>>16)); show_word((uint16_t)v);
}
"""

# Both targets use IEEE binary32. Keep the sign, exponent and the top
# eleven fraction bits after rounding. Avoid doing extra floating-point
# arithmetic in the driver or linking a formatter and float conversions.
FLOAT_CHECK = WORD_CHECK + """
static void emit(float x) {
    union { float f; uint32_t u; } bits;
    bits.f = x;
    uint32_t rounded = bits.u + 2048UL;
    show_word((uint16_t)(rounded >> 16));
    putchar('A'+((rounded >> 12)&15));
}
"""
