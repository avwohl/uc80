"""Check speed-mode register, flag, loop and constant-copy rewrites."""

import pytest

from bench.experiments import speed_pairs
from uc80 import peep_flow as flow, peep_local
from ._faml import needs_toolchain, run_both


def records(*lines):
    return flow._parse([s if s.endswith(":") else "\t" + s.replace(" ", "\t", 1)
                        for s in lines])


def rewritten(*lines):
    rs = records(*lines)
    flow._fast_pairs(rs)
    return [r.line.strip().lower().replace("\t", " ") for r in rs if not r.dead]


def test_saved_operands():
    seq = ("push HL", "ld L,(IY+2)", "ld H,(IY+3)", "pop DE", "add HL,DE")
    assert rewritten(*seq)[0] == "ex de,hl"
    for use in ("ld A,D", "ld E,L", "inc HL", "call _f", "??VOL3:", "push BC", "ld SP,HL"):
        assert rewritten(seq[0], use, *seq[1:])[0] == "push hl"
    assert rewritten("push AF", "inc DE", "pop AF") == ["inc de"]
    for use in ("ld A,C", "inc E", "add HL,BC", "or A", "ld A,I"):
        assert rewritten("push AF", use, "pop AF")[0] == "push af"


@pytest.mark.parametrize("disp,ok", [(-129, False), (-128, True), (0, True),
                                      (126, True), (127, False)])
def test_indexed_word_store(disp, ok):
    seq = ("push HL", "push IY", "pop HL", f"ld DE,{disp}", "add HL,DE",
           "pop DE", "ld (HL),E", "inc HL", "ld (HL),D")
    after = ("ld HL,0", "or A", "ret")
    assert (rewritten(*seq, *after)[0] == "ex de,hl") == ok
    # HL contains the address of the second byte and ADD sets carry.
    assert rewritten(*seq, "or A", "ret")[0] == "push hl"
    assert rewritten(*seq, "adc A,E", *after)[0] == "push hl"


def test_pair_liveness_and_fences():
    seq = ("push BC", "ld BC,_array", "add HL,BC", "pop BC")
    assert rewritten(*seq, "ld DE,0", "ret")[0] == "ld de,_array"
    assert rewritten(*seq, "ret")[0] == "push bc"
    stores = ("ld (IX+3),E", "ld (IX+4),D")
    loads = ("ld L,(IX+3)", "ld H,(IX+4)")
    assert rewritten(*stores, *loads)[-2:] == ["ld l,e", "ld h,d"]
    assert rewritten(*stores, "??VOL4:", *loads)[-1] == "ld h,(ix+4)"
    assert rewritten(*stores, "ld L,(IX+3)", "ld H,(IX+5)")[-2] == "ld l,(ix+3)"


def test_loop_copies_require_one_entry_and_an_unchanged_pointer():
    loop = ("@DO1:", "ld H,B", "ld L,C", "inc HL", "ld B,H", "ld C,L",
            "@DOCOND2:", "ld A,H", "or L", "jr nz,@DO1")
    assert speed_pairs._carry_pointer(records(*loop))
    for other in ("jr @DO1", "jr @DOCOND2"):
        assert not speed_pairs._carry_pointer(records(other, *loop))
    for use in ("inc B", "call _f", "??VOL2:", "ld E,C"):
        assert not speed_pairs._carry_pointer(records(*loop[:3], use, *loop[3:]))
    assert not speed_pairs._carry_pointer(records(*loop[:-1], "dec HL", loop[-1]))


def test_saved_byte_does_not_trigger_carry_rewrite():
    def merge(saved):
        lines = records(saved, "and 128", "jr z,@ELSE1", "ld A,C", "add A,C", "xor 49",
                        "jr @END2", "@ELSE1:", "ld A,C", "add A,C", "@END2:", "ret")
        return peep_local._branch_merge_one([r.line for r in lines], 0)[0]
    assert "\tjr\tnc,@END2" not in merge("ld C,A")
    assert "\tjr\tnc,@END2" not in merge("ld B,A")


@needs_toolchain
@pytest.mark.parametrize("flags", [("--opt-code-speed",), ("--opt-code-size",),
                                   ("--opt-code-speed", "--no-unroll-copy")])
