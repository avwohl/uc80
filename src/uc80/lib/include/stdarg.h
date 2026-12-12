/* stdarg.h - Variable argument list handling for uc80 */
#ifndef _STDARG_H
#define _STDARG_H

/*
 * Z80 calling convention: arguments pushed right-to-left
 * Stack layout after function prologue (IX = frame pointer):
 *   IX+4: first argument
 *   IX+6: second argument
 *   etc.
 *
 * va_list is a pointer to the current argument position
 */

typedef char *va_list;

/*
 * The compiler finds the first unnamed stack argument. C23 allows
 * optional trailing macro arguments, which are not evaluated.
 */
#define va_start(ap, ...) ((ap) = __builtin_uc80_va_args())

/*
 * va_arg: Get next argument of type 'type' and advance pointer
 * For Z80: all arguments are at least 16-bit aligned on stack
 * Round up to 2-byte alignment since PUSH works in word units
 */
#define va_arg(ap, type) \
    (*(type *)((ap) += ((sizeof(type) + 1) & ~1), \
               (ap) - ((sizeof(type) + 1) & ~1)))

/*
 * va_end: Clean up (no-op on Z80)
 */
#define va_end(ap) ((void)0)

/*
 * va_copy: Copy va_list (C99)
 */
#define va_copy(dest, src) ((dest) = (src))

#endif /* _STDARG_H */
