#include <time.h>
#include <string.h>

static const char *const cal_days[] = {"Sunday", "Monday", "Tuesday", "Wednesday",
                                        "Thursday", "Friday", "Saturday"};
static const char *const cal_months[] = {"January", "February", "March", "April",
    "May", "June", "July", "August", "September", "October", "November", "December"};

size_t strftime(char *s, size_t max, const char *fmt, const struct tm *t)
{
    const char *resume = NULL;
    size_t used = 0;
    if (!s || !max || !fmt || !t) return 0;
    while (*fmt || resume) {
        const char *text = NULL;
        char buf[6], spec;
        int num = 0, len = 2;
        if (!*fmt) { fmt = resume; resume = NULL; continue; }
        if (*fmt != '%') {
            if (used + 1 >= max) return 0;
            s[used++] = *fmt++;
            continue;
        }
        spec = *++fmt;
        if (!spec) return 0;
        ++fmt;
        switch (spec) {
        case 'a': case 'A':
            if ((unsigned)t->tm_wday > 6) return 0;
            text = cal_days[t->tm_wday];
            len = spec == 'a' ? 3 : strlen(text);
            break;
        case 'b': case 'B': case 'h':
            if ((unsigned)t->tm_mon > 11) return 0;
            text = cal_months[t->tm_mon];
            len = spec == 'B' ? strlen(text) : 3;
            break;
        case 'c': resume = fmt; fmt = "%a %b %e %H:%M:%S %Y"; continue;
        case 'D': case 'x': resume = fmt; fmt = "%m/%d/%y"; continue;
        case 'F': resume = fmt; fmt = "%Y-%m-%d"; continue;
        case 'r': resume = fmt; fmt = "%I:%M:%S %p"; continue;
        case 'R': resume = fmt; fmt = "%H:%M"; continue;
        case 'T': case 'X': resume = fmt; fmt = "%H:%M:%S"; continue;
        case 'C': num = (t->tm_year + 1900) / 100; break;
        case 'd': case 'e': num = t->tm_mday; break;
        case 'H': num = t->tm_hour; break;
        case 'I': num = t->tm_hour % 12; if (!num) num = 12; break;
        case 'j': num = t->tm_yday + 1; len = 3; break;
        case 'm': num = t->tm_mon + 1; break;
        case 'M': num = t->tm_min; break;
        case 'p': text = t->tm_hour < 12 ? "AM" : "PM"; break;
        case 'S': num = t->tm_sec; break;
        case 'u': num = t->tm_wday ? t->tm_wday : 7; len = 1; break;
        case 'U': num = (t->tm_yday + 7 - t->tm_wday) / 7; break;
        case 'w': num = t->tm_wday; len = 1; break;
        case 'W': num = (t->tm_yday + 7 - (t->tm_wday + 6) % 7) / 7; break;
        case 'y': num = (1900 + t->tm_year) % 100; break;
        case 'Y': num = 1900 + t->tm_year; len = 4; break;
        case 'Z': case 'z': continue;
        case '%': text = "%"; len = 1; break;
        case 'n': text = "\n"; len = 1; break;
        case 't': text = "\t"; len = 1; break;
        default: return 0;
        }
        if (max - used <= len) return 0;
        if (!text) {
            int i = len;
            if (num < 0) return 0;
            while (i) {
                buf[--i] = '0' + num % 10;
                num /= 10;
            }
            if (num) return 0;
            if (spec == 'e' && buf[0] == '0') buf[0] = ' ';
            text = buf;
        }
        memcpy(s + used, text, len);
        used += len;
    }
    s[used] = 0;
    return used;
}
