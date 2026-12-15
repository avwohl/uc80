/* CONCAT-SKIP: the CP/M image builder supplies the window and identity. */
#include <overlay.h>
#include <cpm.h>
#include <string.h>

extern unsigned char ovl_window[];
extern const unsigned char ovl_identity[8];
extern const unsigned short ovl_capacity;
static unsigned char ovl_busy;
static unsigned char ovl_fcb[36];
static unsigned char ovl_header[128];

static int ovl_read(unsigned char *dest)
{
    cpm_bdos(26, (unsigned short)dest);
    return cpm_bdos(20, (unsigned short)ovl_fcb);
}

/* CRC-16/CCITT-FALSE. Include record padding in the check. */
static unsigned short ovl_crc(unsigned char *p, unsigned n)
{
    unsigned short crc = 65535;
    while (n--) {
        unsigned i;
        crc ^= (unsigned)*p++ << 8;
        for (i = 0; i < 8; ++i)
            crc = (crc << 1) ^ ((crc & 0x8000) ? 0x1021 : 0);
    }
    return crc;
}

static int ovl_load(void)
{
    unsigned len, i, checksum;
    if (ovl_read(ovl_header)) return OVL_IO;
    if (memcmp(ovl_header, "UC01", 4) ||
        memcmp(ovl_header + 4, ovl_identity, 8)) return OVL_FORMAT;
    for (i = 0; i < 11; ++i)
        if (ovl_header[12 + i] != (ovl_fcb[1 + i] & 127)) return OVL_FORMAT;
    len = ovl_header[23] | ((unsigned)ovl_header[24] << 8);
    checksum = ovl_header[25] | ((unsigned)ovl_header[26] << 8);
    if (!len || (len & 127) || len > ovl_capacity) return OVL_SIZE;
    for (i = 0; i < len; i += 128)
        if (ovl_read(ovl_window + i)) return OVL_IO;
    if (ovl_read(ovl_header) != 1) return OVL_SIZE;
    if (ovl_crc(ovl_window, len) != checksum) return OVL_CHECKSUM;
    /* The builder pads the last data record with zeroes. The rest of
     * the window includes COMMON and has no bytes in the file. */
    memset(ovl_window + len, 0, ovl_capacity - len);
    return OVL_OK;
}

int ovl_call(const char *file, int arg, int *result)
{
    int status, value;
    int (*entry)(int) = (int (*)(int))ovl_window;
    if (ovl_busy) return OVL_BUSY;
    if (result && (unsigned short)result < (unsigned short)ovl_window + ovl_capacity &&
        (unsigned short)result >= (unsigned short)ovl_window - 1) return OVL_POINTER;
    if (cpm_fcb(ovl_fcb, file, 0)) return OVL_NAME;
    if (cpm_bdos(15, (unsigned short)ovl_fcb) == 255) return OVL_OPEN;
    ovl_busy = 1;
    status = ovl_load();
    cpm_bdos(26, 0x80);
    if (cpm_bdos(16, (unsigned short)ovl_fcb) == 255) status = OVL_IO;
    if (status == OVL_OK) {
        value = entry(arg);
        if (result) *result = value;
    }
    ovl_busy = 0;
    return status;
}
