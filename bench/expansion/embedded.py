"""Standalone application-level callers of small embedded C libraries."""

import re


def combine(files, *names):
    return (
        "\n".join(re.sub('^#include "[^"]+"', "", files[n], flags=re.MULTILINE) for n in names)
        + "\n#include <stdio.h>\n"
    )


def regex(files):
    return (
        "re.c",
        combine(files, "re.h", "re.c")
        + r"""
int main(void) {
    char *data[] = {"rev-08.312", "No numbers", "score=63", "u9", "up-1033"};
    for (int i=0; i<5; ++i) {
        int n=0;
        int pos=re_match("[0-9]+", data[i], &n);
        printf("%d %d\n",pos,n);
    }
    return 0;
}
""",
    )


def vec(files):
    return (
        "src/vec.c",
        combine(files, "src/vec.h", "src/vec.c")
        + r"""
int main(void) {
    vec_int_t v;
    vec_init(&v);
    for (int i=0;i<23;++i) vec_push(&v, (i*i+1)%37);
    vec_splice(&v, 2, 5);
    vec_insert(&v, 4, 42);
    vec_reverse(&v);
    while(v.length) printf("%d\n",vec_pop(&v));
    vec_deinit(&v);
    return 0;
}
""",
    )


def ht(files):
    src = combine(files, "ht.h", "ht.c")
    src = src.replace("6037UL", "6037ULL").replace("8211UL", "8211ULL")
    return (
        "ht.c",
        src
        + r"""
int main(void) {
    char *words[]={"oak","beech","elm","oak","fir","oak","ash","elm","birch","fir","yew"};
    ht *map=ht_create();
    int count[11]={0};
    for (int i=0; i<11; ++i) {
        int *n=ht_get(map,words[i]);
        if(!n) {
            n=count+i;
            if(!ht_set(map, words[i], n)) return 1;
        }
        ++*n;
    }
    for(int i=0; i<11; ++i) printf("%s %d\n",words[i],*(int*)ht_get(map,words[i]));
    ht_destroy(map);
    return 0;
}
""",
    )


def npf(files):
    return (
        "nanoprintf.h",
        "#define NANOPRINTF_IMPLEMENTATION\n"
        + files["nanoprintf.h"]
        + r"""
#include <stdio.h>
int main(void) {
    char buf[50];
    for (int i=-80; i<=80; i+=8) {
        npf_snprintf(buf,sizeof(buf),"%+06d %-6u %04x %o",i,(unsigned)(i*i),(unsigned)(i+80),(unsigned)(80-i));
        puts(buf);
    }
    return 0;
}
""",
    )


def tcl(files):
    return (
        "tcl.c",
        "#define TEST\n"
        + files["tcl.c"]
        + r"""
int main(void) {
    struct tcl t;
    const char script[]="set a 2; set b 7; puts [+ $a $b]; puts [* $a $b]; puts [* [+ $a 4] $b];";
    tcl_init(&t);
    int r=tcl_eval(&t,script,sizeof(script)-1);
    tcl_destroy(&t);
    return r != FNORMAL;
}
""",
    )


def jsmn(files):
    return (
        "jsmn.h",
        combine(files, "jsmn.h")
        + r"""
static const char doc[]="{\"name\":\"oak\",\"ports\":[42,65,77],\"on\":true,\"groups\":{\"alpha\":1,\"beta\":2}}";
int main(void) {
   jsmn_parser p;
   jsmntok_t t[32];
   int i,j,n;
   jsmn_init(&p);
   n=jsmn_parse(&p,doc,sizeof(doc)-1,t,32);
   if(n<1) return 1;
   for(i=0;i<n;i++) {
      printf("%d %d ",(int)t[i].type,t[i].size);
      for(j=t[i].start;j<t[i].end;j++) putchar(doc[j]);
      putchar('\n');
   }
   return 0;
}
""",
    )


def inih(files):
    src = combine(files, "ini.h", "ini.c")
    src = (
        src[: src.index("int ini_parse_file(FILE* file, ini_handler handler, void* user)\n{")]
        + src[src.index("/* An ini_reader function") :]
    )
    # Select the standard function to evaluate *--end just once.
    src = "#include <ctype.h>\n#undef isspace\n" + src
    return (
        "ini.c",
        src
        + r"""
static int onitem(void *p, const char *section, const char *name, const char *value) {
   printf("[%s] %s=%s\n",section,name,value);
   return 1;
}
int main(void) {
    int status=ini_parse_string("; config\n[machine]\nname=Kaypro\nram = 64 ; KiB\n[serial]\nport: A\nspeed = 19200\n",onitem,NULL);
    printf("status %d\n",status);
    return status;
}
""",
    )


def heatshrink(files):
    src = "#define HEATSHRINK_DYNAMIC_ALLOC 0\n" + combine(
        files,
        "heatshrink_common.h",
        "heatshrink_config.h",
        "heatshrink_encoder.h",
        "heatshrink_encoder.c",
    )
    return (
        "heatshrink_encoder.c",
        src
        + r"""
static heatshrink_encoder enc;
static uint8_t message[]="alpha bravo alpha bravo alpha charlie bravo alpha charlie bravo bravo\n";
int main(void) {
    uint8_t data[128]; size_t taken,n,i;
    heatshrink_encoder_reset(&enc);
    if(heatshrink_encoder_sink(&enc,message,sizeof(message)-1,&taken)<0 || taken!=sizeof(message)-1) return 1;
    while(heatshrink_encoder_finish(&enc)==HSER_FINISH_MORE) {
        if(heatshrink_encoder_poll(&enc,data,sizeof(data),&n)<0) return 2;
        for(i=0;i<n;i++)printf("%02x",(unsigned)data[i]);
    }
    putchar('\n');
    return 0;
}
""",
    )


PROGRAMS = {f.__name__: f for f in (regex, vec, ht, npf, tcl, jsmn, inih, heatshrink)}
