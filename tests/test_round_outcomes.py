# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# DECODER-WITNESS — round outcome exporter tests
"""Contract tests of the per-trial round outcome exporter and its command group."""

from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
from importlib import resources
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from jsonschema.protocols import Validator

from decoder_witness.round_outcomes import (
    INPUT_PROFILE,
    MAX_INPUT_BYTES,
    MAX_OBSERVATIONS,
    OUTPUT_PROFILE,
    SCHEMA_ID,
    RoundOutcomeError,
    export_outcomes,
    main,
)

DIGESTS = {"trace_sha256": "a" * 64, "run_sha256": "b" * 64, "config_sha256": "c" * 64}
ROOT = Path(__file__).resolve().parents[1]
COVERED = [
    *(sys.executable, "-m", "coverage", "run"),
    *("--branch", "--parallel-mode", "--source=src"),
]
SCHEMA_PATH = ROOT / "schemas" / f"{SCHEMA_ID}.schema.json"


def _trial(
    name: str, reference: object = "01", decoded: object = "01", cleared: object = True
) -> dict[str, object]:
    return {
        "round_id": name,
        "attempt_id": name + "-attempt",
        "reference_bits": reference,
        "decoded_bits": decoded,
        "syndrome_cleared": cleared,
    }


def _document(rounds: object = None, **overrides: object) -> dict[str, object]:
    document: dict[str, object] = {
        "profile": INPUT_PROFILE,
        **DIGESTS,
        "decoder_revision": "decoder-1.0",
        "evidence": "simulated",
        "rounds": [_trial("r1")] if rounds is None else rounds,
    }
    document.update(overrides)
    return document


def _raw(document: object) -> bytes:
    return json.dumps(document).encode("utf-8")


def _code(raw: Any) -> str:
    with pytest.raises(RoundOutcomeError) as caught:
        export_outcomes(raw)
    assert str(caught.value) == caught.value.code
    return caught.value.code


def _json(value: object) -> Any:
    """Return ``value`` as its JSON document reads back, the form the schema judges."""
    return json.loads(json.dumps(value))


def _outcomes(rounds: list[dict[str, object]]) -> list[object]:
    outcomes: list[dict[str, object]] = _json(export_outcomes(_raw(_document(rounds))))["outcomes"]
    return [row["failed"] for row in outcomes]


def test_sidecar_binds_the_original_bytes_and_identity() -> None:
    """The sidecar names the producer, the exact input bytes and the three artefact digests."""
    raw = _raw(_document([_trial("r1"), _trial("r2", decoded="11")], evidence="measured"))
    sidecar = export_outcomes(raw)
    assert sidecar == {
        "profile": OUTPUT_PROFILE,
        "producer": "DECODER-WITNESS",
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "decoder_revision": "decoder-1.0",
        "evidence": "measured",
        "denominator": "single_round_trial",
        "outcomes": [
            {"round_id": "r1", "attempt_id": "r1-attempt", "failed": False},
            {"round_id": "r2", "attempt_id": "r2-attempt", "failed": True},
        ],
        **DIGESTS,
    }


@pytest.mark.parametrize(
    ("reference", "decoded", "cleared", "failed"),
    [
        ("01", "01", True, False),
        ("01", "11", True, True),
        ("01", "01", False, True),
        ("01", "11", False, True),
        ("01", "01", None, None),
        ("01", "11", None, True),
        (None, "01", True, None),
        ("01", None, True, None),
        (None, None, True, None),
        (None, "01", False, True),
        (None, None, None, None),
    ],
)
def test_composite_outcome_of_every_observation_class(
    reference: object, decoded: object, cleared: object, failed: object
) -> None:
    """A known residual syndrome or bit mismatch fails; only a cleared match succeeds."""
    assert _outcomes([_trial("r1", reference, decoded, cleared)]) == [failed]


def test_an_empty_document_and_the_largest_cohort_are_admitted() -> None:
    """Zero trials and exactly the largest cohort are exported; one more is refused."""
    assert _outcomes([]) == []
    full = [_trial(f"r{index}") for index in range(MAX_OBSERVATIONS)]
    assert len(_outcomes(full)) == MAX_OBSERVATIONS
    assert _code(_raw(_document([*full, _trial("extra")]))) == "too_many_observations"


def test_the_size_limit_is_exact() -> None:
    """A document of exactly the limit is admitted; one byte more is refused."""
    body = _raw(_document())
    exact = body + b" " * (MAX_INPUT_BYTES - len(body))
    assert len(exact) == MAX_INPUT_BYTES
    assert export_outcomes(exact)["source_sha256"] == hashlib.sha256(exact).hexdigest()
    assert _code(exact + b" ") == "document_too_large"


