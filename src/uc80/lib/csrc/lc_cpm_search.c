#include <cpm.h>

static int search_read(cpm_search *s, unsigned fn)
{
    unsigned char *entry;
    unsigned slot, i, n = 0;
    cpm_bdos(26, (unsigned short)s->dma);
    slot = cpm_bdos(fn, (unsigned short)s->fcb);
    cpm_bdos(26, 0x80);
    s->name[0] = 0;
    if (slot > 3) return 0;
    entry = s->dma + 32 * slot;
    for (i = 1; i <= 11; ++i) {
        unsigned char c = entry[i] & 127;
        if (c == ' ') continue;
        if (i == 9) s->name[n++] = '.';
        s->name[n++] = c;
    }
    s->name[n] = 0;
    return 1;
}

int cpm_findfirst(cpm_search *s, const char *pattern)
{
    if (!s || cpm_fcb(s->fcb, pattern, 1)) return -1;
    return search_read(s, 17);
}

int cpm_findnext(cpm_search *s)
{
    if (!s) return -1;
    if (!s->name[0]) return 0;
    return search_read(s, 18);
}
