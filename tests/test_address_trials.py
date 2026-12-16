"""Exercise both private compiler variants and reproduce their comparisons."""
from pathlib import Path
import sys

import pytest

from .test_k2_size import needs_tools, run_both

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import address_trials as trials
    from experiments import addresses
    import retention
    import retention_report as report
    import runtime_trials
finally:
    sys.path.pop(0)


@pytest.mark.parametrize("name", addresses.TRIALS)
def test_isolated_address_compiler(tmp_path, name):
    retention.variant(tmp_path, None)
    package = tmp_path / "uc80"
    addresses.install(package, name)
    for module in ("main", "licm", "trial"):
        path = package / (module + ".py")
        compile(path.read_text(), str(path), "exec")
    with pytest.raises(ValueError, match="repeated"):
        addresses.install(package, name)


MATRIX = r"""
#include <stdio.h>
static int fill(int width, int limit) {
    int grid[4][width];
    width++;
    int s = 0;
    for (int y = 3; y > 0; --y) {
        for (int x = 0; x < limit; ++x) {
            if (x == 1) continue;
            grid[y-1][x] = y+x;
        }
    }
    for (int i = 0; i < 3; ++i) {
        if (i == 1) continue;
        for (int j = 0; j < limit; ++j) {
            if (j != 1) s += grid[i][j];
        }
    }
    return s;
}
int main(void) {
    printf("%d %d\n", fill(5,0), fill(5,5));
    return 0;
}
"""


@needs_tools
@pytest.mark.parametrize("name", addresses.TRIALS)
def test_saved_extent_and_continue(tmp_path, monkeypatch, name):
    flags = ("--opt-code-speed", "--no-literal-output")
    _, _, regular = run_both(tmp_path, MATRIX, *flags)
    retention.variant(tmp_path, None)
    addresses.install(tmp_path / "uc80", name)
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    expected, actual, changed = run_both(tmp_path, MATRIX, *flags)
    assert expected == actual == "0 34"
    assert regular != changed
    _, _, skipped = run_both(tmp_path, MATRIX, *flags, "--optnone", "fill")
    assert skipped == regular


@needs_tools
@pytest.mark.parametrize("qualifier", ["volatile ", ""])
def test_mutated_or_volatile_stride(tmp_path, monkeypatch, qualifier):
    source = r"""
#include <stdio.h>
static int sum(int *p, QUAL int step) {
    int s = 0;
    for (int i=1; i<4; ++i) {
        s += p[i*step+1];
        --step;
    }
    return s;
}
int main(void) {
    int t[] = {1,2,3,4,5,6,7,8};
    printf("%d\n", sum(t, 3));
    return 0;
}
""".replace("QUAL", qualifier)
    retention.variant(tmp_path, None)
    addresses.install(tmp_path / "uc80", "induction")
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    host, actual, _ = run_both(tmp_path, source, "--opt-code-speed", "--no-literal-output")
    assert host == actual == "16"


def test_reproduce_address_results():
    earlier = trials.corpus.load(runtime_trials.SAVED, runtime_trials.CONTROLS)
    rows = trials.corpus.load(trials.SAVED, trials.CONTROLS)
    for (key, mode, name), row in rows.items():
        if key == trials.OUTPUT:
            assert row == dict(earlier["on", mode, name], compiler=row["compiler"])
    for key, modes in {**trials.EXPERIMENTS, trials.OUTPUT: retention.MODES}.items():
        for mode in modes:
            pair = trials.paired(rows, key, mode)
            result = report.evaluate(pair, key, mode)
            assert not result.problems and result.excluded == ["exp"]
            assert len(result.pairs) == 500
            assert report.general_pass(result.unix) == (key == trials.OUTPUT)
    assert trials.render(rows) == trials.REPORT.read_text()
