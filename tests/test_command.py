# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN-QC-HAL — command tests
"""Tests of the ``scpn-qc-hal`` command dispatch."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from scpn_qc_hal import __version__, iq_capture
from scpn_qc_hal.command import main

EX = Path(__file__).resolve().parents[1] / "examples/iq-capture"
_INVALID = '{"code": "invalid_arguments", "status": "invalid_invocation"}\n'


def _run(arguments: list[str]) -> tuple[int, str]:
    stream = io.StringIO()
    return main(arguments, output=stream), stream.getvalue()


def test_package_declares_its_development_version() -> None:
    """The package identity carries the first development version."""
    assert __version__ == "0.1.0.dev0"


def test_group_passes_its_arguments_unchanged() -> None:
    """The iq-capture group prints exactly what the capability's own entry point prints."""
    arguments = [str(EX / "metadata.json"), str(EX / "capture.json")]
    direct = io.StringIO()
    assert iq_capture.main(arguments, output=direct) == 0
    assert _run(["iq-capture", "read", *arguments]) == (0, direct.getvalue())


def test_group_refusal_keeps_its_exit_code(tmp_path: Path) -> None:
    """A group's own refusal passes through with its report and exit code."""
    code, text = _run(
        ["iq-capture", "read", str(tmp_path / "absent.json"), str(EX / "capture.json")]
    )
    assert (code, json.loads(text)) == (
        2,
        {"status": "inadmissible", "reason": "cannot read input"},
    )


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["unknown"],
        ["iq-capture"],
        ["iq-capture", "submit", "x"],
        ["read", "iq-capture"],
        ["--help", "iq-capture"],
    ],
)
def test_unknown_group_or_action_is_an_invalid_invocation(arguments: list[str]) -> None:
    """No group, an unknown group or another action exits 4 with a JSON report."""
    assert _run(arguments) == (4, _INVALID)


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_help_lists_the_group(flag: str) -> None:
    """Help names the group with its action and exits zero."""
    code, text = _run([flag])
    assert code == 0
    assert "iq-capture  read METADATA CAPTURE" in text


def test_command_defaults_to_the_process_arguments(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Without arguments the command reads the process arguments and standard output."""
    monkeypatch.setattr("sys.argv", ["scpn-qc-hal", "--help"])
    assert main() == 0
    assert capsys.readouterr().out.startswith("usage: scpn-qc-hal GROUP ACTION ARGUMENTS\n")
