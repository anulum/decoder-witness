<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
DECODER-WITNESS — repository foundation
-->

<p align="center">
  <img src="docs/assets/decoder_witness_header.png" width="1280" alt="Decoder Witness — a shared syndrome stream tests decoders against withheld logical outcomes">
</p>

# Decoder Witness

[![Repository correctness](https://github.com/anulum/decoder-witness/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/decoder-witness/actions/workflows/ci.yml)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

Decoder Witness is being built as an independent evidence tool: it evaluates decoders of quantum error-correcting codes on identified syndrome data against withheld logical outcomes, and reports the logical error with a stated denominator and uncertainty. It covers:

- released syndrome data sets, each with its noise conditions, licence and digest;
- decoder identity at an exact revision and configuration, including a named reference decoder;
- one logical outcome per trial, with unknown outcomes kept apart from failures;
- a comparison report whose denominator and interval are stated.

Decoder Witness is part of the **SCPN Quantum Computing Systems** group (SCPN-QUANTUM-COMPUTING-SYSTEMS). The [group and project map](https://github.com/anulum/scpn-quantum-control/blob/main/docs/ecosystem.md) shows the group's repositories, their dependencies and where this repository sits.

**What this checkout holds:** repository validation tooling, documentation and the first implemented capability, the round outcome exporter. Full foundation qualification is in progress.

There is no compare or report command, no registered record format, and no syndrome data set, decoder comparison or logical error rate.

**What does not exist yet:**

- a syndrome data set or its licence record;
- a reference decoder or its CI;
- a decoder comparison or logical error rate;
- a registered record schema.

## Boundary

**What this project owns:**

| Record | Scope |
|---|---|
| Syndrome data set | Released shot data with its code, noise conditions and licence |
| Decoder identity | One decoder at an exact revision and configuration |
| Round outcome | The logical outcome of one trial: success, failure or unknown |
| Comparison report | The logical error of each decoder on one data set |

**Static imports:** none from the group's other repositories; it reads their public records by digest. A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

**Records read without importing their code:**

| Source | Records consumed |
|---|---|
| Decoders under evaluation | their released versions and the outcomes they report, by digest |
| Published syndrome data | released data sets under their own licences, by digest |

**Downstream:** library and command-line users, and the Studio typed-document viewer, read its reports by digest.

**Explicit non-claims and operating boundaries:**

- A data set without a licence, a decoder without an exact revision or a changed denominator is refused.
- An unknown outcome is never counted as a success or as a failure.
- It is independent of what it checks: it never imports another repository's internals and reads only public records and releases, by digest.

## Current tooling

Repository controls inspect:

- metadata and source attribution;
- workflows and dependency alignment;
- native documentation and repository inventory;
- preflight orchestration.

Metadata declares computational-prototype maturity with one implemented capability, the round outcome exporter, and an empty claim inventory.

## Round outcomes

`decoder_witness.round_outcomes` converts one bounded observation document into one recovery outcome per single-round trial. The command `decoder-witness round-outcomes export` reads a `decode-observables.v1` document and prints its `decode-logical-rounds.v1` sidecar. The outcome is a composite of syndrome state and bit comparison, not a logical error rate, and undecided trials stay undecided. See the [round outcomes reference](docs/api/round-outcomes.md) and [Validation](VALIDATION.md#round-outcomes).

- Use the exact environment in [Contributing](CONTRIBUTING.md).
- Full CI and preflight belong in CI or in an explicitly admitted pre-push environment.
- See [Validation](VALIDATION.md) for the maintained validation scope.

## Intended evidence

Every comparison report will name its syndrome data set, each decoder at an exact revision, the denominator and the uncertainty interval, and will keep unknown outcomes apart from failures.

Of the planned record schemas, only the round outcome sidecar schema is qualified here, through its exporter and tests. None is registered.

## Documentation and support

Read [Architecture](ARCHITECTURE.md), [support](SUPPORT.md), [security reporting](SECURITY.md) and [citation metadata](CITATION.cff).

**Not claimed:**

- a hosted service, released package or DOI;
- a public CI status;
- a syndrome data set, a decoder comparison or a logical error rate.

## Licence

Source is licensed under [AGPL-3.0-or-later](LICENSE). A commercial licence is available through the contact in [NOTICE](NOTICE.md).

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/brand/anulum_aaa_transparent.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-12-02. Requests for permission: contact the
rightsholder through the contact listed in this repository.
