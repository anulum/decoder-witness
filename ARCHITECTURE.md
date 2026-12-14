<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
DECODER-WITNESS — repository foundation
-->

# Architecture

## Current executable surface

The checkout contains:

- repository validation tooling;
- dedicated tests;
- workflow definitions;
- native documentation.

One domain component of Decoder Witness is implemented: the round outcome exporter `decoder_witness.round_outcomes`. The metadata lists it as the only capability and its sidecar schema as the only qualified record format; the claim inventory is empty.

## Intended data flow

1. **Identify.** The syndrome data set and each decoder are identified by digest and revision.
2. **Decode.** Each decoder processes the same syndrome stream; logical outcomes stay withheld until comparison.
3. **Compare.** Each trial's decoded bits are compared with its reference; unknown outcomes are kept.
4. **Report.** The logical error is reported with its denominator and interval.

## Ownership

**This project owns** the planned Decoder Witness records and their boundary rules.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| error-correcting codes and their circuits | SCPN QC QEC |
| timing and benchmark runs | SCPN QC Bench |
| hardware execution | SCPN QC HAL |

## Interpretation

- **Stated denominator.** A logical error rate is read only with its denominator and interval.
- **Unknown is not failure.** Trials that cannot be decided are reported separately.

Read [the documentation architecture](docs/ARCHITECTURE.md) for the planned records, domain rules and schema identifiers.
