"""One scalar batch calculation per indicator using the upstream untest.txt data."""

import re

INDICATORS = {
    "adx",
    "adxr",
    "apo",
    "aroon",
    "atr",
    "avgprice",
    "bop",
    "cci",
    "cmo",
    "crossover",
    "cvi",
    "decay",
    "di",
    "dm",
    "dpo",
    "dx",
    "edecay",
    "ema",
    "emv",
    "fisher",
    "hma",
    "kama",
    "lag",
    "linreg",
    "macd",
    "marketfi",
    "max",
    "md",
    "medprice",
    "mfi",
    "mom",
    "msw",
    "natr",
    "nvi",
    "obv",
    "ppo",
    "psar",
    "qstick",
    "roc",
    "rsi",
    "sma",
    "stoch",
    "stochrsi",
    "sum",
    "tema",
    "tr",
    "trix",
    "tsf",
    "typprice",
    "ultosc",
    "vhf",
    "volatility",
    "vosc",
    "vwma",
    "wad",
    "wcprice",
    "wilders",
    "willr",
    "wma",
    "zlema",
}

PRELUDE = """
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define TI_REAL float
#define TI_OKAY 0
#define TI_INVALID_OPTION 1
#define TI_OUT_OF_MEMORY 2
"""


def port(files, name):
    path = f"indicators/{name}.c"
    src = files[path]
    # Omit the separate streaming and reference implementations.
    end = src.index("\n}", src.index(f"int ti_{name}("))
    src = src[: end + 2]
    deps = []
    for h in ("truerange.h", "dx.h", "trend.h", "../utils/minmax.h", "../utils/buffer.h"):
        if f'"{h}"' in src or (h == "truerange.h" and '"dx.h"' in src):
            deps.append(files[h[3:] if h.startswith("../") else "indicators/" + h])
    if "ti_buffer" in src:
        deps.append(files["utils/buffer.c"])
    src = re.sub(r'^#include ".*?"', "", "\n".join([*deps, src]), flags=re.MULTILINE)
    # Use binary32 constants on both systems.
    return path, PRELUDE + re.sub(r"\b(\d+\.\d+)\b", r"\1f", src)


def cases(files):
    info = files["indicators.c"]
    for block in files["tests/untest.txt"].split("\n\n"):
        lines = [s.strip() for s in block.splitlines() if s.strip() and not s.startswith("#")]
        if not lines:
            continue
        name, *options = lines[0].split()
        if name not in INDICATORS:
            continue
        meta = re.search(r'\{"' + name + r'",.*?TI_TYPE_(\w+), (\d+), (\d+), (\d+),', info)
        if not meta or meta[1] == "SIMPLE":
            continue
        ni, no, count = map(int, meta.groups()[1:])
        if len(lines) != 1 + ni + count or no != len(options):
            continue
        n = len(lines[1].split(","))
        length = len(lines[-1].split(","))
        if not (1 <= length <= n) or not all(len(s.split(",")) == n for s in lines[1 : 1 + ni]):
            continue
        path, src = port(files, name)
        arrays = "\n".join(f"static const float x{i}[] = {lines[i + 1]};" for i in range(ni))
        inputs = ", ".join(f"x{i}" for i in range(ni))
        outputs = ", ".join(f"data[{i}]" for i in range(count))
        yield (
            name,
            path,
            src
            + f"""
{arrays}
static const float opt[] = {{{", ".join(options) or "0"}}};
int main(void) {{
    const float *inputs[] = {{{inputs}}};
    float data[{count}][{n}] = {{0}};
    float *outputs[] = {{{outputs}}};
    if ({n} - ti_{name}_start(opt) != {length}) return 1;
    if (ti_{name}({n}, inputs, opt, outputs) != TI_OKAY) return 2;
    for (int j = 0; j < {count}; j++) {{
        for (int i = 0; i < {length}; i++)
            printf("%.3f ", data[j][i]);
        putchar('\\n');
    }}
    return 0;
}}
""",
        )
