"""Portable scalar paths of CMSIS-DSP, without ARM headers or SIMD extensions."""
import re
from pathlib import PurePosixPath

from . import FLOAT_CHECK

TYPES = """
#include <math.h>
#include <string.h>
#include <stdint.h>
#include <float.h>
#define ARM_DSP_ATTRIBUTE
#define ARM_DSP_TABLE_ATTRIBUTE
#define __STATIC_INLINE static inline
#define __STATIC_FORCEINLINE static inline
#define ARM_SQ(x) ((x)*(x))
#define PI 3.141592653589793f
#define F32_MAX FLT_MAX
#define F32_MIN (-FLT_MAX)
#define F32_ABSMAX FLT_MAX
#define F32_ABSMIN 0.0f
typedef float float32_t;
typedef enum {ARM_MATH_SUCCESS=0,ARM_MATH_ARGUMENT_ERROR=-1,ARM_MATH_SIZE_MISMATCH=-3,
              ARM_MATH_SINGULAR=-5,ARM_MATH_DECOMPOSITION_FAILURE=-7} arm_status;
#define arm_sqrt_f32(v,p) (*(p)=sqrtf(v))
typedef struct {uint16_t numRows,numCols; float *pData;} arm_matrix_instance_f32;
typedef struct {int dir;} arm_sort_instance_f32;
typedef struct {int dir; float *buffer;} arm_merge_sort_instance_f32;
typedef struct {uint16_t numTaps; float *pState,*pCoeffs;} arm_fir_instance_f32;
typedef struct {uint16_t numStages; float *pState,*pCoeffs;} arm_fir_lattice_instance_f32;
typedef struct {uint16_t numStages; float *pState,*pkCoeffs,*pvCoeffs;} arm_iir_lattice_instance_f32;
typedef struct {uint8_t M; uint16_t numTaps; float *pState,*pCoeffs;} arm_fir_decimate_instance_f32;
typedef struct {uint8_t L; uint16_t phaseLength; float *pState,*pCoeffs;} arm_fir_interpolate_instance_f32;
typedef struct {uint8_t numStages; float *pState,*pCoeffs;} arm_biquad_casd_df1_inst_f32;
typedef arm_biquad_casd_df1_inst_f32 arm_biquad_cascade_df2T_instance_f32;
typedef arm_biquad_casd_df1_inst_f32 arm_biquad_cascade_stereo_df2T_instance_f32;
"""

# API name, arguments and output count. Return values use zero, and indexed
# extrema also emit the index. Each array operation consumes a full block.
def calls():
    for name in ("add", "sub", "mult", "cmplx_mult_cmplx", "cmplx_mult_real"):
        yield name, "a,b,c," + ("8" if name.startswith("cmplx") else "16"), 16
    for name in ("abs", "negate", "copy", "vlog", "vexp"):
        yield name, "a,c,16", 16
    for name in ("scale", "offset"):
        yield name, "a,0.25f,c,16", 16
    for name in ("cmplx_conj", "cmplx_mag", "cmplx_mag_squared"):
        yield name, "a,c,8", 16 if name == "cmplx_conj" else 8
    yield "clip", "a,c,0.125f,0.5f,16", 16
    yield "cmplx_dot_prod", "a,b,8,c,c+1", 2
    for name in "power rms var std mean accumulate".split():
        yield name, "a,16,c", 1
    for name in ("mse", "dot_prod"):
        yield name, "a,b,16,c", 1
    for name in ("min", "max", "absmin", "absmax"):
        yield name, "a,16,c,&idx", 1
    for name in "braycurtis canberra chebyshev cityblock cosine correlation euclidean jensenshannon".split():
        yield name + "_distance", "a,b,16", 0
    yield "minkowski_distance", "a,b,3,16", 0
    yield "entropy", "a,16", 0
    yield "kullback_leibler", "a,b,16", 0
    yield "logsumexp", "a,16", 0
    yield "weighted_average", "a,b,16", 0
    yield "barycenter", "a,b,c,4,4", 4
    for name in "bitonic bubble heap insertion quick selection".split():
        yield name+"_sort", "&sort,a,c,16", 16
    yield "merge_sort", "&merge,a,c,16", 16
    for name in ("conv", "correlate"):
        yield name, "a,16,b,8,c", 23 if name == "conv" else 31
    yield "conv_partial", "a,16,b,8,c,3,12", 15
    for name in FILTERS:
        yield name, "&filter,a,c," + ("8" if "stereo" in name else "16"), {
            "fir_interpolate": 32, "fir_decimate": 8}.get(name, 16)
    for name in ("add", "sub", "mult", "cmplx_mult"):
        yield "mat_"+name, "&ma,&mb,&mc", 8 if name.startswith("cmplx") else 4
    for name in ("trans", "cmplx_trans"):
        yield "mat_"+name, "&ma,&mc", 8 if name.startswith("cmplx") else 4
    yield "mat_scale", "&ma,0.125f,&mc", 4
    yield "mat_vec_mult", "&ma,b,c", 2
    for name in ("norm", "normalize", "conjugate", "inverse"):
        yield "quaternion_"+name, "a,c,4", 4 if name == "norm" else 16
    yield "quaternion_product", "a,b,c,4", 16
    yield "quaternion2rotation", "a,c,4", 36
    for name in "bartlett hamming hanning welch blackman_harris_92db nuttall3 nuttall4 hft90d".split():
        yield name, "c,16", 16


