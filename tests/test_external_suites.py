"""Offline checks for the opt-in external test runners."""
from collections import Counter
import hashlib
import io
from pathlib import Path
import re
import subprocess
import tarfile
import tomllib
import venv

import pytest

import run_sdcc

BENCH = Path(__file__).resolve().parents[1] / "bench"


@pytest.fixture
def peer(monkeypatch):
    monkeypatch.syspath_prepend(str(BENCH))
    import peer_tests
    return peer_tests


def test_archive_paths_and_checksum(tmp_path, monkeypatch, peer):
    import import_suites

    monkeypatch.setattr(peer.run, "CACHE", tmp_path)
    archive = tmp_path / "org/project/revision/sources.tar.gz"
    archive.parent.mkdir(parents=True)
    with tarfile.open(archive, "w:gz") as tar:
        for name in ("include/a.c", "ignored.c", "include/../../escape.c"):
            info = tarfile.TarInfo("project-revision/" + name)
            info.size = 2
            tar.addfile(info, io.BytesIO(b"ok"))
    pin = ("org/project", "revision", "0" * 64, ("include/",))
    monkeypatch.setitem(import_suites.ARCHIVES, "sample", pin)
    dest = tmp_path / "out"
    with pytest.raises(SystemExit, match="sha256 mismatch"):
        import_suites.unpack("sample", dest)
    assert not dest.exists()
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    monkeypatch.setitem(import_suites.ARCHIVES, "sample", (*pin[:2], digest, pin[3]))
    with pytest.raises(ValueError, match="unsafe archive path"):
        import_suites.unpack("sample", dest)
    assert (dest / "include/a.c").read_bytes() == b"ok"
    assert not (dest / "ignored.c").exists()
    assert not (tmp_path / "escape.c").exists()


def test_llvm_manifest_and_16_bit_result(tmp_path, peer):
    lines = (peer.SUPPORT / "llvm-z80.sha256").read_text().splitlines()
    assert len({line.split()[1] for line in lines}) == 78
    assert all(re.fullmatch(r"[0-9a-f]{64} [\w.-]+\.c", line) for line in lines)
    src = "// RUN: %run --expect-result=0xffff %t\nint main(void) { return -1; }\n"
    (tmp_path / "result.c").write_text(src)
    (tmp_path / "inline-asm-sm83.c").write_text("excluded on Z80")
    (name, program, expect), = peer.llvm_z80(tmp_path)
    assert name == "result" and "(unsigned)test_main()" in program and expect == "65535\n"


def test_bench_incomplete_and_incorrect_results(peer):
    from check_z80_bench import check

    cases = {str(i): {"tier": "core" if i < 17 else "cstd"} for i in range(102)}
    rows = [dict(bench=n, preset=p, status="ok") for n in cases
            for p in (("speed", "minsize") if int(n) < 17 else ("speed",))]
    data = dict(benchmarks=cases, results=rows)
    assert not check(data)
    rows[0]["status"] = "wrong"
    assert check(data)
    rows.pop()
    with pytest.raises(SystemExit, match="inventory"):
        check(data)


def test_bench_version_probe_preserves_virtualenv(tmp_path, peer):
    from check_z80_bench import python_launcher

    env = tmp_path / "installed compiler"
    venv.EnvBuilder(with_pip=False).create(env)
    bindir = tmp_path / "bench" / "bin"
    bindir.mkdir(parents=True)
    python_launcher(bindir, env / "bin/python")
    prefix = subprocess.check_output(
        [bindir / "python", "-c", "import sys; print(sys.prefix)"], text=True)
    assert Path(prefix.strip()).samefile(env)


