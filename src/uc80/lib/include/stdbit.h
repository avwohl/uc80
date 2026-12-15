/* C23 bit operations for the five standard unsigned integer types. */
#ifndef _STDBIT_H
#define _STDBIT_H

#define __STDC_VERSION_STDBIT_H__ 202311L
#define __STDC_ENDIAN_LITTLE__ 1234
#define __STDC_ENDIAN_BIG__    4321
#define __STDC_ENDIAN_NATIVE__ __STDC_ENDIAN_LITTLE__

/* Use the existing fixed-width bit helpers. Invert at the operand
 * width, before any integer promotion to the helper's argument type. */
#define __UC_BITS(T,S,W,P,CLZ,CTZ,POP) \
static inline unsigned stdc_leading_zeros_##S(T x) \
    { return x ? CLZ(x) - (P) : (W); } \
static inline unsigned stdc_leading_ones_##S(T x) \
    { return stdc_leading_zeros_##S((T)~x); } \
static inline unsigned stdc_trailing_zeros_##S(T x) \
    { return x ? CTZ(x) : (W); } \
static inline unsigned stdc_trailing_ones_##S(T x) \
    { return stdc_trailing_zeros_##S((T)~x); } \
static inline unsigned stdc_first_leading_one_##S(T x) \
    { return x ? stdc_leading_zeros_##S(x) + 1 : 0; } \
static inline unsigned stdc_first_leading_zero_##S(T x) \
    { return stdc_first_leading_one_##S((T)~x); } \
static inline unsigned stdc_first_trailing_one_##S(T x) \
    { return x ? stdc_trailing_zeros_##S(x) + 1 : 0; } \
static inline unsigned stdc_first_trailing_zero_##S(T x) \
    { return stdc_first_trailing_one_##S((T)~x); } \
static inline unsigned stdc_count_ones_##S(T x) { return POP(x); } \
static inline unsigned stdc_count_zeros_##S(T x) { return (W) - POP(x); } \
static inline _Bool stdc_has_single_bit_##S(T x) { return POP(x) == 1; } \
static inline unsigned stdc_bit_width_##S(T x) \
    { return (W) - stdc_leading_zeros_##S(x); } \
static inline T stdc_bit_floor_##S(T x) \
    { return x ? (T)1 << (stdc_bit_width_##S(x) - 1) : 0; } \
static inline T stdc_bit_ceil_##S(T x) \
    { unsigned w = x ? stdc_bit_width_##S((T)(x-1)) : 0; \
      return w < (W) ? (T)1 << w : 0; }

__UC_BITS(unsigned char, uc, 8, __SIZEOF_INT__*8-8, __builtin_clz, __builtin_ctz, __builtin_popcount)
__UC_BITS(unsigned short, us, 16, __SIZEOF_INT__*8-16, __builtin_clz, __builtin_ctz, __builtin_popcount)
#if __SIZEOF_INT__ == 2
__UC_BITS(unsigned int, ui, 16, 0, __builtin_clz, __builtin_ctz, __builtin_popcount)
#else
__UC_BITS(unsigned int, ui, 32, 0, __builtin_clzl, __builtin_ctzl, __builtin_popcountl)
#endif
#if __SIZEOF_LONG__ == 4
__UC_BITS(unsigned long, ul, 32, 0, __builtin_clzl, __builtin_ctzl, __builtin_popcountl)
#else
__UC_BITS(unsigned long, ul, 64, 0, __builtin_clzll, __builtin_ctzll, __builtin_popcountll)
#endif
__UC_BITS(unsigned long long, ull, 64, 0, __builtin_clzll, __builtin_ctzll, __builtin_popcountll)
#undef __UC_BITS

#define __STDBIT_GENERIC 1
#define __UC_BIT_OP(F,x) _Generic((x), unsigned char: F##_uc(x), \
    unsigned short: F##_us(x), unsigned int: F##_ui(x), \
    unsigned long: F##_ul(x), unsigned long long: F##_ull(x))
#define stdc_leading_zeros(x)       __UC_BIT_OP(stdc_leading_zeros,x)
#define stdc_leading_ones(x)        __UC_BIT_OP(stdc_leading_ones,x)
#define stdc_trailing_zeros(x)      __UC_BIT_OP(stdc_trailing_zeros,x)
#define stdc_trailing_ones(x)       __UC_BIT_OP(stdc_trailing_ones,x)
#define stdc_first_leading_one(x)   __UC_BIT_OP(stdc_first_leading_one,x)
#define stdc_first_leading_zero(x)  __UC_BIT_OP(stdc_first_leading_zero,x)
#define stdc_first_trailing_one(x)  __UC_BIT_OP(stdc_first_trailing_one,x)
#define stdc_first_trailing_zero(x) __UC_BIT_OP(stdc_first_trailing_zero,x)
#define stdc_count_ones(x)          __UC_BIT_OP(stdc_count_ones,x)
#define stdc_count_zeros(x)         __UC_BIT_OP(stdc_count_zeros,x)
#define stdc_has_single_bit(x)      __UC_BIT_OP(stdc_has_single_bit,x)
#define stdc_bit_width(x)           __UC_BIT_OP(stdc_bit_width,x)
#define stdc_bit_floor(x)           __UC_BIT_OP(stdc_bit_floor,x)
#define stdc_bit_ceil(x)            __UC_BIT_OP(stdc_bit_ceil,x)

#endif
