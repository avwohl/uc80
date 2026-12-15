#ifndef UC80_OVERLAY_H
#define UC80_OVERLAY_H

/* One CP/M window. Each file starts fresh at int overlay_main(int).
 * Pass state in the resident program. An overlay must return normally.
 * No pointer into the window survives the call. */
#define OVL_OK        0
#define OVL_BUSY     -1
#define OVL_NAME     -2
#define OVL_OPEN     -3
#define OVL_FORMAT   -4
#define OVL_IO       -5
#define OVL_SIZE     -6
#define OVL_CHECKSUM -7
#define OVL_POINTER  -8

int ovl_call(const char *file, int arg, int *result);
#endif