def test_names_and_bits_at_their_bounds() -> None:
    """The longest admitted name and bit string pass; one character more is refused."""
    name = "a" * 128
    trial = {**_trial("r1", "0" * 64, "0" * 64), "round_id": name, "attempt_id": "b" * 128}
    sidecar = export_outcomes(_raw(_document([trial], decoder_revision=name)))
    assert sidecar["decoder_revision"] == name
    assert _code(_raw(_document(decoder_revision=name + "a"))) == "invalid_identity"
    assert _code(_raw(_document([_trial("r1", "0" * 65, "0" * 65)]))) == "invalid_logical_bits"


@pytest.mark.parametrize(
    ("raw", "code"),
    [
        ("text", "expected_bytes"),
        (bytearray(b"{}"), "expected_bytes"),
        (b"\xff", "invalid_json"),
        (b"{", "invalid_json"),
        (b"[" * 200_000, "invalid_json"),
        (b'{"a": ' + b"9" * 5000 + b"}", "invalid_json"),
        (b'{"profile": 1, "profile": 2}', "duplicate_field"),
        (b"[]", "unexpected_fields"),
        (_raw(sorted(_document())), "unexpected_fields"),
        (
            _raw({key: value for key, value in _document().items() if key != "evidence"}),
            "unexpected_fields",
        ),
        (_raw(_document(extra=1)), "unexpected_fields"),
        (_raw(_document(profile="decode-observables.v2")), "invalid_profile"),
        (_raw(_document(evidence="estimated")), "invalid_evidence"),
        (_raw(_document(trace_sha256="A" * 64)), "invalid_digest"),
        (_raw(_document(run_sha256="b" * 63)), "invalid_digest"),
        (_raw(_document(config_sha256=7)), "invalid_digest"),
        (_raw(_document(decoder_revision="-leading")), "invalid_identity"),
        (_raw(_document(decoder_revision=3)), "invalid_identity"),
        (_raw(_document(rounds={})), "invalid_rounds"),
        (_raw(_document(rounds=[list[object]()])), "invalid_trial"),
        (_raw(_document(rounds=[sorted(_trial("r1"))])), "invalid_trial"),
        (_raw(_document(rounds=[{**_trial("r1"), "extra": 1}])), "invalid_trial"),
        (_raw(_document(rounds=[{"round_id": "r1"}])), "invalid_trial"),
        (_raw(_document(rounds=[_trial("")])), "invalid_identity"),
        (_raw(_document(rounds=[{**_trial("r1"), "attempt_id": "a b"}])), "invalid_identity"),
        (_raw(_document(rounds=[_trial("r1", reference="012")])), "invalid_logical_bits"),
        (_raw(_document(rounds=[_trial("r1", decoded="")])), "invalid_logical_bits"),
        (_raw(_document(rounds=[_trial("r1", reference=1)])), "invalid_logical_bits"),
        (_raw(_document(rounds=[_trial("r1", cleared=1)])), "invalid_syndrome_state"),
        (_raw(_document(rounds=[_trial("r1", cleared="true")])), "invalid_syndrome_state"),
        (_raw(_document(rounds=[_trial("r1", "01", "011")])), "inconsistent_logical_width"),
        (
            _raw(_document(rounds=[_trial("r1"), _trial("r2", None, "011")])),
            "inconsistent_logical_width",
        ),
    ],
)
def test_refusals_name_their_reason(raw: object, code: str) -> None:
    """Every malformed or inconsistent document is refused with its stable code."""
    assert _code(raw) == code


def test_a_repeated_round_or_attempt_is_refused_separately() -> None:
    """A repeated round name and a repeated attempt name are each refused on their own."""
    same_round = [_trial("r1"), {**_trial("r1"), "attempt_id": "other"}]
    same_attempt = [_trial("r1"), {**_trial("r2"), "attempt_id": "r1-attempt"}]
    assert _code(_raw(_document(same_round))) == "duplicate_trial"
    assert _code(_raw(_document(same_attempt))) == "duplicate_trial"


def test_width_is_checked_across_trials_and_ignores_unobserved_bits() -> None:
    """Unobserved bits set no width; the first observed width binds every later trial."""
    assert _outcomes([_trial("r1", None, None), _trial("r2", "011", "011")]) == [None, False]


