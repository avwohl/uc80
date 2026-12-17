# CP/M overlays and Neo Geo ROM banks

Use `uc80-images` for programs with one resident part and named modules
that share an address range. The equivalent command in a source checkout
is `python3 -m uc80.images`. Build the libraries first, and put `um80` and
`ul80` on PATH. The examples use the default Z80 data model.

## CP/M disk overlays

Put these two files in a working directory. The resident file `main.c`
owns the state and a function that only the overlay calls.

```c
#include <overlay.h>
#include <stdio.h>

int total;
int record(int n) { total += n; return total; }

int main(void) {
    int value;
    int status = ovl_call("ADD.OVL", 17, &value);
    if (status == OVL_OK) printf("%d\n", value);
    else printf("Load error %d\n", status);
    return 0;
}
```

The module `add.c` defines one public entry point.

```c
extern int record(int);
int overlay_main(int n) { return record(n + 1); }
```

```sh
uc80-images cpm main.c -m ADD=add.c --window 0x1000 -o DEMO.COM
```

Copy `DEMO.COM` and `ADD.OVL` to the same CP/M directory and run `DEMO`.
It prints 18. Add more resident C files after `main.c`, and repeat
`-m NAME=file.c` for other modules. The name is a C identifier with up to
eight ASCII characters, case insensitive. The loader accepts an optional
drive prefix. Use a dedicated output directory for each application, since
the builder writes the named .OVL files beside the executable.

The builder links each module separately. It collects the module imports,
pulls required library code into the resident link, then uses the resident
symbol addresses as absolute definitions in each module. The companion
`DEMO.json` records the exported addresses, imported names, module symbols,
window base and size, and stack allowance. A jump at offset zero transfers
control to the module entry. Only the resident image has a startup routine.

Use matching declarations across files. The linker checks symbols and
addresses and cannot check C signatures. All units use separate compilation,
stack arguments and stack frames. This keeps callbacks reachable and keeps
one module's automatic variables out of another's storage. `--mode` accepts
`size` (default), `speed` or `default`. Optimizations requiring a whole
program or embedded runtime are unavailable. Repeat `-I dir` to add headers.

### Memory and lifetime

* The fixed window is a named COMMON block between resident storage and
  the heap. `--window` defaults to 16 KiB and must be a multiple of 128.
  The largest module's code, initialized data and BSS must fit. The
  on-disk header occupies a separate 128-byte record. The builder pads
  the payload to a CP/M record boundary with zeroes.
* The link checks the end of resident storage, window and `--stack`
  (default 512 bytes) against `--bdos` (default 0xe400). Before startup
  the program compares that requirement to the BDOS address at 0006h.
  If memory is insufficient it returns to CP/M. This is a startup check.
  Budget for actual call depth, interrupt frames and heap use separately.
* `ovl_call(file, arg, &result)` reloads the module on every call,
  restores its initialized data and clears its BSS. A null result pointer
  discards the return value. The loader writes a result only on success.
  File I/O uses BDOS and restores DMA to 0080h. Complete any directory
  search first. Keep the loader on the main thread of execution.
* Pass long-lived data through resident functions and globals. The
  module must return normally. Pointers into the window expire on return.
  The loader rejects an output slot in the window. It cannot prevent
  user code from storing a pointer in a global, registering a callback
  into unloaded code, or escaping with `longjmp`.
* The loader checks a UC01 header, eight bytes of the resident SHA-256,
  the 8.3 name, length, end of file and a CRC-16/CCITT-FALSE over the
  padded payload. These checks catch mix-ups and accidental damage.
  Only run code from trusted sources.

| Status from [overlay.h](../src/uc80/lib/include/overlay.h) | Meaning |
|---|---|
| `OVL_OK` (0) | The module ran and returned. |
| `OVL_BUSY` (−1) | Another overlay is executing. |
| `OVL_NAME` (−2) | Invalid filename or wildcard. |
| `OVL_OPEN` (−3) | BDOS could not open the file. |
| `OVL_FORMAT` (−4) | Bad magic, resident identity or module name. |
| `OVL_IO` (−5) | Read or close failed, including a missing record. |
| `OVL_SIZE` (−6) | Invalid length, extra data or insufficient window. |
| `OVL_CHECKSUM` (−7) | Payload checksum mismatch. |
| `OVL_POINTER` (−8) | The result would overlap the window. |

### Empire

[The example builder](../bench/empire_overlay.py) downloads the pinned
source on first use and applies the same edits as the benchmark. It keeps
the game state, combat and I/O resident. A human turn and a computer turn
use distinct modules. From the repository root, use dedicated work
directories and pass `--emulator /path/to/cpmemu` if needed.

```sh
python3 bench/empire_overlay.py /tmp/empire-size
python3 bench/empire_overlay.py /tmp/empire-speed --mode speed --window 0x5000
```

Both runs reproduced the full 4,794-line host transcript in cpmemu.
File sizes below include record padding and overlay headers.

| Mode | EMPIRE.COM | HUMAN.OVL | CPU.OVL | Window | First free address |
|---|---:|---:|---:|---:|---:|
| Size | 30,848 | 17,920 | 5,760 | 18,432 | 0xc6fb |
| Speed | 29,824 | 16,640 | 5,120 | 20,480 | 0xcb33 |

An overlay saves resident space at the cost of repeated disk reads and
checksum work. With unrestricted inlining, the 0.10.2 speed build
exceeded the test machine's application area. With the inlining limits
introduced in 0.10.3, [both single-image presets fit](compiler_survey.md#scripted-applications).

## Neo Geo sound ROM

This target uses a fixed 32 KiB region, 2 KiB RAM at 0xf800, and the
16 KiB bank window at 0x8000–0xbfff selected by a read on port 0x0b.
Each named C module defines `int bank_main(int)`. For example, let
`mix.c` contain `int bank_main(int x) { return x + 3; }`. Have the
resident file `sound.c` declare `extern int mix(int);` and call `mix(7)`.

```sh
uc80-images neogeo sound.c -m mix=mix.c -o sound.bin
```

Each module occupies one 16 KiB bank in command-line order, starting at
bank 2. The JSON map names each bank and its resident call stub. Bank
code can call resident functions and other stubs. Put writable globals
and interrupt vectors in the resident files. Do not retain pointers to
bank-local objects across switches. The builder emits a flat ROM. Apply
any board-specific packaging separately.

The stub saves the previous bank on the stack, updates the resident
bank number before the port read, calls the selected entry, and restores
the previous bank before returning. It assumes the initial mapping is
bank 2. Leave port 0x0b under the stubs' control. This order lets an
interrupt make a nested bank call even during a switch. Maintain the
ordinary [ISR restrictions](rom_hardware.md) on runtime work areas,
reentrancy and stack depth. Keep NMIs disabled until the startup data
copy has finished. [The tests](../tests/test_images.py) sweep NMI
arrival times in [romrun](romrun.md). Physical hardware remains untested.
This interface covers one window and one entry signature. There is no
general far-pointer representation.