def test_copy_remainder_and_counter(tmp_path, flags):
    source = r"""
#include <stdio.h>
#include <string.h>
unsigned char a[310], b[310];
volatile unsigned char input = 5;
int main(void) {
    unsigned i, bad = 0, ones = 0;
    unsigned short n = 13;
    for (i = 0; i < 310; ++i) a[i] = (unsigned char)(input + i);
    memcpy(b + 2, a + 1, 17);
    memcpy(b + 19, a + 18, 16);
    memcpy(b + 35, a + 34, 264);
    for (i = 0; i < 310; ++i) {
        bad += b[i] != ((i >= 2 && i < 299) ? a[i-1] : 0);
        ones += b[i] & 1U;
        n -= !b[i];
    }
    printf("%u %u %u\n", bad, ones, (unsigned)n);
    return 0;
}
"""
    want, got, code = run_both(tmp_path, source, *flags)
    assert got == want
    assert ("@LDILOOP" in code) == (flags == ("--opt-code-speed",))


@needs_toolchain
def test_predicates_and_shifts(tmp_path):
    source = r"""
#include <stdio.h>
volatile unsigned int touches;
static unsigned int probe(unsigned int v) { ++touches; return v; }
int main(void) {
    unsigned i, n = 0, u = 0;
    unsigned short w;
    unsigned char b;
    for (i = 0; i < 256; ++i) {
        b = (unsigned char)i;
        w = (unsigned short)(i * 257U);
        n += (i & 1U) && probe(i);
        n -= !probe(i+1);
        b = b & 128 ? (unsigned char)(b << 1) ^ 49 : (unsigned char)(b << 1);
        w = w & 32768U ? (unsigned short)(w << 1) ^ 0x4043U : (unsigned short)(w << 1);
        u ^= w ^ b;
        if (i % 31 == 0) printf("%u %u\n", (unsigned)w, (unsigned)b);
    }
    printf("%u %u %u\n", n, touches, u);
    return 0;
}
"""
    want, got, _ = run_both(tmp_path, source, "--opt-code-speed")
    assert got == want


@needs_toolchain
@pytest.mark.parametrize("type_name", ["int", "unsigned char"])
@pytest.mark.parametrize("extra", [(), ("--no-addr-cse",)])
def test_indexed_copy_and_exchange(tmp_path, type_name, extra):
    src = r"""
#include <stdio.h>
static ELEMENT a[19], b[19];
static volatile int lengths[] = { -7, 0, 1, 8, 9, 19 };
static void move(int n, int k) {
    int i;
    for (i = 0; i < n; ++i) b[i] = a[i];
    printf("%d ", i);
    for (i = 0; i < n; i += 1) {
        ELEMENT tmp = b[i];
        b[i] = b[k-i];
        b[k-i] = tmp;
    }
    printf("%d ", i);
    for (i = 0; i < 19; ++i) printf("%d ", (int)b[i]);
    printf("\n");
}
int main(void) {
    int i;
    for (i = 0; i < 19; ++i) a[i] = 23 * i + 9;
    for (i = 0; i < 6; ++i) move(lengths[i], 18);
    return 0;
}
""".replace("ELEMENT", type_name)
    want, got, code = run_both(tmp_path, src, "--opt-code-speed", *extra)
    assert got == want
    assert "@MOVEDONE" not in code and "@SWAP" not in code


@needs_toolchain
def test_volatile_and_narrowing_exchanges(tmp_path):
    src = r"""
#include <stdio.h>
volatile int v[5];
int a[5] = {500, 600, 700, 800, 900};
static volatile int limit = 2;
static void swap(int n, int k) {
    int i;
    for (i = 0; i < n; i++) v[i] = a[i];
    for (i = 0; i < n; ++i) {
        unsigned char tmp = a[i];
        a[i] = a[k-i];
        a[k-i] = tmp;
    }
}
int main(void) {
    swap(limit, 4);
    printf("%d %d %d %d\n", v[0], v[1], a[3], a[4]);
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, "--opt-code-speed")
    assert got == want
    assert "@MOVEDONE" not in code and "@SWAP" not in code


@needs_toolchain
def test_float_from_integer_times_one(tmp_path):
    src = r"""
#include <stdio.h>
volatile long samples[] = { -99000, 0, 42, 120055 };
int main(void) {
    int i = 0;
    while (i < 4) {
        float f = (float)1 * samples[i++];
        printf("%ld %d\n", (long)f, i);
    }
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, "--opt-code-speed")
    assert got == want
    assert "call\t__fmul" in code.lower()
