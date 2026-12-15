"""Exercise nested automatic initializers found via dcc's tc99init."""
import subprocess
import sys

import pytest

from .test_struct_return_abi import build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize("flags", [(), ("-O0",), ("--opt-code-size",), ("--opt-code-speed",)])
def test_designators_follow_the_whole_path(tmp_path, flags):
    source = r"""
#include <stdio.h>
struct Point { int x, y; };
struct Line { int tag; struct Point p[3]; int width; };
int main(void) {
    struct Line line = { .tag = 42, .p[1] = {5, 6}, .p[0].y = 8, .p[0].x = 7 };
    struct Point path[3] = { [2].y = 10, [0].x = 3, 4, [2].x = 9 };
    printf("%d %d %d %d %d %d %d\n", line.tag, line.p[0].x, line.p[0].y,
           line.p[1].x, line.p[1].y, line.p[2].x, line.width);
    printf("%d %d %d %d %d %d\n", path[0].x, path[0].y, path[1].x,
           path[1].y, path[2].x, path[2].y);
    return 0;
}
"""
    output = build_and_run(tmp_path, source, flags)
    assert "42 7 8 5 6 0 0\n3 4 0 0 9 10\n" in output


@pytest.mark.parametrize("flags", [(), ("--no-shared-storage",)])
def test_nested_range_and_continuation(tmp_path, flags):
    source = r"""
#include <stdio.h>
struct Row { unsigned a:3, b:3; int v[4]; };
struct Table { char title[5]; struct Row rows[2]; int tail; };
int main(void) {
    struct Table t = { .rows[1].b = 6, .rows[0 ... 1].a = 3,
                       .rows[1].v[2] = 8, 9, 10, .title = "he" "ad" };
    printf("%s %d %d %d %d %d %d %d %d\n", t.title, t.rows[0].a, t.rows[0].b,
           t.rows[1].a, t.rows[1].b, t.rows[1].v[1], t.rows[1].v[2],
           t.rows[1].v[3], t.tail);
    return 0;
}
"""
    assert "head 3 0 3 6 0 8 9 10\n" in build_and_run(tmp_path, source, flags)


def test_designated_array_static_image(tmp_path):
    source = r"""
#include <stdio.h>
struct Pair { int x, y; };
static struct Pair a[3] = { [1].y = 4, [2].x = 9, [1].x = 3 };
static int b[2][3] = { [1][2] = 6, [0][1] = 2, 3, 4 };
struct Bits { unsigned x:2, y:3; };
union Word { int x; char y; };
static union Word w[2] = { { .y = 2 }, { .x = 1, .y = 4 } };
struct Nested { int id; struct { int x, y; }; };
static struct Nested n = { .x = 7, .id = 3 };
int main(void) {
    printf("%d %d %d %d %d\n", a[0].x, a[1].x, a[1].y, a[2].x, a[2].y);
    printf("%d %d %d %d %d %d\n", b[0][0], b[0][1], b[0][2],
           b[1][0], b[1][1], b[1][2]);
    printf("%d %d %d %d %d\n", w[0].y, w[1].y, n.id, n.x, n.y);
    return 0;
}
"""
    assert "0 3 4 9 0\n0 2 3 4 0 6\n2 4 3 7 0\n" in build_and_run(tmp_path, source)


@pytest.mark.parametrize("flags", [(), ("--no-shared-storage",), ("--opt-code-size",),
                                   ("--opt-code-speed",)])
def test_braced_scalar_leaves(tmp_path, flags):
    source = r"""
#include <stdio.h>
struct Pair { int x; int *p; };
int calls;
int get(void) { ++calls; return 7; }
int main(void) {
    int n = { get() };
    int *p = { &n };
    struct Pair pair = { { 8 }, { &n } };
    struct Pair *ptr = { &pair };
    int a[] = { { n }, { n + 1 } };
    long b[] = { { -n }, { 100000L } };
    int z = {};
    printf("%d %d %d %d %d %d %ld %ld %d\n",
           calls, *p, ptr->x, *ptr->p, a[0], a[1], b[0], b[1], z);
    return 0;
}
"""
    assert "1 7 8 7 7 8 -7 100000 0" in build_and_run(tmp_path, source, flags)


@pytest.mark.parametrize("flags", [(), ("--no-shared-storage",), ("--int=32",)])
def test_unsized_array_follows_designated_element(tmp_path, flags):
    source = r"""
#include <stdio.h>
struct Point { int x, y; };
int a[] = {5, [2] = 2, 3};
struct Point b[] = {[2].x = 7, 8, 9, 10};
int c[] = {[1] = 1, [1] = 2, [0] = 3};
int main(void) {
    int d[] = {[2 ... 4] = 6, 7};
    if (sizeof a != 4 * sizeof(int) || a[0] != 5 || a[1] || a[2] != 2 || a[3] != 3)
        return 1;
    if (sizeof b != 4 * sizeof(struct Point) || b[2].x != 7 || b[2].y != 8 ||
        b[3].x != 9 || b[3].y != 10) return 2;
    if (sizeof c != 2 * sizeof(int) || c[0] != 3 || c[1] != 2) return 3;
    if (sizeof d != 6 * sizeof(int) || d[2] != 6 || d[4] != 6 || d[5] != 7)
        return 4;
    puts("bounds ok");
    return 0;
}
"""
    assert "bounds ok" in build_and_run(tmp_path, source, flags)


def test_empty_array_element_rejects_scalar(tmp_path):
    src = tmp_path / "empty.c"
    src.write_text("int a[][0] = { [2] = 3 };")
    result = subprocess.run(
        [sys.executable, "-m", "uc80.main", "--no-whole-program", str(src),
         "-o", str(tmp_path / "empty.mac")],
        capture_output=True, text=True, timeout=30)
    assert result.returncode != 0 and "no scalar subobject" in result.stderr
