# Console output

Back to the [README](../README.md). The limits are also in
[Known limits of the C library](libraries.md).

The CP/M library has two entry points for BDOS function 2. Both take the
character in E and share the previous character (`__conout_last`) and
the C variable `__crlf_mode`.

- `__conout` (`lc_conout.mac`) preserves BC, DE and HL. The general
  library writers use it, including the console branches of `fputc` and
  `fwrite`.
- `__putchar_v` (`lc_putchar_v.mac`) can clobber registers. The compiler
  can use it for a [discarded putchar result](void_putchar.md).
  [Short strings](address_optimization.md) can reuse either entry.

These rules apply even when consecutive writes use different entry points.

- LF (0AH) becomes CR LF, unless the character before was CR, or the program
  sets `__crlf_mode` to 0 (`--no-crlf`).
- Every other character goes to the BDOS as it is, with no change. TAB (09H)
  is one of these characters.

## TAB

The CP/M 2.2 BDOS expands a TAB for function 2: it writes spaces up to the
next multiple of 8 columns. The library does not expand it, so it costs no
bytes. Console emulators differ in how they display TAB. `z88dk-ticks`
passes the byte through, so `bench/run.py` compares text with TABs expanded.

## The other control characters

Except for the LF rule above, the library passes control characters
through unchanged. How a terminal displays them depends on the terminal
or emulator. A disk file opened with `fopen` receives the original bytes
from `fputc` or `fwrite`, including TAB and LF.

Test: `tests/test_stdio_library.py` (`test_every_console_route_sends_the_same_bytes`), `tests/test_crlf.py`.
