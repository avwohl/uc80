/* Minimal adapter for the z88dk comparison suites. Each suite registers
 * its tests in execution order. CP/M discards main's return value, so
 * require an explicit completion message and at least one check. */
#include <stdio.h>
#include <stdlib.h>
#ifdef __SDCC
/* The CP/M startup in bench/crt/sdcc supplies exit. */
void exit(int status);
#endif

static unsigned int checks;
static int failed;

#define suite_setup(name) ((void)0)
#ifdef PEER_SCCZ80
/* Some regression tests call Assert only on the failing path. Count
 * completed tests instead of assertions for this suite. */
#define suite_add_test(fn) do { fn(); ++checks; } while (0)
#define Assert(expr, msg) do { if (!(expr) && !failed) failed = __LINE__; } while (0)
#define suite_run() (failed ? printf("FAIL at line %d\n", failed) : puts(checks ? "PASS" : "FAIL"), failed)
#else
#define suite_add_test(fn) fn()
#define Assert(expr, msg) do { ++checks; if (!(expr)) failed = 1; } while (0)
#define suite_run() (puts(failed || !checks ? "FAIL" : "PASS"), failed)
#endif
#define ASSERT(expr) Assert(expr, "")
#define assertEqual(a, b) Assert((a) == (b), "")
#define assertNotEqual(a, b) Assert((a) != (b), "")
