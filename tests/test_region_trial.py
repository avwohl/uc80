"""Offline trial reproducibility and runtime tests for pre-emission allocation."""
from pathlib import Path
import shutil
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import address_trials
    import corpus
    import early
    import region_trial
    import retention
finally:
    sys.path.pop(0)


def test_private_compiler_only(tmp_path, monkeypatch):
    with monkeypatch.context() as env:
        env.setattr(retention, "SOURCE", tmp_path)
        with pytest.raises(ValueError, match="fresh compiler"):
            region_trial.install(tmp_path)
    retention.variant(tmp_path, None)
    package = tmp_path / "uc80"
    region_trial.install(package)
    for name in ("main", "codegen", "region_ir"):
        file = package / (name + ".py")
        compile(file.read_text(), str(file), "exec")
    with pytest.raises(ValueError, match="fresh compiler"):
        region_trial.install(package)


HEADER = r"""
#include <stdint.h>
#include <stdio.h>
static void show(unsigned char x) {
    putchar('A'+(x>>4));
    putchar('A'+(x&15));
}
static void word(uint16_t x) {
    show(x>>8);
    show(x);
}
"""

POSITIVE = r"""
static void sum(const uint8_t *p, uint16_t n) {
    uint16_t x = 65530;
    while (n--) x += *p++;
    word(x); word(n); show(*p);
}
static void branches(uint16_t x, uint16_t n) {
    uint16_t i;
    for (i = 0; i < n; ++i) {
        if (i == 1) continue;
        if (x >= 252 && i != 0) break;
        x += i;
        x += 1;
    }
    word(i); word(x);
}
static void indexed(uint8_t *p, uint16_t x) {
    uint16_t i;
    for (i = 0; i < 6; ++i) x += p[i];
    word(x); word(i);
    for (uint16_t j = 0; j < 4; ++j) p[j] = 99;
    show(p[0]); show(p[3]); show(p[4]);
}
static void scan(const uint8_t *p, uint8_t x) {
    while (*p && *p != 255) x ^= *p++;
    show(x); show(*p);
}
static void copy(uint8_t *q, const uint8_t *p, uint16_t n) {
    do { *q++ = *p++; } while (--n);
    show(*p); word(n);
}
static void arithmetic(uint16_t a, uint16_t b) {
    uint16_t n = 5;
    while (n) {
        a += b;
        if (a == 255 || !b) a ^= 511;
        else a -= b;
        b += a;
        b &= 32767;
        --n;
    }
    word(a); word(b);
}
static void compare(int16_t a, int16_t b) {
    uint8_t result = 0, n = 2;
    do {
        if (a < b) result |= 1;
        if (a > b) result |= 2;
        if (a <= b) result |= 4;
        if (a >= b) result |= 8;
        if (a != b) result |= 16;
        if (a == b) result |= 32;
    } while (--n);
    show(result);
}
int main(void) {
    uint8_t data[] = {1,254,3,4,255,128,0}, out[8] = {0};
    int16_t s[] = {-32767-1,-32767,-256,-1,0,1,255,256,32767};
    unsigned i, j;
    unsigned arg = getchar()-'A';
    sum(data,arg); branches(249,arg); scan(data,arg);
    copy(out,data,5); show(out[0]); show(out[4]);
    indexed(data,arg); arithmetic(255,arg);
    for (i=0; i<9; ++i)
        for (j=0; j<9; ++j) compare(s[i],s[j]);
    putchar(10); return 0;
}
"""

REJECT = r"""
int main(void) {
    unsigned n = getchar()-'A', i, x = 0;
    volatile unsigned v = 0;
    volatile unsigned char *p = (volatile unsigned char *)&v;
    unsigned *escaped = &x;
    uint16_t a=1,b=2,c=3,d=4;
    for (i=0; i<n; ++i) { a+=b; b+=c; c+=d; d+=a; }
    word(a); word(b); word(c); word(d);
    for (i=0; i<n; ++i) v += i;
    for (i=0; i<n; ++i) x += i;
    for (i=0; i<n; ++i) *p = 42;
    for (i=0; i<n; ++i) putchar('A'+i);
    word(*escaped); word(v); putchar(10); return 0;
}
"""



@pytest.mark.skipif(not (early.ticks_path().is_file() and
                        all(shutil.which(t) for t in ("cc", "uc80", "um80", "ul80"))),
                    reason="needs cc, uc80, um80, ul80 and z88dk-ticks")
@pytest.mark.parametrize("mode", retention.MODES)
@pytest.mark.parametrize("frame", [False, True])
@pytest.mark.parametrize("selected", [False, True])
def test_region_paths(tmp_path, monkeypatch, mode, frame, selected):
    retention.variant(tmp_path, None)
    region_trial.install(tmp_path / "uc80")
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    src = tmp_path / "test.c"
    src.write_text(HEADER + (POSITIVE if selected else REJECT))
    expected = {s: early.host(src, stdin=s) for s in ("A", "B", "E", "G")}
    binaries = []
    for enabled in (False, True):
        flags = [] if enabled else ["--no-region-ir"]
        if frame:
            flags.append("--no-shared-storage")
        monkeypatch.setenv("UC80_BENCH_FLAGS", " ".join(flags))
        work = tmp_path / ("on" if enabled else "off")
        work.mkdir()
        build = early.LocalUc80().build([src], [], [], work, mode)
        assert build.ok, build.log
        asm = (work / "prog.mac").read_text()
        lowered = {s.split()[0] for s in asm.split("; Function ")[1:] if "@VREG" in s}
        if selected and enabled:
            assert {"sum", "branches", "indexed", "scan", "compare", "arithmetic"} <= lowered
        else:
            assert not lowered
        binaries.append(build.com.read_bytes())
        for s, want in expected.items():
            got, cycles = early.run_ticks(build.com, stdin=s, timeout=30)
            assert cycles and got.replace("\r", "") == want
    if not selected:
        assert binaries[0] == binaries[1]


def test_reproduce_region_trial():
    previous = corpus.load(address_trials.SAVED, address_trials.CONTROLS)
    rows = corpus.load(region_trial.SAVED, region_trial.CONTROLS)
    for (control, mode, name), row in rows.items():
        if control == "region-ir":
            assert row == dict(previous["on", mode, name], compiler=row["compiler"])
    for mode in retention.MODES:
        result = corpus.report.evaluate(rows, "region-ir", mode)
        assert not result.problems and result.excluded == ["exp"]
        assert len(result.pairs) == 500
        assert not corpus.report.general_pass(result.unix)
    assert region_trial.render(rows) == region_trial.REPORT.read_text()
