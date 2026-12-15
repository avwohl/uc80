# CP/M library interfaces

Use the default 16-bit Z80 ABI with the prebuilt CP/M library.
[Disk overlays](images.md) use the same BDOS and filename helpers.

## BDOS and directory search

[<cpm.h>](../src/uc80/lib/include/cpm.h) declares `cpm_bdos(fn, de)`
for the byte result in A and `cpm_bdoshl(fn, de)` for a word in HL.
The wrappers preserve IX and IY. Both arguments are unsigned shorts.

```c
#include <cpm.h>
#include <stdio.h>

int main(void) {
    cpm_search s;
    int found = cpm_findfirst(&s, "B:*.C");
    while (found == 1) {
        puts(s.name);
        found = cpm_findnext(&s);
    }
    return found < 0;
}
```

Each match supplies an uppercase filename without a drive prefix. A search
returns 1 on success, 0 at end and −1 on invalid arguments. BDOS has one
search cursor. Finish a search before starting another or doing other disk
I/O. The helpers restore the default DMA address of 0080h after each call.
`cpm_fcb(buf, name, wildcards)` fills a 36-byte FCB, including a drive
number for A through P. It returns 0 on success, −1 for invalid input.
With wildcards enabled, `?` matches one character and `*` fills the rest
of the field. CP/M paths use the current user number.

## Time and locale

`time` reads the CP/M 3 clock using [BDOS function 105](https://www.df.lth.se/~pi/cpm/files/ftp.mayn.de/pub/cpm/systems/cpm-3/cpm3doc/cpm3-pgr.pdf#page=159).
It converts day 1 (1978-01-01) and BCD clock fields to signed 32-bit
seconds since 1970. Missing clocks, invalid timestamps and dates after
2038-01-19 03:14:07 give `(time_t)-1`. `clock()` returns −1 because
CP/M supplies no process CPU timer.

`localtime` and `gmtime` share one static result and use the same clock
without a zone or daylight-saving adjustment. `mktime` normalizes the
fields, and `difftime` subtracts before rounding to floating point.
`ctime` and `asctime` share a 26-byte buffer. `strftime` supports the C89
conversions plus `%C %D %e %F %h %n %r %R %t %T %u %z`. Zone fields are
empty. A short buffer or unknown conversion gives zero.

`strcoll` and `strxfrm` use C-locale byte order. `localeconv` supplies
the international monetary fields as well. `system(NULL)` returns zero
because the library has no command processor. Software signal handlers
reset to the default when called. Default SIGINT is ignored and default
SIGTERM exits through BDOS. [Runtime tests](../tests/test_cpm_extensions.py)
exercise a directory, signal callbacks, the calendar and simulated CP/M 3
clocks.
