<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
DECODER-WITNESS — repository foundation
-->

# Repository architecture

## Current executable tooling

**What it contains:** the repository's metadata, source-provenance, workflow, dependency-alignment, documentation, inventory and preflight controls.

**What each control does:** it inspects its fixed, declared local scope.

**What received metadata cannot do:** select another acceptance policy or grant domain authority.

Foundation qualification is in progress.

## Intended domain boundaries

| Record | Responsibility | Required evidence |
| --- | --- | --- |
| Syndrome data set | Released shot data with its code, noise conditions and licence | Digest, licence and stated noise conditions |
| Decoder identity | One decoder at an exact revision and configuration | Name, revision and configuration digest |
| Round outcome | The logical outcome of one trial: success, failure or unknown | Reference bits, decoded bits and syndrome state kept |
| Comparison report | The logical error of each decoder on one data set | Denominator and uncertainty interval stated |

## Isolation

- **Withheld outcomes.** A decoder under evaluation never reads the reference outcomes.
- **Dependencies.** A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

## Planned record schemas

- `decoder_witness.syndrome_dataset.v1`
- `decoder_witness.decoder_identity.v1`
- `decoder_witness.round_outcome.v1`
- `decoder_witness.comparison_report.v1`

These are planned identifiers. None of them is registered or qualified here.

Read [validation tooling](validation-tooling.md) for the executable repository interfaces.