FILTERS = {
    "fir": "4,s,b", "fir_lattice": "4,s,b", "iir_lattice": "4,s,b,b+4",
    "fir_decimate": "2,4,s,b", "fir_interpolate": "2,4,s,b",
    "biquad_cascade_df1": "2,s,b", "biquad_cascade_df2T": "2,s,b",
    "biquad_cascade_stereo_df2T": "2,s,b",
}
DEPEND = {
    "std": ["var"], "quaternion_product": ["quaternion_product_single"],
    "cosine_distance": ["power", "dot_prod"],
    "correlation_distance": ["mean", "offset", "power", "dot_prod"],
}


def cases(files):
    index = {PurePosixPath(p).stem[4:-4]: p for p in files if p.endswith("_f32.c")}
    for name, args, count in calls():
        parts = [TYPES]
        if name == "mat_cmplx_trans":
            parts.append("#define CMPLX_DIM 2")
        for fn in DEPEND.get(name, []) + [name]:
            parts.append(re.sub(r"^\s*#\s*include[^\n]*", "", files[index[fn]], flags=re.M))
        parts.append(FLOAT_CHECK)
        data = [1, 6, 13, 5, 3, 10, 14, 4, 2, 8, 11, 7, 12, 16, 9, 15]
        for key, seq in (("a", data), ("b", data[::-1])):
            positive = name in ("vlog", "entropy", "kullback_leibler", "jensenshannon_distance")
            values = [x/136 if positive else (x-6)/16 for x in seq]
            parts.append(f"static float {key}[16]={{" + ",".join(map(str, values)) + "};")
        parts.append("static float c[36];\nint main(void) {")
        if name in FILTERS:
            typ = "arm_" + name.replace("cascade_df1", "casd_df1")
            typ += "_inst_f32" if name.endswith("df1") else "_instance_f32"
            parts.append("static float s[64];")
            parts.append(f"{typ} filter={{{FILTERS[name]}}};")
        if "ma," in args:
            parts.append("arm_matrix_instance_f32 ma={2,2,a},mb={2,2,b},mc={2,2,c};")
        if "&sort" in args:
            parts.append("arm_sort_instance_f32 sort={1};")
        if "&merge" in args:
            parts.append("float tmp[16]; arm_merge_sort_instance_f32 merge={1,tmp};")
        if "&idx" in args:
            parts.append("uint32_t idx;")
        call = f"arm_{name}_f32({args})"
        if count:
            parts.append(call + f"; for(int i=0;i<{count};i++) emit(c[i]);")
        else:
            parts.append(f"emit({call});")
        if "&idx" in args:
            parts.append('show_word((uint16_t)idx);')
        parts.append('puts(""); return 0; }\n')
        yield name, index[name], "\n".join(parts)
