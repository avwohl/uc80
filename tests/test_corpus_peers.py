"""Offline checks for the complete CP/M peer comparison."""
from pathlib import Path
import sys

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import corpus_peers as peers
finally:
    sys.path.pop(0)


def test_only_correct_peers_can_win_or_tie():
    rows = {}
    for compiler, cycles, image in (("uc80", 10, 17), ("sdcc", 10, 18), ("llvm-z80", 11, 15)):
        for mode in peers.METRIC:
            rows[compiler, mode, "example"] = dict(status="PASS", cycles=cycles, image=image)
    choices = ("sdcc", "llvm-z80")

    def result(mode):
        return peers.score(rows, mode, "example", choices)

    assert result("speed") == ("Tie", 10, 10, ["SDCC"])
    assert result("size") == ("Loss", 17, 15, ["LLVM-Z80"])
    rows["llvm-z80", "size", "example"]["status"] = "WRONG"
    assert result("size") == ("Win", 17, 18, ["SDCC"])
    rows["sdcc", "size", "example"]["status"] = "BUILD"
    assert result("size") == ("No peer", 17, None, [])
    rows["uc80", "speed", "example"]["status"] = "WRONG"
    assert result("speed")[0] == "uc80 failed"


def test_best_peer_ties_count_once():
    rows = {(c, "speed", "program"): {"status": "PASS", "cycles": "600"}
            for c in peers.TOOLS}
    assert peers.counts(rows, "speed", ["program"]) == [0, 1, 0, 0, 0]
    rows["sdcc", "speed", "program"]["cycles"] = "599"
    assert peers.counts(rows, "speed", ["program"]) == [0, 0, 1, 0, 0]
    rows["sdcc", "speed", "program"]["status"] = "TIMEOUT"
    rows["uc80", "speed", "program"]["cycles"] = "599"
    assert peers.counts(rows, "speed", ["program"]) == [1, 0, 0, 0, 0]
