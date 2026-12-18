"""Exercise the CP/M bank contract with a deliberately clobbering BDOS."""
import csv
import gzip
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import address_trials
    import bdos_trial as trial
    import corpus
    import early
    import retention
finally:
    sys.path.pop(0)


def around(*ops):
    return "\n".join(["; Function f", "_f:", *["\t"+op for op in ops],
                      "@f_ret:", "\tret"])


def test_move_argument_after_exchange():
    one = around("ld e,a", "push bc", "call __putchar_v", "pop bc")
    assert trial.caller(one, False) == around("exx", "ld\tE,A", "call\t__putchar_v", "exx")
    assert trial.caller(one, True) == one
    two = around("push de", "ld e,c", "push hl", "call __putchar_v", "pop hl", "pop de")
    assert trial.caller(two, True) == around("ld\tA,C", "exx", "ld\tE,A",
                                            "call\t__putchar_v", "exx")


@pytest.mark.parametrize("ops", [
    ["push bc", "call __conout", "pop bc"],
    ["push bc", "call __putchar_v", "pop de"],
    ["push de", "ld e,4", "push de", "call __putchar_v", "pop de", "pop de"],
    ["push bc", "ld e,4", "push de", "call __putchar_v", "pop de", "pop bc"],
    ["push de", "ld e,(hl)", "call __putchar_v", "pop de"],
    ["push bc", "ld e,a", "jr nz,$+3", "call __putchar_v", "pop bc"],
    ["exx", "ld e,a", "push hl", "call __putchar_v", "pop hl", "exx"],
])
def test_unsupported_contract(ops):
    code = around(*ops)
    assert trial.caller(code, False) == code


def body(filename, label, exchange):
    source = (trial.LIB / "lc" / filename).read_text()
    if exchange:
        source = trial.console(source)
    return source[source.index(label + ":"):source.rindex("\tEND")]


def program(library, enabled):
    text = ["    .z80", "CONOUT EQU 2", "    ld SP,57000", "    ld BC,255",
            "    ld DE,1248", "    ld HL,4299", "    exx"]
    for mode in [1, 0]:
        text += [f"    ld A,{mode}", "    ld (___crlf_mode),A"]
        for c in [65, 10, 13, 10, 66]:
            text += ["    ld BC,513", "    ld HL,1027", "    ld D,5", f"    ld E,{c}"]
            if library:
                text += ["    call __conout"]
            else:
                code = around("push hl", "push de", "push bc", "call __putchar_v",
                              "pop bc", "pop de", "pop hl")
                if enabled:
                    code = trial.caller(code, False)
                text += code.splitlines()[2:-2]
            for r, expected in zip("CBLHDE", [1, 2, 3, 4, 5, c]):
                text += [f"    ld A,{r}", f"    cp {expected}", "    jp NZ,fail"]
    text += ["    jp 0", "fail:", "    ld E,88", "    ld C,2", "    call 5", "    jp 0",
             # Map CR and LF to printable distinct bytes before host translation.
             "BDOS:", "    ld A,C", "    cp 2", "    jp NZ,fail", "    ld A,E",
             "    add A,32", "    ld E,A", "    call 5", "    ld HL,65535", "    ld BC,0",
             "    ld DE,0", "    xor A", "    ret",
             "___crlf_mode:", "    db 1", "__conout_last:", "    db 0",
             body("lc_conout.mac", "__conout", library and enabled) if library else
             body("lc_putchar_v.mac", "__putchar_v", False), "    end"]
    return "\n".join(text) + "\n"


@pytest.mark.skipif(not (early.ticks_path().is_file() and shutil.which("um80")
                         and shutil.which("ul80")), reason="needs um80, ul80 and z88dk-ticks")
@pytest.mark.parametrize("library", [False, True])
def test_console_modes_bytes_registers_and_cycles(tmp_path, library):
    times = []
    for enabled in [False, True]:
        d = tmp_path / str(enabled)
        d.mkdir()
        (d / "prog.mac").write_text(program(library, enabled))
        for command in (["um80", "prog.mac", "-o", "prog.rel"],
                        ["ul80", "prog.rel", "-o", "prog.com"]):
            subprocess.run(command, cwd=d, check=True)
        out, cycles = early.run_ticks(d / "prog.com")
        assert out == "a-*-*ba*-*b"
        times.append(cycles)
    assert times[0] - times[1] == 10 * (51 if library else 47)


@pytest.mark.parametrize("key", trial.TRIALS)
def test_individual_controls(key):
    path = trial.RESULTS / (key + ".csv.gz")
    rows = corpus.load(path, {"on": retention.MODES, key: retention.MODES})
    previous = corpus.load(address_trials.SAVED, address_trials.CONTROLS)
    for mode in retention.MODES:
        result = corpus.report.evaluate(rows, key, mode)
        assert not result.problems and result.excluded == ["exp"]
        assert len(result.pairs) == 500
        assert corpus.report.general_pass(result.unix) == (
            key == "bdos-library" and mode == "speed")
        for n in corpus.original_references():
            off = rows[key, mode, n]
            assert off == dict(previous["on", mode, n], compiler=off["compiler"])
            assert rows["on", mode, n]["output"] == rows[key, mode, n]["output"]


def test_savings_opportunities():
    with gzip.open(trial.RESULTS / "bank_opportunities.csv.gz", "rt") as fh:
        data = list(csv.DictReader(fh))
    assert len(data) == 1000
    for r in data:
        assert int(r["local"]) + int(r["calls"]) == int(r["matched"]) <= int(r["all"])
        assert int(r["calls"]) == sum(int(r[k]) for k in
                                      ("external", "indirect", "dirty", "candidate"))
