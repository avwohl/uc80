"""Historical commands with deterministic argv, stdin and filesystem fixtures."""

import binascii
import json

from .ports import V7, BERKELEY, BSD43, Case


TEXT = ("Season of mists and mellow fruitfulness,\n"
        "Close bosom-friend of the maturing sun;\n"
        "Conspiring with him how to load and bless\n"
        "With fruit the vines that round the thatch-eves run;\n"
        "To bend with apples the moss'd cottage-trees,\n")
WORDS = "ant\nape\napple\napples\napricot\nbeetle\ncat\ndog\neel\nfish\nfox\nzebra\n"


def command(name, args=(), stream="", *, directory=V7+"cmd/", void="", rename="",
            prefix="", no_args=False, **kw):
    # The old programs modify both the argument strings and the argv pointers.
    params = [f"static char arg{i}[]={json.dumps(a)};" for i,a in enumerate((name,*args))]
    n = len(params)
    argv = ",".join("arg"+str(i) for i in range(n))
    main = "unix_main();" if no_args else f"unix_main({n}, arguments);"
    driver = "\n".join(params) + f"""
static char *arguments[] = {{{argv},0}};
int main(void) {{
    {main}
    return 0;
}}"""
    return Case(name, "command", directory + name + ".c", driver,
                headers="stdlib ctype string", stream=stream, rename="main " + rename,
                prefix="#if defined(__SDCC) && !defined(__Z88DK)\nvoid exit(int);\n#endif\n" + prefix,
                void=void, **kw)


