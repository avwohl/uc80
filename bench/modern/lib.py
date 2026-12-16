"""Hosted callers for small Embedded Artistry libc routines."""
import re


CALLS = {
    "memchr": "puts(fn(a,'l',40));",
    "memrchr": "puts(fn(a,'r',40));",
    "memcmp": 'printf("%d",fn(a,b,27)>0);',
    "memmem": 'puts(fn(a,40,"brown",5));',
    "memset": "fn(a+8,'*',17); puts(a);",
    "strcat": "puts(fn(b,a));",
    "strchr": "puts(fn(a,'x'));",
    "strchrnul": "puts(fn(a,'v'));",
    "strcmp": 'printf("%d",fn(a,b)>0);',
    "strcpy": "puts(fn(b,a));",
    "strcspn": 'printf("%u",(unsigned)fn(a,"yz"));',
    "strdup": "puts(fn(a));",
    "strncat": "puts(fn(b,a,15));",
    "strncmp": 'printf("%d",fn(a,b,27)>0);',
    "strncpy": "fn(b,a,23); puts(b);",
    "strndup": "puts(fn(a,29));",
    "strnlen": 'printf("%u",(unsigned)fn(a,55));',
    "strnstr": 'puts(fn(a,"jumps",31));',
    "strpbrk": 'puts(fn(a,"yz"));',
    "strrchr": "puts(fn(a,'o'));",
    "strspn": 'printf("%u",(unsigned)fn(a,"the quickbrownfxjumps"));',
    "strstr": 'puts(fn(a,"over"));',
    "strtok": 'char *p=fn(a," "); while(p){puts(p);p=fn(0," ");}',
}
CONVERSIONS = {
    "atoi": 'fn("-19762!")', "atol": 'fn("-17292301!")',
    "strtol": 'fn("  -0x4e71abc!",0,0)', "strtoul": 'fn("ab4350",0,16)',
    "atof": 'fn("-173.125")*8',
}
HEADER = """
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <limits.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
"""
ARRAY = """
static int cmp_int(const void *a, const void *b) {return *(const int*)a-*(const int*)b;}
"""
DEPENDS = {"strrchr": "memrchr", "strchr": "strchrnul", "strcspn": "strchrnul",
           "strncpy": "strnlen", "strncat": "strnlen"}


def cases(files):
    for name in list(CALLS) + list(CONVERSIONS) + ["bsearch", "qsort", "heapsort"]:
        base = "src/string/" if name in CALLS else "src/stdlib/"
        path = base + name + ".c"
        code = files[path]
        if name in DEPENDS:
            code = files[base + DEPENDS[name] + ".c"] + "\n" + code
        code = re.sub(r'^#include (?:".*?"|<sys/cdefs.h>|<strings.h>)', "", code, flags=re.M)
        code = code.replace("__attribute__((weak))", "").replace("__restrict", "restrict")
        symbol = "__" + name if name in ("strchrnul", "memrchr") else name
        code = re.sub(rf"\b{symbol}\b", "lib_test", code)
        code = code.replace("__strchrnul", "find_end").replace("__memrchr", "find_last")
        if name in CALLS:
            body = ('char a[64]="the quick brown fox jumps over the lazy dog",'
                    'b[96]="the quick brown fox jumps onto the log";\n' + CALLS[name])
        elif name in CONVERSIONS:
            body = 'printf("%ld",(long)(' + CONVERSIONS[name] + '));'
        else:
            code += "\n" + ARRAY
            if name == "bsearch":
                body = ('int a[]={1,2,4,6,7,9,12,13,15,16,18,21,22,25,27,31},key=21;'
                        'printf("%d",*(int*)fn(&key,a,16,sizeof(int),cmp_int));')
            else:
                body = ('int a[]={9,8,7,11,3,8,16,3,4,5,2,1,10,15,7,6};'
                        'fn(a,16,sizeof(int),cmp_int);'
                        'for(int i=0;i<16;i++) printf("%d ",a[i]);')
        yield name, path, (HEADER + code + '\nint main(void){\n' + body.replace("fn(", "lib_test(")
                           + '\nputs(""); return 0;}\n')
