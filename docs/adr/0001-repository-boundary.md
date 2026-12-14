<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
DECODER-WITNESS — repository foundation
-->

# Decision: keep independent decoder evaluation in Decoder Witness

## Context

A decoder evaluated on its author's own data and denominator cannot be compared with another. An independent tool with identified syndrome data, a named reference decoder and one stated denominator lets any decoder be evaluated the same way, with unknown outcomes kept.

## Decision

**What Decoder Witness owns:**

- syndrome data set;
- decoder identity;
- round outcome;
- comparison report.

**What it imports:** none from the group's other repositories; it reads their public records by digest.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| error-correcting codes and their circuits | SCPN QC QEC |
| timing and benchmark runs | SCPN QC Bench |
| hardware execution | SCPN QC HAL |

## Consequences

**What can be qualified now:** repository governance and validation tooling, before domain code exists.

**What it cannot qualify:** unimplemented schemas, checks or records.

**Architectural consequences:**

- Syndrome data sets are identified by digest and carry their licence.
- Reports state their denominator and keep unknown outcomes.
- A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.