def commands():
    yield command("wc", stream=TEXT*2, void="wcp")
    yield command("rev", stream=TEXT*2, void="main")
    yield command("basename", ("/usr/src/cmd/awk/parse.c", ".c"),
                  edits=(("puts(p2, stdout)", "puts(p2)"),))
    yield command("echo", ("early", "Unix", "on", "a", "small", "machine"))
    yield command("uniq", ("-c",), "ant\nant\nbee\ncat\ncat\ncat\nfox\n"*4,
                  edits=(("char\t*skip();", ""),), void="printe pline")
    yield command("checkeq", ("-d$",), ".EQ\ndelim $$\n.EN\n$x\n+y$\n.EN\n.EQ\nx\n.EQ\n"*3,
                  void="main check")
    yield command("sum", stream=TEXT*4)
    yield command("cal", ("9", "1752"), void="main cal pstr",
                  edits=(("char\tdayw[] = {\n\t\" S  M Tu  W Th  F  S\"\n};",
                          'char dayw[] = " S  M Tu  W Th  F  S";'),))
    yield command("tr", ("-s", "a-z", "A-Z"), TEXT*2, edits=(("if(c==0) *--s->p = 0;", "if(c==0) --s->p;"),))
    yield command("cat", ("A", "B"), TEXT, second=WORDS, prefix="""
struct stat { int st_dev,st_ino,st_mode; };
#define S_IFMT 0170000
#define S_IFCHR 0020000
#define S_IFBLK 0060000
#define fileno(f) ((f)?0:1)
#define fstat(fd,b) ((b)->st_dev=0,(b)->st_ino=(fd),(b)->st_mode=0)
""")
    yield command("comm", ("A", "B"), WORDS, second="ant\nape\nball\ndog\nfrog\nprune\n",
                  void="wr copy", edits=(("FILE *openfil();", ""),
                      ("ra = --a;", "ra = a;"), ("rb = --b;", "rb = b;"),
                      ("while(*++ra == *++rb)\n\t\tif(*ra == '\\0')\treturn(0);",
                       "while(*ra == *rb) { if(!*ra) return 0; ++ra; ++rb; }")))
    yield command("cmp", ("A", "B"), TEXT, second=TEXT.replace("apples", "pears"),
                  edits=(("long\totoi();", ""), ('exit(1);\n\t}\n\teflg = 1;', 'exit(0);\n\t}\n\teflg = 1;')))
    yield command("grep", ("-n", "th.*e"), TEXT*3, void="execute compile succeed errexit",
                  edits=(("long ftell();", ""), ("%D", "%ld"), ("lp-- > curlp", "lp > curlp && --lp >= curlp")),
                  prefix="#define BSIZE 512\n")
    yield command("cb", stream="int f(int x){while(x>1){if(x%2)x=3*x+1;else x=x/2;}return x;}\n",
                  edits=(("char argv[];", "char *argv[];"),), rename="puts gets getch",
                  void="main ptabs puts gotelse comment")
    yield command("look", ("ap",), WORDS, void="main canon",
                  edits=(("puts(entry,stdout)", "puts(entry)"),))
    yield command("od", ("-x",), "0123456789abcdef"*3 + WORDS, void="main line putx cput putn pre offset",
                  edits=(("i, f, c;", "i, f; unsigned c;"),))
    yield command("join", ("A", "B"), "a 1\nb 2\nc 3\nc 4\ne 5\n",
                  second="a one\nb two\nc three\nc four\nd five\n",
                  void="output error", edits=(("long ftell();", ""), ('file1 file2");', 'file1 file2", "");'),
                      ("error(s1, s2, s3, s4, s5)\nchar *s1;", "error(s1,s2)\nchar *s1,*s2;"),
                      ("s1, s2, s3, s4, s5);", "s1, s2);")))
    yield command("tsort", stream="top mid\nmid bottom\nx y\nx mid\nmid y\nend end\ntop z\ny z\nz bottom\n",
                  void="main error note", rename="index",
                  edits=(("struct nodelist *index();", ""), ("struct nodelist *findloop();", ""),
                         ("struct nodelist *mark();", ""), ("char *malloc();", ""),
                         ('error("error 1")', 'error("error 1",empty)'), ('error("error 2")', 'error("error 2",empty)'),
                         ("t+1-s", "t-s+1")), prefix="""
static int pair_in(FILE *file,char *a,char *b) {
    char *s = file->p;
    if (!*s) return EOF;
    while (*s && *s!=' ') *a++=*s++;
    *a=0;
    if (*s) ++s;
    while (*s && *s!=10) *b++=*s++;
    *b=0;
    file->p=s+(*s!=0);
    return 2;
}
#define fscanf(f,fmt,a,b) pair_in(f,a,b)
""")
    yield command("col", ("-bx",), "abc\bX\txyz\n12345\b\b67\n"*4,
                  edits=(("char *strcpy();", ""), ("char *malloc();", "")),
                  void="outc store fetch emit incr decr")
    yield command("split", ("-3",), WORDS, prefix="""
#undef fopen
#define fopen(s,m) (puts(s),stdin)
""")
    ucb = BERKELEY + "ucb/"
    yield command("head", ("-6",), WORDS, directory=ucb, void="main copyout")
    yield command("expand", ("-4,10,16",), "a\tb\tc\td\nhello\tworld\n"*8, directory=ucb, void="getstops")
    yield command("fold", ("-18",), TEXT, directory=ucb, void="putch")
    yield command("colrm", ("3","11"), TEXT, directory=BSD43+"usr.bin/colrm/", void="main")
    yield command("unexpand", ("-a",), "        one     two             four\n"*6, directory=ucb, void="tabify")
    yield command("what", stream=TEXT+'@(#)early.c 1.0\nignore @()@(#)other 2.0>\n', directory=ucb, void="find")
    yield command("printenv", ("USER",), directory=ucb,
                  edits=(("extern\tchar **environ;", 'char *environ[]={"TZ=EST","USERS=all","USER=ken","PATH=/bin",0};'),),
                  rename="environ")
    yield command("soelim", stream=".TH cat 1\n.so B\n.SH NAME\ncat\n", second=TEXT, directory=ucb)
    yield command("apply", ("copy %1 to %2", "aa","bb","cc","dd","ee","ff"),
                  directory=ucb, lines=((1,106),), void="main",
                  edits=(("extern\tchar *getenv();", ""), ("system(cmd)", "(puts(cmd),0)"),
                         ("[-a%]", "[-a%%]")))
    yield command("colcrt", stream="Name\n_\bU_\bn_\bi_\bx\n  |\n---\nDescription\n",
                  directory=ucb, void="pflush move copy clear",
                  edits=(("267", "120"), ("266", "119"), ("265", "118"),
                         (") < 0) {", ") == NULL) {"), ("copy(page,", "copy(page[0],")))
    yield command("number", stream="12563\n90210\n8000015\n1.23\n", directory=BERKELEY+"games/",
                  no_args=True, void="main conv print cprint nline ones tens",
                  edits=(("while(c = getchar())", "while((c=getchar())!=EOF)"),
                         ("print(s)\n{", "print(s)\nchar *s;\n{")))
    yield command("factor", ("13860",), directory=BERKELEY+"games/", void="main printfactors",
                  edits=(('sscanf(argv[1], "%d", &n);', 'n=atoi(argv[1]);'),
                         ('while (scanf("%d", &n) == 1)', 'while (0)')))
    yield command("bcd", ("UNIX V7",), directory=BERKELEY+"games/", void="main puts", rename="puts",
                  edits=(("i>l", "i>=l"), ("&c!=", "&&c!="), ("[\b\1\1\1\1\1]", "*"), ("{&s[0]}", "s")))
    yield command("uuencode", ("verse",), TEXT*3, directory=BSD43+"usr.bin/uuencode/", void="encode outdec",
                  prefix="""
struct stat {int st_mode;};
#define fstat(fd,b) (-1)
#define isatty(fd) 0
#define umask(mask) 022
""")
    encoded = "".join(binascii.b2a_uu(WORDS[i:i+42].encode()).decode() for i in range(0,len(WORDS),42))
    yield Case("uudecode", "extract", BSD43+"usr.bin/uudecode/uudecode.c",
               "int main(void) { decode(stdin,stdout); return 0; }", stream=encoded+"\x60\n",
               headers="stdlib", lines=((17,17),(98,146)), void="decode outdec")


