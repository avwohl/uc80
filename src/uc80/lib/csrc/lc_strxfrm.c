#include <string.h>

/* The C locale's sort key is the byte string itself. */
size_t strxfrm(char *dest, const char *src, size_t n)
{
    size_t len = strlen(src);
    if (n) memcpy(dest, src, n <= len ? n : len + 1);
    return len;
}
