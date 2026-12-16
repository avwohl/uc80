"""Compare native math with the byte interpreter, including exceptional inputs."""

import random
import struct

import pytest

from .test_peer_optimizations import SPEED, SIZE, assembly
from .test_struct_return_abi import build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize("functions", [
    "sin cos tan", "asin acos atan atan2", "exp exp2 expm1",
    "log log10 log2 log1p", "sinh cosh tanh", "asinh acosh atanh",
    "pow", "hypot fma",
])
def test_native_math_bits(tmp_path, functions):
    def bits(x):
        return struct.unpack("<I", struct.pack("<f", x))[0]

    rng = random.Random(9876)
    values = [0, 1, 0x7fffff, 0x800000, 0x7f7fffff, 0x7f800000, 0x7fc12345, 0x7f800001]
    for x in (0.125, 0.5, 0.78539816, 1., 1.41421356, 1.57079633, 2., 3., 88.72, 6000.):
        values.extend([bits(x)-1, bits(x), bits(x)+1])
    values += [x ^ 0x80000000 for x in values]
    values += [rng.getrandbits(32) for _ in range(48)]
    values += [bits(rng.uniform(-1, 1)) for _ in range(48)]
    calls = []
    for name in functions.split():
        args = "x.f,y.f,z.f" if name == "fma" else (
            "x.f,y.f" if name in ("pow", "atan2", "hypot") else "x.f")
        calls.append(f'r.f={name}({args}); printf("%08lx\\n",r.u);')
    source = """
#include <stdio.h>
#include <math.h>
typedef union {float f; unsigned long u;} bits;
static volatile unsigned long data[] = { VALUES };
int main(void) {
    bits x,y,z,r;
    unsigned i;
    for(i=0;i<COUNT;i++) {
        x.u=data[i]; y.u=data[(i+13)%COUNT]; z.u=data[(i+55)%COUNT];
        CALLS
    }
    return 0;
}
""".replace("VALUES", ",".join(f"0x{x:08x}UL" for x in values)).replace(
        "COUNT", str(len(values))).replace("CALLS", "\n".join(calls))
    want = build_and_run(tmp_path, source, (SPEED, "--no-native-math"), name="vm")
    got = build_and_run(tmp_path, source, (SPEED,), name="native")
    assert "@mathstack:" in (tmp_path / "native.mac").read_text()
    assert len(want.splitlines()) == len(values) * len(calls)
    assert got.splitlines() == want.splitlines()


def test_only_normal_speed_builds_use_native_math(tmp_path):
    source = "#include <math.h>\nvolatile float x; int main(void){return sinf(x)>0;}"
    assert "@mathstack:" in assembly(tmp_path, source, SPEED)
    for flags in [(SIZE,), (), (SPEED, "--no-native-math"), (SPEED, "--no-whole-program"),
                  (SPEED, "--no-embed-runtime"), (SPEED, "--isr-safe")]:
        assert "@mathstack:" not in assembly(tmp_path, source, *flags)
