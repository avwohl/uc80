#include <time.h>

double difftime(time_t end, time_t start)
{
    /* Subtract first so that adjacent times remain distinguishable. */
    if (end >= start) return (double)((unsigned long)end - start);
    return -(double)((unsigned long)start - end);
}
