<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
DECODER-WITNESS — repository foundation
-->

# Validation

This checkout's repository foundation is under qualification. Another repository's tests or coverage do not qualify it.

**Not qualified here:**

- any record schema;
- any decoder comparison or logical error rate.

## Maintained scope

The Python repository controls and their dedicated tests are enrolled in:

- Ruff linting and formatting;
- strict mypy;
- native NumPy-style documentation;
- statement and branch coverage.

**Coverage target:** full meaningful coverage of every maintained source file.

**Test surface:** each repository control exposes a public entry point tested on both success and refusal paths.

## Round outcomes

The first implemented capability is the round outcome exporter, `decoder_witness.round_outcomes`, run as `decoder-witness round-outcomes export` through the command module `decoder_witness.command`.

**What its tests establish** (`tests/test_round_outcomes.py`, `tests/test_command.py`):

- the sidecar names the SHA-256 of the exact input bytes and the three artefact digests;
- the outcome of every observation class: a known residual syndrome or bit mismatch fails, only a cleared match succeeds, and anything else stays undecided;
- the size, cohort, name and bit-width limits are exact at their bounds;
- every malformed, inconsistent or repeated input is refused with its stable code, and nothing is normalised silently;
- every exported sidecar satisfies the schema `decoder_witness.round_outcome.v1`, whose packaged copy is byte-identical to the repository's, and a changed sidecar does not.

**Installed artefact.** The preflight builds the wheel offline from the hash-locked environment, installs it in a fresh environment outside the checkout and runs the command from the installed package. It also checks that two builds from separate exports are byte-identical, and that removing or weakening any decision guard of the package makes a test fail.

**Limits.** The tests use synthetic observation documents. The outcome is a composite recovery outcome: a residual syndrome with matching bits counts as failed, so it is not a logical error rate. No decoder is run, no experiment is authenticated and no statistical statement is made.

## Local and CI entry points

- **Environment:** the selected interpreter and hash-locked dependencies in [Contributing](CONTRIBUTING.md).
- **Named make targets:** inspect their declared local scopes only.
- **Full runs:** full `make ci` and `make preflight` belong in CI or in an admitted pre-push environment.
- **Partial preflight:** records omitted checks as not run and never clears whole-repository acceptance.
- **Public CI:** runs on public material only.

## Evidence limits

- **Reports.** A report holds for its data set, decoders, denominator and noise conditions.
- **Workflows.** A static workflow policy check is not hosted execution.

**The maintained repository controls do not establish:**

- domain correctness;
- a release or DOI;
- hosted acceptance.
