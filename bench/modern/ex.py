"""Exercism reference implementations with enabled upstream example tests."""
import re


CHECKS = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdbool.h>
#include <math.h>
static unsigned checks_run;
static void check_value(int ok) {
    if (!ok) { printf("FAIL %u\n", checks_run); exit(1); }
    checks_run++;
}
#define UNITY_BEGIN() ((void)0)
#define UNITY_END() (printf("checked %u\n", checks_run), 0)
#define TEST_IGNORE() ((void)0)
#define RUN_TEST(fn) do { setUp(); fn(); tearDown(); } while (0)
#define TEST_ASSERT(x) check_value(!!(x))
#define TEST_ASSERT_TRUE(x) TEST_ASSERT(x)
#define TEST_ASSERT_FALSE(x) TEST_ASSERT(!(x))
#define TEST_ASSERT_NULL(x) TEST_ASSERT(!(x))
#define TEST_ASSERT_NOT_NULL(x) TEST_ASSERT(x)
#define TEST_FAIL(msg) check_value(0)
#define TEST_ASSERT_EQUAL(a,b) check_value((a)==(b))
#define TEST_ASSERT_EQUAL_MESSAGE(a,b,m) TEST_ASSERT_EQUAL(a,b)
#define TEST_ASSERT_EQUAL_STRING(a,b) check_value(!strcmp(a,b))
#define TEST_ASSERT_EQUAL_STRING_LEN(a,b,n) check_value(!strncmp(a,b,n))
#define TEST_ASSERT_EQUAL_STRING_ARRAY(a,b,n) do { for (size_t uq=0; uq<(n); ++uq) check_value(!strcmp((a)[uq],(b)[uq])); } while(0)
#define TEST_ASSERT_EQUAL_MEMORY_ARRAY_MESSAGE(a,b,s,n,m) check_value(!memcmp(a,b,(s)*(n)))
#define TEST_ASSERT_FLOAT_WITHIN(d,a,b) check_value(fabs((a)-(b))<=(d))
#define TEST_ASSERT_DOUBLE_WITHIN(d,a,b) TEST_ASSERT_FLOAT_WITHIN(d,a,b)
#define TEST_ASSERT_EQUAL_FLOAT(a,b) TEST_ASSERT_FLOAT_WITHIN(0.00001f,a,b)
"""
for typ in "INT CHAR PTR size_t INT16 INT32 UINT UINT8 UINT16 UINT32 UINT64".split():
    CHECKS += f"#define TEST_ASSERT_EQUAL_{typ}(a,b) TEST_ASSERT_EQUAL(a,b)\n"
    CHECKS += f"#define TEST_ASSERT_EQUAL_{typ}_MESSAGE(a,b,m) TEST_ASSERT_EQUAL(a,b)\n"
for typ in "INT UINT INT8 UINT8 INT32 INT64 HEX8 HEX32".split():
    CHECKS += (f"#define TEST_ASSERT_EQUAL_{typ}_ARRAY(a,b,n) "
               "check_value(!memcmp(a,b,(n)*sizeof((a)[0])))\n")


def cases(files):
    for path, code in sorted(files.items()):
        if not path.endswith("/.meta/example.c"):
            continue
        folder = path.split("/.meta/")[0]
        name = folder.rsplit("/", 1)[-1]
        base = name.replace("-", "_")
        tests = files.get(f"{folder}/test_{base}.c")
        header = files.get(f"{folder}/{base}.h")
        if not (tests and header):
            continue
        text = "\n".join([header, code, tests])
        text = re.sub(r'^#include ".*?"', "", text, flags=re.M)
        if name == "isogram":
            text = text.replace("1 << bit_number", "1UL << bit_number")
        yield name, path, CHECKS + text
