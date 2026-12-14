# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# DECODER-WITNESS — per-trial round outcomes for replay
"""Export one recovery outcome per single-round trial from a bounded observation document.

The input is one UTF-8 JSON object of profile ``decode-observables.v1``: three artefact
digests, the decoder revision, the evidence class and the trials. Each trial names its
round and attempt and gives the prepared logical bits, the decoded logical bits and
whether the syndrome was cleared; any of the three may be ``null`` when it was not
observed.

The output is a sidecar of profile ``decode-logical-rounds.v1`` with one ``failed``
value per trial. That value is a **composite recovery outcome**, not a pure logical
error:

- ``true`` when the syndrome is known not to be cleared, or the bits are known to differ;
- ``false`` when the syndrome is known to be cleared and the bits are known to match;
- ``null`` otherwise, so an undecided trial is never counted as a success or a failure.

A residual syndrome with matching bits is therefore reported as failed. A consumer that
needs the logical mismatch and the residual syndrome as separate observables must read
the observation document itself.

Run it as ``decoder-witness round-outcomes export OBSERVATIONS``. The module compares
supplied outcomes; it neither runs nor authenticates the experiment.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

__all__ = ["RoundOutcomeError", "export_outcomes", "main"]

#: Identifier of the JSON Schema of the sidecar, hosted in ``schemas/`` and packaged.
SCHEMA_ID = "decoder_witness.round_outcome.v1"

#: Profile of the observation document read.
INPUT_PROFILE = "decode-observables.v1"
#: Profile of the sidecar written.
OUTPUT_PROFILE = "decode-logical-rounds.v1"
#: Largest admitted observation document, in bytes (4 MiB).
MAX_INPUT_BYTES = 4 * 1024 * 1024
#: Largest admitted number of trials in one document.
MAX_OBSERVATIONS = 8192

_IDENTITY = ("trace_sha256", "run_sha256", "config_sha256")
_DOCUMENT_FIELDS = frozenset({"profile", *_IDENTITY, "decoder_revision", "evidence", "rounds"})
_TRIAL_FIELDS = frozenset(
    {"round_id", "attempt_id", "reference_bits", "decoded_bits", "syndrome_cleared"}
)
_EVIDENCE = ("simulated", "measured")
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_BITS = re.compile(r"[01]{1,64}")
_DIGEST = re.compile(r"[0-9a-f]{64}")

_USAGE = (
    "usage: decoder-witness round-outcomes export OBSERVATIONS\n"
    "Read one decode-observables.v1 document and print its decode-logical-rounds.v1 sidecar.\n"
    "Exit 0 exported, 2 refused, 3 unavailable input, 4 invalid invocation.\n"
)


class RoundOutcomeError(ValueError):
    """An observation document that is refused.

    Parameters
    ----------
    code : str
        The stable refusal code, also available as :attr:`code`.
    """

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Build one JSON object, refusing a repeated key."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise RoundOutcomeError("duplicate_field")
        result[key] = value
    return result


def _name(value: object) -> str:
    """Return an admitted round, attempt or revision name."""
    if not isinstance(value, str) or _NAME.fullmatch(value) is None:
        raise RoundOutcomeError("invalid_identity")
    return value


def _bits(value: object) -> str | None:
    """Return admitted logical bits, or ``None`` for an unobserved value."""
    if value is None:
        return None
    if not isinstance(value, str) or _BITS.fullmatch(value) is None:
        raise RoundOutcomeError("invalid_logical_bits")
    return value


def _failed(cleared: bool | None, mismatch: bool | None) -> bool | None:
    """Return the composite recovery outcome of one trial."""
    if cleared is False or mismatch is True:
        return True
    if cleared is True and mismatch is False:
        return False
    return None


def export_outcomes(raw: bytes) -> dict[str, object]:
    """Compare the prepared and decoded logical bits of each named single-round trial.

    Parameters
    ----------
    raw : bytes
        The original bytes of one ``decode-observables.v1`` document, at most
        :data:`MAX_INPUT_BYTES` long.

    Returns
    -------
    dict
        The ``decode-logical-rounds.v1`` sidecar: producer, SHA-256 of ``raw``, the three
        artefact digests, decoder revision, evidence class, the denominator
        ``single_round_trial`` and one ``failed`` value per trial in input order.

    Raises
    ------
    RoundOutcomeError
        When the document is not bytes, too large, not strict UTF-8 JSON, or breaks the
        profile; :attr:`RoundOutcomeError.code` names the reason.
    """
    if not isinstance(raw, bytes):
        raise RoundOutcomeError("expected_bytes")
    if len(raw) > MAX_INPUT_BYTES:
        raise RoundOutcomeError("document_too_large")
    try:
        document = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs)
    except (UnicodeError, RecursionError, json.JSONDecodeError) as error:
        raise RoundOutcomeError("invalid_json") from error
    if not isinstance(document, dict) or set(document) != _DOCUMENT_FIELDS:
        raise RoundOutcomeError("unexpected_fields")
    if document["profile"] != INPUT_PROFILE:
        raise RoundOutcomeError("invalid_profile")
    if document["evidence"] not in _EVIDENCE:
        raise RoundOutcomeError("invalid_evidence")
    for key in _IDENTITY:
        digest = document[key]
        if not isinstance(digest, str) or _DIGEST.fullmatch(digest) is None:
            raise RoundOutcomeError("invalid_digest")
    revision = _name(document["decoder_revision"])
    rows = document["rounds"]
    if not isinstance(rows, list):
        raise RoundOutcomeError("invalid_rounds")
    if len(rows) > MAX_OBSERVATIONS:
        raise RoundOutcomeError("too_many_observations")
    seen_rounds: set[str] = set()
    seen_attempts: set[str] = set()
    outcomes: list[dict[str, object]] = []
    width: int | None = None
    for row in rows:
        if not isinstance(row, dict) or set(row) != _TRIAL_FIELDS:
            raise RoundOutcomeError("invalid_trial")
        round_id, attempt_id = _name(row["round_id"]), _name(row["attempt_id"])
        if round_id in seen_rounds or attempt_id in seen_attempts:
            raise RoundOutcomeError("duplicate_trial")
        seen_rounds.add(round_id)
        seen_attempts.add(attempt_id)
        reference, decoded = _bits(row["reference_bits"]), _bits(row["decoded_bits"])
        cleared = row["syndrome_cleared"]
        if cleared is not None and type(cleared) is not bool:
            raise RoundOutcomeError("invalid_syndrome_state")
        for known in (reference, decoded):
            if known is None:
                continue
            if width is not None and len(known) != width:
                raise RoundOutcomeError("inconsistent_logical_width")
            width = len(known)
        mismatch = None if reference is None or decoded is None else reference != decoded
        outcomes.append(
            {"round_id": round_id, "attempt_id": attempt_id, "failed": _failed(cleared, mismatch)}
        )
    return {
        "profile": OUTPUT_PROFILE,
        "producer": "DECODER-WITNESS",
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "decoder_revision": revision,
        "evidence": document["evidence"],
        "denominator": "single_round_trial",
        "outcomes": outcomes,
        **{key: document[key] for key in _IDENTITY},
    }


def main(argv: Sequence[str] | None = None, *, output: TextIO | None = None) -> int:
    """Run ``round-outcomes export`` and return its exit code.

    Parameters
    ----------
    argv : sequence of str or None, optional
        ``export OBSERVATIONS``, where ``OBSERVATIONS`` is the path of the observation
        document. Defaults to the process arguments. ``--help`` prints the usage.
    output : text stream or None, optional
        Report destination, defaulting to standard output.

    Returns
    -------
    int
        0 with the sidecar; 2 with a ``refused`` report naming the code; 3 with an
        ``unavailable`` report when the file cannot be read; 4 with an
        ``invalid_invocation`` report. Help exits zero.
    """
    stream = sys.stdout if output is None else output
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments in (["--help"], ["-h"]):
        stream.write(_USAGE)
        return 0
    if len(arguments) != 2 or arguments[0] != "export":
        report = {"code": "invalid_arguments", "status": "invalid_invocation"}
        stream.write(json.dumps(report, sort_keys=True) + "\n")
        return 4
    try:
        with Path(arguments[1]).open("rb") as handle:
            raw = handle.read(MAX_INPUT_BYTES + 1)
    except OSError:
        stream.write(json.dumps({"code": "input_unavailable", "status": "unavailable"}) + "\n")
        return 3
    try:
        sidecar = export_outcomes(raw)
    except RoundOutcomeError as error:
        stream.write(json.dumps({"code": error.code, "status": "refused"}, sort_keys=True) + "\n")
        return 2
    stream.write(json.dumps(sidecar, sort_keys=True) + "\n")
    return 0
