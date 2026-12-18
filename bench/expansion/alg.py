"""Additional TheAlgorithms/C modules outside the original LeetCode directory."""

import re

HEADER = """
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <ctype.h>
#include <assert.h>
"""

SORTS = {
    "comb_sort": "sort",
    "cycle_sort": "cycleSort",
    "pancake_sort": "pancakeSort",
    "patience_sort": "patienceSort",
    "pigeonhole_sort": "pigeonholeSort",
    "shell_sort2": "shell_sort",
}
SEARCH = {
    "fibonacci_search": "fibMonaccianSearch(a,x,11)",
    "interpolation_search": "interpolationSearch(a,11,x)",
    "jump_search": "jump_search(a,x,11)",
    "ternary_search": "ternarySearch(0,10,x,a)",
}

CALLS = {
    "misc/pid": """
    struct pid c = {0.5f,0.125f,0.25f,0,0};
    float errors[]={6.0f,4.0f,1.0f,-2.0f,0.0f};
    for(int i=0;i<5;i++) printf("%.4f\\n",pid_step(&c,0.5f,errors[i]));
""",
    "misc/demonetization": r'int coins[]={1,3,5,8}; printf("%d\n",ways(17,coins,4));',
    "misc/shunting_yard": 'char buf[100]={0}; shuntingYard("3+4*2/(1-5)",buf); puts(buf);',
    "misc/lexicographic_permutations": 'char s[]="ACBD"; PrintSortedPermutations(s);',
    "math/armstrong_number": r'for(int x=150;x<160;x++) printf("%d\n",isArmstrong(x));',
    "math/strong_number": r'for(int x=140;x<151;x++) printf("%d\n",isStrong(x));',
    "numerical_methods/secant_method": r'printf("%.4f\n",secant_method(1,2,0.0001));',
    "numerical_methods/bisection_method": r'printf("%.4f\n",bisection(0,3,0.0001));',
    "numerical_methods/lu_decompose": r"""
    double x[3][3]={{2,3,4},{1,3,2},{4,2,3}}, l[3][3]={0}, u[3][3]={0};
    double *A[]={x[0],x[1],x[2]}, *L[]={l[0],l[1],l[2]}, *U[]={u[0],u[1],u[2]};
    lu_decomposition(A,L,U,3);
    for(int i=0;i<3;i++) for(int j=0;j<3;j++) printf("%.3f %.3f\n",L[i][j],U[i][j]);
""",
    "conversions/binary_to_decimal": r'printf("%d\n",convert_to_decimal(1011001101UL));',
    "conversions/int_to_string": "char s[32]; puts(int_to_string(1979,s,13));",
}


def drivers():
    yield from CALLS.items()
    for name, fn in SORTS.items():
        yield (
            "sorting/" + name,
            f"""
    int a[]={{11,4,6,17,7,3,9,13,2,10,5,8}};
    {fn}(a,12);
    for(int i=0; i<12; ++i) printf("%d\\n",a[i]);
""",
        )
    for name, call in SEARCH.items():
        yield (
            "searching/" + name,
            f"""
    int a[]={{1,3,4,8,13,17,20,29,33,41,52}};
    for(int x=3; x<37; x+=5) printf("%d\\n",{call});
""",
        )
    for name in ("adler32", "crc32", "djb2", "sdbm", "xor8"):
        yield (
            "hash/hash_" + name,
            f'printf("%llu\\n",(unsigned long long){name}("West wind at 17 knots"));',
        )


def cases(files):
    for name, body in drivers():
        path = name + ".c"
        text = files[path]
        text = re.split(r"^(?:(?:static )?void test\w*|int main)\s*\(", text, flags=re.MULTILINE)[0]
        text = re.sub(r"^#include .*", "", text, flags=re.MULTILINE)
        yield (
            name.split("/")[-1],
            path,
            HEADER + text + "\nint main(void){\n    " + body + "\n    return 0;\n}\n",
        )
