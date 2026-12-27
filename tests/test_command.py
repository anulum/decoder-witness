# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# DECODER-WITNESS — command tests
"""Tests of the ``decoder-witness`` command dispatch."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from decoder_witness import __version__
from decoder_witness.command import main
from decoder_witness.round_outcomes import INPUT_PROFILE, export_outcomes

ROOT = Path(__file__).resolve().parents[1]
COVERED = [
    *(sys.executable, "-m", "coverage", "run"),
    *("--branch", "--parallel-mode", "--source=src"),
]
_INVALID = '{"code": "invalid_arguments", "status": "invalid_invocation"}\n'


def _run(arguments: list[str]) -> tuple[int, str]:
    stream = io.StringIO()
    return main(arguments, output=stream), stream.getvalue()


def test_package_declares_its_development_version() -> None:
    """The package identity carries the first development version."""
    assert __version__ == "0.1.0.dev0"


def test_group_receives_its_arguments_unchanged(tmp_path: Path) -> None:
    """The round-outcomes group runs with the arguments that follow its name."""
    document: dict[str, object] = {
        "profile": INPUT_PROFILE,
        "trace_sha256": "a" * 64,
        "run_sha256": "b" * 64,
        "config_sha256": "c" * 64,
        "decoder_revision": "decoder-1.0",
        "evidence": "simulated",
        "rounds": [],
    }
    raw = json.dumps(document).encode("utf-8")
    path = tmp_path / "observations.json"
    path.write_bytes(raw)
    code, text = _run(["round-outcomes", "export", str(path)])
    assert code == 0
    assert text == json.dumps(export_outcomes(raw), sort_keys=True) + "\n"
    assert _run(["round-outcomes", "--help"])[0] == 0
    assert _run(["round-outcomes"]) == (4, _INVALID)


@pytest.mark.parametrize("arguments", [[], ["unknown"], ["unknown", "export"], ["--help", "more"]])
def test_an_unknown_group_is_an_invalid_invocation(arguments: list[str]) -> None:
    """No group, or an unknown one, exits 4 with a JSON report."""
    assert _run(arguments) == (4, _INVALID)


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_help_lists_the_groups(flag: str) -> None:
    """Help lists the groups and exits zero."""
    code, text = _run([flag])
    assert code == 0
    assert "round-outcomes  export OBSERVATIONS" in text


def test_command_reads_the_arguments_and_output_of_its_process(tmp_path: Path) -> None:
    """An entry script like the installed command's reads a real process's arguments and output."""
    script = tmp_path / "decoder-witness"
    script.write_text(
        "import sys\n\nfrom decoder_witness.command import main\n\nsys.exit(main())\n"
    )
    result = subprocess.run(
        [*COVERED, str(script), "-h"],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("usage: decoder-witness GROUP ARGUMENTS\n")
