#include <cpm.h>
#include <time.h>
#include <limits.h>

static int time_unbcd(unsigned char b)
{
    if ((b & 15) > 9) return -1;
    return (b >> 4) * 10 + (b & 15);
}

time_t time(time_t *out)
{
    unsigned char stamp[4] = {0};
    unsigned day;
    int h, m, s;
    time_t result = -1;
    if (cpm_bdos(12, 0) >= 0x30) {
        s = time_unbcd(cpm_bdos(105, (unsigned short)stamp));
        day = stamp[0] | (unsigned)stamp[1] << 8;
        h = time_unbcd(stamp[2]);
        m = time_unbcd(stamp[3]);
        /* CP/M day 1 = 1978-01-01. Reject absent clocks and timestamps
         * outside signed 32-bit time_t, including the last partial day. */
        if (day && day <= 21934 && h >= 0 && h < 24 &&
            m >= 0 && m < 60 && s >= 0 && s < 60) {
            unsigned long t = 252460800UL + (day - 1UL) * 86400UL +
                              h * 3600UL + m * 60UL + s;
            if (t <= LONG_MAX) result = (time_t)t;
        }
    }
    if (out) *out = result;
    return result;
}
