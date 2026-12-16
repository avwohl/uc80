"""Independent drivers for Unix library implementations, not calls to the target libc."""

from .ports import BERKELEY, BSD43, V7, Case


def library():
    def add(name, body, *, path=None, kind="libc", rename=None, **kw):
        return Case(name, kind, path or V7 + "libc/gen/" + name + ".c",
                    "int main(void) {\n" + body + "\nreturn 0;\n}",
                    rename=name if rename is None else rename, **kw)

    # The offset is read at run time even with a whole-program optimizer.
    strings = """
static char a[] = "silence is a source of great strength";
static char b[] = "silence is a source of great wisdom";
static volatile int offset;
"""
    for name, expr in {
        "strlen": "unix_strlen(s)",
        "strcmp": "unix_strcmp(s, b+i)",
        "strncmp": "unix_strncmp(s, b+i, 33-i)",
        "index": "unix_index(s, 'g') - s",
        "rindex": "unix_rindex(s, 'e') - s",
        "bcmp": "unix_bcmp(s, b+i, 33-i)",
        "memcmp": "unix_memcmp(s, b+i, 33-i)",
        "memchr": "unix_memchr(s, 'g', 35-i) - s",
        "strcspn": 'unix_strcspn(s, "vwxg")',
        "strpbrk": 'unix_strpbrk(s, "vwxg") - s',
        "strspn": 'unix_strspn(s, " silenctraouf")',
    }.items():
        path = None if name in ("strlen", "strcmp", "strncmp", "index", "rindex") else (
            BSD43 + "lib/libc/string/" + name + ".c")
        yield add(name, f"""
int i, sum = 0;
char *s;
for (i=offset; i<20; ++i) {{
    s = a+i;
    sum += {expr};
}}
printf("%d\\n", sum);""", path=path, prefix=strings)
    for name, operation in {
        "strcat": "unix_strcat(dst, s);",
        "strncat": "unix_strncat(dst, s, 21);",
        "strcpy": "unix_strcpy(dst, s);",
        "strncpy": "unix_strncpy(dst, s, 39);",
        "memcpy": "unix_memcpy(dst, s, 29);",
        "memccpy": "unix_memccpy(dst, s, 'g', 34);",
        "memset": "unix_memset(dst, 'a'+i, 30);",
        "bzero": "unix_bzero(dst+21-i, 14);",
    }.items():
        path = None if name.startswith("str") else BSD43 + "lib/libc/string/" + name + ".c"
        yield add(name, f"""
int i;
char *s;
for (i=offset; i<4; ++i) {{
    s = a+i;
    {"dst[4] = 0;" if name.startswith("str") else ""}
    {operation}
    puts(dst);
}}""", path=path, prefix=strings + 'static char dst[64] = "head of a very long message goes here";')
    yield add("strtok", """
static char s[] = "two,three four:fifty::six, and nine";
char *p = unix_strtok(s, ", :");
while (p) { puts(p); p = unix_strtok(0, ", :"); }""",
              path=BSD43 + "lib/libc/string/strtok.c", headers="string", edits=(("index(", "strchr("),))
    yield add("ffs", """
int i, sum=0;
for (i=offset; i<30; ++i) sum += unix_ffs(3L << i);
printf("%d\\n", sum);""", path=BSD43 + "lib/libc/string/ffs.c", prefix="static volatile int offset;")
    yield add("atoi", """
int i, sum=0;
for (i=0;i<5;++i) sum += unix_atoi(values[i]);
printf("%d\\n", sum);""", prefix='char *values[]={"  +1213", " -0078", "12.5", "333", "n/a"};')
    yield add("atol", """
int i;
long sum=0;
for (i=0;i<5;++i) sum += unix_atol(values[i]);
printf("%ld\\n", sum);""", prefix='char *values[]={"  210000000", "-109888", "30203", "55.", "+67"};')
    yield add("rand", """
int i;
unsigned short x=0;
unix_srand(456);
for(i=0;i<100;++i) x ^= unix_rand();
printf("%u\\n", (unsigned)x);""", void="srand", rename="rand srand",
              edits=(("static\tlong", "static unsigned long"),))
    yield add("getenv", """
puts(unix_getenv("PATH")); puts(unix_getenv("USER")); putchar(unix_getenv("NO")?'Y':'N');
putchar(10);""", prefix='char *env[]={"USER=fred","PAT=wrong","SHELL=sh","PATH=/bin:/usr/bin",0};',
              edits=(("extern\tchar **environ;", "char **environ=env;"), ("char\t*nvmatch();", "")),
              rename="getenv environ")
    yield add("mktemp", """
char s[]="tmp.file.XXXXXX";
puts(unix_mktemp(s));""", prefix="""
static int tries;
#define getpid() 12345
#define access(path,mode) (++tries < 5 ? 0 : -1)
""")
    yield add("swab", """
int i;
unsigned short a[64], b[64];
for (i=0;i<64;i++) a[i]=i*111;
unix_swab(a,b,128);
for (i=0;i<64;i++) putchar('A'+(b[i]%26));
putchar(10);""", void="swab", edits=(("short *pf", "unsigned short *pf"),
                                      ("(*pf << 8)", "((unsigned)*pf << 8)")))
    yield add("qsort", 'unix_qsort(s, sizeof(s)-1, 1, order); puts(s);', void="qsort qs1 qsexc qstexc",
              edits=(("(*qscmp)()", "(*qscmp)(char *,char *)"), ("(*fc)()", "(*fc)(char *,char *)")),
              prefix="""
static char s[]="314159265358979323846264338327950288419716939937510";
static int order(char *a,char *b) { return *a-*b; }
""")
    yield add("timezone", """
int i;
for(i=0;i<=480;i+=60) puts(unix_timezone(i, i%120==0));""")
    yield add("ecvt", """
int d,s;
puts(unix_ecvt(-123.625,6,&d,&s)); printf("%d %d\\n",d,s);
puts(unix_ecvt(.0078125,5,&d,&s)); printf("%d %d\\n",d,s);""",
              edits=(("char\t*cvt();", ""), ("double modf();", "")), rename="ecvt fcvt", headers="math")
    for name in ("inet_addr", "inet_network"):
        yield add(name, f"""
int i;
unsigned long n;
for(i=0;i<4;++i) {{
    n = unix_{name}(values[i]);
    printf("%u %u\\n",(unsigned)(n>>16)&65535U,(unsigned)n&65535U);
}}""", path=BERKELEY + "lib/libc/inet/" + name + ".c", headers="ctype",
                  prefix='typedef unsigned long u_long;\n#define htonl(x) (x)\n'
                         'char *values[]={"17.4.3.1","127.3","0x12.024.7","9.8.7.6"};')
    for name in ("fgets", "gets", "rdwr", "fputs", "puts"):
        body = {
            "fgets": "char s[20]; while(unix_fgets(s,20,stdin)) puts(s);",
            "gets": "char s[80]; while(unix_gets(s)) puts(s);",
            "rdwr": "char s[12]; int n; while((n=unix_fread(s,2,6,stdin))) unix_fwrite(s,2,n,stdout); putchar(10);",
            "fputs": "int i; for(i=0;i<5;i++) unix_fputs(a+i,stdout); putchar(10);",
            "puts": "int i; for(i=0;i<5;i++) unix_puts(a+i);",
        }[name]
        yield add(name, body, path=V7 + "libc/stdio/" + name + ".c",
                  stream="1. The quick brown fox jumps over the lazy dog.\n2. Last line.\n"*3,
                  prefix=strings if name in ("fputs", "puts") else "",
                  rename="fread fwrite" if name == "rdwr" else name)
    yield add("abs", """
int i,sum=0;
for(i=offset-500;i<=500;i+=19) sum+=unix_abs(i);
printf("%d\\n",sum);""", prefix="static volatile int offset;")
    yield add("l3", """
char packed[48],back[64];
int i;
for(i=0;i<48;i++) packed[i]='A'+i%26;
unix_l3tol(back,packed,16);
for(i=0;i<64;i++) putchar(back[i]?back[i]:'_');
putchar(10);""", rename="l3tol ltol3", void="l3tol ltol3",
              edits=(("long\t*lp;", "char\t*lp;"),))
    yield add("getopt", """
int c;
while((c=unix_getopt(7,args,"ab:cdf:"))!=EOF) {
    putchar(c);
    if(optarg) puts(optarg);
    else putchar(10);
}
puts(args[optind]);""", path=BSD43+"lib/libc/stdlib/getopt.c", headers="string",
              edits=(("char\t*index();", ""), ("index(ostr", "strchr(ostr"),
                     ("fputs(*nargv,stderr);fputs(s,stderr);", 'printf("%s%s",*nargv,s);'),
                     ("fputc(optopt,stderr)", "putchar(optopt)"),
                     ("fputc('\\n',stderr)", "putchar(10)")),
              prefix='static char *args[]={"test","-acb","one","-fhello","-d","--","file",0};')
    yield add("icvt", """
int digits, negative, i;
char *p;
long v;
for(v=-120034;v<120034;v+=11083) {
    p=icvt(v,&digits,&negative,8);
    if(negative) putchar('-');
    for(i=0;i<digits;i++) putchar(p[i]);
    putchar(10);
}""", path=V7+"libI77/fmtlib.c", kind="libI77", rename="")
    yield add("b_char", """
int i;
char a[41];
for(i=8;i<=40;i+=4) {
    b_char("A blank-padded string",a,i);
    a[i]=0;
    puts(a);
}""", path=V7+"libI77/util.c", lines=((12,16),), void="b_char", kind="libI77",
              edits=(("ftnlen", "int"),), rename="")
    for name in ("inet_netof", "inet_lnaof", "inet_ntoa", "inet_makeaddr"):
        # The original ABI passes a four-byte struct by value. Use its single
        # unsigned field directly on targets without struct argument support.
        edits = (("struct in_addr", "u_long"),)
        if name == "inet_makeaddr":
            edits += (("int net, host", "u_long net, host"), ("(*(u_long *)&addr)", "addr"))
            call = "unix_inet_makeaddr(nets[i],i+3)"
        elif name == "inet_ntoa":
            call = "unix_inet_ntoa(addr[i])"
        else:
            edits += (("in.s_addr", "in"), ("\n"+name+"(in)", "\nu_long "+name+"(in)"))
            call = "unix_"+name+"(addr[i])"
        expr = "puts("+call+");" if name=="inet_ntoa" else (
            "n="+call+'; printf("%u %u\\n",(unsigned)(n>>16)&65535U,(unsigned)n&65535U);')
        yield add(name, "int i;\nu_long n;\nfor(i=0;i<4;i++) {"+expr+"}",
                  path=BERKELEY+"lib/libc/inet/"+name+".c", edits=edits, prefix="""
typedef unsigned long u_long;
static u_long addr[]={0x12345678UL,0x80334455UL,0xc0000299UL,0x7f000001UL};
static u_long nets[]={42,0x8899UL,0xc00002UL,127};
#define htonl(x) (x)
#define ntohl(x) (x)
#define IN_CLASSA(x) (((x)&0x80000000UL)==0)
#define IN_CLASSB(x) (((x)&0xc0000000UL)==0x80000000UL)
#define IN_CLASSA_NET 0xff000000UL
#define IN_CLASSB_NET 0xffff0000UL
#define IN_CLASSC_NET 0xffffff00UL
#define IN_CLASSA_HOST 0xffffffUL
#define IN_CLASSB_HOST 0xffffUL
#define IN_CLASSC_HOST 0xffUL
#define IN_CLASSA_NSHIFT 24
#define IN_CLASSB_NSHIFT 16
#define IN_CLASSC_NSHIFT 8
""")
