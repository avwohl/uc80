"""C implementations from V7 libm and the Fortran runtime."""

from .ports import V7, Case


def numeric():
    # Quantize each result separately to avoid comparing binary representations.
    for name, other, arg in (
        ("sqrt", "", "x"), ("sin", "cos", "x"), ("atan", "atan2", "x"),
        ("asin", "acos", "x"), ("exp", "", "x"), ("log", "log10", "x"),
        ("floor", "ceil", "x-0.5"), ("hypot", "", "x, 0.375"),
        ("pow", "", "x, 1.25"), ("sinh", "cosh", "x"), ("tan", "", "x"),
        ("tanh", "", "x"), ("j0", "y0", "x"), ("j1", "y1", "x"),
    ):
        edits = ()
        if name == "log":
            edits = (("log2", "ln_two"),)
        if name == "atan":
            edits = (("satan", "atan_inner"),)
        yield Case(name, "libm", V7 + "libm/" + name + ".c", f"""
static volatile double step = .0625;
int main(void) {{
    int i;
    double x;
    for (i=1; i<=15; i++) {{
        x=step*i;
        printf("%d\\n", (int)(1000.0*unix_{name}({arg})));
    }}
    return 0;
}}""", lines=((1, 26),) if name == "hypot" else (), edits=edits, rename=name + " " + other,
                   headers="math", void="asympt", prefix="#define HUGE 1.e37\n#define EDOM 33\n#define ERANGE 34\n")
    yield Case("atof", "libc", V7 + "libc/gen/atof.c", """
static char *numbers[]={"12.375", "  -1.25e1", "+.002e4", ".00390625", "-35.0E-1"};
int main(void) {
    int i;
    for(i=0;i<5;i++) printf("%d\\n",(int)(unix_atof(numbers[i])*256));
    return 0;
}""", headers="math ctype", rename="atof", prefix="#define LOGHUGE 38\n")

    for name, body in {
        "i_indx": """
char *s="one two three four";
int i;
for(i=0;i<16;i++) printf("%d\\n",(int)i_indx(s+i,"four",18-i,4));""",
        "s_cat": """
static char *parts[]={"twelve","four","five","eleven"};
static long sizes[]={6,4,4,6};
long n=4;
char result[33];
int i;
for (i=9;i<=30;i+=3) { s_cat(result,parts,sizes,&n,i); result[i]=0; puts(result); }""",
        "s_cmp": """
int i;
for(i=2;i<13;i++) printf("%d\\n",s_cmp("one two four","one two three",i,13));""",
        "s_copy": """
char result[31];
int i;
for(i=4;i<=30;i+=2) {s_copy(result,"pad this string",i,15); result[i]=0; puts(result);}""",
        "pow_ii": """
long x=3,i;
for(i=0;i<19;i++) printf("%ld\\n",pow_ii(&x,&i));""",
        "pow_di": """
double x=1.125;
long i;
for(i=-12;i<=12;i++) printf("%d\\n",(int)(pow_di(&x,&i)*1000));""",
        "c_div": """
struct complex a,b,r;
int i;
a.real=2; a.imag=-4; b.real=4;
for(i=1;i<=8;i++) {
    b.imag=i;
    c_div(&r,&a,&b);
    printf("%d %d\\n",(int)(100*r.real),(int)(100*r.imag));
}""",
        "c_exp": """
complex a,r;
int i;
a.real=.5;
for(i=1;i<=8;i++) {
    a.imag=i*.25;
    c_exp(&r,&a);
    printf("%d %d\\n",(int)(100*r.real),(int)(100*r.imag));
}""",
    }.items():
        yield Case(name, "libF77", V7 + "libF77/" + name + ".c",
                   "int main(void) {\n" + body + "\nreturn 0;\n}", void=name,
                   prefix="typedef struct {float real,imag;} complex;" if name == "c_exp" else "",
                   headers="math" if name == "c_exp" else "",
                   edits=(("abort();", "return;"),) if name == "c_div" else ())

    # Distinct arithmetic intrinsics. Exercise sign, magnitude and rounding
    # across zero with pointer arguments, as in the Fortran calling convention.
    for name in ("i_dim", "i_sign", "i_mod"):
        yield Case(name, "libF77", V7+"libF77/"+name+".c", f"""
static volatile long start = -420075;
int main(void) {{
    long x, y=305;
    for(x=start;x<420075;x+=39309) {{
        y = -y;
        printf("%ld\\n",{name}(&x,&y));
    }}
    return 0;
}}""")
    for name, args in (
        ("d_abs", "&x"), ("d_nint", "&x"), ("d_int", "&x"),
        ("d_mod", "&x,&y"), ("d_prod", "&x,&y"), ("d_lg10", "&x"),
    ):
        positive = name == "d_lg10"
        yield Case(name, "libF77", V7+"libF77/"+name+".c", f"""
static volatile int start = {1 if positive else -10};
int main(void) {{
    int i;
    {"float" if name=="d_prod" else "double"} x,y=2.25;
    for(i=start;i<=10;i++) {{
        x=i*.875;
        printf("%d\\n",(int)(256*{name}({args})));
    }}
    return 0;
}}""", headers="math" if positive else "")
    yield Case("cabs", "libF77", V7+"libF77/cabs.c", """
int main(void) {
    int i;
    for(i=-8;i<=8;i++) printf("%d\\n",(int)(unix_cabs(i,4.5)*100));
    return 0;
}""", headers="math", rename="cabs", edits=(("temp, sqrt()", "temp"),))
    for name in ("c_sin", "c_cos", "c_sqrt", "c_log", "pow_zi", "d_cnjg"):
        # The math headers supply the native sqrt and log. Provide the
        # two-argument magnitude operation used by the original libF77.
        prefix = "typedef struct {float real,imag;} complex;\n"
        edits = ()
        if name in ("c_sqrt", "c_log"):
            prefix += "#define cabs(x,y) sqrt((x)*(x)+(y)*(y))\n"
        if name == "c_log":
            prefix += "#if defined(__SDCC) && !defined(__Z88DK)\n#define atan2 atan2f\n#endif\n"
        if name == "c_sqrt":
            edits = (("mag, sqrt(), cabs()", "mag"),)
        if name == "pow_zi":
            edits = (("z_div(&x, a);", "return;"),)
        wide = name in ("pow_zi", "d_cnjg")
        if wide:
            prefix = "typedef struct {double dreal,dimag;} complex;\n"
            edits += (("dcomplex", "complex"),)
        field = "d" if wide else ""
        yield Case(name, "libF77", V7+"libF77/"+name+".c", f"""
int main(void) {{
    complex a,r;
    long i;
    a.{field}real=.75;
    for(i=1;i<=8;i++) {{
        a.{field}imag={".5" if name=="pow_zi" else "(i-4)*.25"};
        {name}(&r,&a{",&i" if name=="pow_zi" else ""});
        printf("%d %d\\n",(int)(100*r.{field}real),(int)(100*r.{field}imag));
    }}
    return 0;
}}""", headers="" if wide else "math", void=name, prefix=prefix, edits=edits)
