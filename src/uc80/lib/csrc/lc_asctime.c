#include <time.h>

char *asctime(const struct tm *t)
{
    static char cal_string[26];
    return strftime(cal_string, sizeof(cal_string), "%a %b %e %T %Y\n", t)
           ? cal_string : NULL;
}

char *ctime(const time_t *stamp)
{
    return asctime(localtime(stamp));
}
