/* stdalign.h - Alignment specifier macros (C11)
 *
 * This header provides macros for alignment specifications.
 * On Z80, all types are naturally aligned to byte boundaries,
 * so alignment is less critical than on modern processors.
 */
#ifndef _STDALIGN_H
#define _STDALIGN_H

/* alignas - Specifies alignment requirement for a type or object
 * Usage: alignas(type) or alignas(expression)
 *
 * uc80 supports extended alignment for static objects with um80/ul80.
 */
#ifndef __alignas_is_defined
#define alignas _Alignas
#define __alignas_is_defined 1
#endif

/* alignof - Queries the alignment requirement of a type
 * Usage: alignof(type)
 *
 * On Z80, all types are byte-aligned (alignment = 1).
 */
#ifndef __alignof_is_defined
#define alignof _Alignof
#define __alignof_is_defined 1
#endif

#endif /* _STDALIGN_H */
