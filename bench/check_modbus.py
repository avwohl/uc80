"""Check the unmodified ModbusMaster CRC routine outside both benchmark suites."""

import hashlib
import os
import urllib.request

from early import ROOT, LocalUc80, measure, ticks_path
from early_unix.ports import Case


# Keep the upstream input identical to the historical comparison in audit.md.
REV = "3a05ff87677a9bdd8e027d6906dc05ca15ca8ade"
URL = f"https://raw.githubusercontent.com/4-20ma/ModbusMaster/{REV}/src/util/crc16.h"
SHA256 = "d9439cd1dd62d03225e920a3f72a1b8a7be4e1052bda3e67b73b8d61c08351c2"
DRIVER = r"""
int main(void) {
    uint16_t state = 0xffff;
    unsigned i;
    for (i=0;i<1024;i++)
        state=crc16_update(state, (uint8_t)i);
    printf("%x\n", (unsigned)state);
    return 0;
}
"""


def source():
    header = ROOT / "sources/modbus" / REV / "crc16.h"
    if header.exists():
        data = header.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=60) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"unexpected ModbusMaster header, check {header}")
    if not header.exists():
        header.parent.mkdir(parents=True, exist_ok=True)
        header.write_bytes(data)
    return "#include <stdint.h>\n#include <stdio.h>\n" + data.decode() + DRIVER


def main():
    compiler = LocalUc80()
    if not compiler.available() or not ticks_path().is_file() or os.environ.get("UC80_BENCH_FLAGS"):
        raise SystemExit("check the uc80 tools and ticks path and unset UC80_BENCH_FLAGS")
    case = Case("modbus", "library", URL, DRIVER)
    code = source()
    failed = False
    for mode in ("size", "speed"):
        row = measure((case, code, compiler, mode, "uc80", "ecfe\n"))
        print(mode, row["status"], row.get("cycles", "-"), "cycles", row.get("image", "-"), "bytes")
        failed |= row["status"] != "PASS"
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
