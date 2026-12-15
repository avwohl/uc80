"""CP/M library interfaces against cpmemu and a controllable CP/M 3 clock."""
import subprocess
import sys

from .test_struct_return_abi import build_and_run, CPMEMU, REPO, pytestmark  # noqa: F401

sys.path.insert(0, str(REPO / "bench"))
from romrun import Machine  # noqa: E402


def test_directory(tmp_path):
    source = r"""
#include <stdio.h>
#include <string.h>
#include <cpm.h>
int main(void) {
    unsigned char f[36];
    cpm_search search;
    int result, seen = 0;
    if (cpm_fcb(f, "b:abc*.t?t", 1) || f[0] != 2 ||
        memcmp(f + 1, "ABC?????T?T", 11) || f[35]) return 1;
    if (!cpm_fcb(f, "*.txt", 0) || !cpm_fcb(f, "Q:X", 0) ||
        !cpm_fcb(f, "toolongxx.c", 0) || !cpm_fcb(f, ".xxx", 0) ||
        !cpm_fcb(f, "x.xxx.y", 1) || !cpm_fcb(f, "a/b", 1)) return 1;
    if (cpm_findfirst(NULL, "*.*") != -1 || cpm_findnext(NULL) != -1) return 2;
    result = cpm_findfirst(&search, "a*.txt");
    while (result == 1) {
        if (!strcmp(search.name, "A01.TXT")) seen |= 1;
        else if (!strcmp(search.name, "A02.TXT")) seen |= 2;
        else return 3;
        result = cpm_findnext(&search);
    }
    if (!result && !cpm_findnext(&search) && seen == 3) puts("found both");
    return 0;
}
"""
    for f in ("A01.TXT", "A02.TXT", "A03.BIN", "B.TXT"):
        (tmp_path / f).write_text("test")
    build_and_run(tmp_path, source)
    p = subprocess.run([str(CPMEMU), "t.com"], cwd=tmp_path, capture_output=True, timeout=10)
    assert b"found both" in p.stdout, p


def test_c_locale(tmp_path):
    source = r"""
#include <wchar.h>
#include <stdlib.h>
#include <locale.h>
#include <limits.h>
#include <signal.h>
#include <stdint.h>
#include <string.h>
int main(void) {
    char d[8] = "1234567";
    sig_atomic_t value = SIG_ATOMIC_MAX;
    if (INTMAX_C(1) != 1 || sizeof(UINT64_C(1)) != 8 || sizeof(INT32_C(1)) != 4 ||
        UINT16_C(65535) != USHRT_MAX || UINT8_C(255) != 255 ||
        sizeof(wchar_t) != 2 || WCHAR_MAX != SHRT_MAX || value != INT_MAX) return 1;
    if (strxfrm(NULL, "abcd", 0) != 4 || strxfrm(d, "abcd", 2) != 4 ||
        strcmp(d, "ab34567") || strxfrm(d, "ab", 8) != 2 || strcmp(d, "ab")) return 2;
    if (strcoll("a","b") >= 0 || strcoll("x","x") || strcoll("b","a") <= 0) return 3;
    if (system(NULL) || mblen("a",0) != -1 || mblen(NULL,0) || mblen("a",1) != 1) return 4;
    if (localeconv()->int_n_sign_posn != CHAR_MAX || !setlocale(LC_ALL, "C")) return 5;
    puts("locale ok");
    return 0;
}
"""
    assert "locale ok" in build_and_run(tmp_path, source)


def test_calendar(tmp_path):
    source = r"""
#include <time.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
int main(void) {
    time_t times[] = {LONG_MIN, -1L, 0L, 951782400L, LONG_MAX};
    char text[80];
    int i;
    struct tm *t;
    for (i=0; i<5; ++i) {
        t = gmtime(&times[i]);
        printf("%s", asctime(t));
        if (mktime(t) != times[i]) { puts("roundtrip failed"); return 1; }
    }
    ++t->tm_sec;
    if (mktime(t) != -1) return 2;
    t = localtime(&times[3]);
    if (strftime(text, 10, "%F", t) || strftime(text, 11, "%F", t) != 10) return 3;
    puts(text);
    strftime(text, 80, "%A %B %j %w %U %W %r %%%z", t);
    puts(text);
    t->tm_mday = 0; t->tm_mon = 2; t->tm_hour = -1;
    if (mktime(t) != 951778800L || t->tm_mday != 28 || t->tm_hour != 23) return 4;
    if (difftime(LONG_MAX, LONG_MAX-1) != 1 || difftime(-2, -1) != -1) return 5;
    if (gmtime(NULL) || ctime(NULL) || asctime(NULL) || mktime(NULL) != -1) return 6;
    puts("calendar ok");
    return 0;
}
"""
    out = build_and_run(tmp_path, source)
    assert """Fri Dec 13 20:45:52 1901
Wed Dec 31 23:59:59 1969
Thu Jan  1 00:00:00 1970
Tue Feb 29 00:00:00 2000
Tue Jan 19 03:14:07 2038
2000-02-29
Tuesday February 060 2 09 09 12:00:00 AM %
calendar ok""" in out


def test_cpm3_clock(tmp_path):
    source = r"""
#include <cpm.h>
#include <time.h>
#include <stdio.h>
int main(void) {
    time_t t = 1, x = time(&t);
    if (x == t && clock() == -1) printf("%ld\n", t);
    return 0;
}
"""
    build_and_run(tmp_path, source)

    class Clock(Machine):
        def _bdos(self, m, pc):
            s = self.cpu.get()
            if s["C"] not in (12, 105):
                return super()._bdos(m, pc)
            if s["C"] == 105:
                assert version >= 0x30
                de = (s["D"] << 8) | s["E"]
                self.cpu.mem[de:de+4] = day.to_bytes(2, "little") + bytes([hours, minutes])
            super()._bdos(m, pc)
            self.cpu.set(A=version if s["C"] == 12 else seconds)

    for version, day, hours, minutes, seconds, expected in [
            (0x22, 1, 0, 0, 0, -1), (0x31, 0, 0, 0, 0, -1),
            (0x31, 1, 0x12, 0x34, 0x56, 252506096), (0x31, 1, 0x1A, 0, 0, -1),
            (0x31, 21934, 3, 0x14, 7, 2147483647), (0x31, 21934, 3, 0x14, 8, -1)]:
        m = Clock(mode="cpm")
        m.load_com((tmp_path / "t.com").read_bytes())
        assert m.run(max_tstates=1_000_000).reason == "exit"
        assert bytes(m.console).strip() == str(expected).encode(), (version, day, seconds)


def test_signal_handlers(tmp_path):
    source = r"""
#include <stdio.h>
#include <signal.h>
volatile sig_atomic_t seen;
void handle(int n) { seen = n; }
int main(void) {
    if (signal(257, handle) != SIG_ERR || raise(0) == 0) return 1;
    if (signal(SIGTERM, handle) != SIG_DFL || raise(SIGTERM) || seen != SIGTERM) return 2;
    if (signal(SIGTERM, SIG_IGN) != SIG_DFL || raise(SIGTERM)) return 3;
    if (signal(SIGTERM, SIG_DFL) != SIG_IGN) return 4;
    puts("signal ok");
    return 0;
}
"""
    assert "signal ok" in build_and_run(tmp_path, source)
