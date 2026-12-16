"""Differential tests for allocation of early-exit byte scans."""
from ._faml import needs_toolchain, run_both, uc80_output


@needs_toolchain
def test_search_preserves_count_pointer_and_full_comparison(tmp_path):
    src = r"""
#include <stdio.h>
static signed char bytes[] = {-128, 4, -1, 0, 42, 4, 127};
static unsigned char u[] = {128, 4, 255, 0, 42, 4, 127};
static unsigned char *volatile start = u;
static volatile int keys[] = {-256,-129,-128,-1,0,4,42,127,128,255,256,260,511};
static int forward(signed char *p, int v, int n) {
    while (--n >= 0) if (v == *p++) break;
    return (p-bytes)*10 + n;
}
static int rev(unsigned char *p, int v, unsigned n) {
    while (n--) { if (p[n] == v) return n+10; }
    return n == (unsigned)-1 ? -1 : -2;
}
static int post(unsigned char *p, int v, int n) {
    while (n--) if (*p++ == v) return 100*n+(p-u);
    return n*10+(p-u);
}
static int terminated(signed char *p, signed char v) {
    do { if (*p == v) return p-bytes; } while (*p++);
    return 10+(p-bytes);
}
int main(void) {
    for (unsigned i=0;i<sizeof keys / sizeof *keys;i++) {
        int key=keys[i];
        for (int n=0;n<8;n++)
            printf("%d %d %d\n", forward(bytes,key,n), rev(start,key,n), post(u,key,n));
        printf("%d %d\n",terminated(bytes,key),forward(bytes,key,-4));
    }
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, "--opt-code-speed")
    assert got == want
    assert "cpir" in code and "cpdr" in code and "@SCANHIT" in code
    for flags in (("--opt-code-speed", "--no-scan-loops"), ("--opt-code-size",)):
        other, text = uc80_output(tmp_path, src, *flags)
        assert other == want
        assert "@SCANHIT" not in text


@needs_toolchain
def test_scan_rejects_observable_or_different_reads(tmp_path):
    src = r"""
#include <stdio.h>
static char a[]="abc";
int observed(volatile char *p, char x, int n){
    while (--n>=0) if (*p++ == x) return n;
    return 0;
}
int wider(int *p,int x,int n){
    while (--n>=0) if (*p++ == x) return n;
    return 0;
}
int differs(char *p,char x){
    do { if (*p++ == x) return p-a; } while (*p++);
    return 0;
}
int other(char *p, int x, int n) {
    int i=0;
    while (n--) if (p[i] == x) return n;
    return 0;
}
int alias(char *p,int n) {
    int *q=&n;
    while (--n>=0) if (*p++ == n) return *q;
    return 0;
}
int main(void){
    int w[]={1,258};
    printf("%d %d %d %d %d\n", observed(a,'a',3), wider(w,258,2),
           differs(a,'c'), other(a,'b',3), alias(a,3));
    return 0;
}
"""
    want, got, text = run_both(tmp_path, src, "--opt-code-speed")
    assert got == want and "@SCANHIT" not in text


@needs_toolchain
def test_scan_does_not_merge_atomic_reads(tmp_path):
    src = r"""
#include <stdio.h>
typedef _Atomic char cell;
int lookup(cell *p, int n, int key) {
    while(n--) if (*p++ == key) return n;
    return -1;
}
int search(char *p, int n, _Atomic int key) {
    while(n--) if (*p++ == key) return n;
    return -1;
}
static cell a[4] = {'a','b','c'};
static char b[] = "abc";
int main(void) { printf("%d %d\n",lookup(a,4,'c'),search(b,4,'b')); return 0; }
"""
    output, code = uc80_output(tmp_path, src, "--opt-code-speed")
    assert output.strip() == "1 2"
    assert "@SCANHIT" not in code


@needs_toolchain
def test_scan_handles_more_than_one_page_and_reversed_comparison(tmp_path):
    src = r"""
#include <stdio.h>
static unsigned char data[516];
static unsigned char *volatile cursor = data;
static volatile unsigned limit = 516;
static int find(unsigned char *p, unsigned n, unsigned char v) {
    while (n--) if (v == *p++) break;
    return (int)(p-data) + (n == (unsigned)-1 ? 1000 : 0);
}
static int last(unsigned char *p, unsigned n, unsigned char v) {
    while (n--) if (v == p[n]) return n;
    return -1;
}
int main(void) {
    data[256] = 7;
    data[514] = 9;
    for (int i = 7; i < 10; ++i)
        printf("%d %d\n",find(cursor,limit,i),last(cursor,limit,i));
    return 0;
}
"""
    want, got, code = run_both(tmp_path, src, "--opt-code-speed")
    assert want == got
    assert "cpir" in code and "cpdr" in code
