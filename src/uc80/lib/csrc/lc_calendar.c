#include <time.h>

/* CP/M has a local clock without a timezone. Use the same scale for
 * localtime and gmtime. Day zero is Thursday, 1970-01-01. */
static int cal_leap(int year)
{
    return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
}

static int cal_month(int year, int month)
{
    static const unsigned char days[] = {31,28,31,30,31,30,31,31,30,31,30,31};
    return days[month] + (month == 1 && cal_leap(year));
}

static void cal_split(struct tm *t, long day, long sec)
{
    int year = 1970, month = 0;
    t->tm_sec = sec % 60;
    sec /= 60;
    t->tm_min = sec % 60;
    t->tm_hour = sec / 60;
    t->tm_wday = (day + 4 + 7L * 4000) % 7;
    while (day < 0) {
        --year;
        day += 365 + cal_leap(year);
    }
    while (day >= 365 + cal_leap(year)) {
        day -= 365 + cal_leap(year);
        ++year;
    }
    t->tm_year = year - 1900;
    t->tm_yday = day;
    while (day >= cal_month(year, month)) {
        day -= cal_month(year, month);
        ++month;
    }
    t->tm_mon = month;
    t->tm_mday = day + 1;
    t->tm_isdst = 0;
}

/* ALIAS: gmtime = localtime */
struct tm *gmtime(const time_t *stamp)
{
    static struct tm cal_time;
    long d, sec;
    if (!stamp) return NULL;
    d = *stamp / 86400L;
    sec = *stamp % 86400L;
    if (sec < 0) { sec += 86400L; --d; }
    cal_split(&cal_time, d, sec);
    return &cal_time;
}

time_t mktime(struct tm *t)
{
    long d, sec, year;
    int month, y;
    if (!t) return -1;
    year = 1900L + t->tm_year + t->tm_mon / 12;
    month = t->tm_mon % 12;
    if (month < 0) { month += 12; --year; }
    /* Even the largest 16-bit day/hour corrections cannot span 100 years. */
    if (year < 1800 || year > 2140) return -1;
    sec = t->tm_hour * 3600L + t->tm_min * 60L + t->tm_sec;
    d = t->tm_mday - 1L + sec / 86400L;
    sec %= 86400L;
    if (sec < 0) { sec += 86400L; --d; }
    for (y = 1970; y < year; ++y) d += 365 + cal_leap(y);
    for (y = 1970; y > year; ) { --y; d -= 365 + cal_leap(y); }
    while (month) { --month; d += cal_month(year, month); }
    /* The first and last days are partial. Avoid signed overflow even
     * while forming midnight on the first day. */
    if (d < -24856L || d > 24855L ||
        (d == -24856L && sec < 74752L) ||
        (d == 24855L && sec > 11647L)) return -1;
    cal_split(t, d, sec);
    return (time_t)((unsigned long)d * 86400UL + sec);
}
