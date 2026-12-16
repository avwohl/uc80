"""Small in-memory Unix input files. No target needs a Unix filesystem."""
import json
import re


def streams(first, second, source):
    code = """
#undef FILE
#define FILE input_file
typedef struct {char *p; int eof;} input_file;
#undef stdin
#define stdin (&input_one)
#undef EOF
#define EOF (-1)
#undef BUFSIZ
#define BUFSIZ 512
#undef getc
#undef getchar
#undef putc
#undef ferror
#undef feof
#define getchar() take(stdin)
#define getc(f) take(f)
#define putc(c,f) putchar(c)
#define ferror(f) 0
#define feof(f) ((f)->eof)
#define fflush(f) 0
#define fclose(f) 0
#define close(fd) 0
#define setbuf(f,b)
#define perror(s) puts(s)
#define freopen(s,m,f) (f)
#define fopen(s,m) (*(s)=='B'?&input_two:stdin)
"""
    seek = re.search(r"\b(fseek|ftell)\s*\(", source)
    if seek:
        code += f"static char start_one[]={json.dumps(first)};\n"
        code += f"static char start_two[]={json.dumps(second)};\n"
        code += "static FILE input_one = {start_one,0}, input_two = {start_two,0};\n"
    else:
        code += f"static FILE input_one = {{{json.dumps(first)},0}};\n"
        if re.search(r"\bfopen\s*\(", source):
            code += f"static FILE input_two = {{{json.dumps(second)},0}};\n"
    if re.search(r"\b(getc|getchar|fgets)\s*\(", source):
        code += """
static int take(FILE *f) {
    if (*f->p) return *f->p++;
    f->eof=1;
    return EOF;
}
"""
    if re.search(r"\bfgets\s*\(", source):
        code += """
#define fgets line_in
static char *line_in(char *s,int n,FILE *f) {
    int c, i=0;
    while(i<n-1 && (c=take(f))!=EOF) {
        s[i++]=c;
        if(c==10) break;
    }
    s[i]=0;
    return i?s:0;
}
"""
    if re.search(r"\bfputs\s*\(", source):
        code += """
#undef fputs
#define fputs(s,f) text_out(s)
static void text_out(char *s) {while(*s) putchar(*s++);}
"""
    if seek:
        code += """
#define ftell(f) ((long)((f)->p-((f)==stdin?start_one:start_two)))
static int reposition(FILE *f,long pos,int whence) {
    f->p = f==stdin?start_one:start_two;
    if (whence==2) while (*f->p) f->p++;
    f->p += (int)pos;
    f->eof=0;
    return 0;
}
#define fseek reposition
"""
    if re.search(r"\bfread\s*\(", source):
        code += """
#define fread(s,w,n,f) read_bytes(s,n,f)
static int read_bytes(char *s,int n,FILE *file) {
    int i=0;
    while(i<n && *file->p) s[i++]=*file->p++;
    return i;
}
"""
    if "malloc(" in source:
        code += "#ifdef __Z88DK\n#pragma output CRT_HEAP_AMALLOC = 1\n#endif\n"
    return code
