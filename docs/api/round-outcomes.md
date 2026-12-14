<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
DECODER-WITNESS — round outcomes reference
-->

# Round outcomes

`decoder_witness.round_outcomes` converts one bounded observation document into one recovery outcome per single-round trial, for replay by a timing or benchmark reader:

```text
decoder-witness round-outcomes export OBSERVATIONS
```

## Input

One UTF-8 JSON object of at most 4 MiB with exactly these fields:

| Field | Value |
| --- | --- |
| `profile` | `decode-observables.v1` |
| `trace_sha256`, `run_sha256`, `config_sha256` | 64 lower-case hexadecimal digits each |
| `decoder_revision` | a name |
| `evidence` | `simulated` or `measured` |
| `rounds` | at most 8,192 trials |

Each trial has exactly `round_id`, `attempt_id`, `reference_bits`, `decoded_bits` and `syndrome_cleared`.

- **Names.** 1 to 128 ASCII letters, digits, hyphens, dots or underscores, beginning with a letter or digit. Round names are unique, and so are attempt names.
- **Bits.** 1 to 64 characters `0` or `1`, in one shared logical basis and order; every observed value has the same width. An unobserved value is `null`.
- **Syndrome state.** `true`, `false` or `null`.

## Output

A sidecar of profile `decode-logical-rounds.v1`: the producer, the SHA-256 of the exact input bytes, the three artefact digests, the decoder revision, the evidence class, the denominator `single_round_trial`, and one `failed` value per trial in input order. Its structure is the JSON Schema `decoder_witness.round_outcome.v1`, hosted in `schemas/` and packaged with the module.

`failed` is a **composite recovery outcome**, not a pure logical error:

| Syndrome cleared | Bits | `failed` |
| --- | --- | --- |
| `false` | any | `true` |
| any | differ | `true` |
| `true` | match | `false` |
| otherwise | | `null` |

A residual syndrome with matching bits is therefore reported as failed, and an undecided trial is never counted as a success or a failure. A consumer that needs the logical mismatch and the residual syndrome as separate observables reads the observation document itself.

## Refusals

A refused document exits 2 with `{"code": ..., "status": "refused"}`. The codes are `expected_bytes`, `document_too_large`, `invalid_json`, `duplicate_field`, `unexpected_fields`, `invalid_profile`, `invalid_evidence`, `invalid_digest`, `invalid_identity`, `invalid_rounds`, `too_many_observations`, `invalid_trial`, `duplicate_trial`, `invalid_logical_bits`, `invalid_syndrome_state` and `inconsistent_logical_width`.

## Limits

The module compares supplied outcomes. It neither runs nor authenticates the experiment, and it makes no statistical statement: aggregate memory experiments with repeated syndrome rounds need their own model.

::: decoder_witness.round_outcomes
