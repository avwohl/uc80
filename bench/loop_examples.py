"""Test equivalent C loops in isolation with the same CP/M harness.

These are explanatory examples only. They never enter retention scores.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor

import early
from early_markdown import table
from early_unix.ports import Case

DATA = [(i * 73 + 19) % 256 for i in range(96)]
N, K, D = 32, 307, 3

# Name, C before and after, and a separately computed 16-bit result.
EXAMPLES = [
    ("triple",
     "for(i=0;i<n;i++) s += a[3*i];",
     "p=a; for(i=0;i<n;i++) { s += *p; p += 3; }",
     sum(DATA[:3 * N:3])),
    ("stride",
     "for(i=0;i<n;i++) s += a[d*i];",
     "p=a; for(i=0;i<n;i++) { s += *p; p += d; }",
     sum(DATA[:D * N:D])),
    ("product",
     "for(i=0;i<n;i++) s += a[i] ^ (k*d);",
     "t=k*d; for(i=0;i<n;i++) s += a[i] ^ t;",
     sum(x ^ (K * D) for x in DATA[:N])),
    ("dependent",
     "for(i=0;i<n;i++) { t=k+3; s += a[i] ^ (t*d); }",
     "t=(k+3)*d; for(i=0;i<n;i++) s += a[i] ^ t;",
     sum(x ^ ((K + 3) * D) for x in DATA[:N])),
    ("division",
     "for(i=0;i<n;i++) s += a[i] ^ (k/d);",
     "if(n) { t=k/d; for(i=0;i<n;i++) s += a[i] ^ t; }",
     sum(x ^ (K // D) for x in DATA[:N])),
    ("unswitch",
     "for(i=0;i<n;i++) { if(k&1) s+=a[i]; else s^=a[i]; }",
     "if(k&1) { for(i=0;i<n;i++) s+=a[i]; } else { for(i=0;i<n;i++) s^=a[i]; }",
     sum(DATA[:N])),
    ("fusion",
     "for(i=0;i<n;i++) s+=a[i]; for(i=0;i<n;i++) t+=a[i]&7; s+=t;",
     "for(i=0;i<n;i++) { s+=a[i]; t+=a[i]&7; } s+=t;",
     sum(x + (x & 7) for x in DATA[:N])),
]


def program(body):
    return f"""#include <stdio.h>
static unsigned char a[] = {{{','.join(map(str, DATA))}}};
volatile unsigned length={N}, factor={K}, stride={D};
int main(void) {{
    unsigned n=length,k=factor,d=stride,i,s=0,t=0;
    unsigned char *p;
    {body}
    putchar('A'+(s>>12)); putchar('A'+((s>>8)&15));
    putchar('A'+((s>>4)&15)); putchar('A'+(s&15));
    return 0;
}}
"""


def run(workers):
    jobs = []
    for name, before, after, result in EXAMPLES:
        want = "".join(chr(65 + ((result >> bit) & 15)) for bit in (12, 8, 4, 0))
        case = Case("probe-" + name, "example", "", "")
        for mode in ("speed", "size"):
            for label, body in (("before", before), ("after", after)):
                jobs.append((case, program(body), early.LocalUc80(), mode, label, want))
    rows = {}
    with ThreadPoolExecutor(workers) as pool:
        for row in pool.map(early.measure, jobs):
            if row["status"] != "PASS":
                raise ValueError(row)
            rows[row["name"], row["mode"], row["compiler"]] = row
    lines = []
    for name, *_ in EXAMPLES:
        metrics = [rows["probe-" + name, mode, label][metric]
                   for mode, metric in (("speed", "cycles"), ("size", "image"))
                   for label in ("before", "after")]
        lines.append([name, *metrics])
    return table(["Example", "Cycles before", "Cycles after", "Bytes before", "Bytes after"],
                 lines, (1, 2, 3, 4))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-j", type=int, default=4)
    print(run(ap.parse_args().j))
