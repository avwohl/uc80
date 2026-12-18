"""Scalar statistics and distinct generator families from GNU GSL."""

import re

HEADER = """
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define GSL_ERROR_VAL(msg, code, value) abort()
#define BASE double
"""

# Use one top-level operation per implementation. Weighted versions are
# deliberately separate accumulators, not the same loop on new inputs.
STATS = {
    "absdev": ("mean", "absdev(x,1,10)"),
    "covariance": ("mean", "covariance(x,1,y,1,10)"),
    "lag1": ("mean", "lag1_autocorrelation(x,1,10)"),
    "kurtosis": ("mean variance", "kurtosis(x,1,10)"),
    "skew": ("mean variance", "skew(x,1,10)"),
    "p_variance": ("mean variance", "pvariance(x,1,10,y,1,10)"),
    "ttest": ("mean variance p_variance", "ttest(x,1,10,y,1,10)"),
    "quantiles": ("", "quantile_from_sorted_data(z,1,10,0.35)"),
    "select": ("", "select(x,1,10,6)"),
    "trmean": ("select median", "trmean_from_sorted_data(0.2,z,1,10)"),
    "gastwirth": ("quantiles select median", "gastwirth_from_sorted_data(z,1,10)"),
    "wmean": ("", "wmean(w,1,x,1,10)"),
    "wabsdev": ("wmean", "wabsdev(w,1,x,1,10)"),
    "wvariance": ("wmean", "wvariance(w,1,x,1,10)"),
    "wskew": ("wmean wvariance", "wskew(w,1,x,1,10)"),
    "wkurtosis": ("wmean wvariance", "wkurtosis(w,1,x,1,10)"),
}


def stat_source(files, name):
    text = files[f"statistics/{name}_source.c"]
    if name == "covariance":
        # Spearman's rank correlation needs the full vector and sort APIs.
        text = text[: text.index("FUNCTION(gsl_stats,spearman)")].rsplit("double", 1)[0]
    return re.sub(r"FUNCTION\s*\((\w+),\s*(\w+)\)", r"\1_\2", text)


def cases(files):
    for name, (deps, call) in STATS.items():
        src = "\n".join(stat_source(files, key) for key in [*deps.split(), name])
        prototypes = re.findall(r"(?m)^(double\s+gsl_stats_\w+\s*\([^;{}]+?\))\s*\{", src)
        src = HEADER + "".join(f"{p};\n" for p in prototypes) + src
        yield (
            name,
            f"statistics/{name}_source.c",
            src
            + f"""
int main(void) {{
    double x[] = {{7,4,12,21,5,7,10,18,9,3}};
    double y[] = {{14,11,9,7,18,4,19,16,21,5}};
    double z[] = {{3,4,5,7,7,9,10,12,18,21}};
    double w[] = {{1,3,1,2,1,4,1,2,2,3}};
    printf("%.4f\\n", gsl_stats_{call});
    return 0;
}}
""",
        )

    # Take a single seed/step implementation per file, omitting registration.
    for name in (
        "cmrg",
        "fishman2x",
        "knuthran",
        "mrg",
        "mt",
        "r250",
        "ran1",
        "ran2",
        "ran3",
        "ranf",
        "ranlux",
        "ranmar",
        "rand48",
        "taus",
        "tt",
        "uni",
        "zuf",
    ):
        path = f"rng/{name}.c"
        src = files[path].partition("static const gsl_rng_type")[0]
        src = re.sub(r"^#include .*", "", src, flags=re.MULTILINE)
        fn = "ran" if name in ("fishman2x", "knuthran") else name
        yield (
            name,
            path,
            HEADER
            + src
            + f"""
int main(void) {{
    static {fn}_state_t state;
    {fn}_set(&state, 31UL);
    for (int i = 0; i < 16; i++)
        printf("%lu\\n", (unsigned long){fn}_get(&state));
    return 0;
}}
""",
        )
