#include <cpm.h>
#include <string.h>

static unsigned char fcb_upper(unsigned char c)
{
    return c >= 'a' && c <= 'z' ? c - 32 : c;
}

int cpm_fcb(unsigned char *fcb, const char *name, int wildcards)
{
    unsigned i = 1, end = 9;
    unsigned char c;
    if (!fcb || !name || !*name) return -1;
    memset(fcb, 0, 36);
    memset(fcb + 1, ' ', 11);
    if (name[1] == ':') {
        c = fcb_upper(*name);
        if (c < 'A' || c > 'P') return -1;
        fcb[0] = c - 'A' + 1;
        name += 2;
    }
    if (!*name || *name == '.') return -1;
    while (*name) {
        c = fcb_upper(*name++);
        if (c == '.' && end == 9) {
            i = 9;
            end = 12;
        } else if (c == '*' && wildcards && i < end) {
            while (i < end) fcb[i++] = '?';
        } else {
            if (i >= end || c <= ' ' || c >= 127 ||
                strchr(".:;/\\<>[]=,", c) || c == '*' || (c == '?' && !wildcards))
                return -1;
            fcb[i++] = c;
        }
    }
    return 0;
}
