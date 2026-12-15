#ifndef UC80_CPM_H
#define UC80_CPM_H

/* A or HL result respectively. Arguments are the BDOS function and DE. */
unsigned short cpm_bdos(unsigned short function, unsigned short de);
unsigned short cpm_bdoshl(unsigned short function, unsigned short de);

typedef struct {
    unsigned char fcb[36];
    unsigned char dma[128];
    char name[13];
} cpm_search;

/* Fill an FCB for the current user. An optional A: through P: selects
 * the drive. With wildcards enabled, ? matches a byte and * fills a field. */
int cpm_fcb(unsigned char *fcb, const char *name, int wildcards);

/* Return 1 for a match, 0 at end, -1 for invalid arguments.
 * CP/M maintains one search cursor, so finish it before other disk I/O.
 * Both calls restore the default DMA address (0080h). */
int cpm_findfirst(cpm_search *search, const char *pattern);
int cpm_findnext(cpm_search *search);
#endif