def test_bench_control_only_changes_measured_uc80_presets(tmp_path, peer):
    from check_z80_bench import add_options, run_flags

    path = tmp_path / "compilers.toml"
    block = 'z80.minsize = ["--opt-code-size"]\nz80.speed = ["--opt-code-speed"]\n'
    path.write_text("[peer]\n" + block + "[uc80]\n" + block + "[other]\n" + block)
    with pytest.raises(ValueError):
        add_options(path, disable="one --no-two")
    with pytest.raises(ValueError, match="--crc-tables"):
        add_options(path, disable="loop-ir-regs")
    add_options(path, crc_tables=True, disable="loop-ir-regs")
    assert run_flags(path) == (["--opt-code-size", "--crc-tables", "--no-loop-ir-regs"],
                               ["--opt-code-speed", "--crc-tables", "--no-loop-ir-regs"])
    assert path.read_text().count(block) == 2


def test_sdcc_template_header_and_variants(tmp_path):
    src = tmp_path / "example.c.in"
    src.write_bytes(b"/*\n Z80: bug/description\n type: int, long\n*/\n"
                    b"void test_it(void) { {type} x; /* \xe9 */ }\n")
    instances = run_sdcc.generate_instances(src, tmp_path)
    assert [name for _, name in instances] == ["example_type_int", "example_type_long"]
    assert "long x;" in instances[1][0].read_text()


def test_cached_bench_inventory(peer):
    import import_suites

    root = peer.run.CACHE / "suites/z80-bench" / import_suites.ARCHIVES["z80-bench"][1]
    if not root.exists():
        pytest.skip("optional Z80 Bench archive is not imported")
    manifests = list(root.glob("benchmarks/*/bench.toml"))
    assert len(manifests) == 18  # 17 workloads and the empty harness
    for manifest in manifests:
        for pattern in tomllib.loads(manifest.read_text())["sources"]:
            assert any(manifest.parent.glob(pattern)), pattern
    features = tomllib.loads((root / "cstd/features.toml").read_text())["feature"]
    assert Counter(f.get("check", "auto") for f in features) == {
        "auto": 85, "manual": 19, "none": 37}
    assert len(list(peer.games(None))) == 25


def test_tracking_resolves_new_revisions_once_per_cache(tmp_path, peer, monkeypatch):
    import import_suites

    monkeypatch.setattr(peer.run, "CACHE", tmp_path)
    calls = []
    head = "a" * 40
    monkeypatch.setattr(import_suites, "resolve", lambda project, source: head)

    def checkout(name, revision, dest):
        calls.append((name, revision))
        (dest / "data").write_text(revision)

    monkeypatch.setattr(import_suites, "checkout", checkout)
    first = import_suites.import_suite("z88dk")
    assert first == import_suites.import_suite("z88dk")
    head = "b" * 40
    assert import_suites.import_suite("z88dk").name == head
    assert (first / "data").read_text() == "a" * 40
    assert calls == [("z88dk", "a" * 40), ("z88dk", head)]
    monkeypatch.setattr(import_suites, "snapshot", lambda name: "archived")
    assert import_suites.import_suite("z88dk", "snapshot") == "archived"


def test_release_uses_peeled_tag_and_falls_back_if_absent(peer, monkeypatch):
    import import_suites as si

    def refs(command, **kw):
        ref = command[-2]
        if ref == "HEAD":
            return "f" * 40 + "\tHEAD\n"
        assert ref == "refs/tags/v3.0"
        return "a" * 40 + "\t" + ref + "\n" + "b" * 40 + "\t" + ref + "^{}\n"

    monkeypatch.setattr(si.subprocess, "check_output", refs)
    monkeypatch.setattr(si.urllib.request, "urlopen",
                        lambda *a, **k: io.BytesIO(b'{"tag_name":"v3.0"}'))
    assert si.resolve("org/project", "release") == "b" * 40

    def no_release(url, **kw):
        raise si.urllib.error.HTTPError(url, 404, "no release", {}, None)

    monkeypatch.setattr(si.urllib.request, "urlopen", no_release)
    assert si.resolve("org/project", "release") == "f" * 40
