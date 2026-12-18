"""Independent checks for speed-mode loop lowering and address reuse."""

import random
import struct

import pytest

from bench.experiments import speed_flow
from ._faml import needs_toolchain, run_both
from .test_struct_return_abi import build_and_run

SPEED = ("--opt-code-speed",)


@needs_toolchain
def test_word_conversions_and_short_products(tmp_path):
    rng = random.Random(5329)
    words = [0, 1, 255, 256, 32768, 65535, 65536, 0x80000000, 0xffffffff]
    for i in range(24, 32):
        words.extend((1 << i) + j * (1 << (i-24)) for j in (-1, 0, 1, 2, 3))
    words.extend(rng.getrandbits(32) for _ in range(240))
    data = ",".join(f"0x{x:08x}UL" for x in words)
    src = r"""
#include <stdio.h>
typedef union { unsigned long u; float f; } bits;
static volatile unsigned long input[] = { DATA };
int main(void) {
    unsigned i;
    for (i=0; i<sizeof input / sizeof input[0]; ++i) {
        unsigned long w = input[i];
        bits a, b, c;
        a.f = w;
        b.f = (long)w;
        printf("%08lx %08lx ", a.u, b.u);
        a.u = 0x3f800000UL | (w & 0x7f0000UL);
        b.u = 0x40000000UL | ((w << 16) & 0x7f0000UL);
        c.f = a.f * b.f;
        printf("%08lx\n", c.u);
    }
    return 0;
}
""".replace("DATA", data)
    def binary32(x):
        return struct.pack(">f", x).hex()
    want = []
    for w in words:
        signed = w if w < 2**31 else w - 2**32
        product = (1 + ((w >> 16) & 127)/128) * (2 + (w & 127)/64)
        want.append(f"{binary32(w)} {binary32(signed)} {binary32(product)}\n")
    assert build_and_run(tmp_path, src, SPEED) == "".join(want)
    assert "__pack_uint:" in (tmp_path / "t.mac").read_text()


@needs_toolchain
def test_inclusive_ranges_and_strides(tmp_path):
    src = r"""
#include <stdio.h>
volatile unsigned input = 238;
static void apply(unsigned n, unsigned step) {
    unsigned char data[300];
    unsigned i, total = 1023;
    unsigned char *p, *stop;
    for(i=0; i<=n; ++i) data[i]=247;
    for(i=step; i<=n; i+=step) data[i]^=0x55;
    printf("%u ",i);
    p = data; stop = p+n+1;
    do { *p += 9; p += step; } while(p < stop);
    for(i=3; i<=n; ++i) total += data[i];
    printf("%u %u %u %u\n",i,total,(unsigned)data[0],(unsigned)(p-data));
}
int main(void) {
    apply(0,5); apply(2,1); apply(3,4); apply(input,13); apply(256,7);
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, *SPEED)
    assert got == want
    assert all(label not in code for label in ("@BYTESUM", "@STRIDE", "@FILLED"))


@needs_toolchain
def test_scan_resumes_at_mismatch(tmp_path):
    src = r"""
#include <stdio.h>
static unsigned char data[320];
static void scan(unsigned char *p,unsigned n,unsigned char c) {
    unsigned i, bad=0;
    for(i=0;i<n;i++) {
        if(*p!=c) { bad+=i+1; if(*p==3) break; }
        p++;
    }
    printf("%u %u %u\n", bad,i,(unsigned)(p-data));
}
static void slow(volatile unsigned char *p,unsigned n,unsigned char c) {
    unsigned i;
    for(i=0;i<n;i++) { if(*p!=c) break; p++; }
    printf("%u\n",i);
}
int main(void) {
    scan(data,0,0); scan(data,320,0);
    data[319]=1; scan(data,320,0);
    data[256]=3; scan(data,320,0);
    data[0]=1; scan(data,320,0); slow(data,320,0);
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, *SPEED)
    assert got == want
    assert "\tcpi\n" not in code


@needs_toolchain
def test_conditional_subtraction_preserves_both_results(tmp_path):
    src = r"""
#include <stdio.h>
static void diff(unsigned a,unsigned b) {
    while(a!=b) { if (a<b) b-=a; else a-=b; }
    printf("%u %u\n",a,b);
}
static void order(unsigned a,unsigned b) {
    while(b) { if (a>b) { unsigned temp=a; a=b; b=temp; } b-=a; }
    printf("%u %u\n",a,b);
}
int main(void) {
    diff(128,128); diff(245,98); diff(99,450); diff(54000,60000);
    order(987,0); order(2016,144); order(181,181); order(90,225);
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, *SPEED)
    assert got == want
    assert "@DIFF" not in code


@needs_toolchain
def test_record_updates_and_bitfield_neighbors(tmp_path):
    src = r"""
#include <stdio.h>
struct rec {unsigned a,b,c,d,e;};
struct bits {unsigned lo:2, hi:6, bit:1, rest:7;} g;
static void update(struct rec *p) {
    unsigned i, sum=0;
    for (i=0;i<21;i++) {
        p->a=(p->a+p->b)&1023;
        p->c=p->c^p->a;
        p->d=(p->d+p->a)&511;
        if (p->c&4) p->e=(p->e+p->a)&255;
        else p->b=(p->b^p->d)&127;
        sum=sum+p->d+p->e;
    }
    printf("%u %u %u %u %u %u %u\n",i,sum,p->a,p->b,p->c,p->d,p->e);
}
int main(void) {
    struct rec r={91,67,19,323,1};
    unsigned i;
    update(&r); update(&r);
    for(i=0;i<40;i++) {
        g.lo=i&3;
        g.hi=(g.hi+g.lo)&63;
        g.bit=!g.bit;
        g.rest=g.rest+(i>>1);
        printf("%u %u %u %u\n",(unsigned)g.lo,(unsigned)g.hi,(unsigned)g.bit,(unsigned)g.rest);
    }
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, *SPEED)
    assert got == want
    assert "@FIELDS" not in code


@pytest.mark.parametrize("barrier", ("", "call _f", "ld (_array),hl", "??VOL1:", "pop bc", "push bc"))
def test_address_reuse_only_in_uninterrupted_expression(barrier):
    addr = ["ld HL,(??AUTO+8)", "add HL,HL", "ld BC,_index", "add HL,BC",
            "ld E,(HL)", "inc HL", "ld D,(HL)", "ex DE,HL",
            "add HL,HL", "ld BC,??AUTO+2", "add HL,BC"]
    seq = [*addr, "ld E,(HL)", "inc HL", "ld D,(HL)", "push DE", "ld HL,(_other)"]
    if barrier:
        seq.append(barrier)
    seq += ["pop DE", "add HL,DE", "push HL", *addr, "pop DE",
            "ld (HL),E", "inc HL", "ld (HL),D"]
    code = "\n".join(seq)
    optimized = speed_flow.optimize(code)
    assert optimized.count("ld BC,_index") == (2 if barrier else 1)
