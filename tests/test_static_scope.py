"""Block-scope static data is emitted after its declaration scope has closed."""

import pytest

from tests.test_struct_return_abi import build_and_run, pytestmark  # noqa: F401


@pytest.mark.parametrize("mode", ["-O0", "--opt-code-speed", "--opt-code-size"])
def test_static_initializer_scope(tmp_path, mode):
    source = r"""
#include <stdio.h>
struct span { int *ptr; int n; };
int v[9];
int main(void) {
    static int v[] = {7, 8, 9};
    static struct span outer = {v, sizeof(v) / sizeof(int)};
    {
        static int v[2] = {4, 5};
        static struct span inner = {&v[1], sizeof v / sizeof *v};
        printf("%d %d\n", *inner.ptr, inner.n);
    }
    static struct span again = {v, sizeof v / sizeof v[0]};
    printf("%d %d %d %d\n", *outer.ptr, outer.n, *again.ptr, again.n);
    return 0;
}
"""
    assert build_and_run(tmp_path, source, (mode,)) == "5 2\n7 3 7 3\n"
