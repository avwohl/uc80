"""Compare loop results with the host compiler and the original Z80 code."""

import pytest

from ._faml import needs_toolchain, run_both, uc80_output

SPEED = "--opt-code-speed"


@needs_toolchain
@pytest.mark.parametrize("term", ["p[i * d]", "p[d * i]", "p[3 * i]", "p[i]"])
def test_array_sum(tmp_path, term):
    source = r"""
#include <stdio.h>
static volatile int length = 5;
static unsigned char data[13] = {201,2,3,4,5,6,7,8,9,10,11,12,253};
static int add(unsigned char *p, int n, int d) {
    int i, value = 11;
    for (i = 0; i < n; ++i) value += TERM;
    return value + 17*i;
}
int main(void) {
    printf("%d %d %d %d %d\n", add(data,length,3), add(data,length,0),
        add(data,length,1), add(0,0,3), add(0,-1,3));
    return 0;
}
""".replace("TERM", term)
    expected, result, text = run_both(tmp_path, source, SPEED)
    assert result == expected
    assert "@ARRAYSUM" in text
    assert "__mul16" not in text
    for flags in ((SPEED, "--no-array-sum"), ("--opt-code-size",), (SPEED, "--optnone", "add")):
        result, other = uc80_output(tmp_path, source, *flags)
        assert result == expected
        assert "@ARRAYSUM" not in other


@needs_toolchain
def test_signed_elements_and_wide_carries(tmp_path):
    source = r"""
#include <stdio.h>
volatile int count = 5;
static long difference(int *a, int n, long init) {
    long v=init;
    for (int i=0; i<n; i++) v -= a[i];
    return v;
}
static long sum(int *a, int n, int d, long init) {
    long v=init;
    for (int i=0; n>i; ++i) v = a[d*i]+v;
    return v;
}
static int bytes(signed char *a, int n) {
    int v=0;
    for (int i=0; i<n; i+=1) v = v - a[i];
    return v;
}
int main(void) {
    int w[]={-1,32767,-32768,32767,32767};
    signed char b[]={-128,127,-3,-1,-121};
    for (int n=0; n<=count; ++n)
        printf("%ld %ld %ld %d\n", sum(w,n,1,65535L),
            sum(w+4,n,-1,-65536L), difference(w,n,0), bytes(b,n));
    return 0;
}
"""
    expected, result, text = run_both(tmp_path, source, SPEED)
    assert result == expected
    assert "@SUMHIGH" in text and "@SUMPOS" in text
    assert uc80_output(tmp_path, source, SPEED, "--no-array-sum")[0] == expected


@needs_toolchain
def test_array_sum_preserves_word_wrap_and_zero_stride(tmp_path):
    source = r"""
#include <stdio.h>
volatile unsigned n=300;
unsigned sample(unsigned *a, unsigned count, unsigned d) {
    unsigned v=65530;
    for (unsigned j=0; j<count; j++) v+=a[j*d];
    return v;
}
int main(void) {
    unsigned a[]={11,65535,1,3,8};
    printf("%u %u %u\n", sample(a,n,0), sample(a,3,2), sample(a,5,1));
    return 0;
}
"""
    result, text = uc80_output(tmp_path, source, SPEED)
    assert result == "3294 14 16"
    assert "@ARRAYSUM" in text
    assert uc80_output(tmp_path, source, SPEED, "--no-array-sum")[0] == result


@needs_toolchain
def test_array_sum_fallbacks(tmp_path):
    source = r"""
#include <stdio.h>
volatile int n=3;
int read_terms(int *a, int limit, volatile int d) {
    int x=0, i;
    int *p=&x;
    for (i=0; i<limit; ++i) x+=p[i*0];
    int y=0;
    for (i=0; i<limit; ++i) y+=a[i*d];
    for (i=0; i<limit; ++i) y+=a[i*y];
    for (i=0; i<limit; ++i) { y+=a[i]; ++i; }
    return x+y;
}
int main(void) {
    int a[]={0,0,0,1,2,3};
    printf("%d\n",read_terms(a,n,1));
    return 0;
}
"""
    expected, result, text = run_both(tmp_path, source, SPEED)
    assert result == expected
    assert "@ARRAYSUM" not in text


MATRIX = r"""
#include <stdio.h>
int rows(int width, int n) {
    int a[6][width];
    int v=0, col=width-1;
    width++;
    a[0][col]=2;
    for (int i=1; i<n; ++i) {
        a[i][col] = a[i-1][col]+i;
        if (i==2) continue;
        v+=a[i][col];
    }
    return v;
}
int reverse(int cols) {
    int a[6][cols];
    int k, __uc80_row1 = 7;
    a[5][0]=3;
    for (k=4; k>=0; k--) {
        a[k][0]=a[1+k][0]+__uc80_row1;
        if (k==1) break;
    }
    return a[1][0]+k;
}
int main(void) {
    printf("%d %d %d %d\n",rows(3,0),rows(1,6),rows(5,4),reverse(4));
    return 0;
}
"""


@needs_toolchain
def test_adjacent_rows(tmp_path):
    expected, result, text = run_both(tmp_path, MATRIX, SPEED)
    assert result == expected
    for flags in ((SPEED, "--no-row-reuse"), (SPEED, "--optnone=rows,reverse"),
                  ("--opt-code-size",)):
        result, original = uc80_output(tmp_path, MATRIX, *flags)
        assert result == expected
        assert text.count("call\t__mul16") < original.count("call\t__mul16")


@needs_toolchain
def test_row_reuse_requires_a_stable_private_counter(tmp_path):
    source = r"""
#include <stdio.h>
int skip(int width) {
    int a[6][width];
    int i, *alias=&i, sum=0;
    for (i=0; i<6; i++) a[i][0]=i;
    for (i=1; i<6; i++) {
        sum+=a[i][0]+a[i-1][0];
        ++*alias;
    }
    for (int k=0; k<5; k++) {
        ++k;
        sum+=a[k][0]+a[k-1][0];
    }
    for (volatile int r=1; r<6; ++r) sum+=a[r][0]+a[r-1][0];
    for (int j=0; j<2; ++j) {
        int j=3;
        sum+=a[j][0]+a[j-1][0];
    }
    return sum;
}
int main(void) { printf("%d\n", skip(2)); return 0; }
"""
    expected, result, text = run_both(tmp_path, source, SPEED)
    assert result == expected
    assert uc80_output(tmp_path, source, SPEED, "--no-row-reuse") == (result, text)
