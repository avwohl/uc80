"""Portable 16.16 operations using libfixmath's small, cache-free configuration."""

import re

OPERATIONS = {
    "fix16": {
        "mul": "fix16_mul(x, 117173L)",
        "div": "fix16_div(x, 19251L)",
        "mod": "fix16_mod(x, 15273L)",
        "lerp": "fix16_lerp16(x, 75913L, (uint16_t)(i * 7183U))",
    },
    "fix16_sqrt": {"sqrt": "fix16_sqrt(x)"},
    "fix16_exp": {"exp": "fix16_exp(x)", "log": "fix16_log(x)", "log2": "fix16_log2(x)"},
    "fix16_trig": {
        "sin": "fix16_sin(x)",
        "atan2": "fix16_atan2(x, 31253L)",
        "asin": "fix16_asin(x)",
    },
    "fix16_str": {
        "parse": "fix16_from_str(text[i])",
        "format": "fix16_to_str(x, buf, 4)",
    },
}


def cases(files):
    for module, ops in OPERATIONS.items():
        sources = ["fix16.h", "int64.h", "fix16.c"]
        if module == "fix16_trig":
            sources.append("fix16_sqrt.c")
        if module != "fix16":
            sources.append(module + ".c")
        text = "\n".join(files["libfixmath/" + n] for n in sources)
        text = re.sub(r'^#include "[^"]+"', "", text, flags=re.MULTILINE)
        for name, op in ops.items():
            driver = f'printf("%ld\\n", (long){op});'
            if name == "format":
                driver = f"char buf[32]; {op}; puts(buf);"
            if name == "parse":
                driver = (
                    'char *text[]={"0.02","1","31.5","0.319","2.7","0.0625","25.03"}; ' + driver
                )
            yield (
                name,
                "libfixmath/" + module + ".c",
                f"""
#define FIXMATH_NO_CACHE
#define FIXMATH_OPTIMIZE_8BIT
#define FIXMATH_FUNC_ATTRS
#include <stdio.h>
{text}
int main(void) {{
    for(int i=0; i<7; ++i) {{
        fix16_t x = 6367L + 7983L*i;
        {driver}
    }}
    return 0;
}}
""",
            )
