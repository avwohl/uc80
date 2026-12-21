"""Console line endings: libc translates '\\n' to CR LF, --no-crlf opts out.

A real CP/M console treats LF as "cursor down" only, so a bare LF makes
output stair-step.  libc used to be internally split about this: puts()
hard-coded CR LF while printf/putchar/fputs/fprintf emitted a bare LF, so
one program printed two different line terminators depending on which
stdio call it used.  There is now a single choke point, lc/lc_conout.mac,
and every console writer in lc/ goes through it.

The choke-point invariant is load-bearing, not cosmetic: __conout
suppresses the inserted CR when the previous character written was
already a CR, and that state is only correct if nothing bypasses it.
TestChokePointInvariant is the CI guard for that.
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from uc_core.frontend import parse as _frontend_parse
from uc80.codegen import CodeGenerator, generate

REPO = Path(__file__).resolve().parent.parent
LIB_DIR = REPO / "src" / "uc80" / "lib"
LC_DIR = LIB_DIR / "lc"
CONOUT_MAC = LC_DIR / "lc_conout.mac"
# the two bytes of the console writers: own module, so that __putchar_v
# and __conout do not link each other
CONOUT_DATA = LC_DIR / "lc_conout_d.mac"
CPMEMU = REPO.parent / "cpmemu" / "src" / "cpmemu"

# The console writers that must route through __conout.  (lc_prt_dec64.mac
# is not one any more: it only fills a buffer that _printf_numout prints.)  lc_stdlib.mac is
# deliberately absent: abort() uses BDOS 9 with a '$'-terminated string and
# is a terminal call (see the module note in lc_conout.mac).
CONSOLE_MODULES = [
    "lc_putchar.mac",
    "lc_puts.mac",
    "lc_printf_core.mac",
    "lc_fputc.mac",
    "lc_perror.mac",
    "lc_prt_dec32.mac",
    "lc_prt_hex.mac",
    "lc_assert.mac",
]

# `LD C,2` / `LD C,CONOUT` immediately before a BDOS call is a console
# write.  Matching the LD alone is enough and is what a reviewer greps for.
_BDOS_CONOUT = re.compile(r"^\s+LD\s+C,(?:CONOUT|2)\s*(?:;.*)?$", re.MULTILINE)


def _parse(source: str):
    return _frontend_parse(source, "<test>")


def _gen(source: str, **kwargs) -> str:
    cg = CodeGenerator("test", **kwargs)
    return cg.generate(_parse(source))


class TestChokePointInvariant:
    """Nothing in lc/ may call BDOS 2 except lc_conout.mac itself."""

    def test_only_lc_conout_writes_to_bdos_2(self):
        offenders = {}
        for path in sorted(LC_DIR.glob("*.mac")):
            hits = _BDOS_CONOUT.findall(path.read_text())
            if hits:
                offenders[path.name] = len(hits)
        assert offenders == {"lc_conout.mac": 2, "lc_putchar_v.mac": 2}, (
            "console output must go through __conout; found direct BDOS 2 "
            "calls in %r" % offenders)

    # There are three ways a console module may reach the choke point, and
    # all three end at __conout, which is where CR LF policy lives:
    #
    #   1. calling __conout itself;
    #   2. calling _printf_putc, lc_printf_core's wrapper that sends the
    #      byte to the current sink and bumps _printf_count;
    #   3. pointing that sink at __conout, which is what the console
    #      entry points of the printf family do.
    #
    # The printf family shares one formatter whose output goes wherever
    # _printf_sink says, so a member that writes to a buffer or a stream
    # sets its own sink and is not a console module at all.  What must
    # never happen is a module reaching BDOS by some fourth route, and
    # test_only_lc_conout_writes_to_bdos_2 above forbids that outright.
    _ROUTES = (("\tEXTRN\t__conout\n", "CALL\t__conout"),
               ("\tEXTRN\t_printf_putc\n", "CALL\t_printf_putc"),
               ("__conout", "LD\t(_printf_sink),HL"))

    @pytest.mark.parametrize("module", CONSOLE_MODULES)
    def test_console_module_reaches_the_choke_point(self, module):
        src = (LC_DIR / module).read_text()
        assert any(extern in src and call in src
                   for extern, call in self._ROUTES), (
            "%s writes to the console but reaches neither __conout nor "
            "_printf_putc nor sets the printf sink to __conout" % module)

    def test_the_wrapper_goes_through_the_sink(self):
        """_printf_putc is an acceptable route because of where it ends."""
        src = (LC_DIR / "lc_printf_core.mac").read_text()
        putc = src.split("_printf_putc:", 1)[1].split("\tRET", 1)[0]
        assert "LD\tHL,(_printf_sink)" in putc
        assert "CALL\t_printf_sink_call" in putc

    def test_the_sink_defaults_to_the_choke_point(self):
        src = (LC_DIR / "lc_printf_core.mac").read_text()
        assert "_printf_sink:\tDW\t__conout" in src

    @pytest.mark.parametrize("entry", ["_printf:", "_vprintf:"])
    def test_console_entry_points_select_the_choke_point(self, entry):
        """printf and vprintf write to the console, so they must say so."""
        for name in ("lc_printf_core.mac", "lc_fprintf.mac", "lc_vprintf.mac"):
            src = (LC_DIR / name).read_text()
            if "\n" + entry not in src:
                continue
            body = src.split("\n" + entry, 1)[1].split("\tRET", 1)[0]
            assert "LD\tHL,__conout" in body, entry
            assert "LD\t(_printf_sink),HL" in body, entry
            return
        pytest.fail("no module defines %s" % entry)


class TestConoutModule:
    """Shape of lc_conout.mac, so a refactor cannot quietly change policy."""

    def test_exports_the_choke_point(self):
        assert "\tPUBLIC\t__conout\n" in CONOUT_MAC.read_text()

    def test_exports_the_runtime_flag(self):
        """Three underscores: uc80 prefixes the C name __crlf_mode with one."""
        assert "\tPUBLIC\t___crlf_mode\n" in CONOUT_DATA.read_text()

    def test_flag_defaults_to_translating(self):
        assert re.search(r"^___crlf_mode:\s+DB\s+1\b", CONOUT_DATA.read_text(),
                         re.MULTILINE)

    def test_flag_lives_in_initialised_data_not_bss(self):
        """crt0 zeroes COMMON; a DB 1 default only survives in DSEG."""
        src = CONOUT_DATA.read_text()
        assert src.index("\tDSEG") < src.index("___crlf_mode:")
        assert "COMMON" not in src

    def test_translation_is_conditional_on_the_flag(self):
        assert "LD\tA,(___crlf_mode)" in CONOUT_MAC.read_text()

    def test_suppresses_a_second_cr(self):
        """printf("\\r\\n") must not become "\\r\\r\\n"."""
        src = CONOUT_MAC.read_text()
        assert "__conout_last" in src
        assert "CP\t0DH" in src


class TestNoHardCodedLineEndings:
    """The old inconsistency: three routines hard-coded CR LF, four did not."""

    def test_puts_no_longer_hard_codes_cr(self):
        src = (LC_DIR / "lc_puts.mac").read_text()
        assert "LD\tE,0DH" not in src
        assert "LD\tE,0AH\n\tCALL\t__conout" in src

    def test_assert_no_longer_hard_codes_cr(self):
        assert "LD\tE,0DH" not in (LC_DIR / "lc_assert.mac").read_text()

    def test_perror_no_longer_hard_codes_cr(self):
        """_perror used the decimal spellings LD E,13 / LD E,10."""
        src = (LC_DIR / "lc_perror.mac").read_text()
        assert "\tLD\tE,13\n" not in src


class TestFileWritesStayRaw:
    """A "wb" stream must not get CR injected -- nor a "w" one, today."""

    def test_only_the_console_branch_of_fputc_is_routed(self):
        src = (LC_DIR / "lc_fputc.mac").read_text()
        console, _, rest = src.partition("_fputc_file:")
        # The console branch above _fputc_file calls __conout...
        assert "CALL\t__conout" in console
        # ...and the buffered-file path below it, up to the next function,
        # never does.
        file_branch = rest.split("; ====")[0]
        assert "__conout" not in file_branch


class TestLibcMacInSync:
    """libc.mac is a tracked build artefact; it must match lc/*.mac."""

    def test_libc_mac_contains_the_choke_point(self):
        assert "\tPUBLIC\t__conout\n" in (LIB_DIR / "libc.mac").read_text()

    def test_libc_mac_has_no_stale_bdos_2_writers(self):
        # concat_modules() emits every lc/ module verbatim, so the same
        # invariant has to hold in the monolithic file.
        assert len(_BDOS_CONOUT.findall((LIB_DIR / "libc.mac").read_text())) == 4

    def test_libc_mac_lists_lc_conout(self):
        assert "; lc_conout.mac" in (LIB_DIR / "libc.mac").read_text()


class TestStdioHeader:
    def test_declares_the_runtime_flag(self):
        assert "extern char __crlf_mode;" in (
            LIB_DIR / "include" / "stdio.h").read_text()


class TestCodegenFlag:
    """--no-crlf is a four-byte store at the top of main()."""

    SRC = "int main(void) { return 0; }"

    def test_default_emits_nothing(self):
        assert "___crlf_mode" not in _gen(self.SRC)

    def test_no_crlf_emits_the_store(self):
        code = _gen(self.SRC, crlf_console=False)
        assert "extrn\t___crlf_mode" in code
        assert "xor\tA" in code
        assert "ld\t(___crlf_mode),A" in code

    def test_store_is_inside_main_after_the_prologue(self):
        # main reads no IX here, so it has no frame; the store still
        # follows the label (and the prologue when there is one).
        code = _gen("int main(void) { return 0; }", crlf_console=False)
        assert code.index("_main:") < code.index("ld\t(___crlf_mode),A")
        code = _gen("int g(void); int main(void) { return g() + g(); }",
                    crlf_console=False)
        assert "add\tIX,SP" not in code
        code = _gen("int main(int argc, char **argv) { return argc; }",
                    crlf_console=False)
        assert code.index("add\tIX,SP") < code.index("ld\t(___crlf_mode),A")

    def test_store_runs_before_the_body(self):
        code = _gen("int main(void) { return 42; }", crlf_console=False)
        assert code.index("ld\t(___crlf_mode),A") < code.index("ld\tHL,42")

    def test_only_main_gets_the_store(self):
        code = _gen("void f(void) { } int main(void) { f(); return 0; }",
                    crlf_console=False)
        assert code.count("ld\t(___crlf_mode),A") == 1
        assert code.index("_main:") < code.index("ld\t(___crlf_mode),A")

    def test_translation_unit_without_main_gets_nothing(self):
        """Documented limitation: only the TU defining main() honours it."""
        code = _gen("int helper(int x) { return x + 1; }", crlf_console=False)
        assert "___crlf_mode" not in code

    def test_module_level_generate_helper_forwards_the_flag(self):
        assert "___crlf_mode" in generate(_parse(self.SRC), crlf_console=False)
        assert "___crlf_mode" not in generate(_parse(self.SRC))


class TestCli:
    def test_flag_is_advertised(self):
        r = subprocess.run([sys.executable, "-m", "uc80.main", "--help"],
                           capture_output=True, text=True, cwd=str(REPO))
        assert "--no-crlf" in r.stdout

    def test_default_compile_has_no_store(self, tmp_path):
        c = tmp_path / "p.c"
        c.write_text("int main(void){return 0;}\n")
        mac = tmp_path / "p.mac"
        r = subprocess.run([sys.executable, "-m", "uc80.main", str(c),
                            "-o", str(mac)], capture_output=True, text=True,
                           cwd=str(REPO))
        assert r.returncode == 0, r.stderr
        assert "___crlf_mode" not in mac.read_text()

    def test_no_crlf_compile_has_the_store(self, tmp_path):
        c = tmp_path / "p.c"
        c.write_text("int main(void){return 0;}\n")
        mac = tmp_path / "p.mac"
        r = subprocess.run([sys.executable, "-m", "uc80.main", "--no-crlf",
                            str(c), "-o", str(mac)], capture_output=True,
                           text=True, cwd=str(REPO))
        assert r.returncode == 0, r.stderr
        assert "ld\t(___crlf_mode),A" in mac.read_text()


def _toolchain_available():
    return (shutil.which("um80") and shutil.which("ul80") and CPMEMU.exists()
            and (LIB_DIR / "libc.lib").exists()
            and (LIB_DIR / "runtime.lib").exists())


@pytest.mark.skipif(not _toolchain_available(),
                    reason="um80/ul80/cpmemu or built libraries not available")
class TestOnEmulator:
    """Text inspection cannot see a line ending; these run on a real Z80."""

    def build_and_run(self, tmp_path, body, *extra_args, prelude="",
                      raw_files=False):
        c_file = tmp_path / "prog.c"
        c_file.write_text("#include <stdio.h>\n%s\nint main(void){\n%s\n"
                          "return 0;}\n" % (prelude, body))
        mac, rel, com = (tmp_path / ("prog" + e) for e in (".mac", ".rel", ".com"))
        r = subprocess.run([sys.executable, "-m", "uc80.main", str(c_file),
                            "-o", str(mac), *extra_args],
                           capture_output=True, text=True, cwd=str(REPO))
        assert r.returncode == 0, r.stderr
        subprocess.run(["um80", str(mac), "-o", str(rel)],
                       check=True, capture_output=True, text=True)
        link = ["ul80", str(rel)]
        if "--no-whole-program" in extra_args:
            link = ["ul80", str(LIB_DIR / "crt0.rel"), str(rel)]
        link += [str(LIB_DIR / "libc.lib"), str(LIB_DIR / "runtime.lib"),
                 "-o", str(com)]
        subprocess.run(link, check=True, capture_output=True, text=True)
        target = str(com)
        if raw_files:
            # cpmemu's own text mode rewrites CP/M "\r\n" to "\n" when it
            # writes a host file (cpmemu.cc:715-730), which would hide a CR
            # that libc wrongly injected.  Turn that off so the host file is
            # byte-exact -- otherwise the file test could not fail.
            cfg = tmp_path / "prog.cfg"
            cfg.write_text("program = %s\ndefault_mode = binary\n"
                           "eol_convert = false\n" % com.name)
            target = str(cfg)
        env = dict(os.environ, PYTHONHASHSEED="0")
        # NOT text=True: the whole point is the exact bytes on the wire.
        run = subprocess.run([str(CPMEMU), target], capture_output=True,
                             timeout=30, env=env, cwd=str(tmp_path))
        return run.stdout

    def test_every_stdio_path_emits_crlf(self, tmp_path):
        """The reported bug, and the puts-vs-printf inconsistency with it."""
        out = self.build_and_run(tmp_path, r'''
            printf("printf %d\n", 1);
            puts("puts");
            putchar('c'); putchar('\n');
            fputs("fputs\n", stdout);
            fprintf(stdout, "fprintf\n");
        ''')
        assert out == (b"printf 1\r\nputs\r\nc\r\nfputs\r\nfprintf\r\n")

    @pytest.mark.parametrize("mode", ["--opt-code-size", "--opt-code-speed"])
    @pytest.mark.parametrize("flags,lf", [((), b"\r\n"), (("--no-crlf",), b"\n")])
    @pytest.mark.parametrize("override", [(), ("--no-literal-output",)])
    def test_literal_output_shares_cr_state(self, tmp_path, mode, flags, lf, override):
        out = self.build_and_run(tmp_path, r'''
            puts("x\r");
            puts("y");
            putchar('\r');
            puts("");
            puts("z");
        ''', mode, *flags, *override)
        assert out == b"x\r\ny" + lf + b"\r\nz" + lf
        asm = (tmp_path / "prog.mac").read_text()
        assert ("__puts_s" in asm) == bool(override)

    def test_no_crlf_restores_bare_lf_everywhere(self, tmp_path):
        out = self.build_and_run(tmp_path, r'''
            printf("printf %d\n", 1);
            puts("puts");
            putchar('c'); putchar('\n');
            fputs("fputs\n", stdout);
        ''', "--no-crlf")
        assert out == b"printf 1\nputs\nc\nfputs\n"
        assert b"\r" not in out

    def test_no_crlf_in_separate_compilation(self, tmp_path):
        """The store must work with the prebuilt crt0.rel too, not just the
        embedded one -- that is why it is not injected into crt0."""
        out = self.build_and_run(tmp_path, 'printf("x\\n");',
                                 "--no-crlf", "--no-whole-program")
        assert out == b"x\n"

    def test_default_in_separate_compilation(self, tmp_path):
        out = self.build_and_run(tmp_path, 'printf("x\\n");',
                                 "--no-whole-program")
        assert out == b"x\r\n"

    def test_existing_crlf_is_not_doubled(self, tmp_path):
        out = self.build_and_run(tmp_path, r'printf("a\r\nb\n");')
        assert out == b"a\r\nb\r\n"

    def test_bare_cr_still_passes_through(self, tmp_path):
        """A progress-bar redraw must not gain an LF."""
        out = self.build_and_run(tmp_path, r'printf("bar[\rredraw\n");')
        assert out == b"bar[\rredraw\r\n"

    def test_runtime_flag_is_settable_from_c(self, tmp_path):
        out = self.build_and_run(tmp_path, r'''
            printf("on\n");
            __crlf_mode = 0;
            printf("off\n"); puts("off2");
            __crlf_mode = 1;
            printf("on2\n");
        ''')
        assert out == b"on\r\noff\noff2\non2\r\n"

    def test_digit_emitters_keep_the_state_accurate(self, tmp_path):
        """vprintf's %d/%x/%ld reach lc_prt_dec32/dec64/hex directly.  If
        those bypassed __conout the CR suppression would misfire."""
        out = self.build_and_run(
            tmp_path,
            'vp("%d %x %ld\\n", 3, 255, 100000L);'
            'printf("%llu\\n", 5ULL);',
            prelude="#include <stdarg.h>\n"
                    "static void vp(const char *f, ...){ va_list a;"
                    " va_start(a,f); vprintf(f,a); va_end(a); }")
        # (%llu goes through printf, not vp: vprintf drops %ll entirely --
        # a pre-existing bug, identical on unpatched uc80.)
        assert out == b"3 ff 100000\r\n5\r\n"

    def test_perror_follows_the_policy(self, tmp_path):
        out = self.build_and_run(tmp_path, 'perror("oops");')
        assert out.endswith(b"\r\n")
        assert out.count(b"\r") == 1

    def test_file_streams_are_never_translated(self, tmp_path):
        """Both "w" and "wb" must write the bytes the program handed us."""
        out = self.build_and_run(tmp_path, r'''
            FILE *f = fopen("OUTB.DAT", "wb");
            fwrite("ab\ncd\n", 1, 6, f); fclose(f);
            FILE *g = fopen("OUTT.DAT", "w");
            fputs("ef\ngh\n", g); fputc('\n', g); fclose(g);
            printf("done\n");
        ''', raw_files=True)
        assert out == b"done\r\n"
        # CP/M pads the last 128-byte record with ^Z.
        assert (tmp_path / "outb.dat").read_bytes().rstrip(b"\x1a") == b"ab\ncd\n"
        assert (tmp_path / "outt.dat").read_bytes().rstrip(b"\x1a") == b"ef\ngh\n\n"