def additional():
    yield command("fgrep", ("-n", "fruit\napples\nmists"), TEXT*2, void="execute cgotofn cfail overflo",
                  edits=(("MAXSIZ 6000", "MAXSIZ 512"), ("QSIZE 400", "QSIZE 96")),
                  prefix="""
#define open(path,mode) 0
static int block_read(char *p, int n) {
    int i=0;
    while (i<n && *input_one.p) p[i++]=*input_one.p++;
    return i;
}
#define read(fd,p,n) block_read(p,n)
""")
    yield command("chmod", ("u+x,g=u,o-rwx", "a", "b", "c", "d"), rename="abs",
                  prefix="""
struct stat {unsigned st_mode;};
#define umask(m) 022
#define stat(s,b) ((b)->st_mode=0600+((*s-'a')<<6),0)
#define chmod(s,m) printf("%s %d\\n",s,(int)(m))
""")
    yield command("fortune", stream=WORDS + TEXT, directory=V7+"games/", no_args=True,
                  edits=(("time(&t);", "t=1024;"), ("getpid()", "33"), ("srand(", "seed_rng("),
                         ("rand()", "roll()")), prefix="""
static unsigned short rng;
static void seed_rng(int n) {rng=n;}
static int roll(void) {rng=rng*109U+89U; return rng>>1;}
""")
    yield command("hangman", stream="a\ne\nx\ne\nm\nu\nl\nt\no\nr\n", directory=V7+"games/",
                  second="ant\nape\nemulator\ncomputer\n", void="main setup startnew stateout getguess wordout youwon fatal getword pscore",
                  edits=(("time(tvec);",""),("srand(tvec[1]+tvec[2]);",""),
                         ("rand()/32768.", "0.0"), ("dictfile=DICT", 'dictfile="B"'),
                         ("gets(gbuf)", "fgets(gbuf,128,stdin)"),
                         ('fscanf(dict,"%s\\n",buf)', 'fgets(buf,128,dict)'),
                         ('fscanf(dict,"%s\\n",wbuf)==EOF', 'fgets(wbuf,128,dict)==NULL'),
                         ("for(i=j=0;", "wbuf[strlen(wbuf)-1]=0; for(i=j=0;"),
                         ("long int freq[]", "long int freq[] ="),
                         ("else youwon();", "else youwon(); break;")),
                  prefix="""
struct stat { long st_size; };
#define stat(s,b) ((b)->st_size=strlen(start_two),0)
""")
    yield Case("ls-mode", "extract", V7+"cmd/ls.c", """
int main(void) {
    int i;
    for(i=0; i<32; ++i) {pmode(i*127); putchar(10);}
    return 0;
}""", lines=((245,275),), void="pmode select", prefix="""
#define S_IREAD 0400
#define S_IWRITE 0200
#define S_IEXEC 0100
#define S_ISUID 04000
#define S_ISGID 02000
#define S_ISVTX 01000
int flags;
""")
    yield Case("sort-lines", "extract", V7+"cmd/sort.c", """
int main(void) {fields[0].rflg=1; sort(); return 0;}
""", stream=TEXT + WORDS + TEXT, lines=((287,342),(661,675),(819,900)), void="sort qsort",
               prefix="""
static char *lspace[100], tspace[2048];
static int nlines=99,ntext=1900,eargc=1,nfiles=1,uflg;
static FILE *is,*os;
static struct field {int rflg;} fields[1];
#define setfil(i) ((i),(char *)0)
#define cant(s) puts("input error")
#define oldfile()
#define newfile() puts("out of space")
""", rename="qsort", edits=(("(*compare)(", "cmpa("),))
    yield Case("awk-fields", "extract", V7+"cmd/awk/lib.c", """
int main(void) {
    int j;
    while(fgets(record,256,stdin)) {
        fldbld();
        for(j=1;j<=maxfld;j++) {
            if(fldtab[j].tval&NUM) printf("%d\\n",(int)fldtab[j].fval);
            else puts(fldtab[j].sval);
        }
    }
    return 0;
}""", lines=((101,154),(159,159),(212,271)), void="fldbld", rename="isnumber", headers="stdlib ctype math",
               stream="arch pdp 11 1979\nwords 21.50 -17\n +2e2 text 1000 .125\n3.2.1 nope\n"*3,
               prefix="""
#define MAXFLD 32
#define FLD 1
#define STR 2
#define NUM 4
#define xfree(p)
#define error(a,b,c) puts("field overflow")
struct cell {int tval; char *sval; double fval;} fldtab[MAXFLD];
char record[256], fields[256], *sepstr=" ", **FS=&sepstr;
int maxfld, donefld;
""")
    yield Case("uucp", "extract", V7+"cmd/uucp/getprm.c", """
int main(void) {
    char token[64],sys[64],rest[64];
    char *p="copy east!list (local file) | cat > lhs!out; echo (all done)";
    while((p=getprm(p,token))!=0) {
        if(split(token,sys,rest)) puts(sys);
        puts(rest);
    }
    return 0;
}""", headers="string", edits=(("index(", "strchr("),))
    yield Case("refer-shell", "extract", V7+"cmd/refer/shell.c", """
int main(void) {shell(sizeof(data)-1,before,exchange); puts(data); return 0;}
""", void="shell", edits=(("(*comp)(), (*exch)()", "(*comp)(int,int), (*exch)(int,int)"),), prefix="""
static char data[]="The quick brown fox jumps over the lazy dog";
static int before(int i,int j) {return data[i]<=data[j];}
static int exchange(int i,int j) {char x=data[i]; data[i]=data[j]; data[j]=x; return 0;}
""")
    yield Case("cribbage", "extract", BERKELEY+"games/cribbage/score.c", """
int main(void) {
    struct card hand[5];
    int i,j;
    for(i=0;i<8;i++) {
        for(j=0;j<5;j++) hand[j].rank=i+j/2;
        printf("%d %d\\n",fifteens(hand,5),pairuns(hand,5));
    }
    return 0;
}""", lines=((59,60),(143,254)), edits=(("CARD","struct card"),("BOOLEAN","int")),
               prefix="struct card {int rank,suit;};\n#define TRUE 1\n#define FALSE 0\n")

    # The original drivers use Unix files, terminals or live play. Take
    # self-contained algorithms with repeatable inputs from those programs.
    yield Case("quiz", "extract", V7+"games/quiz.c", r"""
int main(void) {
    static char *word[]={"Cat","dog","dogs","bats","bat","rat","Hat","catalog"};
    int i;
    for(i=0;i<8;i++) printf("%d\n",cmp(word[i],"[cat|bat|dog]{s}"));
    return 0;
}""", lines=((60,178),), prefix="static char *eu,*ev;")
    yield Case("wump", "extract", V7+"games/wump.c", r"""
int main(void) {
    int i,j;
    for(i=0;i<NROOM;i++) {
        for(j=0;j<NTUNN;j++) room[i].tunn[j]=(i+1+j*j*3)%NROOM;
        room[i].flag=i%5==1?1:i%3==2?2:0;
    }
    for(i=0;i<NROOM;i++)
        printf("%d %d\n",hazard(room+i,1),hazard(room+i,2));
    return 0;
}""", lines=((9,17),(356,369)), edits=(("near(", "hazard("),))
    yield Case("backgammon", "extract", V7+"games/backgammon.c",
               "int main(void) { prtbrd(); return 0; }", lines=((15,20),(504,563)),
               edits=(("[]  ", "[]= "), ("putchar('\\r' )", "putchar('\\n' )")),
               void="prtbrd numline colorline")
    yield Case("dd", "extract", V7+"cmd/dd.c", r"""
int main(void) {
    static char *sizes[]={"2k","3x4b","4*5x6","12","7b","2x6k"};
    int i;
    for(i=0;i<6;i++) { string=sizes[i]; printf("%d\n",number(BIG)); }
    return 0;
}""", lines=((380,417),), prefix="#define BIG 32767\nchar *string;",
               edits=(("fprintf(stderr,", "printf("), ("%D", "%ld"), ("exit(1);", "return -1;")))
    yield Case("make-suffix", "extract", V7+"cmd/make/misc.c", """
int main(void) {
    static char *src[]={"sub/asm.c","test.o","a.c","Makefile","libc/cc.c","c",".c.old"};
    int i;
    char dst[32];
    for(i=0;i<7;i++) if(suffix(src[i],".c",dst)) puts(dst);
    return 0;
}""", lines=((111,131),))
    yield Case("units-hash", "extract", V7+"cmd/units.c", r"""
int main(void) {
    static char *keys[]={"ounce","pound","grain","foot","meter","yard","kg","ounce","meter"};
    int i;
    struct table *t;
    for(i=0;i<9;i++) {
        t=hash(keys[i]);
        t->name=keys[i];
        printf("%d\n",(int)(t-table));
    }
    return 0;
}""", lines=((252,263),(434,457)), prefix="#define NTAB 11\nstruct table {char *name;} table[NTAB];",
               edits=(("unsigned h;", "unsigned short h;"), ("h*57", "(unsigned)h*57")))
    words = 'static char *words[]={"brim","speak","Sun","written","twig","boxes","jump","can","run","win"};\n'
    for name, path, lines, func, edits in (
        ("ptx", "ptx", ((505,530),), "hash", ()),
        ("spell", "spell/spell", ((461,473),(486,498)), "monosyl",
         (("while(--ep>=bp)", "while(ep>bp && --ep>=bp)"),)),
    ):
        yield Case(name, "extract", V7+"cmd/"+path+".c", f"""
int main(void) {{
    int i;
    char *p;
    for(i=0;i<10;i++) {{
        p=words[i];
        printf("%d\\n",{func}(p,p+strlen(p)));
    }}
    return 0;
}}""", lines=lines, edits=edits, headers="string ctype",
                   prefix=words+"#define MASK 03777\n#define Tolower tolower\n")
    yield Case("sh-glob", "extract", V7+"cmd/sh/expand.c", r"""
int main(void) {
    int i;
    for(i=0;i<10;i++) printf("%d %d\n",gmatch(words[i],"*[a-i]?"),gmatch(words[i],"[b-r]*n"));
    return 0;
}""", lines=((114,157),), edits=(("REG STRING\ts, p;", "char *s, *p;"),),
               prefix=words+"""
#define REG
#define INT int
#define CHAR char
#define BOOL int
#define STRIP 0177
#define MINUS '-'
#define IF if(
#define THEN ){
#define FI ;}
#define ELIF ;}else if(
#define ELSE ;}else{
#define SWITCH switch(
#define IN ){
#define ENDSW }
#define WHILE while(
#define DO ){
#define OD ;}
#define ANDF &&
""")