def _run(arguments: list[str]) -> tuple[int, str]:
    stream = io.StringIO()
    return main(arguments, output=stream), stream.getvalue()


def test_export_prints_the_sidecar_of_the_original_file(tmp_path: Path) -> None:
    """The group prints the sorted sidecar of the file's exact bytes and exits zero."""
    raw = _raw(_document([_trial("r1", decoded="11")]))
    path = tmp_path / "observations.json"
    path.write_bytes(raw)
    code, text = _run(["export", str(path)])
    assert code == 0
    assert text == json.dumps(export_outcomes(raw), sort_keys=True) + "\n"


def test_export_reports_refused_unavailable_and_invalid_invocations(tmp_path: Path) -> None:
    """A refused document exits 2, an unreadable path 3 and a wrong invocation 4."""
    bad = tmp_path / "bad.json"
    bad.write_bytes(b"[]")
    assert _run(["export", str(bad)]) == (2, '{"code": "unexpected_fields", "status": "refused"}\n')
    large = tmp_path / "large.json"
    large.write_bytes(b" " * (MAX_INPUT_BYTES + 1))
    assert _run(["export", str(large)]) == (
        2,
        '{"code": "document_too_large", "status": "refused"}\n',
    )
    missing = _run(["export", str(tmp_path / "absent.json")])
    assert missing == (3, '{"code": "input_unavailable", "status": "unavailable"}\n')
    assert _run(["export", str(tmp_path)])[0] == 3
    good = tmp_path / "good.json"
    good.write_bytes(_raw(_document()))
    invalid = '{"code": "invalid_arguments", "status": "invalid_invocation"}\n'
    for arguments in ([], ["export"], ["export", str(good), "more"], ["import", str(good)]):
        assert _run(arguments) == (4, invalid)


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_help_prints_the_usage(flag: str) -> None:
    """Help names the invocation and exits zero."""
    code, text = _run([flag])
    assert code == 0
    assert text.startswith("usage: decoder-witness round-outcomes export OBSERVATIONS\n")


def test_group_reads_the_arguments_and_output_of_its_process(tmp_path: Path) -> None:
    """An entry script like the installed command's reads a real process's arguments and output."""
    script = tmp_path / "decoder-witness"
    script.write_text(
        "import sys\n\nfrom decoder_witness.round_outcomes import main\n\nsys.exit(main())\n"
    )
    result = subprocess.run(
        [*COVERED, str(script), "--help"],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("usage: decoder-witness round-outcomes")


def _validator() -> Validator:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["$id"] == SCHEMA_ID
    return Draft202012Validator(schema)


def test_packaged_schema_equals_repository_schema() -> None:
    """Keep the packaged schema byte-identical to the repository's schema."""
    packaged = resources.files("decoder_witness").joinpath("schemas/round_outcome.v1.schema.json")
    assert packaged.read_bytes() == SCHEMA_PATH.read_bytes()


def test_every_exported_sidecar_satisfies_the_schema() -> None:
    """Sidecars of every outcome class, of no trial and of measured evidence validate."""
    validator = _validator()
    rounds = [
        _trial("r1"),
        _trial("r2", decoded="11"),
        _trial("r3", None, None, None),
        _trial("r4", cleared=False),
    ]
    for document in (_document(rounds), _document([]), _document(evidence="measured")):
        assert list(validator.iter_errors(_json(export_outcomes(_raw(document))))) == []


@pytest.mark.parametrize(
    "change",
    [
        {"profile": "decode-logical-rounds.v2"},
        {"producer": "another"},
        {"denominator": "repeated_round"},
        {"evidence": "estimated"},
        {"source_sha256": "A" * 64},
        {"decoder_revision": ""},
        {"extra": 1},
        {"outcomes": [{"round_id": "r1", "attempt_id": "a1", "failed": "no"}]},
        {"outcomes": [{"round_id": "r1", "attempt_id": "a1"}]},
        {"outcomes": [{"round_id": "r1", "attempt_id": "a1", "failed": None, "extra": 1}]},
    ],
)
def test_the_schema_refuses_a_changed_sidecar(change: dict[str, Any]) -> None:
    """A sidecar with a changed constant, format or field does not satisfy the schema."""
    sidecar: dict[str, Any] = _json(export_outcomes(_raw(_document())))
    assert list(_validator().iter_errors({**sidecar, **change})) != []
    missing = {key: value for key, value in sidecar.items() if key != "outcomes"}
    assert list(_validator().iter_errors(missing)) != []
