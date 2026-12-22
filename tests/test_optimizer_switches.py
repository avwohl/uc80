"""Keep the developer controls usable without advertising them in public help."""

import argparse
import re
import sys
from pathlib import Path

import pytest

from uc80.main import _add_optimizer_test_options, main

ROOT = Path(__file__).resolve().parents[1]


def test_internal_switch_reference_matches_parser():
    parser = argparse.ArgumentParser(add_help=False)
    _add_optimizer_test_options(parser)
    reference = (ROOT / "docs/optimization_switches.md").read_text()
    internal = reference.split("## Opt-in experiments\n", 1)[1]
    names = set(re.findall(r"`(--[a-z0-9-]+)`", internal))
    defaults = vars(parser.parse_args([]))
    assert {name for name, active in defaults.items() if active} == {
        "known_args", "byte_extract", "loop_eval", "resident_loops"}
    assert names == {option for action in parser._actions for option in action.option_strings}
    for name in names:
        parser.parse_args([name])
    assert parser.parse_args(["--no-byte-extract", "--byte-extract"]).byte_extract
    assert not parser.parse_args(["--byte-extract", "--no-byte-extract"]).byte_extract


def test_help_and_user_guide_only_list_public_options(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["uc80", "--help"])
    with pytest.raises(SystemExit) as exit_info:
        main()
    assert exit_info.value.code == 0
    result = capsys.readouterr()
    assert not result.err
    for public in (
        "--opt-code-size",
        "--opt-code-speed",
        "--crc-tables",
        "--no-crc-tables",
        "-O0",
        "--optnone",
        "--no-whole-program",
        "--no-register-cc",
        "--no-module-bss",
        "--no-regcall",
    ):
        assert public in result.out
    parser = argparse.ArgumentParser(add_help=False)
    _add_optimizer_test_options(parser)
    hidden = {option for action in parser._actions for option in action.option_strings}
    for text in (
        result.out,
        (ROOT / "README.md").read_text(),
        (ROOT / "docs/compiler_options.md").read_text(),
    ):
        assert not hidden.intersection(re.findall(r"--[a-z0-9-]+", text))
