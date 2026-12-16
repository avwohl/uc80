"""Offline checks for the historical Unix experiment and its saved results."""

import csv
import io
import json
from pathlib import Path
import sys

import pytest

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
try:
    import early
    import check_modbus
    import early_report as report
    import early_markdown as markdown
    from early_unix.ports import Case
finally:
    sys.path.pop(0)


def test_port_translates_grouped_and_implicit_parameters():
    case = Case("demo", "libc", "demo.c", "int main(void){return f(0,0,0);}")
    source = "f(a,b,c)\nregister char *a,*b;\n{\nregister i;\nreturn c;\n}\n"
    code = case.render({case.path: source})
    sig = "int f(char *a, char *b, int c)"
    assert sig + ";" in code and sig + "\n{" in code and "int i;" in code
    case.edits = (("missing", "anything"),)
    with pytest.raises(ValueError, match="missing"):
        case.render({case.path: source})


def test_unique_historical_sources_and_references():
    cases = list(early.cases())
    assert len({case.path for case in cases}) == len(cases)
    refs = json.loads(early.GOLDEN.read_text())
    assert {case.name for case in cases} == refs.keys()
    assert len({r["sha256"] for r in refs.values()}) == len(cases)
    assert all(r["output"].endswith("\n") for r in refs.values())


def test_complete_saved_comparison():
    rows = report.read_rows([report.SAVED])
    included = report.common(rows)
    assert len(included) >= 100
    out = io.StringIO()
    report.summary(rows, out)
    assert out.getvalue() == (BENCH / "results/early_unix_summary.csv").read_text()
    assert "qsort" in included
    assert any(case.kind == "command" and case.name in included for case in early.cases())
    # A single failed build, even in a different preset, excludes the case.
    name = min(included)
    key = name, early.PEERS[-1], "size"
    rows[key] = dict(rows[key], status="WRONG", cycles="")
    assert report.common(rows) == included - {name}


@pytest.mark.parametrize("problem", ["duplicate", "missing", "source", "cycles", "overflow"])
def test_report_rejects_damaged_results(tmp_path, problem):
    with report.SAVED.open() as f:
        data = list(csv.DictReader(f))
    row = next(r for r in data if r["status"] == "PASS")
    if problem == "duplicate":
        data.append(row)
    elif problem == "missing":
        data.remove(row)
    elif problem == "source":
        row["source"] = "0" * 64
    elif problem == "cycles":
        row["status"] = "WRONG"
    elif problem == "overflow":
        row["image"] = "65535"
    path = tmp_path / "broken.csv"
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, early.FIELDS)
        writer.writeheader()
        writer.writerows(data)
    with pytest.raises(ValueError):
        report.read_rows([path])


def test_best_peer_is_chosen_per_program():
    rows = {(n, cc, "speed"): {"cycles": str(cycles)}
            for n, times in (("a", (10, 5, 50)), ("b", (10, 25, 20)))
            for cc, cycles in zip(("uc80", "one", "two"), times)}
    assert report.compare(rows, {"a", "b"}, "uc80", ("one", "two"), "speed") == (1, 0, 1, 1.0)


def test_build_timeout_stops_compiler_children(tmp_path):
    from compilers import _run

    # The driver waits for its child. Killing just the driver would let
    # the child finish writing a stale file after the timeout.
    import time
    script = 'touch started; (sleep 0.7; touch finished) & wait'
    code, log = _run(["sh", "-c", script], tmp_path, timeout=0.3)
    assert code == 124 and "timeout" in log
    assert (tmp_path / "started").is_file()
    time.sleep(0.8)
    assert not (tmp_path / "finished").exists()


def test_markdown_reports_match_checked_data():
    reports = markdown.render()
    assert set(reports) == {"programs.md", "builds.md", "optimizations.md", "crc.md"}
    for name, contents in reports.items():
        assert (markdown.OUTPUT / name).read_text() == contents
    headings = {s.removeprefix("## ") for s in reports["builds.md"].splitlines()
                if s.startswith("## ")}
    assert headings == {c.name for c in early.cases()}


def test_preset_control_flags_and_thresholds():
    assert early.LocalUc80._flags("O0") == ["-O0"]
    assert markdown.reached((95, 100), 5)
    assert not markdown.reached((95001, 100000), 5)
    assert not markdown.reached((100, 100), 0)
    assert markdown.sign_test(4, 0) == markdown.sign_test(0, 4) == 0.125
    assert markdown.sign_test(5, 5) == 1.0


def test_prepare_preserves_original_bytes_and_writes_port(tmp_path):
    case = Case("sample", "libc", "v7/src/sample.c", "int main(void){return f();}")
    files = {case.path: "/* \u00a9 example */\nf()\n{\nreturn 0;\n}\n",
             "v7/LICENSE": "sample notice\n", "v7/Caldera-license.pdf": "\x00\xfe"}
    code = case.render(files)
    early.prepare(tmp_path, [(case, code, "unused")], files)
    for path, original in files.items():
        assert (tmp_path / "original" / path).read_bytes() == original.encode("latin1")
    assert (tmp_path / "ported/sample.c").read_bytes() == code.encode()


def test_known_difference_must_match_every_byte(tmp_path):
    row = dict(name="exp", compiler="uc80", mode="size", status="WRONG")
    output = tmp_path / "builds/exp/uc80/size/output"
    output.parent.mkdir(parents=True)
    observed = (early.KNOWN / "exp.txt").read_bytes()
    output.write_bytes(observed)
    assert early.known_mismatch(row, tmp_path)
    assert not early.known_mismatch(dict(row, status="TIMEOUT"), tmp_path)
    assert not early.known_mismatch(dict(row, name="qsort"), tmp_path)
    output.write_bytes(observed[:-1])
    assert not early.known_mismatch(row, tmp_path)


def test_full_check_rejects_partial_runs(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["early.py", "--check", "qsort"])
    with pytest.raises(SystemExit) as exc:
        early.main()
    assert exc.value.code == 2


def test_modbus_verifies_download_and_cache(tmp_path, monkeypatch):
    header = b"/* unmodified header */\n"
    monkeypatch.setattr(check_modbus, "ROOT", tmp_path)
    monkeypatch.setattr(check_modbus, "SHA256", early.digest(header.decode()))
    monkeypatch.setattr(check_modbus.urllib.request, "urlopen", lambda *a, **kw: io.BytesIO(header))
    code = check_modbus.source()
    assert code.endswith(header.decode() + check_modbus.DRIVER)
    cached = next(tmp_path.rglob("crc16.h"))
    assert cached.read_bytes() == header
    cached.write_bytes(header + b"changed")
    with pytest.raises(ValueError, match="unexpected ModbusMaster header"):
        check_modbus.source()


def test_modbus_runs_both_presets_on_mismatch(monkeypatch):
    modes = []

    def run(job):
        modes.append(job[3])
        return {"status": "WRONG" if len(modes) == 1 else "PASS"}

    monkeypatch.delenv("UC80_BENCH_FLAGS", raising=False)
    monkeypatch.setattr(check_modbus.LocalUc80, "available", lambda self: True)
    monkeypatch.setattr(check_modbus, "ticks_path", lambda: Path(__file__))
    monkeypatch.setattr(check_modbus, "source", lambda: "")
    monkeypatch.setattr(check_modbus, "measure", run)
    assert check_modbus.main() == 1
    assert modes == ["size", "speed"]
